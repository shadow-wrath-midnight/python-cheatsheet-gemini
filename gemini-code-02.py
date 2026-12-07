"""
================================================================================
COMPREHENSIVE PYTHON CHEAT SHEET & RUNNABLE REFERENCE
================================================================================
Covers:
  1.  Variables, Primitive Types & Type Casting
  2.  Strings & String Formatting
  3.  Numbers, Math & Operators
  4.  Lists (Arrays) & List Comprehensions
  5.  Tuples & Unpacking
  6.  Sets & Set Operations
  7.  Dictionaries & Dict Comprehensions
  8.  Control Flow (if / elif / else, match-case)
  9.  Loops (for, while, break, continue, enumerate, zip)
  10. Functions, *args, **kwargs, Lambdas & Decorators
  11. Error & Exception Handling
  12. File I/O, JSON & CSV Handling
  13. Object-Oriented Programming (Classes, Inheritance, Dataclasses)
  14. Iterators, Generators & Context Managers
  15. Standard Library Essentials (datetime, collections, itertools, re, pathlib)
  16. Data Mining Patterns (requests.Session & BeautifulSoup)
  17. MySQL Database Patterns (Parameterized Queries)
  18. Financial Analysis Patterns (pandas & numpy basics)
================================================================================
"""

# ==============================================================================
# 1. VARIABLES, PRIMITIVE TYPES & TYPE CASTING
# ==============================================================================

# This is how you assign an integer (whole number) to a variable.
share_count = 150

# This is how you assign a floating-point number (decimal) to a variable.
share_price = 184.75

# This is how you assign a string (text) using single or double quotes.
ticker_symbol = "AAPL"

# This is how you assign a boolean value (True or False, capitalized).
is_market_open = True

# This is how you represent the absence of a value using None.
dividend_date = None

# This is how you assign multiple variables on a single line.
open_price, high_price, low_price = 182.00, 185.50, 181.20

# This is how you check the data type of any variable.
price_type = type(share_price)

# This is how you verify if a variable is an instance of a specific type.
is_float = isinstance(share_price, float)

# This is how you convert (cast) a string to an integer.
parsed_shares = int("250")

# This is how you convert a string or integer to a float.
parsed_price = float("99.95")

# This is how you convert a number into a string.
price_as_text = str(share_price)

# This is how you evaluate the truthiness of a value (0, "", None, [] are False).
has_shares = bool(share_count)

# This is how you write large numbers legibly using underscores as separators.
market_cap = 2_850_000_000_000


# ==============================================================================
# 2. STRINGS & STRING FORMATTING
# ==============================================================================

# This is how you create a multi-line string using triple quotes.
query_template = """
SELECT ticker, close_price
FROM daily_prices
WHERE volume > 1000000;
"""

# This is how you format strings with embedded variables using f-strings.
summary = f"{ticker_symbol}: {share_count} shares @ ${share_price:.2f}"

# This is how you format numbers with comma separators and percentage signs.
formatted_cap = f"Market Cap: ${market_cap:,} | Yield: {0.0054:.2%}"

# This is how you concatenate (join) two strings together.
full_exchange = "NASDAQ" + ":" + ticker_symbol

# This is how you repeat a string multiple times.
divider_line = "-" * 40

# This is how you access individual characters by index (0-based) or from the end.
first_letter = ticker_symbol[0]   # 'A'
last_letter = ticker_symbol[-1]   # 'L'

# This is how you slice a substring using [start:stop:step].
sample_text = "FinancialData2026"
word_part = sample_text[0:9]      # 'Financial'
year_part = sample_text[-4:]      # '2026'
reversed_text = sample_text[::-1] # '6202ataDlaicnaniF'

# This is how you change the case of a string.
upper_ticker = "msft".upper()     # 'MSFT'
lower_ticker = "GOOGL".lower()    # 'googl'
title_text = "annual report".title()  # 'Annual Report'

# This is how you remove leading and trailing whitespace or specific characters.
raw_input = "   $450.20\n"
clean_price = raw_input.strip().lstrip("$")  # '450.20'

