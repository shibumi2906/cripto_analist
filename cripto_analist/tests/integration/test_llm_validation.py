"""Integration tests for LLM validation."""

import pytest

from app.core.llm.validator import LLMValidator
from app.core.llm.prompts import STOP_WORDS


class TestLLMValidator:
    """Tests for LLM response validation."""
    
    def test_validator_accepts_clean_response(self):
        """Test that validator accepts response without stop words."""
        validator = LLMValidator()
        
        clean_response = """
        # Анализ рисков BTCUSDT
        
        Текущий риск-скор составляет 65/100, что указывает на умеренно высокий уровень риска.
        
        **Основные факторы риска:**
        - Высокая волатильность
        - Аномальный объем торгов
        - Цена значительно выше скользящих средних
        
        Рекомендуется осторожность при принятии решений.
        """
        
        is_valid, validated = validator.validate(clean_response)
        
        assert is_valid is True
        assert "ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ" in validated
        assert clean_response in validated
    
    def test_validator_rejects_buy_word(self):
        """Test that validator rejects response with 'купи'."""
        validator = LLMValidator()
        
        bad_response = "Рекомендую купи сейчас, это хорошая возможность."
        
        is_valid, validated = validator.validate(bad_response)
        
        assert is_valid is False
        assert "недопустимые формулировки" in validated.lower()
        assert "ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ" in validated
    
    def test_validator_rejects_sell_word(self):
        """Test that validator rejects response with 'продай'."""
        validator = LLMValidator()
        
        bad_response = "Сейчас хорошее время продай свои активы."
        
        is_valid, validated = validator.validate(bad_response)
        
        assert is_valid is False
    
    def test_validator_rejects_guarantee_word(self):
        """Test that validator rejects response with 'гарантирую'."""
        validator = LLMValidator()
        
        bad_response = "Гарантирую, что цена вырастет."
        
        is_valid, validated = validator.validate(bad_response)
        
        assert is_valid is False
    
    def test_validator_rejects_all_stop_words(self):
        """Test that validator rejects response with any stop word."""
        validator = LLMValidator()
        
        for stop_word in STOP_WORDS:
            bad_response = f"Текст с запрещенным словом: {stop_word}"
            is_valid, _ = validator.validate(bad_response)
            assert is_valid is False, f"Should reject '{stop_word}'"
    
    def test_validator_case_insensitive(self):
        """Test that validator is case-insensitive."""
        validator = LLMValidator()
        
        # Test uppercase (Cyrillic)
        bad_response_upper = "КУПИ СЕЙЧАС!"
        is_valid_upper, _ = validator.validate(bad_response_upper)
        assert is_valid_upper is False
        
        # Test mixed case (Cyrillic)
        bad_response_mixed = "КуПи сейчас"
        is_valid_mixed, _ = validator.validate(bad_response_mixed)
        assert is_valid_mixed is False
        
        # Test English stop words (case insensitive)
        bad_response_english = "BUY NOW!"
        is_valid_english, _ = validator.validate(bad_response_english)
        assert is_valid_english is False
    
    def test_validator_adds_disclaimer(self):
        """Test that validator always adds disclaimer."""
        validator = LLMValidator()
        
        clean_response = "Чистый ответ без стоп-слов."
        is_valid, validated = validator.validate(clean_response)
        
        assert is_valid is True
        assert "ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ О РИСКАХ" in validated
        assert "не является финансовой консультацией" in validated
    
    def test_validator_custom_stop_words(self):
        """Test validator with custom stop words."""
        custom_stop_words = ["опасно", "рискованно"]
        validator = LLMValidator(stop_words=custom_stop_words)
        
        # Should reject custom stop words
        bad_response = "Это очень опасно!"
        is_valid, _ = validator.validate(bad_response)
        assert is_valid is False
        
        # Should accept default stop words (not in custom list)
        good_response = "Купи сейчас!"  # Would be rejected by default validator
        is_valid, _ = validator.validate(good_response)
        assert is_valid is True  # Accepted because 'купи' not in custom list

