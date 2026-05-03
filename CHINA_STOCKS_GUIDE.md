# 中国股票支持指南

## 一、系统数据获取架构

### 整体流程

```
用户输入 (ticker, date)
    ↓
Agents 调用工具
    ↓
route_to_vendor() [dataflows/interface.py]
    ↓
选择数据供应商 (yfinance / alpha_vantage)
    ↓
执行具体实现
    ↓
返回数据给 Agent
```

### 数据供应商

目前系统支持两个数据供应商：

1. **yfinance** (默认)
   - 优点：免费，支持全球股票，包括中国股票
   - 缺点：有速率限制，不提供期权数据
   - 支持范围：A股、港股、美股

2. **Alpha Vantage**
   - 优点：详细的基本面数据，更多指标
   - 缺点：需要 API 密钥，有免费配额限制
   - 支持范围：主要是美股

### 配置优先级

```python
# 1. 工具级别（最高优先级）
config["tool_vendors"] = {
    "get_stock_data": "yfinance",  # 特定工具用特定供应商
}

# 2. 分类级别
config["data_vendors"] = {
    "core_stock_apis": "yfinance",           # OHLCV 数据
    "technical_indicators": "yfinance",      # 技术指标
    "fundamental_data": "yfinance",          # 基本面数据
    "news_data": "yfinance",                 # 新闻数据
}
```

---

## 二、系统获取的股票信息类型

### 1. **核心股票数据 (OHLCV)**
**来源**: `get_stock_data(symbol, start_date, end_date)`

获取的数据：
- **O** (Open): 开盘价
- **H** (High): 最高价
- **L** (Low): 最低价
- **C** (Close): 收盘价
- **V** (Volume): 成交量
- **Adj Close**: 复权收盘价 (用于技术分析)

**格式**: CSV 表格

```
Date,Open,High,Low,Close,Adj Close,Volume
2026-01-15,150.25,151.50,149.80,150.75,150.75,1000000
2026-01-14,149.50,151.00,149.25,150.50,150.50,950000
```

### 2. **技术指标**
**来源**: `get_indicators(symbol, indicator, curr_date, look_back_days)`

支持的指标：
- **移动平均线**: close_50_sma, close_200_sma, close_10_ema
- **MACD**: macd, macds, macdh
- **RSI**: rsi (动量指标)
- **布林带**: boll, boll_ub, boll_lb (波动率指标)
- **ATR**: atr (波动率)
- **VWMA**: vwma (成交量加权平均线)
- **MFI**: mfi (资金流指数)

### 3. **基本面数据**
**来源**: 以下工具获取

- `get_fundamentals()`: 关键财务指标
  - 市盈率 (P/E)
  - 股价/账面值 (P/B)
  - 股息率
  - 市值等

- `get_balance_sheet()`: 资产负债表
  - 总资产、总负债、股东权益
  - 流动资产、非流动资产
  - 流动负债、非流动负债

- `get_income_statement()`: 收入声明
  - 营业收入
  - 营业利润
  - 净利润
  - 每股收益 (EPS)

- `get_cashflow()`: 现金流
  - 经营现金流
  - 投资现金流
  - 融资现金流

### 4. **新闻和内部交易**
**来源**: 

- `get_news(symbol, date)`: 与公司相关的新闻
- `get_global_news()`: 全球经济新闻
- `get_insider_transactions(symbol, date)`: 内部人士交易记录

---

## 三、中国股票支持详解

### 支持的中国股票代码格式

| 市场 | 代码格式 | 示例 | 说明 |
|------|---------|------|------|
| **A股上海** | `XXXXXX.SS` | `600519.SS` | 贵州茅台 |
| **A股深圳** | `XXXXXX.SZ` | `000001.SZ` | 平安银行 |
| **港股** | `XXXX.HK` | `0001.HK` | 腾讯 |
| **美股ADR** | 英文代码 | `BABA` | 阿里巴巴 |
| **美股ADR** | 英文代码 | `PDD` | 拼多多 |

