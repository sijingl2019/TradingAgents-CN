# Analysts 信息获取与新闻来源扩展指南

## 第一部分：四个 Analysts 如何获取信息

### 系统架构图

```
Trading Graph
    ↓
┌───────────────────────────────────────────────────────────────┐
│                    4 个专业 Analysts                            │
├───────────────────────────────────────────────────────────────┤
│                                                                 │
│  1️⃣ Market Analyst      2️⃣ News Analyst     3️⃣ Social Media      4️⃣ Fundamentals  │
│     (技术分析)           (新闻分析)          Analyst             Analyst          │
│                                            (社媒/情绪分析)       (基本面分析)     │
│                                                                 │
└───────────────────────────────────────────────────────────────┘
    ↓                ↓                ↓                 ↓
    ↓                ↓                ↓                 ↓
    使用工具          使用工具          使用工具          使用工具
    ↓                ↓                ↓                 ↓
```

---

## 一、Market Analyst (技术分析)

### 📊 信息来源
- **文件**: `tradingagents/agents/analysts/market_analyst.py`
- **类型**: 技术面分析

### 🔧 使用的工具

1. **`get_stock_data(symbol, start_date, end_date)`**
   - 获取 OHLCV (Open, High, Low, Close, Volume)
   - 返回历史价格数据 (CSV 格式)
   - 来源: yfinance / alpha_vantage

2. **`get_indicators(symbol, indicator, curr_date, look_back_days)`**
   - 计算技术指标
   - 支持的指标 (8+ 种):
     - 移动平均线: SMA 50, SMA 200, EMA 10
     - MACD: macd, macds, macdh
     - 动量: RSI
     - 波动率: Bollinger Bands (boll, boll_ub, boll_lb), ATR
     - 成交量: VWMA, MFI
   - 来源: stockstats 库计算

### 📋 分析流程

```python
# Market Analyst 的伪代码
1. 获取历史价格数据
   └─ get_stock_data("AAPL", "2024-01-01", "2024-05-10")
      └─ 返回: CSV 格式的 OHLCV 数据

2. 分析市场趋势
   ├─ 获取 SMA 50/200: 判断长期/中期趋势
   ├─ 获取 MACD: 判断动量
   ├─ 获取 RSI: 判断超买/超卖
   ├─ 获取 Bollinger Bands: 判断支撑/阻力
   └─ 综合分析 → 生成技术分析报告
```

### 📤 输出
- **market_report**: 详细的技术分析报告
- 包含: 趋势判断、关键价格位、支持/阻力水位

---

## 二、News Analyst (新闻分析)

### 📰 信息来源
- **文件**: `tradingagents/agents/analysts/news_analyst.py`
- **类型**: 新闻事件分析

### 🔧 使用的工具

1. **`get_news(ticker, start_date, end_date)`**
   - 获取特定公司新闻
   - 返回: 新闻标题、摘要、发布商、链接
   - 来源: yfinance (调用 `ticker.get_news()`)

2. **`get_global_news(curr_date, look_back_days=7, limit=5)`**
   - 获取宏观经济新闻
   - 搜索关键词:
     - "stock market economy"
     - "Federal Reserve interest rates"
     - "inflation economic outlook"
     - "global markets trading"
   - 来源: yfinance Search

### 📋 分析流程

```python
# News Analyst 的伪代码
1. 获取公司相关新闻
   ├─ get_news("AAPL", "2024-05-01", "2024-05-10")
   │  └─ 返回: 关于苹果的新闻列表
   │
2. 获取全球宏观新闻
   └─ get_global_news("2024-05-10", look_back_days=7)
      └─ 返回: 全球经济、央行、通胀新闻

3. 综合分析
   ├─ 提取关键事件
   ├─ 评估市场影响
   └─ 生成新闻分析报告
```

### 📤 输出
- **news_report**: 新闻分析报告
- 包含: 关键事件、市场影响评估

---

## 三、Social Media Analyst (社媒/情绪分析)

### 💬 信息来源
- **文件**: `tradingagents/agents/analysts/social_media_analyst.py`
- **类型**: 社媒情绪分析

### 🔧 使用的工具

