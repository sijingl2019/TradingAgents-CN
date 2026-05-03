# Analysts 快速参考

## 四个 Analysts 一览表

```
┌─────────────────────────────────────────────────────────────────────────┐
│                  4 个 Analysts 的工作流程                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  1️⃣ Market Analyst          2️⃣ News Analyst         3️⃣ Social Analyst      │
│  (技术面分析)               (事件分析)              (社媒/情绪分析)        │
│  ├─ get_stock_data      ├─ get_news           ├─ get_news             │
│  └─ get_indicators      └─ get_global_news    └─ (社媒查询)           │
│  ↓                      ↓                     ↓                        │
│  market_report          news_report           sentiment_report         │
│                                                                           │
│                                                                           │
│  4️⃣ Fundamentals Analyst                                                 │
│  (基本面分析)                                                             │
│  ├─ get_fundamentals                                                     │
│  ├─ get_balance_sheet                                                    │
│  ├─ get_cashflow                                                         │
│  └─ get_income_statement                                                 │
│  ↓                                                                        │
│  fundamentals_report                                                     │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 数据来源速查

| Analyst | 工具 | 数据来源 | 覆盖范围 | 实时性 |
|---------|------|---------|---------|--------|
| **Market** | get_stock_data | OHLCV (yfinance/alpha_vantage) | 全球 | 延迟15分钟 |
| **Market** | get_indicators | 技术指标计算 (本地) | 全球 | 实时 |
| **News** | get_news | yfinance News API | 全球新闻 | 延迟1小时 |
| **News** | get_global_news | yfinance Search | 宏观新闻 | 延迟1小时 |
| **Social** | get_news | yfinance News API | 社媒讨论 | 延迟1小时 |
| **Fundamentals** | get_fundamentals | 财务比率数据 | 全球 | 延迟1-3月 |
| **Fundamentals** | get_balance_sheet | 资产负债表 | 全球 | 延迟1-3月 |
| **Fundamentals** | get_cashflow | 现金流 | 全球 | 延迟1-3月 |
| **Fundamentals** | get_income_statement | 收入声明 | 全球 | 延迟1-3月 |

---

## 添加新 News 来源 - 3 步快速实现

### 步骤 1️⃣：创建数据源文件

创建 `tradingagents/dataflows/your_news_source.py`:

```python
def get_news(ticker, start_date, end_date) -> str:
    """获取新闻"""
    # 实现你的逻辑
    return formatted_news_string

def get_global_news(curr_date, look_back_days=7, limit=10) -> str:
    """获取全球新闻"""
    # 实现你的逻辑
    return formatted_news_string
```

### 步骤 2️⃣：注册到 interface.py

```python
# dataflows/interface.py

# 导入
from .your_news_source import get_news, get_global_news

# 添加到 VENDOR_LIST
VENDOR_LIST = [
    "yfinance",
    "alpha_vantage",
    "your_news_source",  # ← 新增
]

# 添加到 VENDOR_METHODS
VENDOR_METHODS = {
    "get_news": {
        # ... 已有的 ...
        "your_news_source": get_news,  # ← 新增
    },
    "get_global_news": {
        # ... 已有的 ...
        "your_news_source": get_global_news,  # ← 新增
    },
}
```

### 步骤 3️⃣：在配置中使用

```python
config["data_vendors"]["news_data"] = "your_news_source"
```

---

## 小红书 + 头条新闻实现代码

### 简化版实现 (可直接使用)

```python
# tradingagents/dataflows/chinese_news.py

import requests
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


