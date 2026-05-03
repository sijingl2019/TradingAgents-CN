# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**TradingAgents** is a multi-agent LLM-powered financial trading framework. It orchestrates specialized agents (analysts, researchers, traders, risk managers) to evaluate market conditions and make trading decisions. The framework uses LangGraph for agent orchestration and supports multiple LLM providers (OpenAI, Anthropic, Google, xAI, DeepSeek, Qwen, GLM, OpenRouter, Ollama, Azure).

### Key Concepts
- **Multi-agent architecture**: Fundamental analysts, sentiment analysts, news analysts, technical analysts, bullish/bearish researchers, trader, risk management, and portfolio manager.
- **LangGraph-based orchestration**: Graph-based state machine for agent communication and decision flow.
- **Multi-provider LLM support**: Unified client interface that supports 10+ LLM providers with different authentication methods.
- **Persistence**: Decision memory log and checkpoint-based resume for crash recovery.
- **Configurable debates**: Agents engage in multi-round discussions before final decisions.

## Repository Structure

```
tradingagents/
├── agents/                          # Agent implementations
│   ├── analysts/                    # Market, sentiment, news, technical analysts
│   ├── managers/                    # Portfolio manager
│   ├── researchers/                 # Bullish/bearish debate researchers
│   ├── risk_mgmt/                   # Risk management agents
│   ├── trader/                      # Trader agent (makes final trading decision)
│   ├── utils/                       # Shared utilities (memory, schemas, agent state)
│   └── schemas.py                   # Pydantic schemas for all agent outputs
│
├── graph/                           # LangGraph orchestration
│   ├── trading_graph.py             # Main graph orchestrator class
│   ├── setup.py                     # Graph node setup and connections
│   ├── conditional_logic.py         # Graph routing logic
│   ├── propagation.py               # Forward pass execution
│   ├── reflection.py                # Learning from past decisions
│   ├── checkpointer.py              # SQLite checkpoint/resume logic
│   └── signal_processing.py         # Market signal aggregation
│
├── dataflows/                       # Data retrieval abstraction layer
│   └── config.py                    # Vendor routing (which API to use for which tool)
│
├── llm_clients/                     # Multi-provider LLM client factory
│   ├── factory.py                   # Provider selection logic
│   ├── openai_client.py             # OpenAI-compatible providers (xAI, DeepSeek, etc.)
│   ├── anthropic_client.py
│   ├── google_client.py
│   ├── azure_client.py
│   ├── model_catalog.py             # Known models per provider
│   └── validators.py                # Model name validation
│
├── default_config.py                # Configuration defaults
└── __init__.py

cli/                                 # Interactive CLI
├── main.py                          # Typer CLI app with interactive prompts
├── utils.py                         # UI helpers (tables, progress bars)
└── static/                          # UI assets (HTML/CSS for web interface)
```

## Key Files

- **`tradingagents/graph/trading_graph.py`**: The main `TradingAgentsGraph` class. Initialize with `TradingAgentsGraph(config=config_dict)` and call `.propagate(ticker, date)` to run the full pipeline.
- **`tradingagents/default_config.py`**: All configuration keys. Override by copying and modifying `DEFAULT_CONFIG`.
- **`tradingagents/agents/schemas.py`**: Pydantic models for agent outputs (ratings, decisions, etc.). Always use these for structured agent communication.
- **`tradingagents/llm_clients/factory.py`**: Entry point for LLM client creation. Supports 10+ providers with environment variable configuration.
- **`cli/main.py`**: The interactive CLI entry point (`tradingagents` command). Uses Questionary for menus and Rich for formatted output.

## Common Development Commands

### Installation & Setup
```bash
# Clone and install
git clone https://github.com/TauricResearch/TradingAgents.git
cd TradingAgents
conda create -n tradingagents python=3.13
conda activate tradingagents
pip install -e .

# Or with Docker
docker compose run --rm tradingagents
```

### Running the Framework