### 中国股票支持情况

✅ **完全支持**:
- 使用 yfinance 可以直接获取 A股、港股、美股中国企业

⚠️ **部分支持**:
- 基本面数据可能不如美股详细
- 某些港股的基本面数据可能不完整

❌ **不支持**:
- 实时数据（yfinance 有延迟）
- 深度行情数据
- 期权数据

---

## 四、实现中国股票支持的三种方式

### 方式 1：直接使用 yfinance (推荐，无需修改)

最简单的方式，无需任何代码修改：

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"
config["deep_think_llm"] = "gpt-5.4"

ta = TradingAgentsGraph(config=config)

# 中国股票示例
_, decision1 = ta.propagate("600519.SS", "2024-05-10")  # 贵州茅台
_, decision2 = ta.propagate("0001.HK", "2024-05-10")    # 腾讯
_, decision3 = ta.propagate("BABA", "2024-05-10")       # 阿里巴巴

print(decision1)
```

### 方式 2：添加中国股票数据源（自定义实现）

如果需要更详细的中国股票数据，可以添加专门的中国股票数据源。

#### 步骤 1：创建新的数据源文件

创建 `tradingagents/dataflows/tushare.py` (使用 Tushare API):

```python
"""Tushare 数据源 - 专门用于中国股票"""

import pandas as pd
import os
from typing import Annotated

# 需要: pip install tushare

try:
    import tushare as ts
except ImportError:
    ts = None

def get_tushare_stock_data(
    symbol: Annotated[str, "中国股票代码，如 600519 (贵州茅台)"],
    start_date: Annotated[str, "Start date in yyyy-mm-dd format"],
    end_date: Annotated[str, "End date in yyyy-mm-dd format"],
):
    """从 Tushare 获取中国股票 OHLCV 数据"""
    
    if not ts:
        raise RuntimeError("tushare not installed. Run: pip install tushare")
    
    # 获取 token（需要从 tushare 官网获取）
    token = os.environ.get("TUSHARE_TOKEN")
    if not token:
        raise ValueError("TUSHARE_TOKEN environment variable not set")
    
    pro = ts.pro_api(token)
    
    # Tushare 要求 A 股代码不带市场后缀
    clean_symbol = symbol.replace(".SZ", "").replace(".SS", "")
    
    # 获取日线数据
    df = pro.daily(
        ts_code=f"{clean_symbol}.SZ" if len(clean_symbol) == 6 else f"{clean_symbol}.SS",
        start_date=start_date.replace("-", ""),
        end_date=end_date.replace("-", "")
    )
    
    if df.empty:
        return f"No data found for symbol '{symbol}'"
    
    # 转换列名以匹配 yfinance 格式
    df_converted = df[['trade_date', 'open', 'high', 'low', 'close', 'vol']]
    df_converted.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
    
    csv_string = df_converted.to_csv(index=False)
    header = f"# 中国股票数据: {symbol} from {start_date} to {end_date}\n"
    
    return header + csv_string


def get_tushare_fundamentals(
    symbol: Annotated[str, "股票代码"],
):
    """获取 Tushare 基本面数据"""
    
    if not ts:
        raise RuntimeError("tushare not installed")
    
    token = os.environ.get("TUSHARE_TOKEN")
    pro = ts.pro_api(token)
    
    # 获取基本面数据
    df = pro.daily_basic(
        ts_code=symbol,
        fields='ts_code,trade_date,pb,pe,ps,pcf'
    )
    
    return df.to_csv()
```

#### 步骤 2：更新 interface.py 添加新数据源

```python
# 在 dataflows/interface.py 中添加

from .tushare import (
    get_tushare_stock_data,
    get_tushare_fundamentals,
)

VENDOR_LIST = [
    "yfinance",
    "alpha_vantage",
    "tushare",  # 添加新数据源
]

