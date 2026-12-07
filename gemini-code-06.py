"""
Paginated Financial Table Scraper:
1. Configures a persistent requests.Session with retries, timeouts, and headers.
2. Iterates through paginated table pages using URL query parameters or next-page links.
3. Enforces rate limiting between requests (with small jitter).
4. Parses HTML tables with BeautifulSoup, deduplicates rows, and saves to CSV.
"""

from dataclasses import dataclass
import random
import time
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# This is how you define a clean data structure to hold scraper configuration settings.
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


# This is how you create a requests.Session with retries and default headers.
def build_session(connect_timeout: float = 5.0, read_timeout: float = 15.0) -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; FinancialTableCollector/1.0)",
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    })

    # Retry transient server errors and 429 rate-limit responses with exponential backoff
    retries = Retry(
        total=3,
        backoff_factor=0.75,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    session.default_timeout = (connect_timeout, read_timeout)  # type: ignore[attr-defined]
    return session


# This is how you enforce polite rate limiting with slight jitter between page requests.
def sleep_between_requests(min_delay: float, max_delay: float) -> None:
    if max_delay <= 0:
        return
    delay = random.uniform(min(min_delay, max_delay), max(min_delay, max_delay))
    time.sleep(delay)


# This is how you fetch a single HTML page through the shared Session.
def fetch_html(session: requests.Session, url: str, params: dict[str, Any] | None = None) -> str:
    timeout = getattr(session, "default_timeout", (5.0, 15.0))
    response = session.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"
    return response.text


# This is how you extract table headers and row dictionaries from an HTML table using BeautifulSoup.
def parse_financial_table(html: str, table_selector: str = "table.financial-data") -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.select_one(table_selector)
    if table is None:
        return []

    # Extract column headers from <thead> or the first row
    headers: list[str] = []
    header_cells = table.select("thead th") or table.select("tr th")
    for idx, th in enumerate(header_cells):
        header_text = " ".join(th.get_text(" ", strip=True).split())
        headers.append(header_text or f"column_{idx + 1}")

    # Extract body rows (skipping rows that only contain header <th> cells)
    body_rows = table.select("tbody tr") or table.select("tr")
    parsed_rows: list[dict[str, str]] = []

    for tr in body_rows:
        cells = tr.find_all("td")
        if not cells:
            continue

        # Fallback if a table had no explicit headers
        if not headers:
            headers = [f"column_{i + 1}" for i in range(len(cells))]

        row_dict: dict[str, str] = {}
        for idx, td in enumerate(cells):
            col_name = headers[idx] if idx < len(headers) else f"column_{idx + 1}"
            cell_text = " ".join(td.get_text(" ", strip=True).split())
            row_dict[col_name] = cell_text

        if any(row_dict.values()):
            parsed_rows.append(row_dict)

    return parsed_rows


# This is how you check for a "Next" pagination link in the parsed HTML as an optional stop signal.
def find_next_page_url(html: str, current_url: str, next_selector: str = "a.next-page") -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one(next_selector)
    if next_link and next_link.get("href"):
        return urljoin(current_url, str(next_link["href"]))
    return None


# This is how you paginate through pages, collect rows, stop on empty/duplicate pages, and rate-limit.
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
            # Pause before subsequent requests to respect rate limits
            if page_num > config.start_page:
                sleep_between_requests(config.min_delay_sec, config.max_delay_sec)

            params = {config.page_param: page_num} if current_url == config.base_url else None
            html = fetch_html(session, current_url, params=params)
            page_rows = parse_financial_table(html, table_selector=table_selector)

            # Stop if a page has no table rows
            if not page_rows:
                print(f"[Page {page_num}] No rows found; stopping pagination.")
                break

            # Detect repeated/looping pages (some sites return page 1 when page > last_page)
            page_sig = tuple(tuple(sorted(r.items())) for r in page_rows)
            if page_sig in seen_page_signatures:
                print(f"[Page {page_num}] Duplicate page content detected; stopping pagination.")
                break
            seen_page_signatures.add(page_sig)

            for r in page_rows:
                r["_page"] = str(page_num)
            all_rows.extend(page_rows)
            print(f"[Page {page_num}] Collected {len(page_rows)} rows (total={len(all_rows)}).")

            if stop_when_no_next_link:
                next_url = find_next_page_url(html, current_url)
                if not next_url:
                    print(f"[Page {page_num}] No next-page link found; stopping pagination.")
                    break
                current_url = next_url

            page_num += 1

    finally:
        session.close()

    if not all_rows:
        return pd.DataFrame()

    df = pd.DataFrame(all_rows).drop_duplicates().reset_index(drop=True)
    return df


# This is how you clean numeric text columns (like "$1,250.50" or "-3.4%") after scraping.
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
        # Convert parenthesized negatives like "(12.34)" to "-12.34"
        series = series.str.replace(r"^\((.+)\)$", r"-\1", regex=True)
        cleaned[col] = pd.to_numeric(series, errors="coerce")
    return cleaned


# This is how you run a quick local offline test using sample HTML before pointing at a live site.
def run_offline_sample_test() -> None:
    sample_page_1 = """
    <html><body>
      <table class="financial-data">
        <thead><tr><th>Ticker</th><th>Price</th><th>Change</th></tr></thead>
        <tbody>
          <tr><td>AAPL</td><td>$242.10</td><td>+1.25%</td></tr>
          <tr><td>MSFT</td><td>$438.50</td><td>(0.40%)</td></tr>
        </tbody>
      </table>
      <a class="next-page" href="/markets?page=2">Next</a>
    </body></html>
    """
    rows_p1 = parse_financial_table(sample_page_1, table_selector="table.financial-data")
    df_sample = pd.DataFrame(rows_p1)
    df_clean = clean_numeric_columns(df_sample, columns=["Price", "Change"])
    print("Offline sample parsed & cleaned:")
    print(df_clean)


if __name__ == "__main__":
    run_offline_sample_test()

    # Replace base_url, table_selector, and columns with your target page's structure:
    # cfg = ScraperConfig(
    #     base_url="https://example.com/financials",
    #     page_param="page",
    #     start_page=1,
    #     max_pages=5,
    #     min_delay_sec=1.5,
    #     max_delay_sec=3.0,
    # )
    # result_df = scrape_paginated_tables(cfg, table_selector="table#screener-table")
    # result_df = clean_numeric_columns(result_df, columns=["Last Price", "Market Cap"])
    # result_df.to_csv("scraped_financial_table.csv", index=False)