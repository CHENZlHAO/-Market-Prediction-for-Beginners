"""
Application configuration with global MOCK_MODE switch
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Global mode switch
    mock_mode: bool = True  # True = use mock data, no real API calls
    
    # AI mode: "api" or "browser"
    ai_mode: str = "api"
    
    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    gnews_api_key: Optional[str] = None
    kalshi_api_key: Optional[str] = None
    kalshi_api_secret: Optional[str] = None
    
    # Playwright browser automation settings
    playwright_user_data_dir: str = "./browser-profile"
    ai_website_url: str = "https://chat.openai.com"
    
    # Server settings
    backend_port: int = 8000
    frontend_port: int = 5173
    
    # Trading settings
    fees_percentage: float = 0.02  # 2% platform fee
    
    # News settings
    news_window_hours: int = 72  # Get news from last 72 hours
    max_news_articles: int = 30
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
