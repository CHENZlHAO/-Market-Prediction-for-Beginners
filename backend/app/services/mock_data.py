"""
Mock data provider for MOCK_MODE=true
Provides realistic 2026 prediction market data matching real-world context
"""
from typing import Tuple, List, Dict
from datetime import datetime
from app.models.schemas import MarketData, NewsArticle, AIAnalysisResult


# Sample mock markets for 2026
MOCK_MARKETS = {
    "us-election": {
        "question": "Will Donald Trump win the 2026 US presidential election?",
        "resolution_criteria": "The candidate who receives the majority of Electoral College votes will be declared the winner.",
        "current_ask_price": 0.48,
        "platform": "polymarket",
        "volume": 145000000,
    },
    "fed-rate-cut": {
        "question": "Will the Fed cut rates by more than 50 bps in Q2 2026?",
        "resolution_criteria": "Resolution will be based on the cumulative rate cut announced by the FOMC in the second quarter of 2026.",
        "current_ask_price": 0.62,
        "platform": "kalshi",
        "volume": 89000000,
    },
    "bitcoin-etf": {
        "question": "Will Bitcoin spot ETFs exceed $100 billion in assets under management by end of 2026?",
        "resolution_criteria": "Based on the aggregate AUM reported by all US spot Bitcoin ETFs on December 31, 2026.",
        "current_ask_price": 0.38,
        "platform": "polymarket",
        "volume": 52000000,
    },
    "china-gdp": {
        "question": "Will China's 2026 full-year GDP growth exceed 5%?",
        "resolution_criteria": "Based on the official year-end figure published by China's National Bureau of Statistics.",
        "current_ask_price": 0.57,
        "platform": "kalshi",
        "volume": 36000000,
    },
    "openai-agi": {
        "question": "Will OpenAI achieve AGI by the end of 2026?",
        "resolution_criteria": "Resolution based on public statement from OpenAI leadership meeting agreed AGI criteria.",
        "current_ask_price": 0.15,
        "platform": "polymarket",
        "volume": 28000000,
    },
}

# Mock news articles matching 2026 context
MOCK_NEWS = [
    {
        "title": "Fed Signals Dovish Turn as Inflation Continues Cool",
        "description": "Federal Reserve officials indicated they are prepared to begin cutting interest rates in the coming months if inflation continues to approach the 2% target. Recent PCE data showed core inflation running at 2.1%, the lowest in three years.",
        "url": "https://example.com/fed-dovish-turn",
        "source": "Financial Times",
        "published_at": "2026-04-10T14:30:00Z",
    },
    {
        "title": "PCE Inflation Falls Below 2% in March",
        "description": "The latest core PCE inflation reading came in at 1.9%, below the Federal Reserve's 2% target for the first time since 2019. This strengthens the case for aggressive rate cuts in Q2.",
        "url": "https://example.com/pce-inflation-below-2",
        "source": "Wall Street Journal",
        "published_at": "2026-04-12T08:15:00Z",
    },
    {
        "title": "Labor Market Remains Resilient Despite Slowdown",
        "description": "Nonfarm payrolls grew at a slower but steady pace, with unemployment holding at 3.8%. The mixed data gives the Fed room to cut rates without triggering overheating concerns.",
        "url": "https://example.com/labor-market-resilient",
        "source": "Bloomberg",
        "published_at": "2026-04-08T09:00:00Z",
    },
    {
        "title": "Trump Holds Narrow Lead in Latest Polling Aggregate",
        "description": "The former president maintains a 1.8 point lead over Biden in the RealClearPolitics polling average, with 47% of likely voters favoring Trump.",
        "url": "https://example.com/trump-lead-poll",
        "source": "CNN",
        "published_at": "2026-04-14T12:00:00Z",
    },
    {
        "title": "Bitcoin Spot ETF Inflows Accelerate to $2.3 Billion Weekly",
        "description": "Cumulative AUM for US spot Bitcoin ETFs now stands at $68 billion, up from $42 billion at the start of the year. Inflows have picked up as institutional adoption continues.",
        "url": "https://example.com/bitcoin-etf-aum",
        "source": "CNBC",
        "published_at": "2026-04-11T16:45:00Z",
    },
]

