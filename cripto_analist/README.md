# Crypto Risk Analysis Bot

Telegram bot for cryptocurrency risk analysis, built on Clean Architecture principles.

## Architecture

The project is divided into two isolated layers:

1. **Deterministic Core (DC)**: Pure Python for risk calculations, uses Pydantic for validation
2. **LLM Interpretation Layer**: GPT-5.2 for interpreting analysis results
   - ⚠️ **Important**: LLM **does not have direct access to market data** and **cannot initiate additional requests to data sources**. LLM only receives a ready RiskReport for interpretation.

### Data Sources

The bot uses **7 external data sources** for comprehensive risk analysis:

1. **Binance API** - OHLCV data, prices, volumes (primary source for indicator calculations)
2. **CoinGecko API** - Cross-check prices and volumes
   - ⚠️ **Important**: CoinGecko is used **exclusively for cross-checking and validating Binance data** and **does not directly participate in indicator and risk score calculations**
3. **Fear & Greed Index** - Market sentiment (fear and greed index 0-100)
4. **CryptoPanic API** - News and events (hacks, delistings, regulations)
5. **CoinGlass API** - Derivatives (funding rate, open interest, long/short)
6. **GeckoTerminal API** - DEX liquidity and volumes
7. **FRED API** - Macroeconomic conditions
   - ⚠️ **Important**: Macroeconomic data (FRED) is used only as a **background correction factor** and **is not an independent alert trigger**

### Analysis Profiles

The bot supports **2 profiles** with different component weights:

**Profile A: "In Position"** (focus on liquidation/impulses)
- Volatility and impulse: 22 points
- Derivatives/overheating: 26 points
- Event risk: 16 points
- Trend instability: 10 points
- Volume anomaly: 10 points
- Sentiment: 8 points
- Cross-check: 4 points
- DEX liquidity: 3 points
- Macro background: 1 point

**Profile B: "Thinking to Buy"** (focus on FOMO/overheating)
- Event risk: 20 points
- Trend and confirmation: 18 points
- Derivatives/overheating: 18 points
- Volatility and impulse: 16 points
- Sentiment: 12 points
- Volume anomaly: 8 points
- Cross-check: 5 points
- DEX liquidity: 2 points
- Macro background: 1 point

## Technology Stack

