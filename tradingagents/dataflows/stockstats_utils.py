import random
import time
import logging

import pandas as pd
from stockstats import wrap
from typing import Annotated, Callable, TypeVar
import os
from .config import get_config

logger = logging.getLogger(__name__)

T = TypeVar("T")


def _is_transient_network_error(exc: BaseException) -> bool:
    """True for dropped connections, timeouts, and similar recoverable HTTP failures."""
    try:
        import requests

        if isinstance(
            exc,
            (
                requests.exceptions.ConnectionError,
                requests.exceptions.Timeout,
                requests.exceptions.ChunkedEncodingError,
            ),
        ):
            return True
    except ImportError:
        pass

    name = type(exc).__name__
    if name in ("RemoteDisconnected", "ProtocolError", "IncompleteRead"):
        return True

    msg = str(exc).lower()
    if "remote end closed connection" in msg or "connection aborted" in msg:
        return True
    if "timed out" in msg or "timeout" in msg:
        return True
    return False


def _retry_transient_request(
    label: str,
    fn: Callable[[], T],
    *,
    max_attempts: int = 5,
    base_sleep: float = 1.25,
) -> T:
    for attempt in range(1, max_attempts + 1):
        try:
            return fn()
        except Exception as e:
            if not _is_transient_network_error(e):
                raise
            if attempt >= max_attempts:
                logger.warning("%s failed after %d attempts: %s", label, max_attempts, e)
                raise
            delay = base_sleep * (2 ** (attempt - 1)) + random.uniform(0, 0.5)
            logger.debug(
                "%s attempt %d/%d: %s; retry in %.2fs",
                label,
                attempt,
                max_attempts,
                e,
                delay,
            )
            time.sleep(delay)


def yf_retry(fn: Callable[[], T], max_attempts: int = 5, base_sleep: float = 1.25) -> T:
    """Retry yfinance / HTTP calls on transient connection drops (e.g. RemoteDisconnected)."""
    return _retry_transient_request("yfinance", fn, max_attempts=max_attempts, base_sleep=base_sleep)