# Mock AI analysis results for common questions
MOCK_AI_ANALYSIS = {
    "fed-rate-cut": {
        "core_factors": "Recent inflation below 2% target and dovish Fed commentary strongly support multiple rate cuts. Labor market softness further enables aggressive policy.",
        "p_real": 75,
        "reasoning": "Base rate: Historical data shows Fed typically cuts 25bps per meeting when inflation hits target. With inflation already below 2% and three meetings in Q2, the probability of cumulative >50bps is high (75%). Recent forward guidance from multiple Fed governors supports this outcome.",
    },
    "us-election": {
        "core_factors": "Tight polling race with Trump holding narrow lead. Economic conditions are mixed - moderate growth with low inflation favors incumbency but voter dissatisfaction remains high.",
        "p_real": 46,
        "reasoning": "Base rate from historical models: incumbent party has slight edge with growth above 1%, but Trump as challenger has momentum from recent polling. Current 48% market price is slightly above our 46% estimate, suggesting EV is negative after fees.",
    },
    "bitcoin-etf": {
        "core_factors": "Current growth trajectory would need to accelerate significantly. Current AUM is $68B with 8 months remaining - needs $32B more.",
        "p_real": 28,
        "reasoning": "Current run rate suggests about $48B additional inflows for the year, which would get close but the likelihood of crossing $100B by year-end is below 50%. The market implies 38% probability, we're at 28%, so negative EV.",
    },
}


class MockDataProvider:
    """Provides realistic mock data when MOCK_MODE is enabled"""
    
    def __init__(self):
        pass
    
    def get_market_by_query(self, query: str) -> MarketData:
        """Find matching mock market based on user query"""
        query_lower = query.lower()
        
        # Match keywords to mock markets
        if "fed" in query_lower or "rate" in query_lower or "cut" in query_lower or "inflation" in query_lower:
            data = MOCK_MARKETS["fed-rate-cut"]
        elif "trump" in query_lower or "election" in query_lower or "presidential" in query_lower:
            data = MOCK_MARKETS["us-election"]
        elif "bitcoin" in query_lower or "btc" in query_lower or "etf" in query_lower:
            data = MOCK_MARKETS["bitcoin-etf"]
        elif "china" in query_lower or "gdp" in query_lower:
            data = MOCK_MARKETS["china-gdp"]
        elif "openai" in query_lower or "agi" in query_lower:
            data = MOCK_MARKETS["openai-agi"]
        else:
            # Default to fed rate cut
            data = MOCK_MARKETS["fed-rate-cut"]
        
        implied_probability = data["current_ask_price"]
        
        return MarketData(
            question=data["question"],
            resolution_criteria=data["resolution_criteria"],
            current_ask_price=data["current_ask_price"],
            volume=data["volume"],
            platform=data["platform"],
            implied_probability=implied_probability,
        )
    
    def get_news_for_market(self, question: str) -> List[NewsArticle]:
        """Return relevant mock news based on question"""
        question_lower = question.lower()
        
        articles = []
        
        if "fed" in question_lower or "rate" in question_lower or "inflation" in question_lower:
            # Return fed-related news
            for article in MOCK_NEWS[:3]:
                articles.append(NewsArticle(**article))
        elif "election" in question_lower or "trump" in question_lower:
            articles.append(NewsArticle(**MOCK_NEWS[3]))
            articles.append(NewsArticle(**MOCK_NEWS[0]))
        elif "bitcoin" in question_lower or "etf" in question_lower:
            articles.append(NewsArticle(**MOCK_NEWS[4]))
            articles.append(NewsArticle(**MOCK_NEWS[0]))
        else:
            # Return a mix
            articles = [NewsArticle(**article) for article in MOCK_NEWS[:3]]
        
        return articles
    
    def get_ai_analysis(self, question: str, p_real_override: float = None) -> AIAnalysisResult:
        """Return mock AI analysis"""
        question_lower = question.lower()
        
        if "fed" in question_lower or "rate" in question_lower:
            data = MOCK_AI_ANALYSIS["fed-rate-cut"]
        elif "trump" in question_lower or "election" in question_lower:
            data = MOCK_AI_ANALYSIS["us-election"]
        elif "bitcoin" in question_lower or "etf" in question_lower:
            data = MOCK_AI_ANALYSIS["bitcoin-etf"]
        else:
            data = MOCK_AI_ANALYSIS["fed-rate-cut"]
        
        p_real = p_real_override if p_real_override is not None else data["p_real"]
        
        return AIAnalysisResult(
            core_factors=data["core_factors"],
            p_real=p_real,
            reasoning=data["reasoning"],
        )
    
    def generate_mock_report(self, query: str) -> Tuple[MarketData, List[NewsArticle], AIAnalysisResult]:
        """Generate a complete mock report from user query"""
        market = self.get_market_by_query(query)
        news = self.get_news_for_market(market.question)
        analysis = self.get_ai_analysis(market.question)
        return market, news, analysis