# This is how you split a string into a list based on a delimiter.
csv_row = "2026-05-01,AAPL,184.75,52000000"
columns = csv_row.split(",")

# This is how you join a list of strings into a single string with a separator.
rejoined_row = " | ".join(columns)

# This is how you replace substrings inside a string.
cleaned_number = "$1,250,000".replace("$", "").replace(",", "")

# This is how you check prefixes, suffixes, and substring membership.
is_csv = "report_q1.csv".endswith(".csv")
has_prefix = "PRE_MARKET_ORDER".startswith("PRE_")
contains_word = "AAPL" in csv_row

# This is how you create a raw string so backslashes are not treated as escapes.
windows_path = r"C:\Users\Analyst\Documents\data.csv"


# ==============================================================================
# 3. NUMBERS, MATH & OPERATORS
# ==============================================================================

# This is how you perform basic arithmetic operations.
total_cost = 10 * 25.50        # Multiplication: 255.0
net_profit = 1500.0 - 420.5    # Subtraction: 1079.5
average_price = (100 + 110) / 2  # True division (always returns float): 105.0

# This is how you perform floor division (rounds down to nearest integer).
whole_lots = 275 // 100        # 2

# This is how you get the remainder using the modulo operator.
odd_lot_shares = 275 % 100     # 75

# This is how you raise a number to a power (exponentiation).
compound_factor = (1 + 0.07) ** 10  # 1.07 to the 10th power

# This is how you use augmented assignment operators to update a variable in place.
balance = 1000.0
balance += 250.0   # Same as: balance = balance + 250.0
balance -= 50.0    # Same as: balance = balance - 50.0
balance *= 1.05    # Same as: balance = balance * 1.05

# This is how you use built-in math functions without importing anything.
loss = abs(-45.80)             # Absolute value: 45.8
rounded_val = round(3.14159, 2)  # Round to 2 decimal places: 3.14
highest = max(102.5, 108.1, 99.4)
lowest = min(102.5, 108.1, 99.4)

# This is how you import and use the math module for advanced calculations.
import math

volatility = 0.22 * math.sqrt(252)  # Annualized volatility (sqrt of 252 days)
log_return = math.log(185.0 / 180.0)  # Natural logarithm

# This is how you use the Decimal module to avoid floating-point rounding errors in finance.
from decimal import Decimal, ROUND_HALF_UP

