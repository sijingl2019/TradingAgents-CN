from typing import Annotated
from datetime import datetime
from dateutil.relativedelta import relativedelta
import pandas as pd
import akshare as ak
import os
from .stockstats_utils import StockstatsUtils, _clean_dataframe, load_ohlcv, filter_financials_by_date, _is_transient_network_error

def get_akshare_data_online(
    symbol: Annotated[str, "ticker symbol of the company"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
):
    datetime.strptime(start_date, "%Y-%m-%d")
    datetime.strptime(end_date, "%Y-%m-%d")

    ak_start = start_date.replace("-", "")
    ak_end = end_date.replace("-", "")
    clean_symbol = symbol.split(".")[0]

    try:
        data = ak.stock_zh_a_hist(symbol=clean_symbol, start_date=ak_start, end_date=ak_end, adjust="qfq")
    except Exception as e:
        return f"Error retrieving data for {symbol}: {str(e)}"

    if data.empty:
        return f"No data found for symbol '{symbol}' between {start_date} and {end_date}"

    data = data.rename(columns={
        "日期": "Date",
        "开盘": "Open",
        "收盘": "Close",
        "最高": "High",
        "最低": "Low",
        "成交量": "Volume",
        "成交额": "Amount"
    })

    numeric_columns = ["Open", "High", "Low", "Close"]
    for col in numeric_columns:
        if col in data.columns:
            data[col] = data[col].round(2)

    csv_string = data.to_csv(index=False)

    header = f"# Stock data for {symbol.upper()} from {start_date} to {end_date}\n"
    header += f"# Total records: {len(data)}\n"
    header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    return header + csv_string

def get_stock_stats_indicators_window(
    symbol: Annotated[str, "ticker symbol of the company"],
    indicator: Annotated[str, "technical indicator to get the analysis and report of"],
    curr_date: Annotated[
        str, "The current trading date you are trading on, YYYY-mm-dd"
    ],
    look_back_days: Annotated[int, "how many days to look back"],
) -> str:
    best_ind_params = {
        "close_50_sma": "50 SMA: A medium-term trend indicator.",
        "close_200_sma": "200 SMA: A long-term trend benchmark.",
        "close_10_ema": "10 EMA: A responsive short-term average.",
        "macd": "MACD: Computes momentum via differences of EMAs.",
        "macds": "MACD Signal: An EMA smoothing of the MACD line.",
        "macdh": "MACD Histogram: Shows the gap between the MACD line and its signal.",
        "rsi": "RSI: Measures momentum to flag overbought/oversold conditions.",
        "boll": "Bollinger Middle: A 20 SMA serving as the basis for Bollinger Bands.",
        "boll_ub": "Bollinger Upper Band: Typically 2 standard deviations above the middle line.",
        "boll_lb": "Bollinger Lower Band: Typically 2 standard deviations below the middle line.",
        "atr": "ATR: Averages true range to measure volatility.",
        "vwma": "VWMA: A moving average weighted by volume.",
        "mfi": "MFI: The Money Flow Index is a momentum indicator.",
    }

    if indicator not in best_ind_params:
        raise ValueError(f"Indicator {indicator} is not supported. Please choose from: {list(best_ind_params.keys())}")

    end_date = curr_date
    curr_date_dt = datetime.strptime(curr_date, "%Y-%m-%d")
    before = curr_date_dt - relativedelta(days=look_back_days)

    try:
        indicator_data = _get_stock_stats_bulk(symbol, indicator, curr_date)
        current_dt = curr_date_dt
        date_values = []
        while current_dt >= before:
            date_str = current_dt.strftime('%Y-%m-%d')
            if date_str in indicator_data:
                indicator_value = indicator_data[date_str]
            else:
                indicator_value = "N/A: Not a trading day (weekend or holiday)"
            date_values.append((date_str, indicator_value))
            current_dt = current_dt - relativedelta(days=1)
        ind_string = ""
        for date_str, value in date_values:
            ind_string += f"{date_str}: {value}\n"
    except Exception as e:
        print(f"Error getting bulk stockstats data: {e}")
        ind_string = ""
        loop_dt = curr_date_dt
        if _is_transient_network_error(e):
            # Network already failed; per-date calls would also fail — degrade to N/A
            while loop_dt >= before:
                ind_string += f"{loop_dt.strftime('%Y-%m-%d')}: N/A\n"
                loop_dt = loop_dt - relativedelta(days=1)
        else:
            # Non-network error; per-date calls may succeed from cache
            while loop_dt >= before:
                indicator_value = get_stockstats_indicator(
                    symbol, indicator, loop_dt.strftime("%Y-%m-%d")
                )
                ind_string += f"{loop_dt.strftime('%Y-%m-%d')}: {indicator_value}\n"
                loop_dt = loop_dt - relativedelta(days=1)

    result_str = (
        f"## {indicator} values from {before.strftime('%Y-%m-%d')} to {end_date}:\n\n"
        + ind_string
        + "\n\n"
        + best_ind_params.get(indicator, "No description available.")
    )
    return result_str

def _get_stock_stats_bulk(
    symbol: Annotated[str, "ticker symbol of the company"],
    indicator: Annotated[str, "technical indicator to calculate"],
    curr_date: Annotated[str, "current date for reference"]
) -> dict:
    from stockstats import wrap
    data = load_ohlcv(symbol, curr_date)
    df = wrap(data)
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    df[indicator]
    result_dict = {}
    for _, row in df.iterrows():
        date_str = row["Date"]
        indicator_value = row[indicator]
        if pd.isna(indicator_value):
            result_dict[date_str] = "N/A"
        else:
            result_dict[date_str] = str(indicator_value)
    return result_dict

def get_stockstats_indicator(
    symbol: Annotated[str, "ticker symbol of the company"],
    indicator: Annotated[str, "technical indicator to get the analysis and report of"],
    curr_date: Annotated[
        str, "The current trading date you are trading on, YYYY-mm-dd"
    ],
) -> str:
    curr_date_dt = datetime.strptime(curr_date, "%Y-%m-%d")
    curr_date = curr_date_dt.strftime("%Y-%m-%d")
    try:
        indicator_value = StockstatsUtils.get_stock_stats(
            symbol,
            indicator,
            curr_date,
        )
    except Exception as e:
        print(f"Error getting stockstats indicator data for indicator {indicator} on {curr_date}: {e}")
        return ""
    return str(indicator_value)

def get_fundamentals(
    ticker: Annotated[str, "ticker symbol of the company"],
    curr_date: Annotated[str, "current date (not used for akshare)"] = None
):
    try:
        clean_symbol = ticker.split(".")[0]
        data = ak.stock_individual_info_em(symbol=clean_symbol)
        if data.empty:
            return f"No fundamentals data found for symbol '{ticker}'"
        
        lines = []
        for _, row in data.iterrows():
            lines.append(f"{row['item']}: {row['value']}")
        
        header = f"# Company Fundamentals for {ticker.upper()}\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        return header + "\n".join(lines)
    except Exception as e:
        return f"Error retrieving fundamentals for {ticker}: {str(e)}"

def get_balance_sheet(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None
):
    try:
        clean_symbol = ticker.split(".")[0]
        # Using akshare's financial statement interface (balancesheet)
        data = ak.stock_zcfz_em(symbol=clean_symbol)
        data = filter_financials_by_date(data, curr_date)
        if data.empty:
            return f"No balance sheet data found for symbol '{ticker}'"
        
        csv_string = data.to_csv(index=False)
        header = f"# Balance Sheet data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        return header + csv_string
    except Exception as e:
        return f"Error retrieving balance sheet for {ticker}: {str(e)}"

def get_cashflow(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None
):
    try:
        clean_symbol = ticker.split(".")[0]
        data = ak.stock_xjll_em(symbol=clean_symbol)
        data = filter_financials_by_date(data, curr_date)
        if data.empty:
            return f"No cash flow data found for symbol '{ticker}'"
        
        csv_string = data.to_csv(index=False)
        header = f"# Cash Flow data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        return header + csv_string
    except Exception as e:
        return f"Error retrieving cash flow for {ticker}: {str(e)}"

def get_income_statement(
    ticker: Annotated[str, "ticker symbol of the company"],
    freq: Annotated[str, "frequency of data: 'annual' or 'quarterly'"] = "quarterly",
    curr_date: Annotated[str, "current date in YYYY-MM-DD format"] = None
):
    try:
        clean_symbol = ticker.split(".")[0]
        data = ak.stock_lrb_em(symbol=clean_symbol)
        data = filter_financials_by_date(data, curr_date)
        if data.empty:
            return f"No income statement data found for symbol '{ticker}'"
        
        csv_string = data.to_csv(index=False)
        header = f"# Income Statement data for {ticker.upper()} ({freq})\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        return header + csv_string
    except Exception as e:
        return f"Error retrieving income statement for {ticker}: {str(e)}"

def get_insider_transactions(
    ticker: Annotated[str, "ticker symbol of the company"]
):
    try:
        clean_symbol = ticker.split(".")[0]
        data = ak.stock_dzjy_mrtj(symbol=clean_symbol)
        if data is None or data.empty:
            return f"No insider transactions data found for symbol '{ticker}'"
        
        csv_string = data.to_csv(index=False)
        header = f"# Insider Transactions data for {ticker.upper()}\n"
        header += f"# Data retrieved on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        return header + csv_string
    except Exception as e:
        return f"Error retrieving insider transactions for {ticker}: {str(e)}"
