"""Configuration management."""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings."""
    
    # Bot
    bot_token: str = Field(..., description="Telegram bot token")
    
    # Database
    database_url: str = Field(..., description="Database URL (postgresql+asyncpg://...)")
    
    # OpenAI
    openai_api_key: str = Field(..., description="OpenAI API key")
    openai_model: str = Field(default="gpt-5.2", description="OpenAI model name")
    openai_base_url: str | None = Field(default=None, description="Optional OpenAI base URL")
    
    # Redis (optional, for caching)
    redis_url: str | None = Field(default=None, description="Redis URL (optional)")
    
    # Additional API keys (optional)
    cryptopanic_api_key: str | None = Field(default=None, description="CryptoPanic API key (optional)")
    coinglass_api_key: str | None = Field(default=None, description="CoinGlass API key (optional)")
    coingecko_api_key: str | None = Field(default=None, description="CoinGecko API key (optional)")
    fred_api_key: str | None = Field(default=None, description="FRED API key (optional)")
    
    # Logging
    log_level: str = Field(default="INFO", description="Log level")
    log_dir: str = Field(default="logs", description="Log directory")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()