exact_price = Decimal("19.99")
tax_rate = Decimal("0.0825")
total_with_tax = (exact_price * (1 + tax_rate)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ==============================================================================
# 4. LISTS (ORDERED, MUTABLE COLLECTIONS)
# ==============================================================================

# This is how you create a list of items.
watchlist = ["AAPL", "MSFT", "NVDA", "AMZN"]

# This is how you create an empty list.
empty_orders = []

# This is how you access elements in a list by index.
top_pick = watchlist[0]        # 'AAPL'
last_pick = watchlist[-1]      # 'AMZN'

# This is how you modify an existing element in a list.
watchlist[1] = "GOOGL"         # Replaces 'MSFT' with 'GOOGL'

# This is how you append a single item to the end of a list.
watchlist.append("META")

# This is how you insert an item at a specific index.
watchlist.insert(1, "TSLA")

# This is how you extend a list with all items from another list.
more_tickers = ["JPM", "BAC"]
watchlist.extend(more_tickers)

# This is how you remove an item by value (raises ValueError if not found).
watchlist.remove("TSLA")

# This is how you remove and return the last item (or item at a given index).
popped_ticker = watchlist.pop()      # Removes 'BAC'
second_ticker = watchlist.pop(1)     # Removes 'GOOGL'

# This is how you find the length of a list and count occurrences.
num_tickers = len(watchlist)
aapl_count = watchlist.count("AAPL")

# This is how you sort a list in place vs. returning a new sorted list.
prices = [142.5, 98.0, 210.3, 175.8]
sorted_copy = sorted(prices)               # Returns new list; original unchanged
prices.sort(reverse=True)                  # Sorts 'prices' descending in place

# This is how you create a shallow copy of a list so modifying it won't affect the original.
watchlist_backup = watchlist.copy()

# This is how you build a new list cleanly using a list comprehension.
closing_prices = [100.0, 102.5, 101.0, 105.0]
adjusted_prices = [round(p * 1.02, 2) for p in closing_prices]

# This is how you filter items inside a list comprehension.
prices_above_101 = [p for p in closing_prices if p > 101.0]


# ==============================================================================
# 5. TUPLES (ORDERED, IMMUTABLE COLLECTIONS)
# ==============================================================================

# This is how you define a tuple (cannot be modified after creation).
shakespeare_plays = ("Hamlet", "Macbeth", "Romeo and Juliet", "King Lear")

# This is how you define a tuple with a single element (note the trailing comma).
single_item_tuple = ("AAPL",)

# This is how you represent a fixed record (like an OHLC candle) as a tuple.
ohlc_candle = ("2026-05-01", 182.00, 185.50, 181.20, 184.75)

# This is how you unpack a tuple into individual variables.
trade_date, open_p, high_p, low_p, close_p = ohlc_candle

# This is how you unpack only the values you care about using '_' and '*'.
first_play, *middle_plays, last_play = shakespeare_plays

# This is how you swap two variables cleanly using tuple packing/unpacking.
bid_price = 184.70
ask_price = 184.75
bid_price, ask_price = ask_price, bid_price


# ==============================================================================
# 6. SETS (UNORDERED COLLECTIONS OF UNIQUE ITEMS)
# ==============================================================================

# This is how you create a set (duplicates are automatically removed).
unique_ids = {101, 102, 103, 101}  # Result: {101, 102, 103}

# This is how you create an empty set (note: {} creates an empty dict, not a set).
visited_urls = set()

# This is how you deduplicate a list by converting it to a set and back.
raw_tags = ["finance", "python", "sql", "finance", "python"]
distinct_tags = list(set(raw_tags))

# This is how you add and safely remove elements in a set.
visited_urls.add("https://example.com/page1")
visited_urls.add("https://example.com/page2")
visited_urls.discard("https://example.com/nonexistent")  # Does not raise error if missing

# This is how you perform mathematical set operations (union, intersection, difference).
tech_portfolio = {"AAPL", "MSFT", "NVDA", "AMD"}
sp500_top = {"AAPL", "MSFT", "AMZN", "BRK.B"}

all_holdings = tech_portfolio | sp500_top         # Union: all unique tickers in either
overlap_holdings = tech_portfolio & sp500_top     # Intersection: tickers in both
tech_only = tech_portfolio - sp500_top            # Difference: in tech, not in sp500_top
non_overlapping = tech_portfolio ^ sp500_top      # Symmetric difference: in one, not both

# This is how you check membership in O(1) constant time (very fast for large datasets).
is_held = "NVDA" in tech_portfolio


# ==============================================================================
# 7. DICTIONARIES (KEY-VALUE MAPPINGS)
# ==============================================================================

# This is how you create a dictionary mapping keys to values.
stock_quote = {
    "ticker": "NVDA",
    "price": 135.40,
    "volume": 48_500_000,
    "sector": "Technology"
}

# This is how you create an empty dictionary.
portfolio_positions = {}

# This is how you access a value by key (raises KeyError if key does not exist).
current_sector = stock_quote["sector"]

# This is how you safely access a key with a default fallback using .get().
dividend_yield = stock_quote.get("dividend_yield", 0.0)

# This is how you add a new key-value pair or update an existing one.
stock_quote["pe_ratio"] = 42.5
stock_quote["price"] = 136.10

# This is how you merge another dictionary into an existing dictionary.
extra_metrics = {"market_cap": "3.3T", "exchange": "NASDAQ"}
stock_quote.update(extra_metrics)

# This is how you remove a key and return its value.
removed_pe = stock_quote.pop("pe_ratio", None)

# This is how you iterate over keys, values, or key-value pairs.
all_keys = list(stock_quote.keys())
all_values = list(stock_quote.values())
for key, value in stock_quote.items():
    pass  # Replace 'pass' with processing logic

# This is how you build a dictionary using a dictionary comprehension.
tickers_list = ["AAPL", "MSFT", "NVDA"]
initial_allocations = {ticker: 0.0 for ticker in tickers_list}

# This is how you invert or filter a dictionary with a comprehension.
raw_prices = {"AAPL": 185.0, "MSFT": 420.0, "F": 12.5}
expensive_stocks = {k: v for k, v in raw_prices.items() if v > 100.0}


# ==============================================================================
# 8. CONTROL FLOW (CONDITIONALS & PATTERN MATCHING)
# ==============================================================================

# This is how you write an if / elif / else conditional block.
rsi_value = 74.2

if rsi_value >= 70:
    signal = "OVERBOUGHT"
elif rsi_value <= 30:
    signal = "OVERSOLD"
else:
    signal = "NEUTRAL"

# This is how you combine multiple conditions using 'and', 'or', and 'not'.
volume = 2_500_000
price_change_pct = 0.045

if volume > 1_000_000 and price_change_pct > 0.03:
    alert = "High-volume breakout"
elif not is_market_open or volume == 0:
    alert = "No active trading"
else:
    alert = "Normal activity"

# This is how you write a concise one-line ternary conditional expression.
order_side = "BUY" if rsi_value < 30 else "HOLD"

# This is how you check if a value falls within a range using chained comparisons.
if 30 < rsi_value < 70:
    zone = "Normal trading band"

# This is how you use structural pattern matching (match / case, Python 3.10+).
http_status = 429

match http_status:
    case 200:
        status_msg = "OK"
    case 401 | 403:
        status_msg = "Authentication or permission error"
    case 429:
        status_msg = "Rate limited - slow down requests"
    case code if 500 <= code < 600:
        status_msg = f"Server error ({code})"
    case _:
        status_msg = "Unhandled status"


# ==============================================================================
# 9. LOOPS (FOR, WHILE, ENUMERATE, ZIP)
# ==============================================================================

# This is how you iterate directly over elements in a sequence.
daily_returns = [0.012, -0.005, 0.021, 0.004]
cumulative_return = 1.0
for r in daily_returns:
    cumulative_return *= (1 + r)

# This is how you loop a fixed number of times using range().
for attempt in range(1, 4):  # Generates 1, 2, 3
    pass

# This is how you get both the index and the value while looping using enumerate().
for idx, ticker in enumerate(tickers_list, start=1):
    entry = f"Rank #{idx}: {ticker}"

# This is how you iterate over two or more lists in parallel using zip().
dates = ["2026-05-01", "2026-05-02", "2026-05-03"]
closes = [184.75, 186.10, 185.40]
paired_history = []
for dt, cl in zip(dates, closes):
    paired_history.append((dt, cl))

# This is how you use 'continue' to skip an iteration and 'break' to exit early.
sample_rows = ["HEADER", "100.5", "BAD_DATA", "102.0", "STOP", "105.0"]
valid_numbers = []

for row in sample_rows:
    if row in ("HEADER", "BAD_DATA"):
        continue  # Skip to the next item
    if row == "STOP":
        break     # Exit the loop immediately
    valid_numbers.append(float(row))

# This is how you write a while loop with a safety counter to prevent infinite loops.
retries = 0
max_retries = 3
connected = False

while not connected and retries < max_retries:
    retries += 1
    if retries == 2:
        connected = True  # Simulated success on 2nd attempt


# ==============================================================================
# 10. FUNCTIONS, *ARGS, **KWARGS, LAMBDAS & DECORATORS
# ==============================================================================

# This is how you define a standard function with type hints and a default parameter.
def calculate_position_value(shares: int, price: float, fee: float = 0.0) -> float:
    """Calculates total position value minus optional transaction fees."""
    return round((shares * price) - fee, 2)

# This is how you call a function using positional and keyword arguments.
val_1 = calculate_position_value(50, 184.75)
val_2 = calculate_position_value(shares=50, price=184.75, fee=4.95)

# This is how you accept an arbitrary number of positional arguments (*args).
def calculate_average(*numbers: float) -> float:
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)

