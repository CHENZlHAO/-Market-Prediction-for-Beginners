"""
Service Factory - provides the correct service clients based on MOCK_MODE setting
"""
from typing import Union
from app.core.config import settings

# Polymarket
from app.services.polymarket import PolymarketClient, MockPolymarketClient
# Kalshi
from app.services.kalshi import KalshiClient, MockKalshiClient
# GNews
from app.services.news import GNewsClient, MockGNewsClient
# Browser Automation
from app.services.browser_automation import BrowserAutomation, MockBrowserAutomation

# Type aliases
PolymarketClientType = Union[PolymarketClient, MockPolymarketClient]
KalshiClientType = Union[KalshiClient, MockKalshiClient]
GNewsClientType = Union[GNewsClient, MockGNewsClient]
BrowserAutomationType = Union[BrowserAutomation, MockBrowserAutomation]


def get_polymarket_client() -> PolymarketClientType:
    """Get the appropriate Polymarket client based on MOCK_MODE"""
    if settings.mock_mode:
        return MockPolymarketClient()
    return PolymarketClient()


def get_kalshi_client() -> KalshiClientType:
    """Get the appropriate Kalshi client based on MOCK_MODE"""
    if settings.mock_mode:
        return MockKalshiClient()
    return KalshiClient()


def get_gnews_client() -> GNewsClientType:
    """Get the appropriate GNews client based on MOCK_MODE"""
    if settings.mock_mode:
        return MockGNewsClient()
    return GNewsClient()


def get_browser_automation(headless: bool = False) -> BrowserAutomationType:
    """Get the appropriate browser automation based on MOCK_MODE"""
    if settings.mock_mode:
        return MockBrowserAutomation()
    return BrowserAutomation(headless=headless)


__all__ = [
    "get_polymarket_client",
    "get_kalshi_client",
    "get_gnews_client",
    "get_browser_automation",
    "PolymarketClientType",
    "KalshiClientType",
    "GNewsClientType",
    "BrowserAutomationType",
]
