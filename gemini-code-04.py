"""
End-to-End Market Data Pipeline:
1. Fetch daily OHLCV stock prices using a persistent requests.Session.
2. Upsert rows safely into MySQL using parameterized queries (%s).
3. Query MySQL back into a pandas DataFrame and calculate SMA / EMA moving averages.
"""

from datetime import datetime, timezone
import io
import os
from typing import Any

import mysql.connector
from mysql.connector import Error as MySQLError
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# This is how you create a requests.Session with retries and timeouts for resilient fetching.
def create_http_session(timeout_connect: float = 5.0, timeout_read: float = 15.0) -> requests.Session:
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; MarketDataPipeline/1.0)",
        "Accept": "text/csv,application/json,*/*",
    })

    # Retry transient HTTP errors and rate limits with exponential backoff
    retry_policy = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry_policy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    # Store default timeout tuple on the session object for consistent reuse
    session.default_timeout = (timeout_connect, timeout_read)  # type: ignore[attr-defined]
    return session


# This is how you download and normalize daily historical prices into a clean list of tuples.
def fetch_daily_prices(session: requests.Session, ticker: str) -> list[tuple[Any, ...]]:
    normalized_ticker = ticker.strip().upper()
    stooq_symbol = f"{normalized_ticker.lower()}.us"
    url = "https://stooq.com/q/d/l/"

    response = session.get(
        url,
        params={"s": stooq_symbol, "i": "d"},
        timeout=getattr(session, "default_timeout", (5.0, 15.0)),
    )
    response.raise_for_status()

    # Parse CSV text directly in memory
    df = pd.read_csv(io.StringIO(response.text))
    if df.empty or "Date" not in df.columns or "Close" not in df.columns:
        raise ValueError(f"No valid price rows returned for ticker '{normalized_ticker}'.")

    # Standardize column names and drop incomplete rows
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.date
    for col in ("Open", "High", "Low", "Close", "Volume"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["Date", "Open", "High", "Low", "Close"]).sort_values("Date")

    # Convert rows into tuples matching the MySQL INSERT column order
    records: list[tuple[Any, ...]] = [
        (
            normalized_ticker,
            row.Date,
            float(row.Open),
            float(row.High),
            float(row.Low),
            float(row.Close),
            int(row.Volume) if pd.notna(row.Volume) else 0,
        )
        for row in df.itertuples(index=False)
    ]
    return records


# This is how you create a MySQL connection using environment variables with local defaults.
def get_mysql_connection() -> mysql.connector.MySQLConnection:
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "market_data"),
        autocommit=False,
    )


# This is how you ensure the target table exists before writing market data.
def ensure_schema(conn: mysql.connector.MySQLConnection) -> None:
    create_table_sql = """
        CREATE TABLE IF NOT EXISTS daily_stock_prices (
            ticker VARCHAR(16) NOT NULL,
            trade_date DATE NOT NULL,
            open_price DECIMAL(14, 4) NOT NULL,
            high_price DECIMAL(14, 4) NOT NULL,
            low_price DECIMAL(14, 4) NOT NULL,
            close_price DECIMAL(14, 4) NOT NULL,
            volume BIGINT NOT NULL DEFAULT 0,
            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (ticker, trade_date),
            INDEX idx_ticker_date (ticker, trade_date)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    with conn.cursor() as cursor:
        cursor.execute(create_table_sql)
    conn.commit()


# This is how you insert or update rows safely using parameterized queries (%s) and executemany().
def upsert_daily_prices(conn: mysql.connector.MySQLConnection, rows: list[tuple[Any, ...]]) -> int:
    if not rows:
        return 0

    upsert_sql = """
        INSERT INTO daily_stock_prices (
            ticker, trade_date, open_price, high_price, low_price, close_price, volume
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            open_price = VALUES(open_price),
            high_price = VALUES(high_price),
            low_price = VALUES(low_price),
            close_price = VALUES(close_price),
            volume = VALUES(volume);
    """
    try:
        with conn.cursor() as cursor:
            cursor.executemany(upsert_sql, rows)
            affected = cursor.rowcount
        conn.commit()
        return affected
    except MySQLError:
        conn.rollback()
        raise


# This is how you read stored prices back from MySQL using a parameterized WHERE clause.
def load_prices_dataframe(
    conn: mysql.connector.MySQLConnection,
    ticker: str,
    limit_days: int = 250,
) -> pd.DataFrame:
    select_sql = """
        SELECT trade_date, open_price, high_price, low_price, close_price, volume
        FROM daily_stock_prices
        WHERE ticker = %s
        ORDER BY trade_date DESC
        LIMIT %s;
    """
    params = (ticker.strip().upper(), int(limit_days))

    with conn.cursor(dictionary=True) as cursor:
        cursor.execute(select_sql, params)
        fetched_rows = cursor.fetchall()

    if not fetched_rows:
        return pd.DataFrame()

    df = pd.DataFrame(fetched_rows)
    df["trade_date"] = pd.to_datetime(df["trade_date"])

    # Cast DECIMAL/object columns to float64 for fast vectorized math in pandas
    for col in ("open_price", "high_price", "low_price", "close_price"):
        df[col] = df[col].astype(float)
    df["volume"] = df["volume"].astype("int64")

    # Sort chronologically and index by date for time-series operations
    df = df.sort_values("trade_date").set_index("trade_date")
    return df


# This is how you compute Simple Moving Averages (SMA) and Exponential Moving Averages (EMA) in pandas.
def add_moving_averages(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    result = df.copy()

    # Simple Moving Averages (equal weights across window)
    result["sma_20"] = result["close_price"].rolling(window=20, min_periods=20).mean()
    result["sma_50"] = result["close_price"].rolling(window=50, min_periods=50).mean()

    # Exponential Moving Averages (higher weight on recent prices)
    result["ema_12"] = result["close_price"].ewm(span=12, adjust=False).mean()
    result["ema_26"] = result["close_price"].ewm(span=26, adjust=False).mean()

    # Helpful derived columns for quick signal inspection
    result["daily_return_pct"] = result["close_price"].pct_change() * 100.0
    result["above_sma_20"] = result["close_price"] > result["sma_20"]
    return result


# This is how you orchestrate fetching, storing, and analyzing in a single runnable entry point.
def run_pipeline(ticker: str = "AAPL", lookback_days: int = 200) -> None:
    session = create_http_session()
    conn = None

    try:
        rows = fetch_daily_prices(session, ticker)
        print(f"[{datetime.now(timezone.utc).isoformat()}] Fetched {len(rows)} rows for {ticker.upper()}.")

        conn = get_mysql_connection()
        ensure_schema(conn)
        affected = upsert_daily_prices(conn, rows)
        print(f"Upserted rows into MySQL (driver rowcount={affected}).")

        df = load_prices_dataframe(conn, ticker, limit_days=lookback_days)
        df_with_ma = add_moving_averages(df)

        print("\nLatest rows with moving averages:")
        cols = ["close_price", "sma_20", "sma_50", "ema_12", "ema_26", "daily_return_pct"]
        print(df_with_ma[cols].tail(10).round(4))

    except (requests.RequestException, MySQLError, ValueError) as exc:
        print(f"Pipeline error: {exc}")
        raise
    finally:
        session.close()
        if conn is not None and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    run_pipeline(ticker="AAPL", lookback_days=200)