avg_close = calculate_average(180.0, 182.5, 185.0, 184.5)

# This is how you accept arbitrary keyword arguments (**kwargs).
def build_db_config(**options) -> dict:
    defaults = {"host": "localhost", "port": 3306, "charset": "utf8mb4"}
    defaults.update(options)
    return defaults

mysql_cfg = build_db_config(host="10.0.0.12", database="market_data")

# This is how you write a small anonymous function using lambda.
records = [("AAPL", 185.0), ("NVDA", 136.0), ("MSFT", 420.0)]
sorted_by_price = sorted(records, key=lambda item: item[1])

# This is how you create a decorator to wrap and extend another function's behavior.
import functools
import time

def log_execution_time(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return result, round(elapsed_ms, 3)
    return wrapper

# This is how you apply a decorator to a function using the '@' syntax.
@log_execution_time
def sum_large_range(n: int) -> int:
    return sum(range(n))

total_sum, duration_ms = sum_large_range(10_000)


# ==============================================================================
# 11. ERROR & EXCEPTION HANDLING
# ==============================================================================

# This is how you catch specific exceptions safely with try / except / else / finally.
def safe_divide(numerator: float, denominator: float) -> float | None:
    try:
        result = numerator / denominator
    except ZeroDivisionError:
        # Runs only if ZeroDivisionError occurs
        return None
    except TypeError as err:
        # Captures the exception object for inspection
        print(f"Invalid input type: {err}")
        return None
    else:
        # Runs only if NO exception occurred
        return result
    finally:
        # Always runs regardless of success or error (used for cleanup)
        pass

# This is how you define and raise a custom exception for domain-specific errors.
class InsufficientFundsError(Exception):
    """Raised when an account lacks funds to execute an order."""
    pass

def execute_trade(cash_balance: float, order_total: float) -> float:
    if order_total > cash_balance:
        raise InsufficientFundsError(f"Need ${order_total:.2f}, have ${cash_balance:.2f}")
    return cash_balance - order_total


# ==============================================================================
# 12. FILE I/O, JSON & CSV HANDLING
# ==============================================================================

import csv
import io
import json
from pathlib import Path

# This is how you work with file paths cleanly across Windows/macOS/Linux using pathlib.
data_dir = Path("output_data")
json_file_path = data_dir / "portfolio.json"

# This is how you serialize a Python dictionary into a formatted JSON string.
portfolio_data = {
    "account": "IRA-001",
    "holdings": [
        {"ticker": "AAPL", "shares": 25},
        {"ticker": "MSFT", "shares": 15}
    ]
}
json_string = json.dumps(portfolio_data, indent=2)

# This is how you parse a JSON string back into a Python dictionary.
parsed_portfolio = json.loads(json_string)

# This is how you write to and read from a text/JSON file using 'with' (auto-closes file).
# (Commented out file creation on disk; using in-memory StringIO below so script stays clean)
# with open("portfolio.json", "w", encoding="utf-8") as f:
#     json.dump(portfolio_data, f, indent=2)

# This is how you write and read CSV data using the built-in csv module (demonstrated in memory).
csv_buffer = io.StringIO()
fieldnames = ["date", "ticker", "close"]

writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames)
writer.writeheader()
writer.writerow({"date": "2026-05-01", "ticker": "AAPL", "close": 184.75})
writer.writerow({"date": "2026-05-02", "ticker": "AAPL", "close": 186.10})