**CLI (interactive)**:
```bash
tradingagents                    # Launch interactive CLI
python -m cli.main              # Alternative: run directly from source
```

**Python API**:
```bash
python main.py                  # Run example from repo root
python -c "from tradingagents.graph.trading_graph import TradingAgentsGraph; from tradingagents.default_config import DEFAULT_CONFIG; ta = TradingAgentsGraph(config=DEFAULT_CONFIG); ta.propagate('NVDA', '2026-01-15')"
```

### Testing
```bash
# Install test dependencies (if not already installed)
pip install pytest

# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_model_validation.py -v

# Run tests by marker
python -m pytest -m unit            # Fast isolated tests
python -m pytest -m integration     # Tests requiring external APIs
python -m pytest -m smoke           # Quick sanity checks

# Run single test
python -m pytest tests/test_model_validation.py::ModelValidationTests::test_cli_catalog_models_are_all_validator_approved -v
```

### Code Quality
```bash
# Check syntax
python -m py_compile tradingagents/**/*.py

# Manual import test
python -c "from tradingagents.graph.trading_graph import TradingAgentsGraph; print('✓ Imports OK')"
```

## Configuration

### LLM Providers

All providers are configured via environment variables. The factory (`llm_clients/factory.py`) maps providers to clients:

| Provider | Client | Environment Variables | Notes |
|----------|--------|----------------------|-------|
| `openai` | OpenAIClient | `OPENAI_API_KEY`, `OPENAI_BASE_URL` (opt) | Default. Uses Responses API for native OpenAI. |
| `anthropic` | AnthropicClient | `ANTHROPIC_API_KEY` | |
| `google` | GoogleClient | `GOOGLE_API_KEY` | |
| `xai` | OpenAIClient | `XAI_API_KEY` | OpenAI-compatible. Base URL: `https://api.x.ai/v1` |
| `deepseek` | OpenAIClient | `DEEPSEEK_API_KEY` | OpenAI-compatible. Base URL: `https://api.deepseek.com` |
| `qwen` | OpenAIClient | `DASHSCOPE_API_KEY` | OpenAI-compatible. Alibaba DashScope. |
| `glm` | OpenAIClient | `ZHIPU_API_KEY` | OpenAI-compatible. Zhipu (GLM). |
| `minimax` | AnthropicClient | `MINIMAX_API_KEY`, `MINIMAX_BASE_URL` (opt) | Anthropic-compatible. Default: `https://api.minimaxi.com/anthropic` |
| `openrouter` | OpenAIClient | `OPENROUTER_API_KEY` | OpenAI-compatible proxy. Base URL: `https://openrouter.ai/api/v1` |
| `ollama` | OpenAIClient | None (local) | OpenAI-compatible. Default: `http://localhost:11434/v1` |
| `azure` | AzureOpenAIClient | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT_ID` | Enterprise. |

**Key insight**: OpenAI-compatible providers (xAI, DeepSeek, Qwen, GLM, Minimax, OpenRouter, Ollama) all use the same `OpenAIClient` class. New providers can be added by:
1. Adding to `_PROVIDER_CONFIG` dict in `openai_client.py` (base URL and API key env var).
2. Adding to `_OPENAI_COMPATIBLE` tuple in `factory.py`.
3. Adding model options to `model_catalog.py`.

### Adding a New LLM Provider

Example: Adding MINIMAX provider (already integrated as of v0.2.4):

**1. Update `openai_client.py`**:
```python
_PROVIDER_CONFIG = {
    # ... existing providers ...
    "minimax": (None, "MINIMAX_API_KEY"),  # None = get base_url from MINIMAX_BASE_URL env var
}
```

Then handle `None` base_url in `get_llm()` method:
```python
elif self.provider == "minimax":
    minimax_base_url = os.environ.get("MINIMAX_BASE_URL")
    if minimax_base_url:
        llm_kwargs["base_url"] = minimax_base_url
