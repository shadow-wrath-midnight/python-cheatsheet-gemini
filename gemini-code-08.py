"""
Paginated Financial Table Scraper -> MySQL Upsert Pipeline:
1. Scrapes paginated HTML tables via requests.Session + BeautifulSoup with rate limiting.
2. Cleans numeric columns and normalizes rows into a pandas DataFrame.
3. Upserts cleaned DataFrame rows into MySQL using parameterized queries and executemany().
"""

from dataclasses import dataclass
import os
import random
import time
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import mysql.connector
from mysql.connector import Error as MySQLError
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# This is how you define scraper configuration settings in an immutable dataclass.
@dataclass(frozen=True)
class ScraperConfig:
    base_url: str
    page_param: str = "page"
    start_page: int = 1
    max_pages: int = 10
    min_delay_sec: float = 1.0
    max_delay_sec: float = 2.0
    connect_timeout: float = 5.0
    read_timeout: float = 15.0


# This is how you create a requests.Session with retries, timeouts, and headers.
def build_session(connect_timeout: float = 5.0, read_timeout: float = 15.0) -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; FinancialTableCollector/1.0)",
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })

    retry_policy = Retry(
        total=3,
        backoff_factor=0.75,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry_policy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    session.default_timeout = (connect_timeout, read_timeout)  # type: ignore[attr-defined]
    return session


# This is how you pause between page requests to respect server rate limits.
def sleep_between_requests(min_delay: float, max_delay: float) -> None:
    if max_delay <= 0:
        return
    time.sleep(random.uniform(min(min_delay, max_delay), max(min_delay, max_delay)))


# This is how you fetch a single HTML page using the shared Session.
def fetch_html(session: requests.Session, url: str, params: dict[str, Any] | None = None) -> str:
    timeout = getattr(session, "default_timeout", (5.0, 15.0))
    response = session.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    return response.text


# This is how you parse HTML table rows into dictionaries using BeautifulSoup.
def parse_financial_table(html: str, table_selector: str = "table.financial-data") -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one(table_selector)
    if table is None:
        return []

    headers: list[str] = []
    header_cells = table.select("thead th") or table.select("tr th")
    for idx, th in enumerate(header_cells):
        header_text = " ".join(th.get_text(" ", strip=True).split())
        headers.append(header_text or f"column_{idx + 1}")

    body_rows = table.select("tbody tr") or table.select("tr")
    parsed_rows: list[dict[str, str]] = []

    for tr in body_rows:
        cells = tr.find_all("td")
        if not cells:
            continue

        if not headers:
            headers = [f"column_{i + 1}" for i in range(len(cells))]

        row_dict: dict[str, str] = {}
        for idx, td in enumerate(cells):
            col_name = headers[idx] if idx < len(headers) else f"column_{idx + 1}"
            row_dict[col_name] = " ".join(td.get_text(" ", strip=True).split())

        if any(row_dict.values()):
            parsed_rows.append(row_dict)

    return parsed_rows


# This is how you resolve a "Next" pagination link relative to the current URL.
def find_next_page_url(html: str, current_url: str, next_selector: str = "a.next-page") -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one(next_selector)
    if next_link and next_link.get("href"):
        return urljoin(current_url, str(next_link["href"]))
    return None


# This is how you scrape paginated pages into a deduplicated pandas DataFrame.
def scrape_paginated_tables(
    config: ScraperConfig,
    table_selector: str = "table.financial-data",
    stop_when_no_next_link: bool = False,
) -> pd.DataFrame:
    session = build_session(config.connect_timeout, config.read_timeout)
    all_rows: list[dict[str, str]] = []
    seen_page_signatures: set[tuple[tuple[str, str], ...]] = set()

    try:
        current_url = config.base_url
        page_num = config.start_page

        while page_num < config.start_page + config.max_pages:
            if page_num > config.start_page:
                sleep_between_requests(config.min_delay_sec, config.max_delay_sec)

            params = {config.page_param: page_num} if current_url == config.base_url else None
            html = fetch_html(session, current_url, params=params)
            page_rows = parse_financial_table(html, table_selector=table_selector)

            if not page_rows:
                break

            page_sig = tuple(tuple(sorted(r.items())) for r in page_rows)
            if page_sig in seen_page_signatures:
                break
            seen_page_signatures.add(page_sig)

            for r in page_rows:
                r["_page"] = str(page_num)
            all_rows.extend(page_rows)

            if stop_when_no_next_link:
                next_url = find_next_page_url(html, current_url)
                if not next_url:
                    break
                current_url = next_url

            page_num += 1
    finally:
        session.close()

    if not all_rows:
        return pd.DataFrame()

    return pd.DataFrame(all_rows).drop_duplicates().reset_index(drop=True)


# This is how you clean currency, comma, percentage, and parenthesized negative strings into floats.
def clean_numeric_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    cleaned = df.copy()
    for col in columns:
        if col not in cleaned.columns:
            continue
        series = (
            cleaned[col]
            .astype(str)
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.replace("%", "", regex=False)
            .str.strip()
        )
        series = series.str.replace(r"^\((.+)\)$", r"-\1", regex=True)
        cleaned[col] = pd.to_numeric(series, errors="coerce")
    return cleaned


# This is how you normalize a cleaned DataFrame into a list of tuples ready for MySQL binding.
def dataframe_to_upsert_rows(df: pd.DataFrame) -> list[tuple[Any, ...]]:
    if df.empty:
        return []

    working = df.copy()
    working["Ticker"] = working["Ticker"].astype(str).str.strip().str.upper()
    working = working.dropna(subset=["Ticker", "Price", "Change"])

    # Replace NaN/NaT with None so MySQL receives SQL NULL instead of float('nan')
    working = working.astype(object).where(pd.notna(working), None)

    rows: list[tuple[Any, ...]] = [
        (
            str(row.Ticker),
            float(row.Price) if row.Price is not None else None,
            float(row.Change) if row.Change is not None else None,
            int(row._page) if getattr(row, "_page", None) is not None else 1,
        )
        for row in working.itertuples(index=False)
    ]
    return rows


# This is how you open a MySQL connection using environment variables.
def get_mysql_connection() -> mysql.connector.MySQLConnection:
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "market_data"),
        autocommit=False,
    )