# This is how you rewind an in-memory buffer and read CSV rows as dictionaries.
csv_buffer.seek(0)
reader = csv.DictReader(csv_buffer)
parsed_csv_rows = [row for row in reader]


# ==============================================================================
# 13. OBJECT-ORIENTED PROGRAMMING (CLASSES, INHERITANCE, DATACLASSES)
# ==============================================================================

# This is how you define a class with a constructor (__init__), attributes, and methods.
class TradingAccount:
    # Class attribute shared across all instances
    broker_name = "Apex Clearing"

    def __init__(self, account_id: str, initial_cash: float):
        # Instance attributes unique to each object
        self.account_id = account_id
        self.cash = initial_cash
        self._positions: dict[str, int] = {}

    def buy(self, ticker: str, shares: int, price: float) -> None:
        cost = shares * price
        if cost > self.cash:
            raise InsufficientFundsError("Not enough cash for purchase.")
        self.cash -= cost
        self._positions[ticker] = self._positions.get(ticker, 0) + shares

    @property
    def total_positions(self) -> int:
        # @property lets you access a method like a read-only attribute
        return len(self._positions)

    def __repr__(self) -> str:
        # Controls how the object prints in logs and debugging
        return f"TradingAccount(id={self.account_id!r}, cash={self.cash:.2f})"