```

**2. Update `factory.py`**:
```python
_OPENAI_COMPATIBLE = (
    # ... existing ...
    "minimax",
)
```

**3. Update `model_catalog.py`**:
```python
MODEL_OPTIONS: ProviderModeOptions = {
    # ... existing ...
    "minimax": {
        "quick": [
            ("MiniMax Pro", "minimax-01"),
            ("MiniMax Lite", "minimax-lite"),
            ("Custom model ID", "custom"),
        ],
        "deep": [
            ("MiniMax Pro", "minimax-01"),
            ("MiniMax Lite", "minimax-lite"),
            ("Custom model ID", "custom"),
        ],
    },
}
```

**4. Test**:
```python
from tradingagents.llm_clients import create_llm_client
import os
os.environ["MINIMAX_API_KEY"] = "sk-..."
os.environ["MINIMAX_BASE_URL"] = "https://api.minimax.chat/v1"
client = create_llm_client("minimax", "minimax-01")
llm = client.get_llm()  # Should not raise
```

## Architecture Insights

### State Management
All agent communication flows through `AgentState` (defined in `agents/utils/agent_states.py`). Each node receives state, processes, and returns updated state. This immutable state pattern enables:
- Checkpoint/resume (state snapshots at each node)
- Debugging (full state history available)
- Structured output (all outputs are Pydantic models)

### Graph Flow
1. **Data Gathering**: Analysts fetch market data (stock prices, news, sentiment, fundamentals).
2. **Analysis**: Each analyst generates a rating and reasoning.
3. **Debate**: Bullish/bearish researchers discuss trade-offs (configurable rounds).
4. **Trading Decision**: Trader synthesizes debate to decide buy/sell/hold.
5. **Risk Assessment**: Risk management evaluates portfolio impact.
6. **Portfolio Decision**: Portfolio manager approves or rejects trade.
7. **Reflection** (optional): If enabled, reflects on past decisions and updates memory log.

Conditional logic at each step routes to next node based on state (e.g., if consensus < threshold, add more debate rounds).

### Memory & Persistence

**Decision Log** (`~/.tradingagents/memory/trading_memory.md`):
- Appends each decision with reasoning, rating, and date.
- On next run for same ticker, fetches realized return and injects past decisions into Portfolio Manager prompt.
- Pruning: Set `memory_log_max_entries` in config to auto-rotate old entries.

**Checkpoint Resume** (opt-in via `--checkpoint` or `config["checkpoint_enabled"]=True`):
- Saves state after each LangGraph node.
- SQLite database per ticker: `~/.tradingagents/cache/checkpoints/<TICKER>.db`
- Resume automatically on next run if interrupted.
- Clear with `--clear-checkpoints` CLI flag.

### LLM Client Design

**Key principle**: Lazy initialization + unified interface.
- `create_llm_client(provider, model, base_url, **kwargs)` returns a `BaseLLMClient` subclass.
- Each subclass implements `get_llm()` (returns LangChain's `BaseChatModel`) and `validate_model()`.
- Third-party clients (OpenAI-compatible) share code via `OpenAIClient`.
- Thinking/reasoning configuration passed as provider-specific kwargs (e.g., `reasoning_effort` for OpenAI, `google_thinking_level` for Gemini).

## Testing Strategy

**Test markers**:
- `@pytest.mark.unit`: Fast, isolated, no external API calls. Examples: model validation, schema parsing.
- `@pytest.mark.integration`: Requires external APIs (LLM, data vendors). Skipped in CI if keys are missing.
- `@pytest.mark.smoke`: Quick sanity checks. Used for quick local verification.

**Fixtures** (`tests/conftest.py`):
- `mock_llm_client`: Mocks the LLM factory to avoid API calls in unit tests.
- `_dummy_api_keys`: Auto-injected fixture that patches missing API keys with "placeholder" to prevent CI hangs.

**Example test patterns**:
```python
@pytest.mark.unit
def test_model_validation(self):
    # No API keys needed, just check logic
    assert validate_model("openai", "gpt-5.4") == True
    assert validate_model("invalid-provider", "anything") == True  # Unknown providers pass

