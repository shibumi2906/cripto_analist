"""LLM response validator with stop words check."""

from app.core.llm.prompts import STOP_WORDS, DISCLAIMER


class LLMValidator:
    """Validator for LLM responses."""
    
    def __init__(self, stop_words: list[str] = None):
        """
        Initialize validator.
        
        Args:
            stop_words: List of stop words to check (defaults to STOP_WORDS)
        """
        self.stop_words = stop_words or STOP_WORDS
    
    def validate(self, response: str) -> tuple[bool, str]:
        """
        Validate LLM response for stop words.
        
        Args:
            response: LLM response text
        
        Returns:
            Tuple of (is_valid, validated_response)
            If invalid, returns fallback template
        """
        response_lower = response.lower()
        
        # Check for stop words
        found_stop_words = [
            word for word in self.stop_words
            if word.lower() in response_lower
        ]
        
        if found_stop_words:
            return False, self._get_fallback_template()
        
        # Append disclaimer
        validated_response = response + DISCLAIMER
        
        return True, validated_response
    
    @staticmethod
    def _get_fallback_template() -> str:
        """Get fallback template when validation fails."""
        return f"""# Анализ рисков

⚠️ **Обнаружены недопустимые формулировки в ответе**

Извините, автоматический анализ не может быть предоставлен из-за обнаружения потенциально некорректных формулировок.

**Рекомендации:**
- Проведите собственное исследование (DYOR)
- Проанализируйте технические индикаторы самостоятельно
- Консультируйтесь с квалифицированными финансовыми советниками
- Учитывайте высокую волатильность криптовалютных рынков

{DISCLAIMER}"""