# This is how you create an object (instance) of a class and call its methods.
my_account = TradingAccount("ACC-900", 10_000.00)
my_account.buy("AAPL", 10, 185.00)

# This is how you create a subclass that inherits from a parent class.
class MarginAccount(TradingAccount):
    def __init__(self, account_id: str, initial_cash: float, leverage: float = 2.0):
        super().__init__(account_id, initial_cash)  # Call parent __init__
        self.leverage = leverage

    @property
    def buying_power(self) -> float:
        return self.cash * self.leverage

# This is how you define a clean data-holding class using @dataclass (auto-generates __init__, __repr__, __eq__).
from dataclasses import dataclass

@dataclass(frozen=True)  # frozen=True makes instances immutable
class TradeExecution:
    order_id: str
    ticker: str
    quantity: int
    fill_price: float

    def notional_value(self) -> float:
        return self.quantity * self.fill_price

fill_1 = TradeExecution("ORD-101", "NVDA", 20, 135.50)


# ==============================================================================
# 14. ITERATORS, GENERATORS & CONTEXT MANAGERS
# ==============================================================================

# This is how you create a generator function using 'yield' to stream large data lazily without filling RAM.
def stream_price_batches(prices_data: list[float], batch_size: int):
    for i in range(0, len(prices_data), batch_size):
        yield prices_data[i : i + batch_size]

# This is how you consume a generator in a loop.
batches = list(stream_price_batches([10, 11, 12, 13, 14, 15, 16], batch_size=3))

# This is how you write a generator expression (like a list comprehension, but lazy).
sum_of_squares = sum(x * x for x in range(1, 101))

# This is how you build a custom context manager using @contextmanager for setup/teardown.
from contextlib import contextmanager

@contextmanager
def managed_timer(label: str):
    start_time = time.perf_counter()
    try:
        yield  # Code inside the 'with' block executes here
    finally:
        elapsed = time.perf_counter() - start_time
        # Cleanup or logging runs here

with managed_timer("Batch processing"):
    _ = [x ** 2 for x in range(1000)]


# ==============================================================================
# 15. STANDARD LIBRARY ESSENTIALS (DATETIME, COLLECTIONS, ITERTOOLS, RE)
# ==============================================================================

from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta, timezone
import itertools
import re

# This is how you get the current UTC timestamp and format/parse dates.
now_utc = datetime.now(timezone.utc)
formatted_date = now_utc.strftime("%Y-%m-%d %H:%M:%S")
parsed_date = datetime.strptime("2026-05-15", "%Y-%m-%d")
next_week = parsed_date + timedelta(days=7)

# This is how you count frequencies of items in a list using Counter.
trade_log = ["AAPL", "NVDA", "AAPL", "MSFT", "AAPL", "NVDA"]
trade_counts = Counter(trade_log)             # Counter({'AAPL': 3, 'NVDA': 2, 'MSFT': 1})
most_traded = trade_counts.most_common(2)     # [('AAPL', 3), ('NVDA', 2)]

# This is how you group items without checking if keys exist using defaultdict.
trades_by_sector = defaultdict(list)
trades_by_sector["Tech"].append("AAPL")
trades_by_sector["Tech"].append("MSFT")
trades_by_sector["Finance"].append("JPM")

# This is how you maintain a fixed-length sliding window using deque (great for moving averages).
price_window = deque(maxlen=3)
for p in [100.0, 102.0, 104.0, 108.0]:
    price_window.append(p)  # Automatically drops oldest item (100.0); holds [102.0, 104.0, 108.0]

# This is how you flatten nested lists or combine iterables with itertools.
nested_lists = [[1, 2], [3, 4], [5]]
flat_list = list(itertools.chain.from_iterable(nested_lists))

