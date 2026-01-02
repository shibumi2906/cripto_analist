"""OpenAI client for LLM interpretation."""

import json
from typing import Optional

from openai import AsyncOpenAI
from loguru import logger

from app.core.analytics.risk_engine import RiskReport
from app.core.analytics.risk_engine_v2 import RiskReportV2
from app.core.llm.prompts import get_risk_analysis_prompt
from app.core.llm.prompts_v2 import get_risk_analysis_prompt_v2
from app.core.llm.validator import LLMValidator
from app.utils.logging_config import get_logger

llm_logger = get_logger("llm.client")


class LLMClient:
    """Client for OpenAI GPT-5.2 API."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-5.2",
        base_url: Optional[str] = None
    ):
        """
        Initialize LLM client.
        
        Args:
            api_key: OpenAI API key
            model: Model name (default: gpt-5.2)
            base_url: Optional base URL for API (for custom endpoints)
        """
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model
        self.validator = LLMValidator()
    
    async def interpret_risk_report(
        self,
        risk_report: RiskReport | RiskReportV2,
        user_mode: str
    ) -> str:
        """
        Interpret risk report using LLM.
        
        Args:
            risk_report: RiskReport or RiskReportV2 from Deterministic Core
            user_mode: User mode ('IN_POSITION' or 'THINKING_TO_BUY')
        
        Returns:
            Markdown-formatted interpretation
        """
        # Use V2 prompt if RiskReportV2, otherwise V1
        if isinstance(risk_report, RiskReportV2):
            prompt = get_risk_analysis_prompt_v2(risk_report, user_mode)
        else:
            prompt = get_risk_analysis_prompt(risk_report, user_mode)
        
        # Log input
        llm_logger.debug(
            f"LLM Input - Symbol: {risk_report.symbol}, Mode: {user_mode}",
            extra={"prompt": prompt, "risk_report": risk_report.model_dump_json()}
        )
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты — профессиональный криптовалютный аналитик, специализирующийся на оценке рисков. Твоя задача — предоставлять объективный анализ рисков без прямых торговых рекомендаций."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            raw_output = response.choices[0].message.content
            
            # Log raw output
            llm_logger.debug(
                f"LLM Raw Output - Symbol: {risk_report.symbol}",
                extra={"raw_output": raw_output}
            )
            
            # Validate response
            is_valid, validated_response = self.validator.validate(raw_output)
            
            if not is_valid:
                llm_logger.warning(
                    f"LLM response validation failed - Symbol: {risk_report.symbol}",
                    extra={"stop_words_found": True}
                )
            
            return validated_response
            
        except Exception as e:
            llm_logger.error(
                f"LLM API error - Symbol: {risk_report.symbol}",
                exc_info=True
            )
            # Return fallback on error
            return self.validator._get_fallback_template()

