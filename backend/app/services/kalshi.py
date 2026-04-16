"""
Kalshi API Adapter

Fetches market data from Kalshi's REST API.
Documentation: https://docs.kalshi.com/
"""
import httpx
from typing import Optional, Dict, Any
from app.models.schemas import MarketData
from app.core.config import settings


class KalshiClient:
    """Client for Kalshi Prediction Market API"""
    
    BASE_URL = "https://trading-api.kalshi.com"
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        self.api_key = api_key or settings.kalshi_api_key
        self.api_secret = api_secret or settings.kalshi_api_secret
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def get_market_data(self, market_id_or_url: str) -> Optional[MarketData]:
        """Get market data from Kalshi"""
        market_id = self._extract_market_id(market_id_or_url)
        
        if not market_id:
            return None
        
        try:
            # Get market details
            url = f"{self.BASE_URL}/v1/markets/{market_id}"
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = await self.client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            market = data.get("market", {})
            
            # Get latest order book / price
            # On Kalshi, 'yes_ask' is the best ask price for YES in cents
            yes_ask_cents = market.get("yes_ask", 50)
            current_ask_price = yes_ask_cents / 100.0  # convert to 0-1
            
            question = market.get("title", "Unknown question")
            resolution = market.get("description", "")
            volume = float(market.get("volume", 0))
            
            implied_probability = current_ask_price
            
            return MarketData(
                question=question,
                resolution_criteria=resolution,
                current_ask_price=current_ask_price,
                platform="kalshi",
                implied_probability=implied_probability,
                volume=volume,
            )
            
        except Exception as e:
            print(f"Error fetching Kalshi data: {e}")
            return None
    
    def _extract_market_id(self, url_or_id: str) -> Optional[str]:
        """Extract market ID from Kalshi URL"""
        if "kalshi.com" in url_or_id:
            # URL format: https://kalshi.com/markets/{series}/{market}
            parts = url_or_id.split("/")
            for i, part in enumerate(parts):
                if part == "markets" and i + 2 < len(parts):
                    return parts[i + 2]
            return None
        else:
            return url_or_id.strip()
    
    async def close(self):
        await self.client.aclose()


class MockKalshiClient:
    """Mock Kalshi client for MOCK_MODE"""
    
    async def get_market_data(self, market_id_or_url: str) -> Optional[MarketData]:
        return MarketData(
            question="Will the Fed cut rates by more than 50 bps in Q2 2026?",
            resolution_criteria="Resolution based on cumulative FOMC cuts in Q2 2026.",
            current_ask_price=0.62,
            platform="kalshi",
            implied_probability=0.62,
            volume=89000000,
        )