1. **`get_news(query, start_date, end_date)`** (复用 News Analyst 的工具)
   - 查询: 公司名称 + 社媒关键词
   - 搜索公司相关的社媒讨论
   - 返回: 社媒文章、评论、讨论

### 📋 分析流程

```python
# Social Media Analyst 的伪代码
1. 搜索社媒讨论
   └─ get_news("AAPL social media sentiment", "2024-05-01", "2024-05-10")
      └─ 返回: 推特、reddit、博客等讨论

2. 分析公众情绪
   ├─ 提取正面/负面评价
   ├─ 判断热度趋势
   ├─ 识别关键话题
   └─ 生成情绪分析报告
```

### 📤 输出
- **sentiment_report**: 社媒情绪分析报告
- 包含: 公众情绪、热点话题、舆论趋势

### ⚠️ 当前限制
- 当前使用 `get_news()` (通用新闻工具)
- 实际社媒数据受限于 yfinance 的覆盖范围
- 大多数真实的社媒信息来自通用新闻聚合

---

## 四、Fundamentals Analyst (基本面分析)

### 📊 信息来源
- **文件**: `tradingagents/agents/analysts/fundamentals_analyst.py`
- **类型**: 财务基本面分析

### 🔧 使用的工具

1. **`get_fundamentals(ticker)`**
   - 关键财务比率
   - P/E, P/B, 市值, 股息率, 等
   - 来源: yfinance / alpha_vantage

2. **`get_balance_sheet(ticker)`**
   - 资产负债表
   - 总资产、总负债、股东权益
   - 流动资产、非流动资产
   - 流动负债、非流动负债

3. **`get_cashflow(ticker)`**
   - 现金流量表
   - 经营现金流、投资现金流、融资现金流
   - 自由现金流

4. **`get_income_statement(ticker)`**
   - 收入声明
   - 营业收入、营业利润、净利润
   - 每股收益 (EPS)、毛利率

### 📋 分析流程

```python
# Fundamentals Analyst 的伪代码
1. 获取基本财务指标
   └─ get_fundamentals("AAPL")
      └─ P/E=25, P/B=40, Market Cap=$2.5T, Dividend Yield=0.4%

2. 深度财务分析
   ├─ get_balance_sheet("AAPL")
   │  └─ 分析资产质量、负债水平
   ├─ get_cashflow("AAPL")
   │  └─ 分析现金健康度
   └─ get_income_statement("AAPL")
      └─ 分析盈利能力、增长趋势

3. 综合评估
   ├─ 财务健康度评分
   ├─ 增长潜力判断
   └─ 生成基本面分析报告
```

### 📤 输出
- **fundamentals_report**: 基本面分析报告
- 包含: 财务健康度、盈利能力、增长潜力

---

## 第二部分：添加新的 News 来源

### 架构图

```
news_data_tools.py (Agent 工具层)
    │
    ├─ get_news(ticker, start_date, end_date)
    ├─ get_global_news(curr_date, look_back_days, limit)
    └─ get_insider_transactions(ticker)
             ↓
    route_to_vendor("get_news", ...)
             ↓
dataflows/interface.py (路由层)
    │
    ├─ VENDOR_METHODS: 映射方法到实现
    └─ VENDOR_LIST: 支持的供应商列表
             ↓
dataflows/yfinance_news.py (或自定义实现)
    │
    ├─ get_news_yfinance()
    ├─ get_global_news_yfinance()
    └─ get_insider_transactions_yfinance()
```

---

## 实现自定义 News 来源：小红书 + 头条新闻

### 步骤 1：创建新的 News 来源实现

创建文件: `tradingagents/dataflows/chinese_news.py`

