"""
Global Macro Analysis System Configuration
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    model_config = {'extra': 'allow'}  # Allow extra fields from .env file
    # Application
    APP_NAME: str = "Global Macro Analysis System"
    APP_ENV: str = os.getenv("APP_ENV", "development")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/macro_analysis"
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # API Keys (Free Tier)
    FRED_API_KEY: str = os.getenv("FRED_API_KEY", "")  # https://fred.stlouisfed.org/docs/api/api_key.html
    ALPHAVANTAGE_API_KEY: str = os.getenv("ALPHAVANTAGE_API_KEY", "")  # Alternative to Yahoo Finance
    COINGECKO_API_KEY: str = os.getenv("COINGECKO_API_KEY", "")  # Optional for higher rate limits
    
    # Data Collection
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")
    CACHE_EXPIRY_SECONDS: int = int(os.getenv("CACHE_EXPIRY", "3600"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
    
    # Analysis
    LIQUIDITY_LOOKBACK_DAYS: int = int(os.getenv("LIQUIDITY_LOOKBACK", "252"))  # 1 trading year
    RISK_SENTIMENT_LOOKBACK_DAYS: int = int(os.getenv("RISK_LOOKBACK", "252"))
    TREND_DETECTION_WINDOW_DAYS: int = int(os.getenv("TREND_WINDOW", "60"))
    
    # Report Generation
    REPORT_OUTPUT_DIR: str = os.getenv("REPORT_DIR", "./reports")
    REPORT_TIMEZONE: str = os.getenv("REPORT_TIMEZONE", "America/New_York")
    REPORT_SCHEDULE_HOUR: int = int(os.getenv("REPORT_HOUR", "19"))  # 7 PM ET
    
    # Notifications
    EMAIL_ENABLED: bool = os.getenv("EMAIL_ENABLED", "False").lower() == "true"
    EMAIL_SMTP_HOST: str = os.getenv("EMAIL_SMTP_HOST", "")
    EMAIL_SMTP_PORT: int = int(os.getenv("EMAIL_SMTP_PORT", "587"))
    EMAIL_USER: str = os.getenv("EMAIL_USER", "")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD", "")
    EMAIL_RECIPIENTS: str = os.getenv("EMAIL_RECIPIENTS", "")
    
    SLACK_WEBHOOK_URL: str = os.getenv("SLACK_WEBHOOK_URL", "")
    
    # Monitoring
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "./logs/macro_analysis.log")
    METRICS_ENABLED: bool = os.getenv("METRICS_ENABLED", "True").lower() == "true"
    
    model_config = {
        'extra': 'allow',  # Allow extra fields from .env file
        'env_file': '.env',
        'case_sensitive': True
    }


settings = Settings()
