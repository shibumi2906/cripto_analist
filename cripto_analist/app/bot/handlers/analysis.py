"""Risk analysis handlers."""

import re
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.services.risk_analysis_service import RiskAnalysisService
from app.bot.keyboards.main_keyboard import get_main_keyboard
from app.utils.logging_config import get_logger, get_request_id

logger = get_logger("bot.handlers.analysis")
router = Router()


class AnalysisStates(StatesGroup):
    """FSM states for analysis."""
    waiting_for_symbol = State()


@router.message(Command("analyze"))
async def cmd_analyze(message: Message, state: FSMContext, user, session) -> None:
    """Handle /analyze command with symbol."""
    args = message.text.split()[1:] if message.text else []
    
    if args:
        symbol = args[0].upper()
        await perform_analysis(message, symbol, user, session)
    else:
        await message.answer(
            "Введите торговую пару для анализа (например: BTCUSDT):",
            reply_markup=get_main_keyboard()
        )
        await state.set_state(AnalysisStates.waiting_for_symbol)


@router.message(F.text == "📊 Анализ рисков")
async def btn_analyze(message: Message, state: FSMContext) -> None:
    """Handle analysis button."""
    await message.answer(
        "Введите торговую пару для анализа (например: BTCUSDT):",
        reply_markup=get_main_keyboard()
    )
    await state.set_state(AnalysisStates.waiting_for_symbol)


@router.message(AnalysisStates.waiting_for_symbol)
async def process_symbol(message: Message, state: FSMContext, user, session) -> None:
    """Process symbol input."""
    symbol = message.text.strip().upper()
    
    # Validate symbol format (basic check)
    if not re.match(r'^[A-Z0-9]{2,20}$', symbol):
        await message.answer(
            "❌ Неверный формат символа. Используйте формат: BTCUSDT, ETHUSDT и т.д.",
            reply_markup=get_main_keyboard()
        )
        return
    
    await state.clear()
    await perform_analysis(message, symbol, user, session)


async def perform_analysis(message: Message, symbol: str, user, session) -> None:
    """Perform risk analysis."""
    request_id = get_request_id()
    logger.info(f"Analysis requested: {symbol} by user {user.telegram_id}")
    
    # Get service from context (should be set in main.py)
    service: RiskAnalysisService = message.bot.get("risk_service")
    
    if not service:
        await message.answer(
            "❌ Сервис анализа недоступен. Попробуйте позже.",
            reply_markup=get_main_keyboard()
        )
        return
    
    # Send loading message
    loading_msg = await message.answer("⏳ Выполняется анализ... Это может занять несколько секунд.")
    
    try:
        # Perform analysis
        risk_report, llm_interpretation = await service.analyze(symbol, user.user_mode.value)
        
        # Format response
        response = format_analysis_response(risk_report, llm_interpretation)
        
        # Send result
        await loading_msg.delete()
        await message.answer(
            response,
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
        
        # Log audit
        logger.info(
            f"Analysis completed: {symbol} for user {user.telegram_id}",
            extra={"audit": True, "symbol": symbol, "risk_score": risk_report.risk_score}
        )
        
    except ValueError as e:
        await loading_msg.delete()
        await message.answer(
            f"❌ Ошибка: {str(e)}\n\nПроверьте правильность символа (например: BTCUSDT).",
            reply_markup=get_main_keyboard()
        )
    except Exception as e:
        logger.error(f"Analysis error: {e}", exc_info=True)
        await loading_msg.delete()
        await message.answer(
            "❌ Произошла ошибка при анализе. Попробуйте позже.",
            reply_markup=get_main_keyboard()
        )


def format_analysis_response(risk_report, llm_interpretation: str) -> str:
    """Format analysis response for Telegram."""
    # Risk score emoji
    if risk_report.risk_score >= 70:
        risk_emoji = "🔴"
    elif risk_report.risk_score >= 40:
        risk_emoji = "🟡"
    else:
        risk_emoji = "🟢"
    
    header = (
        f"**{risk_emoji} Анализ рисков: {risk_report.symbol}**\n\n"
        f"**Общий риск-скор: {risk_report.risk_score:.1f}/100**\n\n"
        f"**Компоненты риска:**\n"
        f"• Волатильность: {risk_report.volatility_score:.1f}/100 (ATR%: {risk_report.atr_percent:.2f}%)\n"
        f"• Аномалия объема: {risk_report.volume_anomaly_score:.1f}/100 (x{risk_report.volume_ratio:.2f})\n"
        f"• Тренд: {risk_report.trend_score:.1f}/100\n"
        f"• Сентимент: {risk_report.sentiment_score:.1f}/100\n"
        f"  (Fear & Greed: {risk_report.fear_greed_index or 'N/A'})\n\n"
        f"**Текущая цена:** ${risk_report.current_price:,.2f}\n\n"
        f"---\n\n"
    )
    
    return header + llm_interpretation