# This is how you create the target table with a unique key on Ticker so ON DUPLICATE KEY UPDATE works.
def ensure_scraped_table(conn: mysql.connector.MySQLConnection) -> None:
    create_sql = """
        CREATE TABLE IF NOT EXISTS scraped_financial_quotes (
            ticker VARCHAR(24) NOT NULL PRIMARY KEY,
            price DECIMAL(14, 4) NULL,
            change_pct DECIMAL(10, 4) NULL,
            source_page INT NOT NULL DEFAULT 1,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    with conn.cursor() as cursor:
        cursor.execute(create_sql)
    conn.commit()


# This is how you upsert cleaned DataFrame rows in batches using parameterized queries and executemany().
def upsert_scraped_rows(
    conn: mysql.connector.MySQLConnection,
    rows: list[tuple[Any, ...]],
    batch_size: int = 500,
) -> int:
    if not rows:
        return 0

    upsert_sql = """
        INSERT INTO scraped_financial_quotes (ticker, price, change_pct, source_page)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            price = VALUES(price),
            change_pct = VALUES(change_pct),
            source_page = VALUES(source_page);
    """
    total_affected = 0

    try:
        with conn.cursor() as cursor:
            for start in range(0, len(rows), batch_size):
                batch = rows[start : start + batch_size]
                cursor.executemany(upsert_sql, batch)
                total_affected += cursor.rowcount
        conn.commit()
        return total_affected
    except MySQLError:
        conn.rollback()
        raise


# This is how you test DataFrame cleaning and row tuple preparation offline before connecting to MySQL.
def run_offline_dry_run() -> list[tuple[Any, ...]]:
    sample_html = """
    <html><body>
      <table class="financial-data">
        <thead><tr><th>Ticker</th><th>Price</th><th>Change</th></tr></thead>
        <tbody>
          <tr><td>aapl</td><td>$242.10</td><td>+1.25%</td></tr>
          <tr><td>msft</td><td>$438.50</td><td>(0.40%)</td></tr>
          <tr><td>nvda</td><td>$1,120.75</td><td>+3.80%</td></tr>
        </tbody>
      </table>
    </body></html>
    """
    raw_rows = parse_financial_table(sample_html, table_selector="table.financial-data")
    for r in raw_rows:
        r["_page"] = "1"

    df_raw = pd.DataFrame(raw_rows)
    df_clean = clean_numeric_columns(df_raw, columns=["Price", "Change"])
    prepared_rows = dataframe_to_upsert_rows(df_clean)
    print("Prepared rows for executemany():", prepared_rows)
    return prepared_rows


if __name__ == "__main__":
    prepared = run_offline_dry_run()

    # Uncomment below to run against a live page and MySQL database:
    # cfg = ScraperConfig(
    #     base_url="https://example.com/financials",
    #     page_param="page",
    #     start_page=1,
    #     max_pages=5,
    #     min_delay_sec=1.5,
    #     max_delay_sec=3.0,
    # )
    # scraped_df = scrape_paginated_tables(cfg, table_selector="table.financial-data")
    # cleaned_df = clean_numeric_columns(scraped_df, columns=["Price", "Change"])
    # rows_to_save = dataframe_to_upsert_rows(cleaned_df)
    #
    # conn = get_mysql_connection()
    # try:
    #     ensure_scraped_table(conn)
    #     affected_count = upsert_scraped_rows(conn, rows_to_save, batch_size=500)
    #     print(f"Upserted {len(rows_to_save)} rows (driver rowcount={affected_count}).")
    # finally:
    #     if conn.is_connected():
    #         conn.close()