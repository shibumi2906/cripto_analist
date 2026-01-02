"""Start command handler."""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command

from app.bot.keyboards.main_keyboard import get_main_keyboard
from app.utils.logging_config import get_logger

logger = get_logger("bot.handlers.start")
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, user) -> None:
    """Handle /start command."""
    logger.info(f"User {user.telegram_id} started bot")
    
    welcome_text = (
        "👋 Добро пожаловать в Crypto Risk Analysis Bot!\n\n"
        "Я помогу вам проанализировать риски криптовалютных активов.\n\n"
        "**Возможности:**\n"
        "• 📊 Анализ рисков по любому торговому пару\n"
        "• ⭐ Управление ватчлистом\n"
        "• ⚙️ Настройка режима работы\n\n"
        "Используйте меню для навигации."
    )
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_keyboard(),
        parse_mode="Markdown"
    )


@router.message(Command("help"))
@router.message(F.text == "ℹ️ Помощь")
async def cmd_help(message: Message) -> None:
    """Handle help command."""
    help_text = (
        "**📖 Справка по боту:**\n\n"
        "**Команды:**\n"
        "/start - Начать работу\n"
        "/help - Показать эту справку\n"
        "/analyze <SYMBOL> - Быстрый анализ (например: /analyze BTCUSDT)\n\n"
        "**Меню:**\n"
        "• 📊 Анализ рисков - Проанализировать торговую пару\n"
        "• ⭐ Мой ватчлист - Управление отслеживаемыми парами\n"
        "• ⚙️ Настройки - Изменить режим работы\n\n"
        "**Режимы работы:**\n"
        "• ✅ В позиции - Анализ рисков удержания позиции\n"
        "• 🤔 Рассматриваю покупку - Анализ рисков входа\n\n"
        "**Важно:** Бот предоставляет только анализ рисков, не торговые рекомендации."
    )
    
    await message.answer(help_text, parse_mode="Markdown")