def get_chinese_news(
    ticker: str,
    start_date: str,
    end_date: str,
) -> str:
    """
    获取中文新闻 (小红书 + 头条)
    
    注意: 实际生产环境需要处理:
    - 反爬虫机制
    - API 限制
    - 数据授权
    """
    
    # 示例: 使用第三方 API (天眼查)
    # 需要: pip install qcc_crawler
    
    news_list = []
    
    # 方案 A: 使用第三方 API
    try:
        # 示例配置 (需要实际 API 密钥)
        api_key = "your_api_key"
        
        # 简化的新闻获取逻辑
        # 实际需要调用真实的 API
        news_list = _fetch_from_api(ticker, start_date, end_date, api_key)
    
    except Exception as e:
        logger.error(f"Error fetching Chinese news: {e}")
        news_list = []
    
    if not news_list:
        return f"No Chinese news found for {ticker}"
    
    # 格式化输出
    output = f"## 中文新闻: {ticker} ({start_date} to {end_date})\n\n"
    
    for news in news_list:
        output += f"### {news['title']} (来源: {news['source']})\n"
        output += f"{news.get('summary', '')}\n"
        output += f"发布时间: {news['pub_date']}\n\n"
    
    return output


def get_chinese_global_news(
    curr_date: str,
    look_back_days: int = 7,
    limit: int = 10,
) -> str:
    """获取中文全球新闻"""
    
    queries = [
        "股市行情",
        "央行政策",
        "经济数据",
    ]
    
    all_news = []
    
    for q in queries:
        news = get_chinese_news(q, curr_date, curr_date)
        all_news.append(news)
    
    return "\n".join(all_news)


def _fetch_from_api(
    ticker: str,
    start_date: str,
    end_date: str,
    api_key: str,
) -> List[Dict]:
    """
    调用第三方 API 获取数据
    推荐: 天眼查、企查查 等
    """
    # TODO: 实现真实 API 调用
    return []
```

---

## 配置示例

### 使用默认 yfinance (无需修改)

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
ta = TradingAgentsGraph(config=config)
_, decision = ta.propagate("600519.SS", "2024-05-10")
```

### 使用中文新闻源

```python
config = DEFAULT_CONFIG.copy()
config["data_vendors"]["news_data"] = "chinese_news"
ta = TradingAgentsGraph(config=config)
_, decision = ta.propagate("600519.SS", "2024-05-10")
```

### 混合使用 (不同工具用不同源)

```python
config = DEFAULT_CONFIG.copy()
config["tool_vendors"] = {
    "get_news": "chinese_news",        # 公司新闻用中文源
    "get_global_news": "yfinance",     # 全球新闻用 yfinance
}
ta = TradingAgentsGraph(config=config)
```

---

## 常见集成 APIs

### 推荐使用 (已有接口)

| API 名称 | 适用 | 成本 | 优势 |
|---------|------|------|------|
| **yfinance** | 全球新闻 | 免费 | 无需 API 密钥 |
| **天眼查** | 中国企业 | 付费 | A 股数据最全 |
| **企查查** | 中国企业 | 付费 | 企业信息完整 |
| **巨潮资讯** | A 股财报 | 免费 | 官方财报数据 |
| **新浪财经** | 全球股票 | 免费 | 中文新闻丰富 |

### 快速集成新浪财经

```python
# 简单示例 (无需认证)

import requests

def get_sina_news(ticker: str) -> str:
    """从新浪财经获取新闻"""
    
    # 转换代码格式 (600519.SS → sh600519)
    sina_code = _convert_to_sina_code(ticker)
    
    url = f"https://finance.sina.com.cn/realstock/company/{sina_code}/nc.shtml"
    
    try:
        response = requests.get(url, timeout=10)
        # 解析 HTML 获取新闻
        # 使用 BeautifulSoup 或其他 HTML 解析库
        return parse_news(response.text)
    except Exception as e:
        return f"Error: {e}"


def _convert_to_sina_code(ticker: str) -> str:
    """转换代码格式"""
    if ticker.endswith('.SS'):
        return 'sh' + ticker[:6]
    elif ticker.endswith('.SZ'):
        return 'sz' + ticker[:6]
    else:
        return ticker.lower()
```

---

## 各 Analyst 的工作流程详解

### Market Analyst 工作流

