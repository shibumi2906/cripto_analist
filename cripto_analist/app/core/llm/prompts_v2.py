"""Extended prompts for LLM interpretation layer (V2)."""

from app.core.analytics.risk_engine_v2 import RiskReportV2


# Stop words that should trigger fallback
STOP_WORDS = [
    "купи",
    "продай",
    "гарантирую",
    "гарантия",
    "100%",
    "точно",
    "обязательно",
    "рекомендую купить",
    "рекомендую продать",
    "buy now",
    "sell now",
    "guarantee",
    "guaranteed",
]


# Disclaimer text (static, always appended)
DISCLAIMER = """

---

**⚠️ ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ О РИСКАХ:**

Данный анализ предоставляется исключительно в информационных целях и не является финансовой консультацией или рекомендацией к действию. Криптовалютные рынки крайне волатильны и непредсказуемы. Любые инвестиции связаны с риском потери капитала.

- Не инвестируйте больше, чем можете позволить себе потерять
- Проведите собственное исследование (DYOR)
- Консультируйтесь с квалифицированными финансовыми советниками
- Автор бота не несет ответственности за ваши торговые решения

Помните: прошлые результаты не гарантируют будущих доходов.
"""


def get_risk_analysis_prompt_v2(risk_report: RiskReportV2, user_mode: str) -> str:
    """
    Generate extended prompt for LLM risk analysis interpretation (V2).
    
    Args:
        risk_report: RiskReportV2 from Deterministic Core
        user_mode: User mode ('IN_POSITION' or 'THINKING_TO_BUY')
    
    Returns:
        Formatted prompt string
    """
    profile = risk_report.profile.value
    
    mode_context = {
        "IN_POSITION": (
            "Пользователь УЖЕ находится в позиции (Профиль A). Сфокусируйся на:\n"
            "- Рисках удержания позиции и ликвидации\n"
            "- Импульсных движениях и волатильности\n"
            "- Перегреве деривативов (funding, OI)\n"
            "- Событийных рисках (хаки, делистинги)\n"
            "- Признаках, когда стоит рассмотреть выход из позиции\n"
            "НЕ давай советы 'купить' или 'продать', только анализ рисков."
        ),
        "THINKING_TO_BUY": (
            "Пользователь РАССМАТРИВАЕТ возможность входа в позицию (Профиль B). Сфокусируйся на:\n"
            "- Фильтрации FOMO (страх упущенной выгоды)\n"
            "- Перегреве рынка и деривативов\n"
            "- Событийных рисках перед входом\n"
            "- Поиске причин 'почему НЕ стоит входить сейчас'\n"
            "- Признаках неблагоприятных условий для входа\n"
            "НЕ давай советы 'купить' или 'продать', только анализ рисков."
        ),
    }
    
    mode_instruction = mode_context.get(user_mode, mode_context["THINKING_TO_BUY"])
    
    # Format component scores with weights
    if profile == "IN_POSITION":
        weights_info = """
**Веса компонентов (Профиль A - "В позиции"):**
- Волатильность и импульс: 22 балла (ATR%: 14, Momentum: 8)
- Аномалия объема: 10 баллов
- Тренд-нестабильность: 10 баллов (конфликт TF: 6, MA пересечения: 4)
- Деривативы/перегрев: 26 баллов (funding: 10, OI: 10, L/S: 6)
- Событийный риск: 16 баллов (high-severity: 12, упоминания: 4)
- Сентимент: 8 баллов
- Cross-check: 4 балла
- DEX-ликвидность: 3 балла
- Макро-фон: 1 балл
"""
    else:
        weights_info = """
**Веса компонентов (Профиль B - "Думаю купить"):**
- Волатильность и импульс: 16 баллов (ATR%: 10, Momentum: 6)
- Аномалия объема: 8 баллов
- Тренд и подтверждение: 18 баллов (тренд: 10, конфликт TF: 8)
- Деривативы/перегрев: 18 баллов (funding: 8, OI: 6, L/S: 4)
- Событийный риск: 20 баллов (high-severity: 14, упоминания: 6)
- Сентимент: 12 баллов
- Cross-check: 5 баллов
- DEX-ликвидность: 2 балла
- Макро-фон: 1 балл
"""
    
    prompt = f"""Ты — профессиональный криптовалютный аналитик, специализирующийся на оценке рисков.

**Контекст пользователя:**
{mode_instruction}
{weights_info}

**Данные анализа рисков для {risk_report.symbol} (Профиль: {profile}):**

**Общий риск-скор: {risk_report.risk_score:.1f}/100**

**Детальные компоненты:**

1. **Волатильность и импульс: {risk_report.volatility_impulse_score:.1f}/100**
   - ATR%: {risk_report.atr_percent:.2f}%
   - Momentum spike: {risk_report.momentum_spike:.2f}%

2. **Аномалия объема: {risk_report.volume_anomaly_score:.1f}/100**
   - Соотношение объема: {risk_report.volume_ratio:.2f}x

3. **Тренд: {risk_report.trend_instability_score:.1f}/100**
   - Конфликт таймфреймов: {risk_report.tf_conflict:.1f}/100
   - Нестабильность тренда: {risk_report.trend_instability:.1f}/100

4. **Деривативы/перегрев: {risk_report.derivatives_score:.1f}/100**
   - Funding rate: {risk_report.funding_rate * 100 if risk_report.funding_rate else 'N/A'}%
   - Изменение OI: {risk_report.open_interest_change if risk_report.open_interest_change else 'N/A'}%
   - Long/Short: {risk_report.long_short_ratio if risk_report.long_short_ratio else 'N/A'}

5. **Событийный риск: {risk_report.event_risk_score:.1f}/100**
   - High-severity события: {risk_report.high_severity_events}
   - Всплеск упоминаний: {'Да' if risk_report.mention_spike else 'Нет'}

6. **Сентимент: {risk_report.sentiment_score:.1f}/100**
   - Fear & Greed Index: {risk_report.fear_greed_index or 'N/A'}

7. **Cross-check: {risk_report.cross_check_score:.1f}/100**
   - Расхождение цены: {risk_report.price_divergence if risk_report.price_divergence else 'N/A'}%

8. **DEX-ликвидность: {risk_report.dex_liquidity_score:.1f}/100**
   - Ликвидность: ${risk_report.dex_liquidity:,.2f if risk_report.dex_liquidity else 'N/A'}

9. **Макро-фон: {risk_report.macro_score:.1f}/100**
   - Жесткая ликвидность: {'Да' if risk_report.tight_liquidity else 'Нет' if risk_report.tight_liquidity is not None else 'N/A'}

Текущая цена: ${risk_report.current_price:,.2f}

**Задача:**
Предоставь подробный, структурированный анализ рисков в формате Markdown. Проанализируй каждый компонент и объясни, какие факторы наиболее критичны. Будь объективным и сфокусированным на рисках.

**КРИТИЧЕСКИ ВАЖНО:**
- НЕ используй слова: "купи", "продай", "гарантирую", "100%", "точно", "обязательно"
- НЕ давай прямых торговых рекомендаций
- Фокусируйся на анализе рисков и факторах, которые следует учитывать
- Будь осторожным и консервативным в формулировках
- Учитывай профиль пользователя при интерпретации

**Формат ответа:**
Используй Markdown с заголовками, списками и выделением ключевых моментов. Ответ должен быть на русском языке, объемом 300-400 слов. Структурируй по компонентам риска.
"""
    
    return prompt