```python
"""Chinese news sources: Xiaohongshu (小红书) + ByteDance Toutiao (头条新闻)"""

from typing import Optional
from datetime import datetime, timedelta
import requests
from urllib.parse import quote
import logging

logger = logging.getLogger(__name__)


class ChineseNewsProvider:
    """Aggregate Chinese news from multiple sources"""
    
    def __init__(self):
        # 注意: 实际实现需要考虑反爬虫、API 限制等
        self.xiaohongshu_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.toutiao_api_endpoint = "https://www.toutiao.com/api/search/content/"


def get_chinese_news(
    query: str,
    start_date: str,
    end_date: str,
    source: str = "all",  # all, xiaohongshu, toutiao
) -> str:
    """
    获取中文新闻（小红书 + 头条）
    
    Args:
        query: 搜索关键词 (e.g., "贵州茅台", "平安银行")
        start_date: 开始日期 (yyyy-mm-dd)
        end_date: 结束日期 (yyyy-mm-dd)
        source: 新闻来源 (all, xiaohongshu, toutiao)
    
    Returns:
        格式化的新闻字符串
    """
    
    all_news = []
    
    try:
        # 获取小红书内容
        if source in ["all", "xiaohongshu"]:
            xiaohongshu_news = _get_xiaohongshu_news(query, start_date, end_date)
            all_news.extend(xiaohongshu_news)
        
        # 获取头条新闻
        if source in ["all", "toutiao"]:
            toutiao_news = _get_toutiao_news(query, start_date, end_date)
            all_news.extend(toutiao_news)
        
        if not all_news:
            return f"No Chinese news found for '{query}' between {start_date} and {end_date}"
        
        # 格式化输出
        news_str = f"## 中文新闻: {query} (from {start_date} to {end_date}):\n\n"
        
        for news_item in all_news:
            news_str += f"### {news_item['title']} (来源: {news_item['source']})\n"
            if news_item.get('summary'):
                news_str += f"{news_item['summary']}\n"
            if news_item.get('link'):
                news_str += f"链接: {news_item['link']}\n"
            news_str += f"发布时间: {news_item['pub_date']}\n\n"
        
        return news_str
    
    except Exception as e:
        logger.error(f"Error fetching Chinese news: {str(e)}")
        return f"Error fetching Chinese news for '{query}': {str(e)}"


def _get_xiaohongshu_news(
    query: str,
    start_date: str,
    end_date: str,
) -> list:
    """
    从小红书获取相关内容
    
    小红书 API 获取方式：
    1. 使用官方 API（需要申请权限）
    2. Web 爬虫（遵守 robots.txt，添加延迟）
    3. 第三方 API（如 DataEase）
    """
    
    news_list = []
    
    try:
        # 方案 1: 使用第三方 API (示例)
        # 实际实现需要具体的 API 密钥
        
        # 方案 2: Web 爬虫示例 (伪代码)
        url = f"https://www.xiaohongshu.com/web_search/v1/search"
        
        params = {
            'keyword': query,
            'page': 1,
            'page_size': 30,
            'note_type': 0,  # 0=所有, 1=笔记, 2=话题
            'sort': 'general',  # 综合排序
            'search_id': '',
            'filter_type': 0,
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.xiaohongshu.com/',
        }
        
        # 注意: 实际调用需要处理小红书的反爬虫机制
        # try:
        #     response = requests.get(url, params=params, headers=headers, timeout=10)
        #     data = response.json()
        #     
        #     for item in data.get('items', []):
        #         news_list.append({
        #             'title': item['note_card']['interact_info']['title'],
        #             'summary': item['note_card']['desc'],
        #             'source': '小红书',
        #             'link': f"https://www.xiaohongshu.com/explore/{item['note_card']['note_id']}",
        #             'pub_date': item['note_card']['create_time'],
        #         })
        # except Exception as e:
        #     logger.warning(f"小红书爬虫错误: {e}")
        
        return news_list
    
    except Exception as e:
        logger.error(f"Error getting Xiaohongshu news: {e}")
        return []


def _get_toutiao_news(
    query: str,
    start_date: str,
    end_date: str,
) -> list:
    """
    从头条新闻获取相关内容
    
    头条新闻获取方式：
    1. 头条 API（如果有开放权限）
    2. 网页爬虫
    3. 集成媒体 API（如 天眼查、企查查）
    """
    
    news_list = []
    
    try:
        # 方案: 使用头条新闻搜索 API
        # 示例 URL（实际需要处理反爬虫）
        
        base_url = "https://www.toutiao.com/api/search/content/"
        
        params = {
            'keyword': query,
            'offset': 0,
            'count': 30,
            'search_source': 'homepage',
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': 'https://www.toutiao.com/',
        }
        
        # 注意: 实际调用需要处理字节跳动的反爬虫
        # try:
        #     response = requests.get(base_url, params=params, headers=headers, timeout=10)
        #     data = response.json()
        #     
        #     for item in data.get('data', []):
        #         if item.get('article_type') == 0:  # 新闻文章
        #             news_list.append({
        #                 'title': item['title'],
        #                 'summary': item['abstract'],
        #                 'source': '今日头条',
        #                 'link': f"https://www.toutiao.com/article/{item['item_id']}",
        #                 'pub_date': datetime.fromtimestamp(item['create_time']).strftime('%Y-%m-%d'),
        #             })
        # except Exception as e:
        #     logger.warning(f"头条新闻爬虫错误: {e}")
        
        return news_list
    
    except Exception as e:
        logger.error(f"Error getting Toutiao news: {e}")
        return []


def get_chinese_global_news(
    curr_date: str,
    look_back_days: int = 7,
    limit: int = 10,
) -> str:
    """获取中文全球宏观新闻"""
    
    search_queries = [
        "股市行情",
        "央行政策",
        "经济数据",
        "产业动态",
        "科技新闻",
    ]
    
    all_news = []
    
    try:
        for query in search_queries:
            news = get_chinese_news(query, curr_date, curr_date, source="all")
            all_news.append(news)
            
            if len(all_news) >= limit:
                break
        
        return "\n".join(all_news)
    
    except Exception as e:
        return f"Error fetching Chinese global news: {str(e)}"
```

