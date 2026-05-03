"""akshare-based news data fetching functions."""

import akshare as ak
from datetime import datetime
from dateutil.relativedelta import relativedelta


def get_news_akshare(
    ticker: str,
    start_date: str,
    end_date: str,
) -> str:
    """
    Retrieve news for a specific stock ticker using akshare.
    """
    try:
        clean_symbol = ticker.split(".")[0]
        # stock_news_em is typically used for A-share news via EastMoney
        news_df = ak.stock_news_em(symbol=clean_symbol)

        if news_df is None or news_df.empty:
            return f"No news found for {ticker}"

        news_str = ""
        filtered_count = 0

        # Assuming akshare returns titles, publish dates etc.
        for _, row in news_df.iterrows():
            title = row.get("新闻标题", row.get("title", "No Title"))
            pub_date = row.get("发布时间", row.get("date", ""))
            content = row.get("新闻内容", row.get("content", ""))
            link = row.get("新闻链接", row.get("url", ""))
            
            # Simple date filtering could go here if date format is standard
            
            news_str += f"### {title}\n"
            if pub_date:
                news_str += f"Date: {pub_date}\n"
            if content:
                news_str += f"{content}\n"
            if link:
                news_str += f"Link: {link}\n"
            news_str += "\n"
            filtered_count += 1
            
            if filtered_count >= 20: # Limit to 20
                break

        if filtered_count == 0:
            return f"No news found for {ticker} between {start_date} and {end_date}"

        return f"## {ticker} News, from {start_date} to {end_date}:\n\n{news_str}"

    except Exception as e:
        return f"Error fetching news for {ticker}: {str(e)}"


def get_global_news_akshare(
    curr_date: str,
    look_back_days: int = 7,
    limit: int = 10,
) -> str:
    """
    Retrieve global/macro economic news using akshare.
    """
    try:
        # Use Jinshi data or similar for global macro news
        news_df = ak.js_news(time_step=str(limit))
        
        if news_df is None or news_df.empty:
            return f"No global news found for {curr_date}"
            
        # Calculate date range
        curr_dt = datetime.strptime(curr_date, "%Y-%m-%d")
        start_dt = curr_dt - relativedelta(days=look_back_days)
        start_date = start_dt.strftime("%Y-%m-%d")

        news_str = ""
        count = 0
        for _, row in news_df.iterrows():
            title = row.get("datetime", "")
            content = row.get("content", "")
            
            news_str += f"### {title}\n"
            news_str += f"{content}\n"
            news_str += "\n"
            
            count += 1
            if count >= limit:
                break

        return f"## Global Market News, from {start_date} to {curr_date}:\n\n{news_str}"

    except Exception as e:
        return f"Error fetching global news: {str(e)}"