@pytest.mark.integration
def test_with_real_llm(self):
    # Requires OPENAI_API_KEY to be set
    client = create_llm_client("openai", "gpt-5.4-mini")
    llm = client.get_llm()
    # Now can make actual LLM calls
```

## Debugging Tips

### Enable Debug Mode
```python
ta = TradingAgentsGraph(debug=True, config=config)
_, decision = ta.propagate("NVDA", "2026-01-15")
# Prints detailed logs of each node execution, state transitions, etc.
```

### Inspect State at a Node
Insert a breakpoint or print in the node function:
```python
# In agents/traders/trader.py or any node
def trader_node(state: AgentState):
    print(f"Trader state: {json.dumps(state.model_dump(), indent=2)}")
    # ... rest of logic
```

### Check Decision Log
```bash
cat ~/.tradingagents/memory/trading_memory.md
```

### Inspect Checkpoints
```bash
# List checkpoint databases
ls ~/.tradingagents/cache/checkpoints/

# Query checkpoint (requires sqlite3)
sqlite3 ~/.tradingagents/cache/checkpoints/NVDA.db "SELECT * FROM checkpoint_storage LIMIT 5;"
```

### Test LLM Provider Configuration
```python
import os
os.environ["MINIMAX_API_KEY"] = "test-key"
os.environ["MINIMAX_BASE_URL"] = "https://api.minimax.chat/v1"

from tradingagents.llm_clients import create_llm_client
client = create_llm_client("minimax", "minimax-01")
print(f"Provider: {client.provider}, Model: {client.model}")
llm = client.get_llm()
print(f"LLM type: {type(llm).__name__}")
```

## Common Issues

**Issue**: "Unsupported LLM provider: xyz"
- **Cause**: Provider name not in `factory.py`'s `_OPENAI_COMPATIBLE` or dedicated client.
- **Fix**: Add to factory and corresponding client implementation.

**Issue**: Model validation warning "Model 'X' is not in the known model list"
- **Cause**: Model not in `model_catalog.py` for that provider.
- **Fix**: Add to `model_catalog.py`. For flexible providers (ollama, openrouter, minimax), this warning is benign.

**Issue**: API key not found error
- **Cause**: Environment variable not set or wrong name.
- **Fix**: Check `openai_client.py` `_PROVIDER_CONFIG` or client-specific code for exact env var name.

**Issue**: Checkpoint corruption or incomplete resume
- **Cause**: Database file locked or interrupted write.
- **Fix**: `tradingagents analyze --clear-checkpoints` to reset, then re-run.

## Environment Variables Reference

**LLM Providers**:
```
OPENAI_API_KEY, OPENAI_BASE_URL (opt)
ANTHROPIC_API_KEY
GOOGLE_API_KEY
XAI_API_KEY
DEEPSEEK_API_KEY
DASHSCOPE_API_KEY (Qwen)
ZHIPU_API_KEY (GLM)
MINIMAX_API_KEY, MINIMAX_BASE_URL (opt)
OPENROUTER_API_KEY
AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT_ID
```

**Data Vendors**:
```
ALPHA_VANTAGE_API_KEY
```

**Framework Paths** (all optional):
```
TRADINGAGENTS_RESULTS_DIR        # Default: ~/.tradingagents/logs
TRADINGAGENTS_CACHE_DIR          # Default: ~/.tradingagents/cache
TRADINGAGENTS_MEMORY_LOG_PATH    # Default: ~/.tradingagents/memory/trading_memory.md
```

## Resources

- **GitHub**: https://github.com/TauricResearch/TradingAgents
- **Paper**: https://arxiv.org/abs/2412.20138
- **Discord**: https://discord.com/invite/hk9PGKShPK
- **CHANGELOG**: See `CHANGELOG.md` for version history and recent features.
