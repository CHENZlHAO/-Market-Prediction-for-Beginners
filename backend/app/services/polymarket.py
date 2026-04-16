"""
Polymarket CLOB API Adapter

Fetches market data and order book from Polymarket's public API.
Documentation: https://docs.polymarket.com/
"""
import httpx
from typing import Optional, Dict, Any
from app.models.schemas import MarketData
from app.core.config import settings


class PolymarketClient:
    """Client for Polymarket CLOB API"""
    
    BASE_URL = "https://clob.polymarket.com"
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def get_market_data(self, market_id_or_url: str) -> Optional[MarketData]:
        """
        Get market data from Polymarket
        Extracts best ask price for YES token
        """
        # Extract market ID if URL provided
        market_id = self._extract_market_id(market_id_or_url)
        
        if not market_id:
            return None
        
        try:
            # Get market info
            url = f"{self.BASE_URL}/markets/{market_id}"
            response = await self.client.get(url)
            response.raise_for_status()
            data = response.json()
            
            # Get order book for YES token
            # Find the YES token in the market
            tokens = data.get("tokens", [])
            yes_token = None
            for token in tokens:
                # In Polymarket, one token is YES (outcome = Yes)
                if token.get("outcome", "").lower() == "yes":
                    yes_token = token
                    break
            
            if not yes_token:
                # If we can't find YES token, use first token
                if tokens:
                    yes_token = tokens[0]
            
            token_id = yes_token.get("token_id")
            
            # Get order book
            book_url = f"{self.BASE_URL}/book/{token_id}"
            book_response = await self.client.get(book_url)
            book_response.raise_for_status()
            book_data = book_response.json()
            
            # Get best ask (lowest sell price)
            asks = book_data.get("asks", [])
            if not asks:
                # Fallback to mid market price
                if "yes" in data:
                    current_ask = float(data["yes"]["price"]) / 100
                else:
                    current_ask = 0.5
            else:
                # First ask is the lowest price
                current_ask = float(asks[0].get("price", 0.5)) / 100
            
            # Extract metadata
            question = data.get("question", "Unknown question")
            resolution = data.get("description", "")
            volume = float(data.get("volume", 0))
            
            implied_probability = current_ask  # In Polymarket, price = probability
            
            return MarketData(
                question=question,
                resolution_criteria=resolution,
                current_ask_price=current_ask,
                platform="polymarket",
                implied_probability=implied_probability,
                volume=volume,
            )
            
        except Exception as e:
            print(f"Error fetching Polymarket data: {e}")
            return None
    
    def _extract_market_id(self, url_or_id: str) -> Optional[str]:
        """Extract market ID from URL or return directly if already ID"""
        if "polymarket.com" in url_or_id:
            # URL format: https://polymarket.com/market/{market_id}
            parts = url_or_id.split("/")
            for i, part in enumerate(parts):
                if part == "market" and i + 1 < len(parts):
                    return parts[i + 1].split("?")[0]
            return None
        else:
            # Assume it's already a market ID
            return url_or_id.strip()
    
    async def close(self):
        await self.client.aclose()


# Mock client for when MOCK_MODE is enabled
class MockPolymarketClient:
    """Mock Polymarket client that returns fixed data"""
    
    async def get_market_data(self, market_id_or_url: str) -> Optional[MarketData]:
        # Return mock data for testing
        return MarketData(
            question="Will Donald Trump win the 2026 US presidential election?",
            resolution_criteria="The candidate who receives the majority of Electoral College votes wins.",
            current_ask_price=0.48,
            platform="polymarket",
            implied_probability=0.48,
            volume=145000000,
        )
    
    def _extract_market_id(self, url_or_id: str) -> Optional[str]:
        return None
