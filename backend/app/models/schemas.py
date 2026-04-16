"""
Pydantic schemas for API requests/responses
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from decimal import Decimal


class MarketInput(BaseModel):
    """User input: either URL or natural language query"""
    input_text: str = Field(..., description="URL from Polymarket/Kalshi or natural language question")
    mode: Optional[str] = Field(None, description="Force 'api' or 'browser' mode")


class NewsArticle(BaseModel):
    """News article from GNews API"""
    title: str
    description: Optional[str]
    url: str
    source: str
    published_at: str
    content: Optional[str] = None


class MarketData(BaseModel):
    """Prediction market order book data"""
    question: str
    resolution_criteria: Optional[str] = None
    current_ask_price: float  # Best ask for YES contract (0-1)
    current_bid_price: Optional[float] = None
    volume: Optional[float] = None
    platform: str  # "polymarket" or "kalshi"
    implied_probability: float  # Extracted from price


class AIAnalysisResult(BaseModel):
    """Result from AI analysis"""
    core_factors: str  # Key drivers summary (< 150 chars)
    p_real: float  # Estimated probability (0-100)
    reasoning: str  # Logical chain
    raw_output: Optional[str] = None  # Raw AI response


class EVReport(BaseModel):
    """Final diagnostic report"""
    market: MarketData
    news: List[NewsArticle]
    ai_analysis: AIAnalysisResult
    ev_calculation: Dict[str, Any]
    recommendation: str
    is_positive_ev: bool
    generated_at: str
    mock_mode: bool


class HealthCheckResponse(BaseModel):
    """API health check"""
    status: str
    mock_mode: bool
    ai_mode: str
    version: str = "1.0.0"