def _clean_dataframe(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize a stock DataFrame for stockstats: parse dates, drop invalid rows, fill price gaps."""
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data = data.dropna(subset=["Date"])

    price_cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in data.columns]
    data[price_cols] = data[price_cols].apply(pd.to_numeric, errors="coerce")
    data = data.dropna(subset=["Close"])
    data[price_cols] = data[price_cols].ffill().bfill()

    return data


def _resolve_ohlcv_provider(config: dict) -> str:
    """Return 'akshare' or 'yfinance' for OHLCV used by stockstats."""
    raw = config.get("ohlcv_provider")
    if raw:
        return str(raw).strip().lower()
    dv = config.get("data_vendors") or {}
    for key in ("technical_indicators", "core_stock_apis"):
        v = dv.get(key)
        if not v:
            continue
        primary = str(v).split(",")[0].strip().lower()
        if primary in ("akshare", "yfinance"):
            return primary
    return "akshare"


def _symbol_cache_token(symbol: str) -> str:
    return symbol.replace("/", "-").replace("\\", "-")


def _ohlcv_cache_path(config: dict, symbol: str, provider: str) -> str:
    token = _symbol_cache_token(symbol)
    return os.path.join(config["data_cache_dir"], f"{token}-ohlcv-{provider}.csv")


def _needs_ohlcv_refresh(
    path: str,
    cleaned: pd.DataFrame,
    curr_date_dt: pd.Timestamp,
    max_age_hours: float,
) -> bool:
    if cleaned.empty:
        return True
    max_row = cleaned["Date"].max()
    if pd.isna(max_row) or max_row.normalize() < curr_date_dt.normalize():
        return True
    if not os.path.isfile(path):
        return True
    # Historical OHLCV data is immutable — skip age check when curr_date is before today
    today = pd.Timestamp.today().normalize()
    if curr_date_dt.normalize() < today:
        return False
    age_h = (time.time() - os.path.getmtime(path)) / 3600.0
    return age_h > max_age_hours


def _fetch_ohlcv_akshare(symbol: str, start_str: str, end_str: str) -> pd.DataFrame:
    import akshare as ak

    ak_start = start_str.replace("-", "")
    ak_end = end_str.replace("-", "")
    clean_symbol = symbol.split(".")[0]

    def _fetch_hist():
        return ak.stock_zh_a_hist(
            symbol=clean_symbol,
            start_date=ak_start,
            end_date=ak_end,
            adjust="qfq",
        )

    data = _retry_transient_request(
        f"ak.stock_zh_a_hist({clean_symbol})",
        _fetch_hist,
        max_attempts=5,
        base_sleep=1.5,
    )
    return data.rename(
        columns={
            "日期": "Date",
            "开盘": "Open",
            "收盘": "Close",
            "最高": "High",
            "最低": "Low",
            "成交量": "Volume",
            "成交额": "Amount",
        }
    )


def _fetch_ohlcv_yfinance(symbol: str, start_str: str, today_date: pd.Timestamp) -> pd.DataFrame:
    try:
        import yfinance as yf
    except ImportError as e:
        raise ImportError(
            "ohlcv_provider is 'yfinance' but yfinance is not installed. "
            "Install with `pip install yfinance` or set ohlcv_provider to 'akshare'."
        ) from e

    ticker = yf.Ticker(symbol.strip())
    # yfinance `end` is exclusive
    end_exclusive = (today_date.normalize() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")

    def _hist():
        return ticker.history(start=start_str, end=end_exclusive)

    hist = yf_retry(_hist)
    if hist.empty:
        return pd.DataFrame()
    hist = hist.reset_index()
    date_col = hist.columns[0]
    hist = hist.rename(columns={date_col: "Date"})
    hist["Date"] = pd.to_datetime(hist["Date"])
    if hist["Date"].dt.tz is not None:
        hist["Date"] = hist["Date"].dt.tz_convert(None)
    keep = ["Date", "Open", "High", "Low", "Close", "Volume"]
    missing = [c for c in keep if c not in hist.columns]
    if missing:
        raise ValueError(f"yfinance history missing columns {missing} for {symbol!r}")
    return hist[keep]


def load_ohlcv(symbol: str, curr_date: str) -> pd.DataFrame:
    """Fetch OHLCV with disk cache for stockstats.

    Provider comes from config ``ohlcv_provider`` or ``data_vendors`` (``akshare`` / ``yfinance``).
    AkShare uses ``stock_zh_a_hist`` (Chinese A-shares); Yahoo Finance suits US/global symbols.

    Cache uses one stable file per symbol and provider; it is refreshed when stale or when
    cached data does not reach ``curr_date``.
    """
    config = get_config()
    curr_date_dt = pd.to_datetime(curr_date)
    provider = _resolve_ohlcv_provider(config)
    max_age = float(config.get("ohlcv_cache_max_age_hours") or 20.0)

    today_date = pd.Timestamp.today().normalize()
    start_date = today_date - pd.DateOffset(years=5)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = today_date.strftime("%Y-%m-%d")

    os.makedirs(config["data_cache_dir"], exist_ok=True)
    data_file = _ohlcv_cache_path(config, symbol, provider)

    data: pd.DataFrame | None = None
    if os.path.isfile(data_file):
        try:
            data = pd.read_csv(data_file, on_bad_lines="skip", encoding="utf-8")
        except Exception as e:
            logger.warning("Could not read OHLCV cache %s: %s", data_file, e)
            data = None

    cleaned = _clean_dataframe(data) if data is not None else pd.DataFrame()

    if not _needs_ohlcv_refresh(data_file, cleaned, curr_date_dt, max_age):
        data = cleaned
    else:
        if provider == "akshare":
            raw = _fetch_ohlcv_akshare(symbol, start_str, end_str)
        elif provider == "yfinance":
            raw = _fetch_ohlcv_yfinance(symbol, start_str, today_date)
        else:
            raise ValueError(f"Unsupported ohlcv_provider: {provider!r} (use 'akshare' or 'yfinance')")

        raw.to_csv(data_file, index=False, encoding="utf-8")
        data = _clean_dataframe(raw)

    data = data[data["Date"] <= curr_date_dt]

    return data


def filter_financials_by_date(data: pd.DataFrame, curr_date: str) -> pd.DataFrame:
    """Drop financial statement columns (fiscal period timestamps) after curr_date.

    yfinance financial statements use fiscal period end dates as columns.
    Columns after curr_date represent future data and are removed to
    prevent look-ahead bias.
    """
    if not curr_date or data.empty:
        return data
    cutoff = pd.Timestamp(curr_date)
    mask = pd.to_datetime(data.columns, errors="coerce") <= cutoff
    return data.loc[:, mask]


class StockstatsUtils:
    @staticmethod
    def get_stock_stats(
        symbol: Annotated[str, "ticker symbol for the company"],
        indicator: Annotated[
            str, "quantitative indicators based off of the stock data for the company"
        ],
        curr_date: Annotated[
            str, "curr date for retrieving stock price data, YYYY-mm-dd"
        ],
    ):
        data = load_ohlcv(symbol, curr_date)
        df = wrap(data)
        df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
        curr_date_str = pd.to_datetime(curr_date).strftime("%Y-%m-%d")

        df[indicator]  # trigger stockstats to calculate the indicator
        matching_rows = df[df["Date"].str.startswith(curr_date_str)]

        if not matching_rows.empty:
            indicator_value = matching_rows[indicator].values[0]
            return indicator_value
        else:
            return "N/A: Not a trading day (weekend or holiday)"