# This is how you extract patterns from raw text using regular expressions (re).
raw_filing_text = "Q1 Revenue rose to $4,250.50 million (Ticker: ACME) on 2026-04-12."
found_tickers = re.findall(r"Ticker:\s*([A-Z]{1,5})", raw_filing_text)  # ['ACME']
found_amounts = re.findall(r"\$[\d,]+\.\d{2}", raw_filing_text)         # ['$4,250.50']


# ==============================================================================
# 16. DATA MINING PATTERNS (REQUESTS.SESSION & BEAUTIFULSOUP)
# ==============================================================================
# Note: Requires third-party packages: pip install requests beautifulsoup4

def demo_scraping_session_pattern():
    """
    Demonstrates how to configure a persistent requests.Session with custom headers,
    automatic retries, timeouts, and HTML parsing without making live network calls.
    """
    try:
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        from bs4 import BeautifulSoup
    except ImportError:
        return "Install 'requests' and 'beautifulsoup4' to run live HTTP scraping."

    # This is how you create a persistent Session (reuses TCP connections and stores cookies).
    session = requests.Session()

    # This is how you set realistic browser/client headers across all requests in the session.
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)",
        "Accept": "text/html,application/xhtml+xml,application/json",
        "Accept-Language": "en-US,en;q=0.9",
    })

    # This is how you configure automatic retries with exponential backoff for flaky servers or 429 rate limits.
    retry_strategy = Retry(
        total=3,
        backoff_factor=1.0,  # Waits 1s, 2s, 4s between retries
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    # This is how you would send a GET request with query parameters and a strict timeout:
    # response = session.get("https://api.example.com/quotes", params={"symbol": "AAPL"}, timeout=(5, 15))
    # response.raise_for_status()  # Raises HTTPError for 4xx/5xx responses
    # data = response.json()

    # This is how you parse scraped HTML tables using BeautifulSoup.
    sample_html = """
    <table id="earnings">
      <tr class="row"><td>AAPL</td><td class="eps">$2.18</td></tr>
      <tr class="row"><td>MSFT</td><td class="eps">$3.22</td></tr>
    </table>
    """
    soup = BeautifulSoup(sample_html, "html.parser")
    extracted = []
    for tr in soup.select("table#earnings tr.row"):
        cells = tr.find_all("td")
        extracted.append({
            "ticker": cells[0].get_text(strip=True),
            "eps": cells[1].get_text(strip=True)
        })

    # Always close the session when finished (or use 'with requests.Session() as session:').
    session.close()
    return extracted


# ==============================================================================
# 17. MYSQL DATABASE PATTERNS (MYSQL-CONNECTOR-PYTHON)
# ==============================================================================
# Note: Requires: pip install mysql-connector-python

def demo_mysql_pattern():
    """
    Demonstrates connection pooling, context-managed cursors, transactions,
    and parameterized queries (preventing SQL injection) without needing a live DB.
    """
    try:
        import mysql.connector
    except ImportError:
        return "Install 'mysql-connector-python' to connect to MySQL."

    # This is how you structure a parameterized SELECT query using %s placeholders.
    # NEVER use f-strings or string concatenation to inject variables into SQL queries.
    select_sql = """
        SELECT trade_date, close_price, volume
        FROM historical_prices
        WHERE ticker = %s AND trade_date >= %s
        ORDER BY trade_date ASC;
    """
    select_params = ("AAPL", "2026-01-01")

    # This is how you structure a parameterized INSERT ... ON DUPLICATE KEY UPDATE (upsert) query.
    upsert_sql = """
        INSERT INTO historical_prices (ticker, trade_date, close_price, volume)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            close_price = VALUES(close_price),
            volume = VALUES(volume);
    """
    batch_rows = [
        ("AAPL", "2026-05-01", 184.75, 52_000_000),
        ("AAPL", "2026-05-02", 186.10, 49_500_000),
    ]

    # Example execution pattern when connected to a live MySQL server:
    # conn = mysql.connector.connect(
    #     host="localhost",
    #     user="analyst",
    #     password="your_password",
    #     database="finance_db"
    # )
    # try:
    #     with conn.cursor(dictionary=True) as cursor:
    #         cursor.execute(select_sql, select_params)
    #         rows = cursor.fetchall()
    #
    #         # Use executemany() for fast bulk inserts
    #         cursor.executemany(upsert_sql, batch_rows)
    #     conn.commit()  # Commit the transaction
    # except mysql.connector.Error as db_err:
    #     conn.rollback()  # Roll back all changes if any statement fails
    #     raise
    # finally:
    #     conn.close()

    return {"select_sql": select_sql.strip(), "batch_count": len(batch_rows)}


# ==============================================================================
# 18. FINANCIAL ANALYSIS PATTERNS (PANDAS & NUMPY BASICS)
# ==============================================================================
# Note: Requires: pip install pandas numpy

def demo_financial_analysis_pattern():
    """
    Demonstrates creating a time-series DataFrame, computing daily returns,
    moving averages, rolling volatility, and Sharpe ratio.
    """
    try:
        import numpy as np
        import pandas as pd
    except ImportError:
        return "Install 'pandas' and 'numpy' to run financial time-series analysis."

    # This is how you create a pandas DataFrame from a dictionary of market data.
    raw_market_data = {
        "date": pd.date_range(start="2026-01-01", periods=10, freq="B"),  # 'B' = business days
        "close": [180.0, 181.5, 179.8, 182.0, 184.5, 183.9, 186.0, 188.2, 187.5, 190.0],
        "volume": [45e6, 48e6, 51e6, 42e6, 60e6, 39e6, 55e6, 62e6, 44e6, 58e6],
    }
    df = pd.DataFrame(raw_market_data)

    # This is how you set a DatetimeIndex so time-series slicing works cleanly.
    df = df.set_index("date")

    # This is how you calculate percentage daily returns and log returns.
    df["daily_return"] = df["close"].pct_change()
    df["log_return"] = np.log(df["close"] / df["close"].shift(1))

    # This is how you calculate simple moving averages (SMA) and exponential moving averages (EMA).
    df["sma_3"] = df["close"].rolling(window=3).mean()
    df["ema_3"] = df["close"].ewm(span=3, adjust=False).mean()

    # This is how you compute cumulative return over the entire period.
    df["cum_return"] = (1 + df["daily_return"].fillna(0)).cumprod() - 1

    # This is how you compute annualized volatility and Sharpe ratio (assuming 0% risk-free rate).
    annualized_return = df["daily_return"].mean() * 252
    annualized_vol = df["daily_return"].std() * np.sqrt(252)
    sharpe_ratio = annualized_return / annualized_vol if annualized_vol != 0 else 0.0

    # This is how you filter rows using boolean indexing.
    up_days = df[df["daily_return"] > 0]

    # This is how you resample daily data into weekly summary bars (OHLC).
    weekly_ohlc = df["close"].resample("W").ohlc()

    return {
        "final_cum_return": round(float(df["cum_return"].iloc[-1]), 4),
        "sharpe_ratio": round(float(sharpe_ratio), 2),
        "up_days_count": len(up_days),
        "weekly_bars": len(weekly_ohlc),
    }


# ==============================================================================
# ENTRY POINT: RUN VERIFICATION CHECKS WHEN EXECUTED DIRECTLY
# ==============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("PYTHON CHEAT SHEET - EXECUTION SELF-TEST")
    print("=" * 60)
    print(f"Summary String:     {summary}")
    print(f"Exact Tax Total:    ${total_with_tax}")
    print(f"Tech Only Tickers:  {sorted(tech_only)}")
    print(f"RSI Signal:         {signal} ({rsi_value})")
    print(f"Valid Parsed Rows:  {valid_numbers}")
    print(f"Account State:      {my_account}")
    print(f"Most Traded:        {most_traded}")
    print(f"Scraping Demo:      {demo_scraping_session_pattern()}")
    print(f"MySQL Demo:         {demo_mysql_pattern()}")
    print(f"Finance Demo:       {demo_financial_analysis_pattern()}")
    print("=" * 60)
    print("All core blocks executed cleanly.")