VENDOR_METHODS = {
    "get_stock_data": {
        "alpha_vantage": get_alpha_vantage_stock,
        "yfinance": get_YFin_data_online,
        "tushare": get_tushare_stock_data,  # 添加
    },
    # ... 其他方法
}
```

#### 步骤 3：在配置中使用新数据源

```python
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["data_vendors"] = {
    "core_stock_apis": "tushare",           # 中国股票用 tushare
    "technical_indicators": "yfinance",     # 技术指标还是用 yfinance
    "fundamental_data": "tushare",          # 基本面用 tushare
    "news_data": "yfinance",                # 新闻用 yfinance
}

ta = TradingAgentsGraph(config=config)
_, decision = ta.propagate("600519", "2024-05-10")  # 贵州茅台
```

### 方式 3：创建中国股票专用 Agent

如果需要针对中国股票的特殊处理（如处理停牌、涨跌停等）：

```python
# tradingagents/agents/analysts/china_market_analyst.py

from langchain_core.messages import HumanMessage
from typing import Annotated

def china_market_analyst_node(state):
    """中国市场专用分析师"""
    
    # 检查是否是中国股票
    ticker = state["ticker"]
    is_china_stock = ticker.endswith((".SS", ".SZ", ".HK")) or len(ticker) < 6
    
    if not is_china_stock:
        return state  # 不是中国股票，跳过
    
    # 中国特定的分析逻辑
    prompt = f"""
    你是一位中国股票分析专家。
    
    分析股票: {ticker}
    
    重点关注：
    1. 涨跌停限制 (A股每天±10%, 新股±20%)
    2. 停牌风险（重组、公告等）
    3. 政策风险（产业政策、监管等）
    4. 汇率风险（离岸人民币）
    5. 流动性（A股可能流动性较差）
    
    请获取以下数据并分析：
    """
    
    # 继续分析...
    return state
```

---

## 五、完整示例：中国股票分析

```python
import os
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

# 配置
config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"
config["deep_think_llm"] = "gpt-5.4"
config["quick_think_llm"] = "gpt-5.4-mini"

# 创建图
ta = TradingAgentsGraph(config=config)

# 分析中国股票的例子
china_stocks = [
    ("600519.SS", "贵州茅台"),      # A股上海
    ("000001.SZ", "平安银行"),      # A股深圳
    ("0001.HK", "腾讯"),            # 港股
    ("BABA", "阿里巴巴"),           # 美股 ADR
]

for ticker, name in china_stocks:
    print(f"\n{'='*60}")
    print(f"分析: {name} ({ticker})")
    print(f"{'='*60}\n")
    
    _, decision = ta.propagate(ticker, "2024-05-10")
    print(decision)
```

---

## 六、性能优化建议

### 1. 缓存数据
```python
config["data_cache_dir"] = os.path.expanduser("~/.tradingagents/cache")
```

### 2. 选择合适的时间范围
```python
# 不要一次获取太多历史数据
# 推荐: 1-2 年的数据足够技术分析
# A股交易日较少 (~240天/年)，比美股更稀疏
```

### 3. 使用本地时间戳
```python
# A股时区: Asia/Shanghai (UTC+8)
# 港股时区: Asia/Hong_Kong (UTC+8)
# 美股时区: America/New_York (UTC-5)
```

---

## 七、故障排查

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 无数据或数据为空 | 代码格式错误 | 确保使用正确的后缀 (.SS/.SZ/.HK) |
| 速率限制错误 | yfinance 请求过于频繁 | 添加延迟或使用缓存 |
| 基本面数据不完整 | yfinance 对非美股数据有限 | 切换到 Tushare |
| 时间不匹配 | 交易日差异 | 检查是否是节假日 |

---

## 八、参考资源

- **yfinance**: https://github.com/ranaroussi/yfinance
- **Tushare**: http://tushare.org/ (需要付费 token)
- **A股代码规则**: https://baike.baidu.com/item/A股
- **港股代码规则**: https://baike.baidu.com/item/港股
