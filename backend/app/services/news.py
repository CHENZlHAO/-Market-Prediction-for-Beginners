"""
News Aggregation Service - GNews API Integration

Fetches recent news articles related to the prediction market question.
"""
import httpx
from datetime import datetime, timedelta
from typing import List, Optional
from app.models.schemas import NewsArticle
from app.core.config import settings


class GNewsClient:
    """Client for GNews API - aggregates recent news"""
    
    BASE_URL = "https://gnews.io/api/v4/search"
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.gnews_api_key
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def search_news(
        self,
        query: str,
        hours_back: int = None,
        max_articles: int = None
    ) -> List[NewsArticle]:
        """Search for recent news matching the query"""
        if not self.api_key:
            return []
        
        hours_back = hours_back or settings.news_window_hours
        max_articles = max_articles or settings.max_news_articles
        
        # Calculate from date
        from_date = datetime.utcnow() - timedelta(hours=hours_back)
        from_timestamp = int(from_date.timestamp())
        
        # Build query keywords - extract key phrases
        keywords = self._build_search_query(query)
        
        try:
            params = {
                "q": keywords,
                "token": self.api_key,
                "from": from_timestamp,
                "lang": "en",
                "max": max_articles,
                "sortby": "publishedAt",
            }
            
            response = await self.client.get(self.BASE_URL, params=params)
            response.raise_for_status()
            data = response.json()
            
            articles = []
            for article in data.get("articles", []):
                articles.append(NewsArticle(
                    title=article.get("title", ""),
                    description=article.get("description", ""),
                    url=article.get("url", ""),
                    source=article.get("source", {}).get("name", "Unknown"),
                    published_at=article.get("publishedAt", ""),
                ))
            
            return articles
            
        except Exception as e:
            print(f"Error fetching news from GNews: {e}")
            return []
    
    def _build_search_query(self, question: str) -> str:
        """
        Build a boolean search query from the user's question
        GNews supports AND/OR boolean syntax
        """
        # Extract keywords by removing common stop words
        stop_words = {
            "will", "the", "is", "in", "on", "at", "to", "for", "of", "and",
            "a", "an", "by", "that", "this", "be", "are", "was", "were",
            "does", "do", "what", "when", "where", "who", "why", "how"
        }
        
        words = question.lower().split()
        keywords = [w.strip("?.,") for w in words if w.strip("?.,") not in stop_words]
        
        # Build AND query with OR for multi-word terms
        if len(keywords) > 3:
            # Take top 4 keywords to keep query focused
            keywords = keywords[:4]
        
        return " OR ".join(keywords)
    
    def deduplicate_and_summarize(self, articles: List[NewsArticle]) -> str:
        """
        Deduplicate articles and create a condensed text summary
        for feeding to the AI model
        """
        if not articles:
            return "No recent news articles found for this topic."
        
        summary_parts = []
        seen_titles = set()
        
        for i, article in enumerate(articles):
            # Simple deduplication by title
            if article.title.lower() in seen_titles:
                continue
            seen_titles.add(article.title.lower())
            
            # Build condensed entry
            description = article.description or ""
            if len(description) > 200:
                description = description[:197] + "..."
            
            entry = (
                f"[{i+1}] {article.title}\n"
                f"Source: {article.source} | Date: {article.published_at[:10]}\n"
                f"Summary: {description}\n"
            )
            summary_parts.append(entry)
        
        return "\n".join(summary_parts)
    
    async def close(self):
        await self.client.aclose()


class MockGNewsClient:
    """Mock GNews client for MOCK_MODE"""
    
    MOCK_ARTICLES = [
        {
            "title": "Fed Signals Dovish Turn as Inflation Continues Cool",
            "description": "Federal Reserve officials indicated they are prepared to begin cutting interest rates in the coming months if inflation continues to approach the 2% target.",
            "url": "https://example.com/fed-dovish",
            "source": "Financial Times",
            "published_at": "2026-04-12T08:15:00Z",
        },
        {
            "title": "Core PCE Falls Below 2% for First Time Since 2019",
            "description": "The latest Personal Consumption Expenditures inflation reading came in at 1.9%, giving the Fed room to cut rates aggressively.",
            "url": "https://example.com/pce-below-2",
            "source": "Wall Street Journal",
            "published_at": "2026-04-11T14:30:00Z",
        },
        {
            "title": "Labor Market Shows Gradual Cooling",
            "description": "Nonfarm payroll growth slowed to 128k in March, unemployment edged up to 3.8%. The soft landing appears to be intact.",
            "url": "https://example.com/labor-cooling",
            "source": "Bloomberg",
            "published_at": "2026-04-08T09:00:00Z",
        },
    ]
    
    async def search_news(
        self,
        query: str,
        hours_back: int = None,
        max_articles: int = None
    ) -> List[NewsArticle]:
        """Return mock news articles"""
        return [NewsArticle(**article) for article in self.MOCK_ARTICLES]
    
    def deduplicate_and_summarize(self, articles: List[NewsArticle]) -> str:
        """Create summary from mock articles"""
        summary_parts = []
        for i, article in enumerate(articles):
            description = article.description or ""
            entry = (
                f"[{i+1}] {article.title}\n"
                f"Source: {article.source} | Date: {article.published_at[:10]}\n"
                f"Summary: {description}\n"
            )
            summary_parts.append(entry)
        return "\n".join(summary_parts)
