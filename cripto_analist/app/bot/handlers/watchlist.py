"""Watchlist handlers."""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.core.database.repositories import WatchlistRepository
from app.bot.keyboards.main_keyboard import get_main_keyboard
from app.utils.logging_config import get_logger

logger = get_logger("bot.handlers.watchlist")
router = Router()


class WatchlistStates(StatesGroup):
    """FSM states for watchlist."""
    waiting_for_add = State()
    waiting_for_remove = State()


@router.message(F.text == "⭐ Мой ватчлист")
async def show_watchlist(message: Message, user, session) -> None:
    """Show user's watchlist."""
    watchlist_repo = WatchlistRepository(session)
    items = await watchlist_repo.get_by_user(user.id)
    
    if not items:
        await message.answer(
            "⭐ Ваш ватчлист пуст.\n\n"
            "Используйте команду /watchlist_add <SYMBOL> для добавления.",
            reply_markup=get_main_keyboard()
        )
        return
    
    symbols = [item.symbol for item in items]
    watchlist_text = "⭐ **Ваш ватчлист:**\n\n" + "\n".join(f"• {symbol}" for symbol in symbols)
    
    await message.answer(
        watchlist_text + "\n\nИспользуйте /watchlist_remove <SYMBOL> для удаления.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard()
    )


@router.message(F.text.startswith("/watchlist_add"))
async def cmd_watchlist_add(message: Message, state: FSMContext) -> None:
    """Handle watchlist add command."""
    args = message.text.split()[1:] if message.text else []
    
    if args:
        symbol = args[0].upper()
        await add_to_watchlist(message, symbol)
    else:
        await message.answer("Введите символ для добавления (например: BTCUSDT):")
        await state.set_state(WatchlistStates.waiting_for_add)


@router.message(WatchlistStates.waiting_for_add)
async def process_watchlist_add(message: Message, state: FSMContext, user, session) -> None:
    """Process watchlist add."""
    symbol = message.text.strip().upper()
    await state.clear()
    await add_to_watchlist(message, symbol, user, session)


async def add_to_watchlist(message: Message, symbol: str, user, session) -> None:
    """Add symbol to watchlist."""
    watchlist_repo = WatchlistRepository(session)
    
    # Check if already exists
    if await watchlist_repo.exists(user.id, symbol):
        await message.answer(
            f"⚠️ {symbol} уже в вашем ватчлисте.",
            reply_markup=get_main_keyboard()
        )
        return
    
    try:
        await watchlist_repo.add(user.id, symbol)
        await message.answer(
            f"✅ {symbol} добавлен в ватчлист.",
            reply_markup=get_main_keyboard()
        )
        logger.info(f"Symbol {symbol} added to watchlist for user {user.telegram_id}", extra={"audit": True})
    except Exception as e:
        logger.error(f"Error adding to watchlist: {e}", exc_info=True)
        await message.answer(
            "❌ Ошибка при добавлении в ватчлист.",
            reply_markup=get_main_keyboard()
        )


@router.message(F.text.startswith("/watchlist_remove"))
async def cmd_watchlist_remove(message: Message, state: FSMContext) -> None:
    """Handle watchlist remove command."""
    args = message.text.split()[1:] if message.text else []
    
    if args:
        symbol = args[0].upper()
        await remove_from_watchlist(message, symbol)
    else:
        await message.answer("Введите символ для удаления (например: BTCUSDT):")
        await state.set_state(WatchlistStates.waiting_for_remove)


@router.message(WatchlistStates.waiting_for_remove)
async def process_watchlist_remove(message: Message, state: FSMContext, user, session) -> None:
    """Process watchlist remove."""
    symbol = message.text.strip().upper()
    await state.clear()
    await remove_from_watchlist(message, symbol, user, session)


async def remove_from_watchlist(message: Message, symbol: str, user, session) -> None:
    """Remove symbol from watchlist."""
    watchlist_repo = WatchlistRepository(session)
    
    removed = await watchlist_repo.remove(user.id, symbol)
    
    if removed:
        await message.answer(
            f"✅ {symbol} удален из ватчлиста.",
            reply_markup=get_main_keyboard()
        )
        logger.info(f"Symbol {symbol} removed from watchlist for user {user.telegram_id}", extra={"audit": True})
    else:
        await message.answer(
            f"⚠️ {symbol} не найден в ватчлисте.",
            reply_markup=get_main_keyboard()
        )

