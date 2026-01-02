# Руководство по тестированию

## ✅ Важно: Реальные API ключи НЕ нужны для тестов!

Все тесты полностью изолированы и используют **мокирование** вместо реальных API вызовов.

## Что нужно для запуска тестов

### 1. Установить зависимости

```bash
# Установить проект с dev-зависимостями
pip install -e ".[dev]"
```

Это установит:
- `pytest` - фреймворк для тестирования
- `pytest-asyncio` - поддержка async тестов
- `pytest-cov` - покрытие кода
- `respx` - мокирование HTTP запросов
- `aiosqlite` - in-memory SQLite для тестов БД

### 2. Запуск тестов

```bash
# Все тесты
pytest

# С подробным выводом
pytest -v

# Только unit тесты (не требуют никаких зависимостей)
pytest tests/unit/

# Только integration тесты (используют мокирование)
pytest tests/integration/

# С покрытием кода
pytest --cov=app --cov-report=html
```

## Как работают тесты без реальных API ключей

### Unit тесты (`tests/unit/`)
- **Не требуют** никаких внешних зависимостей
- Тестируют только чистую логику расчетов
- Пример: `test_risk_engine.py`, `test_indicators.py`

### Integration тесты (`tests/integration/`)

#### 1. API клиенты (`test_api_clients.py`)
- Используют **`respx`** для мокирования HTTP запросов
- Binance API → мокируется через `respx.get("https://api.binance.com/...")`
- Fear & Greed API → мокируется через `respx.get("https://api.alternative.me/...")`
- **Реальные API ключи НЕ используются**

#### 2. LLM валидация (`test_llm_validation.py`)
- Тестируют только валидатор ответов LLM
- **Не делают реальных вызовов к OpenAI API**
- Проверяют работу стоп-слов и disclaimer

#### 3. Risk Analysis Service (`test_risk_analysis_service.py`)
- Использует **MockLLMClient** вместо реального OpenAI клиента
- Мокирует Binance и Fear & Greed API через `respx`
- **Полностью изолирован от реальных API**

### Database тесты (`conftest.py`)
- Используют **in-memory SQLite** (`sqlite+aiosqlite:///:memory:`)
- **Не требуют** реальной PostgreSQL базы данных
- Таблицы создаются автоматически в памяти

## Пример мокирования

```python
@pytest.mark.asyncio
@respx.mock  # <-- Декоратор для мокирования HTTP
async def test_binance_client():
    # Мокируем ответ Binance API
    respx.get("https://api.binance.com/api/v3/klines").mock(
        return_value=Response(200, json=mock_data)
    )
    
    # Теперь клиент использует мок вместо реального API
    client = BinanceClient()
    data = await client.get_klines("BTCUSDT")
    # Реальный API НЕ вызывается!
```

## Что НЕ нужно для тестов

❌ Реальные API ключи (OpenAI, Binance)  
❌ Реальная база данных PostgreSQL  
❌ Доступ к интернету (все мокируется)  
❌ Переменные окружения из `.env`  

## Что нужно для запуска СЕРВИСА (не тестов)

Для запуска реального бота (`python -m app.main`) нужны:
- ✅ `BOT_TOKEN` - токен Telegram бота
- ✅ `DATABASE_URL` - URL PostgreSQL базы
- ✅ `OPENAI_API_KEY` - ключ OpenAI API

Но для **тестов** ничего из этого не требуется!

## Проверка готовности

Проверьте, что все зависимости установлены:

```bash
python -c "import pytest; import respx; import aiosqlite; print('✅ Все зависимости установлены')"
```

## Результаты тестов

После установки зависимостей вы должны увидеть:

```
tests/unit/          - 42 теста ✅
tests/integration/   - 8 тестов ✅
─────────────────────────────────
Всего:               50 тестов ✅
Покрытие:            > 80% ✅
```

Все тесты работают **без реальных API ключей** благодаря мокированию!

