# Архитектура проекта

## Обзор

Проект построен на принципах Clean Architecture с четким разделением на два изолированных контура:

### 1. Deterministic Core (DC)
- **Расположение**: `app/core/analytics/`
- **Назначение**: Чистые математические расчеты рисков
- **Технологии**: Python, NumPy, Pydantic V2
- **Вход**: Рыночные данные (OHLCV, объемы, индикаторы)
- **Выход**: Валидированный `RiskReport` (Pydantic модель)

**Компоненты:**
- `indicators.py` - Технические индикаторы (ATR, MA, Volume Anomaly)
- `risk_engine.py` - Движок расчета Risk Score (0-100)

### 2. LLM Interpretation Layer (LLM-IL)
- **Расположение**: `app/core/llm/`
- **Назначение**: Интерпретация результатов DC через GPT-5.2
- **Технологии**: OpenAI API, Pydantic
- **Вход**: JSON `RiskReport` от DC
- **Выход**: Markdown-текст с анализом

**Компоненты:**
- `prompts.py` - Шаблоны промптов с учетом user_mode
- `validator.py` - Валидация ответов LLM (стоп-слова)
- `client.py` - Клиент OpenAI API

## Поток данных

```
User Request (Telegram)
    ↓
Bot Handler (app/bot/handlers/)
    ↓
RiskAnalysisService (app/services/)
    ↓
┌─────────────────────────────────────┐
│ 1. Fetch Market Data                │
│    - BinanceClient (OHLCV)          │
│    - FearGreedClient (Sentiment)    │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 2. Calculate Indicators              │
│    - ATR, MA20, MA50                 │
│    - Volume Anomaly                  │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 3. Deterministic Core               │
│    - RiskEngine.calculate_risk_score│
│    - Output: RiskReport (Pydantic)  │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 4. LLM Interpretation               │
│    - LLMClient.interpret_risk_report│
│    - LLMValidator.validate           │
│    - Output: Markdown text          │
└─────────────────────────────────────┘
    ↓
Formatted Response to User
```

## Структура модулей

### app/core/
- **analytics/** - Deterministic Core
- **llm/** - LLM Interpretation Layer
- **sources/** - API клиенты (Binance, CoinGecko, Fear & Greed)
- **database/** - Модели и репозитории (SQLAlchemy)

### app/services/
- **risk_analysis_service.py** - Оркестратор, соединяющий DC и LLM

### app/bot/
- **handlers/** - Обработчики команд и кнопок
- **middlewares/** - Логирование, управление пользователями
- **keyboards/** - Клавиатуры Telegram

### app/utils/
- **logging_config.py** - Настройка Loguru с маскированием
- **config.py** - Управление конфигурацией (Pydantic Settings)

## Безопасность

1. **No-Trade Policy**: В коде нет функций для работы с Private API ключами
2. **Disclaimer**: Каждый ответ заканчивается статичным предупреждением
3. **Validation**: LLM ответы проверяются на стоп-слова
4. **Masking**: API ключи маскируются в логах

## Логирование

Структурированное логирование через Loguru:
- `app.log` - Общие логи
- `api.log` - Запросы/ответы API (с маскированием)
- `llm.log` - Промпты и ответы LLM
- `audit.log` - Действия пользователей

Каждый лог содержит `request_id` через `contextvars`.

## Тестирование

- **Unit tests**: 100% покрытие `risk_engine.py`
- **Integration tests**: Мокирование внешних API через `respx`
- **LLM Validation tests**: Проверка валидации стоп-слов
- **Coverage**: > 80%

## Режимы пользователя

- `IN_POSITION`: Фокус на рисках удержания позиции
- `THINKING_TO_BUY`: Фокус на фильтрации FOMO и поиске причин не входить

Режим влияет на промпт для LLM, но не на расчет Risk Score (детерминированный).

