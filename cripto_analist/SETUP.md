# Инструкция по установке и настройке

## ✅ Что уже сделано

1. ✅ Создано виртуальное окружение `venv/`
2. ✅ Установлены все зависимости из `requirements-dev.txt`
3. ✅ Проект установлен в режиме разработки
4. ✅ Все unit тесты проходят (42/42)

## 📋 Файлы зависимостей

- `requirements.txt` - production зависимости
- `requirements-dev.txt` - development зависимости (включая тесты)

## 🚀 Активация окружения

### Windows (PowerShell):
```powershell
.\venv\Scripts\Activate.ps1
```

### Windows (CMD):
```cmd
venv\Scripts\activate.bat
```

### Linux/Mac:
```bash
source venv/bin/activate
```

## 📦 Установленные пакеты

### Production:
- aiogram 3.24.0
- pydantic 2.12.5
- sqlalchemy 2.0.45
- asyncpg 0.31.0
- httpx 0.28.1
- openai 2.14.0
- loguru 0.7.3
- numpy 2.4.0

### Development:
- pytest 9.0.2
- pytest-asyncio 1.3.0
- pytest-cov 7.0.0
- respx 0.22.0
- aiosqlite 0.22.1
- black 25.12.0
- ruff 0.14.10
- mypy 1.19.1

## ✅ Проверка установки

```bash
# Проверить, что проект установлен
python -c "import app; print('✅ OK')"

# Проверить зависимости
python -c "import pytest; import respx; import aiosqlite; print('✅ Все зависимости доступны')"

# Запустить тесты
pytest tests/unit/ -v
```

## 🔄 Обновление зависимостей

Если нужно обновить зависимости:

```bash
# Активировать окружение
.\venv\Scripts\Activate.ps1

# Обновить все пакеты
pip install --upgrade -r requirements-dev.txt
```

## 📝 Следующие шаги

1. Создайте файл `.env` на основе `.env.example`
2. Настройте переменные окружения (BOT_TOKEN, DATABASE_URL, OPENAI_API_KEY)
3. Создайте PostgreSQL базу данных
4. Запустите бота: `python -m app.main`

## ⚠️ Важно

- Виртуальное окружение уже создано и настроено
- Все зависимости установлены
- Тесты работают без реальных API ключей (используют мокирование)
- Для запуска бота нужны реальные ключи в `.env` файле