### 步骤 2：更新 interface.py 添加新数据源

编辑 `tradingagents/dataflows/interface.py`:

```python
# 在文件顶部添加导入
from .chinese_news import (
    get_chinese_news,
    get_chinese_global_news,
)

# 更新 VENDOR_LIST
VENDOR_LIST = [
    "yfinance",
    "alpha_vantage",
    "chinese_news",  # 新增
]

# 更新 VENDOR_METHODS
VENDOR_METHODS = {
    # ... 其他方法 ...
    
    # news_data
    "get_news": {
        "alpha_vantage": get_alpha_vantage_news,
        "yfinance": get_news_yfinance,
        "chinese_news": get_chinese_news,  # 新增
    },
    "get_global_news": {
        "yfinance": get_global_news_yfinance,
        "alpha_vantage": get_alpha_vantage_global_news,
        "chinese_news": get_chinese_global_news,  # 新增
    },
}
```

### 步骤 3：配置使用新的 News 来源

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"

# 配置使用中文新闻来源
config["data_vendors"] = {
    "core_stock_apis": "yfinance",
    "technical_indicators": "yfinance",
    "fundamental_data": "yfinance",
    "news_data": "chinese_news",  # 使用中文新闻
}

ta = TradingAgentsGraph(config=config)

# 分析中国股票
_, decision = ta.propagate("600519.SS", "2024-05-10")  # 贵州茅台
print(decision)
```

### 步骤 4：自定义 News Analyst 以支持中文

创建 `tradingagents/agents/analysts/chinese_news_analyst.py`:

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_language_instruction,
)
from tradingagents.dataflows.chinese_news import (
    get_chinese_news,
    get_chinese_global_news,
)


def create_chinese_news_analyst(llm):
    """中文新闻分析专用 Analyst"""
    
    def chinese_news_analyst_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        instrument_context = build_instrument_context(ticker)
        
        # 创建中文新闻工具
        from langchain_core.tools import tool
        from typing import Annotated
        
        @tool
        def get_cn_news(
            query: Annotated[str, "搜索关键词"],
            start_date: Annotated[str, "开始日期 yyyy-mm-dd"],
            end_date: Annotated[str, "结束日期 yyyy-mm-dd"],
        ) -> str:
            """获取中文新闻（小红书、头条等）"""
            return get_chinese_news(query, start_date, end_date)
        
        @tool
        def get_cn_global_news(
            curr_date: Annotated[str, "当前日期 yyyy-mm-dd"],
            look_back_days: Annotated[int, "回溯天数"] = 7,
        ) -> str:
            """获取中文宏观新闻"""
            return get_chinese_global_news(curr_date, look_back_days)
        
        tools = [get_cn_news, get_cn_global_news]
        
        system_message = (
            "你是一位中文新闻分析专家。"
            "使用小红书、头条新闻等中文媒体的数据进行分析。"
            "重点关注："
            "1. 公司新闻（重组、融资、产品发布等）"
            "2. 产业动态（政策变化、竞争态势）"
            "3. 宏观经济（央行政策、经济数据）"
            "4. 舆论热点（社交媒体讨论）"
            + get_language_instruction()
        )
        
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "你是一位有帮助的 AI 助手，与其他助手协作。"
                    "使用提供的工具来回答问题。"
                    "你有权访问以下工具: {tool_names}.\n{system_message}"
                    "当前日期: {current_date}. {instrument_context}",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )
        
        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(instrument_context=instrument_context)
        
        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])
        
        report = result.content if len(result.tool_calls) == 0 else ""
        
        return {
            "messages": [result],
            "chinese_news_report": report,
        }
    
    return chinese_news_analyst_node
```