- **Python 3.12+**
- **aiogram 3.x** - Telegram Bot Framework
- **Pydantic V2** - Data validation
- **SQLAlchemy 2.0** - ORM for PostgreSQL
- **Loguru** - Structured logging
- **Pytest** - Testing
- **OpenAI API** - GPT-5.2 for interpretation

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd cripto_analist
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -e ".[dev]"
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit the .env file
```

**Required variables:**
- `BOT_TOKEN` - Telegram Bot Token
- `DATABASE_URL` - PostgreSQL connection string
- `OPENAI_API_KEY` - OpenAI API key

**Optional variables (for extended analysis):**
- `CRYPTOPANIC_API_KEY` - CryptoPanic API key (for event risks)
- `COINGLASS_API_KEY` - CoinGlass API key (for derivatives)
- `COINGECKO_API_KEY` - CoinGecko API key (for cross-check)
- `FRED_API_KEY` - FRED API key (for macro conditions)

5. Create PostgreSQL database and update `DATABASE_URL` in `.env`

## Infrastructure & Storage

### PostgreSQL

**PostgreSQL** is used for storing internal application data:
- User profiles (telegram_id, user_mode)
- User watchlists

⚠️ **Important**: PostgreSQL is an **infrastructure component** for storing user data and **is not a data source for risk analysis**.

6. Run the bot:
```bash
python -m app.main
```

## Project Structure

```
cripto_analist/
├── .coveragerc                          # Coverage configuration for tests
├── .env.example                         # Environment variables example
├── .gitignore                           # Git ignore rules
├── ARCHITECTURE.md                      # Project architecture documentation
├── CHANGELOG_V2.md                      # V2 changelog
├── pyproject.toml                       # Project and dependencies configuration
├── README.md                            # Main documentation (this file)
├── requirements.txt                     # Production dependencies
├── requirements-dev.txt                 # Development dependencies
├── SETUP.md                             # Installation instructions
├── TESTING.md                           # Testing guide
│
├── app/                                 # Main application
│   ├── __init__.py                      # App package initialization
│   ├── main.py                          # Application entry point (bot startup)
│   │
│   ├── bot/                             # Telegram Bot components
│   │   ├── __init__.py
│   │   │
│   │   ├── handlers/                    # Command and message handlers
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py              # Risk analysis handler
│   │   │   ├── settings.py              # Settings handler (profile change)
│   │   │   ├── start.py                 # /start command handler
│   │   │   └── watchlist.py            # Watchlist handler (add/remove)
│   │   │
│   │   ├── keyboards/                    # Telegram keyboards
│   │   │   ├── __init__.py
│   │   │   └── main_keyboard.py         # Main keyboard and profile selection
│   │   │
│   │   └── middlewares/                  # Middleware components
│   │       ├── __init__.py
│   │       ├── logging_middleware.py    # Logging middleware (request_id)
│   │       └── user_middleware.py       # User management middleware (DB)
│   │
│   ├── core/                             # Application core (Clean Architecture)
│   │   ├── analytics/                    # Deterministic Core - risk calculations
│   │   │   ├── __init__.py
│   │   │   ├── indicators.py             # Technical indicators:
│   │   │   │                              #   - ATR, MA, Volume Anomaly
│   │   │   │                              #   - Momentum Spike, TF Conflict
│   │   │   │                              #   - Trend Instability
│   │   │   ├── risk_engine.py            # ⚠️ DEPRECATED: Risk Score Engine V1
│   │   │   │                              #   Used only for backward compatibility / tests
│   │   │   └── risk_engine_v2.py         # Risk Score Engine V2 (current):
│   │   │                                  #   - 100-point weighting system
│   │   │                                  #   - Two profiles (IN_POSITION / THINKING_TO_BUY)
│   │   │                                  #   - 9 risk components
│   │   │
│   │   ├── llm/                          # LLM Interpretation Layer
│   │   │   ├── __init__.py
│   │   │   ├── client.py                # OpenAI GPT-5.2 API client
│   │   │   ├── prompts.py               # LLM prompt templates (V1)
│   │   │   ├── prompts_v2.py            # Extended LLM prompts (V2):
│   │   │   │                              #   - Detailed risk components
│   │   │   │                              #   - User profile consideration
│   │   │   └── validator.py               # LLM response validator:
│   │   │                                  #   - Stop words check
│   │   │                                  #   - Fallback template
│   │   │                                  #   - Disclaimer addition
│   │   │
│   │   ├── sources/                      # API clients for external sources
│   │   │   ├── __init__.py
│   │   │   ├── binance_client.py         # Binance API client:
│   │   │   │                              #   - OHLCV data (klines)
│   │   │   │                              #   - Current price
│   │   │   ├── coingecko_client.py       # CoinGecko API client:
│   │   │   │                              #   - Price cross-check
│   │   │   │                              #   - Market data (volume, change)
│   │   │   ├── fear_greed_client.py      # Fear & Greed Index API client:
│   │   │   │                              #   - Fear and greed index (0-100)
│   │   │   ├── cryptopanic_client.py     # CryptoPanic API client:
│   │   │   │                              #   - News and events
│   │   │   │                              #   - High-severity event analysis
│   │   │   │                              #   - Mention spikes
│   │   │   ├── coinglass_client.py       # CoinGlass API client:
│   │   │   │                              #   - Funding rate
│   │   │   │                              #   - Open Interest
│   │   │   │                              #   - Long/Short ratio
│   │   │   ├── geckoterminal_client.py   # GeckoTerminal API client:
│   │   │   │                              #   - DEX liquidity
│   │   │   │                              #   - DEX volumes
│   │   │   │                              #   - Pool metrics
│   │   │   └── fred_client.py            # FRED API client:
│   │   │                                  #   - Fed Funds Rate
│   │   │                                  #   - Macroeconomic conditions
│   │   │                                  #   - Tight liquidity indicator
│   │   │
│   │   └── database/                     # Database operations
│   │       ├── __init__.py
│   │       ├── connection.py            # DB connection (SQLAlchemy async):
│   │       │                              #   - Table creation
│   │       │                              #   - Session management
│   │       ├── models.py                 # SQLAlchemy models:
│   │       │                              #   - User (telegram_id, user_mode)
│   │       │                              #   - Watchlist (symbols to track)
│   │       └── repositories.py          # Database repositories:
│   │                                      #   - UserRepository (user CRUD)
│   │                                      #   - WatchlistRepository (watchlist management)
│   │
│   ├── services/                         # Service layer (orchestration)
│   │   ├── __init__.py
│   │   ├── risk_analysis_service.py      # Risk analysis service V1 (legacy):
│   │   │                                  #   - Binance + Fear&Greed + LLM
│   │   └── risk_analysis_service_v2.py   # Extended service V2:
│   │                                      #   - All 7 data sources
│   │                                      #   - Profile support
│   │                                      #   - Detailed logging
│   │
│   └── utils/                             # Utilities
│       ├── __init__.py
│       ├── config.py                     # Configuration management:
│       │                                  #   - Pydantic Settings
│       │                                  #   - Loading from .env
│       │                                  #   - API keys (required and optional)
│       └── logging_config.py            # Loguru logging configuration:
│                                          #   - Structured logging
│                                          #   - Multiple sinks (app, api, llm, audit)
│                                          #   - API key masking
│                                          #   - Request ID via contextvars
│
└── tests/                                # Tests
    ├── __init__.py
    ├── conftest.py                       # Pytest configuration and fixtures:
    │                                      #   - Test DB (in-memory SQLite)
    │                                      #   - Event loop for async tests
    │
    ├── integration/                      # Integration tests
    │   ├── __init__.py
    │   ├── test_api_clients.py           # API client tests:
    │   │                                  #   - Binance, Fear&Greed (with respx mocking)
    │   ├── test_llm_validation.py        # LLM response validation tests:
    │   │                                  #   - Stop words check
    │   │                                  #   - Fallback mechanism
    │   ├── test_risk_analysis_service.py # Risk analysis service tests:
    │   │                                  #   - Full flow with mocking
    │   └── test_new_sources.py           # New source tests:
    │                                      #   - CryptoPanic, CoinGlass
    │                                      #   - GeckoTerminal, FRED
    │
    └── unit/                             # Unit tests
        ├── __init__.py
        ├── test_indicators.py             # Technical indicator tests:
        │                                  #   - ATR, MA, Volume Anomaly
        ├── test_indicators_v2.py          # New indicator tests:
        │                                  #   - Momentum, TF Conflict, Trend Instability
        └── test_risk_engine.py           # Risk Engine tests:
                                           #   - 100% coverage of risk_engine.py
                                           #   - All risk components
                                           #   - Edge cases