```
Trade Date: 2024-05-10
    ↓
获取历史数据
├─ get_stock_data("600519.SS", "2024-04-10", "2024-05-10")
│  └─ CSV: Date,Open,High,Low,Close,Volume
│
获取技术指标
├─ get_indicators("600519.SS", "close_50_sma", "2024-05-10", 30)
├─ get_indicators("600519.SS", "macd", "2024-05-10", 30)
├─ get_indicators("600519.SS", "rsi", "2024-05-10", 30)
└─ ...
    ↓
生成报告
└─ market_report: "SMA 50 > SMA 200, 处于上升趋势..."
```

### News Analyst 工作流

```
Trade Date: 2024-05-10
    ↓
公司新闻
├─ get_news("600519.SS", "2024-05-01", "2024-05-10")
│  └─ "茅台发布Q1 财报，营收增长 10%..."
│
宏观新闻
└─ get_global_news("2024-05-10", look_back_days=7)
   └─ "央行下调利率..."
    ↓
生成报告
└─ news_report: "公司利好消息..."
```

### Fundamentals Analyst 工作流

```
Trade Date: 2024-05-10
    ↓
基本面数据
├─ get_fundamentals("600519.SS")
│  └─ P/E=25, P/B=8, Market Cap=2T
├─ get_income_statement("600519.SS")
│  └─ 营收=100B, 净利=20B
├─ get_balance_sheet("600519.SS")
│  └─ 资产=500B, 负债=100B
└─ get_cashflow("600519.SS")
   └─ 经营CF=30B
    ↓
生成报告
└─ fundamentals_report: "PE 偏低，盈利能力强..."
```

---

## 调试技巧

### 查看每个 Analyst 的输出

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"

ta = TradingAgentsGraph(debug=True, config=config)  # debug=True

state, decision = ta.propagate("600519.SS", "2024-05-10")

# 查看各个 analyst 的报告
print("Market Report:")
print(state.get("market_report", "N/A"))
print("\nNews Report:")
print(state.get("news_report", "N/A"))
print("\nSentiment Report:")
print(state.get("sentiment_report", "N/A"))
print("\nFundamentals Report:")
print(state.get("fundamentals_report", "N/A"))
```

### 测试单个工具

```python
from tradingagents.agents.utils.agent_utils import (
    get_stock_data,
    get_indicators,
    get_news,
)

# 测试获取股票数据
print(get_stock_data("600519.SS", "2024-05-01", "2024-05-10"))

# 测试获取技术指标
print(get_indicators("600519.SS", "macd", "2024-05-10", 30))

# 测试获取新闻
print(get_news("600519.SS", "2024-05-01", "2024-05-10"))
```

---

## 性能优化

### 1. 启用缓存

```python
config["data_cache_dir"] = "/path/to/cache"
```

### 2. 批量分析

```python
stocks = ["600519.SS", "000001.SZ", "0001.HK"]

for ticker in stocks:
    _, decision = ta.propagate(ticker, "2024-05-10")
    # 结果会使用缓存
```

### 3. 选择性使用 Analysts

```python
# 只使用需要的 analysts
config["selected_analysts"] = ["market", "news"]  # 不使用 social, fundamentals
```

---

## 常见问题

**Q: 为什么 News Analyst 和 Social Media Analyst 都用 get_news()?**

A: 因为目前 yfinance 的新闻 API 没有区分来源类型。Social Analyst 通过不同的查询关键词来获取社媒讨论。

**Q: 如何完全替换成中文新闻源?**

A: 修改 `config["data_vendors"]["news_data"] = "chinese_news"`

**Q: 添加新 news 源需要修改 Analyst 吗?**

A: 不需要。Analyst 只调用 `get_news()` 和 `get_global_news()` 函数，具体实现由 `route_to_vendor()` 处理。

**Q: 如何同时支持多个 news 源?**

A: 在 `VENDOR_METHODS` 中添加多个实现，然后在配置中指定优先级。