---

## 四个 Analysts 总结表

| Analyst | 信息来源 | 使用工具 | 输出 | 应用 |
|---------|---------|---------|------|------|
| **Market** | OHLCV + 技术指标 | get_stock_data, get_indicators | market_report | 技术面交易信号 |
| **News** | 新闻 API (yfinance) | get_news, get_global_news | news_report | 事件驱动交易 |
| **Social** | 社媒讨论 | get_news (社媒查询) | sentiment_report | 情绪面交易信号 |
| **Fundamentals** | 财务报表 | get_fundamentals, get_balance_sheet, get_cashflow, get_income_statement | fundamentals_report | 价值投资决策 |

---

## 实现新 News 来源的检查清单

- [ ] 创建新的 `dataflows/xxxxx_news.py` 文件
- [ ] 实现 `get_news()` 函数
- [ ] 实现 `get_global_news()` 函数
- [ ] 在 `interface.py` 中注册新供应商
- [ ] 添加到 `VENDOR_METHODS` 字典
- [ ] 添加到 `VENDOR_LIST` 列表
- [ ] 测试数据获取
- [ ] （可选）创建专用 Analyst
- [ ] 更新 default_config.py 的 data_vendors

---

## 注意事项

### ⚠️ 反爬虫与法律合规

1. **小红书爬虫**
   - 需要遵守 `robots.txt`
   - 添加随机延迟（1-3秒）
   - 使用真实 User-Agent
   - 考虑使用官方 API（如有开放）

2. **头条新闻爬虫**
   - 字节跳动有严格的反爬虫
   - 建议使用第三方 API（如 天眼查、企查查）
   - 或与平台联系获得数据授权

3. **法律注意**
   - 遵守《网络信息内容生态治理规定》
   - 尊重平台用户协议
   - 保护个人隐私数据
   - 获取必要的数据授权

### 🔧 实现建议

1. **使用现有 API**
   ```python
   # 推荐: 使用数据服务商 API
   - 天眼查 API (企业数据)
   - 企查查 API (企业信息)
   - 巨潮资讯网 (财报数据)
   - 新浪财经 API
   ```

2. **本地化处理**
   - A股代码格式 (.SS, .SZ)
   - 中文分词 (jieba)
   - 情绪分析 (中文 BERT)

3. **性能优化**
   - 缓存新闻数据
   - 异步请求
   - 增量更新

---

## 完整示例：分析中国股票的新闻

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# 配置
config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "minimax"  # 使用 MINIMAX
config["deep_think_llm"] = "MiniMax-M2.7"
config["data_vendors"]["news_data"] = "chinese_news"

# 创建图
ta = TradingAgentsGraph(config=config)

# 分析中国股票
stocks = [
    "600519.SS",  # 贵州茅台
    "000001.SZ",  # 平安银行
    "0001.HK",    # 腾讯
]

for ticker in stocks:
    print(f"\n分析: {ticker}")
    print("="*60)
    _, decision = ta.propagate(ticker, "2024-05-10")
    print(decision)
```

---

## 参考资源

- yfinance: https://github.com/ranaroussi/yfinance
- 天眼查 API: https://open.tianyancha.com/
- 企查查 API: https://www.qcc.com/openapi
- 巨潮资讯网: http://www.cninfo.com.cn/
- jieba (中文分词): https://github.com/fxsjy/jieba