# ============================================================================
# Additional files (not included in git):
# ============================================================================
# logs/                                     # Logs directory (gitignored)
#   ├── app.log                             # Application logs (all levels)
#   ├── api.log                             # API request/response logs (with masking)
#   ├── llm.log                             # LLM prompt and response logs
#   └── audit.log                           # User action logs (settings changes, alerts)
#
# venv/                                     # Virtual environment (gitignored)
# .pytest_cache/                            # Pytest cache (gitignored)
# __pycache__/                              # Python cache (gitignored)
# *.pyc                                     # Compiled Python files (gitignored)
# crypto_risk_analysis_bot.egg-info/        # Installed package metadata (gitignored)
# ============================================================================
```

## Usage

### Bot Commands:

- `/start` - Start using the bot
- `/help` - Help
- `/analyze <SYMBOL>` - Quick analysis (e.g., `/analyze BTCUSDT`)

### Menu:

- **📊 Risk Analysis** - Analyze a trading pair
- **⭐ My Watchlist** - Manage tracked pairs
- **⚙️ Settings** - Change operation mode

### Operation Modes:

- **✅ In Position** - Analysis of position holding risks
- **🤔 Considering Purchase** - Analysis of entry risks

## Testing

Run tests:
```bash
pytest
```

With coverage:
```bash
pytest --cov=app --cov-report=html
```

## Important Notes

⚠️ **The bot provides risk analysis only, not trading recommendations.**

- The bot does not have functions for working with Private API keys (read-only)
- Every response ends with a risk warning
- LLM responses are checked for stop words
- If stop words are detected, a fallback template is returned
- **LLM does not have direct access to market data** and cannot initiate additional requests to data sources

### Extended Risk Analysis

The bot uses **7 data sources** and **2 analysis profiles**:

**Profile A: "In Position"** - focus on position holding risks:
- Derivatives/overheating: 26 points (most important factor)
- Volatility and impulse: 22 points
- Event risk: 16 points

**Profile B: "Thinking to Buy"** - focus on FOMO filtering:
- Event risk: 20 points (most important factor)
- Trend and confirmation: 18 points
- Derivatives/overheating: 18 points

### New Metrics

- **Momentum spike** - price movement acceleration
- **Timeframe conflict** - conflict between timeframes
- **Trend instability** - trend instability
- **Funding rate** - funding rate extremes
- **Open Interest** - OI spikes
- **Long/Short ratio** - position imbalance
- **Event risk** - news analysis for high-severity events
- **DEX liquidity** - DEX liquidity
- **Macro conditions** - macroeconomic conditions (FRED)

## License

MIT
