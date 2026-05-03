# 快速参考：中国股票

## 📊 系统数据流

```
ticker → Agent 调用工具 → route_to_vendor() → yfinance/alpha_vantage → 返回数据
         ↓
      支持的工具
      ├─ get_stock_data()      → OHLCV (开高低收成交量)
      ├─ get_indicators()      → 技术指标 (MACD/RSI/MA等)
      ├─ get_fundamentals()    → 基本面 (PE/PB/市值等)
      ├─ get_balance_sheet()   → 资产负债表
      ├─ get_income_statement()→ 收入声明
      ├─ get_cashflow()        → 现金流
      └─ get_news()            → 新闻和内部交易
```

---

## 🇨🇳 中国股票代码格式

| 市场 | 代码 | 示例 | yfinance 工作? |
|------|------|------|---|
| A股上海 | `XXXXXX.SS` | `600519.SS` | ✅ |
| A股深圳 | `XXXXXX.SZ` | `000001.SZ` | ✅ |
| 港股 | `XXXX.HK` | `0001.HK` | ✅ |
| 美股ADR | 英文代码 | `BABA`, `PDD` | ✅ |

---

## ⚡ 最简单的使用方式 (不需要修改代码)

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"

ta = TradingAgentsGraph(config=config)

# 直接分析中国股票
_, decision = ta.propagate("600519.SS", "2024-05-10")  # 贵州茅台
print(decision)
```

---

## 📈 获取的数据类型总结

| 数据类型 | 工具 | 包含内容 | 示例 |
|---------|------|---------|------|
| **OHLCV** | `get_stock_data()` | Open, High, Low, Close, Volume, Adj Close | 150.25, 151.50, 149.80, 150.75, 1000000 |
| **技术指标** | `get_indicators()` | SMA, EMA, MACD, RSI, Bollinger, ATR, VWMA, MFI | RSI=65, MACD=0.05 |
| **基本面** | `get_fundamentals()` | P/E, P/B, 市值, 股息率 | P/E=20.5, 市值=1.5T |
| **资产负债表** | `get_balance_sheet()` | 资产, 负债, 股东权益, 流动比率 | 总资产=500B |
| **收入表** | `get_income_statement()` | 营收, 利润, EPS, 毛利率 | 营收=100B, 净利=10B |
| **现金流** | `get_cashflow()` | 经营CF, 投资CF, 融资CF | 经营CF=15B |
| **新闻/交易** | `get_news()`, `get_insider_transactions()` | 公司新闻, 内部人士交易 | 高管减持100万股 |

---

## 🛠️ 三种扩展方式对比

| 方式 | 难度 | 成本 | 优势 | 适用 |
|------|------|------|------|------|
| **方式1: 直接用 yfinance** | ⭐ | 免费 | 无需修改，开箱即用 | A股/港股基础分析 |
| **方式2: 添加 Tushare 数据源** | ⭐⭐⭐ | 付费 ($) | A股详细数据，本地化支持 | 专业 A股分析 |
| **方式3: 中国特用 Agent** | ⭐⭐⭐⭐ | 免费 | 处理涨跌停、停牌等特殊逻辑 | 高级定制分析 |

---

## 📍 中国股票特殊考虑

✅ **yfinance 支持**
- A股、港股、美股中国企业的 OHLCV 数据
- 技术指标计算
- 基本的基本面数据
- 新闻数据

⚠️ **可能不完整**
- A股基本面数据比美股少
- 实时性差（延迟20分钟）
- 停牌期间无数据

❌ **不支持**
- 期权数据
- 深度行情（委托盘）
- 实时数据
- 分时数据

---

## 🚀 性能要点

```python
# 推荐配置
config["data_vendors"] = {
    "core_stock_apis": "yfinance",       # 快速，覆盖全
    "technical_indicators": "yfinance",  # 无延迟
    "fundamental_data": "yfinance",      # 足够基础分析
    "news_data": "yfinance",             # 全球新闻
}

# 最佳实践
1. 使用缓存 (config["data_cache_dir"])
2. 避免频繁请求同一股票
3. 批量分析时添加延迟（防止速率限制）
4. 根据节假日调整（A股交易日少于美股）
```

---

## 📝 常见代码示例

### 示例 1：分析单个中国股票

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG

config = DEFAULT_CONFIG.copy()
config["llm_provider"] = "openai"
config["deep_think_llm"] = "gpt-5.4"

ta = TradingAgentsGraph(config=config)
_, decision = ta.propagate("600519.SS", "2024-05-10")
```

### 示例 2：分析多个中国股票

```python
stocks = [
    ("600519.SS", "贵州茅台"),
    ("0001.HK", "腾讯"),
    ("BABA", "阿里巴巴"),
]

for ticker, name in stocks:
    _, decision = ta.propagate(ticker, "2024-05-10")
    print(f"{name}: {decision}")
```

### 示例 3：自定义数据源

```python
config["data_vendors"] = {
    "core_stock_apis": "tushare",        # 用 tushare 获取 A 股数据
    "technical_indicators": "yfinance",
    "fundamental_data": "tushare",       # A 股基本面更详细
    "news_data": "yfinance",
}
```

---

## 🔍 故障排查速查表

| 错误 | 原因 | 解决 |
|------|------|------|
| `No data found` | 代码格式错 | 检查 `.SS`/`.SZ`/`.HK` 后缀 |
| `Rate limit exceeded` | 请求过频 | 添加 sleep() 或使用缓存 |
| 基本面数据为空 | yfinance 无数据 | 切换到 tushare 或试试其他股票 |
| 时间不匹配 | 不是交易日 | 检查是否是周末/节假日 |

---

## 📚 完整文档

详见: `CHINA_STOCKS_GUIDE.md`
