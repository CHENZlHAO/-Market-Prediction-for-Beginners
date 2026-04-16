"""
AI Analyst Service - coordinates the entire analysis workflow

1. Extract market data from Polymarket/Kalshi (or mock)
2. Fetch recent news (or mock)
3. Get probability estimate from AI (direct API or browser automation)
4. Calculate Expected Value (EV)
5. Generate analysis report
"""
from typing import Optional, Tuple, List
from app.models.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    MarketData,
    NewsArticle,
    EVResult,
    Recommendation,
)
from app.core.config import settings
from app.core.ev_calculator import calculate_ev, get_recommendation
from app.services import (
    get_polymarket_client,
    get_kalshi_client,
    get_gnews_client,
    get_browser_automation,
    PolymarketClientType,
    KalshiClientType,
    GNewsClientType,
    BrowserAutomationType,
)


class AIAnalyst:
    """
    Main AI analysis service that coordinates the full workflow
    """
    
    def __init__(self):
        self.polymarket: PolymarketClientType = get_polymarket_client()
        self.kalshi: KalshiClientType = get_kalshi_client()
        self.gnews: GNewsClientType = get_gnews_client()
        self.browser: BrowserAutomationType = get_browser_automation(headless=settings.playwright_headless)
    
    async def analyze_url(self, request: AnalysisRequest) -> AnalysisResponse:
        """
        Full analysis from a prediction market URL
        """
        # Step 1: Fetch market data based on platform
        if request.platform.lower() == "polymarket":
            market_data = await self.polymarket.get_market_data(request.url)
        elif request.platform.lower() == "kalshi":
            market_data = await self.kalshi.get_market_data(request.url)
        else:
            # Try autodetect from URL
            if "polymarket" in request.url:
                market_data = await self.polymarket.get_market_data(request.url)
            elif "kalshi" in request.url:
                market_data = await self.kalshi.get_market_data(request.url)
            else:
                return AnalysisResponse(
                    success=False,
                    error=f"Could not detect platform from URL {request.url}. Please specify platform.",
                )
        
        if not market_data:
            return AnalysisResponse(
                success=False,
                error=f"Failed to fetch market data from {request.platform}",
            )
        
        # Step 2: Fetch recent news
        news = await self.gnews.search_news(
            market_data.question,
            hours_back=settings.news_window_hours,
            max_articles=settings.max_news_articles,
        )
        
        # Step 3: Build news summary for AI
        news_summary = self.gnews.deduplicate_and_summarize(news)
        
        # Step 4: Get AI probability estimate based on mode
        if settings.ai_mode == "api":
            # Direct API key (OpenAI/Anthropic) - handled via direct call
            # TODO: Implement direct API mode
            # For now, fall back to browser mode behavior
            ai_probability, ai_response = await self._get_ai_probability_browser(
                market_data.question, news_summary
            )
        else:  # browser mode - Playwright automation
            ai_probability, ai_response = await self._get_ai_probability_browser(
                market_data.question, news_summary
            )
        
        if ai_probability is None:
            return AnalysisResponse(
                success=False,
                error=f"Failed to extract probability estimate from AI: {ai_response}",
            )
        
        # Step 5: Calculate EV
        ev_result = calculate_ev(
            p_real=ai_probability,
            current_ask_price=market_data.current_ask_price,
            fee_percent=settings.default_fee_percent,
        )
        
        # Step 6: Get recommendation
        recommendation = get_recommendation(ev_result.ev)
        
        # Step 7: Build response
        return AnalysisResponse(
            success=True,
            market_data=market_data,
            news=news,
            ai_probability=ai_probability,
            ev_result=ev_result,
            recommendation=recommendation,
            ai_full_response=ai_response,
        )
    
    async def analyze_question(self, request: AnalysisRequest) -> AnalysisResponse:
        """
        Analysis from natural language question (no market URL)
        Still calculates EV based on implied probability if provided
        """
        question = request.question or "Unknown question"
        
        # Step 1: Fetch news
        news = await self.gnews.search_news(
            question,
            hours_back=settings.news_window_hours,
            max_articles=settings.max_news_articles,
        )
        news_summary = self.gnews.deduplicate_and_summarize(news)
        
        # Step 2: Get AI probability
        ai_probability, ai_response = await self._get_ai_probability_browser(
            question, news_summary
        )
        
        if ai_probability is None:
            return AnalysisResponse(
                success=False,
                error=f"Failed to get probability estimate: {ai_response}",
            )
        
        # Step 3: If user provided current price, calculate EV
        if request.user_provided_price is not None:
            ev_result = calculate_ev(
                p_real=ai_probability,
                current_ask_price=request.user_provided_price,
                fee_percent=settings.default_fee_percent,
            )
            recommendation = get_recommendation(ev_result.ev)
        else:
            ev_result = None
            recommendation = Recommendation.NEUTRAL
        
        # Build market data stub
        market_data = MarketData(
            question=question,
            resolution_criteria=request.resolution_criteria or "",
            current_ask_price=request.user_provided_price or 0.5,
            platform="manual",
            implied_probability=request.user_provided_price or ai_probability,
            volume=0,
        )
        
        return AnalysisResponse(
            success=True,
            market_data=market_data,
            news=news,
            ai_probability=ai_probability,
            ev_result=ev_result,
            recommendation=recommendation,
            ai_full_response=ai_response,
        )
    
    async def _get_ai_probability_browser(
        self,
        question: str,
        news_summary: str
    ) -> Tuple[Optional[float], Optional[str]]:
        """Get probability via browser automation"""
        if settings.ai_browser == "chatgpt":
            return await self.browser.get_chatgpt_probability(question, news_summary)
        elif settings.ai_browser == "claude":
            return await self.browser.get_claude_probability(question, news_summary)
        else:
            # Default to ChatGPT
            return await self.browser.get_chatgpt_probability(question, news_summary)
    
    async def close(self):
        """Cleanup all clients"""
        if hasattr(self.polymarket, "close"):
            await self.polymarket.close()
        if hasattr(self.kalshi, "close"):
            await self.kalshi.close()
        if hasattr(self.gnews, "close"):
            await self.gnews.close()
        if hasattr(self.browser, "close"):
            await self.browser.stop()
