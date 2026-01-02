"""Main keyboard layouts."""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Get main menu keyboard."""
    builder = ReplyKeyboardBuilder()
    
    builder.add(KeyboardButton(text="📊 Анализ рисков"))
    builder.add(KeyboardButton(text="⭐ Мой ватчлист"))
    builder.add(KeyboardButton(text="⚙️ Настройки"))
    builder.add(KeyboardButton(text="ℹ️ Помощь"))
    
    return builder.as_markup(resize_keyboard=True)


def get_mode_keyboard() -> ReplyKeyboardMarkup:
    """Get user mode selection keyboard."""
    builder = ReplyKeyboardBuilder()
    
    builder.add(KeyboardButton(text="✅ В позиции"))
    builder.add(KeyboardButton(text="🤔 Рассматриваю покупку"))
    builder.add(KeyboardButton(text="🔙 Назад"))
    
    return builder.as_markup(resize_keyboard=True)

