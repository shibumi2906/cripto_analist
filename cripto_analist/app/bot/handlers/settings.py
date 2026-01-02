"""Settings handlers."""

from aiogram import Router, F
from aiogram.types import Message

from app.core.database.models import UserMode
from app.core.database.repositories import UserRepository
from app.bot.keyboards.main_keyboard import get_main_keyboard, get_mode_keyboard
from app.utils.logging_config import get_logger

logger = get_logger("bot.handlers.settings")
router = Router()


@router.message(F.text == "⚙️ Настройки")
async def show_settings(message: Message, user) -> None:
    """Show settings menu."""
    mode_text = {
        UserMode.IN_POSITION: "✅ В позиции",
        UserMode.THINKING_TO_BUY: "🤔 Рассматриваю покупку"
    }
    
    settings_text = (
        f"**⚙️ Настройки:**\n\n"
        f"**Текущий режим:** {mode_text.get(user.user_mode, 'Неизвестно')}\n\n"
        f"Выберите новый режим:"
    )
    
    await message.answer(
        settings_text,
        parse_mode="Markdown",
        reply_markup=get_mode_keyboard()
    )


@router.message(F.text == "✅ В позиции")
async def set_mode_in_position(message: Message, user, session) -> None:
    """Set user mode to IN_POSITION."""
    user_repo = UserRepository(session)
    await user_repo.update_mode(user.telegram_id, UserMode.IN_POSITION)
    
    await message.answer(
        "✅ Режим изменен на: **В позиции**\n\n"
        "Теперь анализ будет фокусироваться на рисках удержания позиции.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    
    logger.info(
        f"User {user.telegram_id} changed mode to IN_POSITION",
        extra={"audit": True}
    )


@router.message(F.text == "🤔 Рассматриваю покупку")
async def set_mode_thinking_to_buy(message: Message, user, session) -> None:
    """Set user mode to THINKING_TO_BUY."""
    user_repo = UserRepository(session)
    await user_repo.update_mode(user.telegram_id, UserMode.THINKING_TO_BUY)
    
    await message.answer(
        "✅ Режим изменен на: **Рассматриваю покупку**\n\n"
        "Теперь анализ будет фокусироваться на фильтрации FOMO и поиске причин не входить.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )
    
    logger.info(
        f"User {user.telegram_id} changed mode to THINKING_TO_BUY",
        extra={"audit": True}
    )


@router.message(F.text == "🔙 Назад")
async def back_to_main(message: Message) -> None:
    """Return to main menu."""
    await message.answer(
        "Главное меню:",
        reply_markup=get_main_keyboard()
    )

