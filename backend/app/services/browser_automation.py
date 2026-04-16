"""
Browser Automation Service - Playwright

Automates browser interaction with existing ChatGPT/Claude web interfaces
to extract AI probability estimates when direct API keys are not available.

Reuses user's existing subscription - no new API key required.
"""
import re
import asyncio
from typing import Optional, Tuple
from playwright.async_api import async_playwright, Browser, Page
from app.core.config import settings


class BrowserAutomation:
    """
    Playwright browser automation for extracting AI probability estimates
    from existing ChatGPT/Claude web sessions
    """
    
    def __init__(
        self,
        user_data_dir: str = None,
        headless: bool = False,
    ):
        self.user_data_dir = user_data_dir or settings.playwright_user_data_dir
        self.headless = headless
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
    
    async def start(self):
        """Start browser with persistent user data to preserve session"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch_persistent_context(
            user_data_dir=self.user_data_dir,
            headless=self.headless,
            default_viewport=None,  # Full viewport
            args=["--start-maximized"],
        )
        self.page = self.browser.pages[0] if self.browser.pages else await self.browser.new_page()
    
    async def stop(self):
        """Close browser and cleanup"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def get_chatgpt_probability(
        self,
        question: str,
        news_summary: str = "",
        timeout_seconds: int = 120
    ) -> Tuple[Optional[float], Optional[str]]:
        """
        Navigate to ChatGPT web, submit question with news context,
        extract probability estimate from response
        """
        if not self.browser:
            await self.start()
        
        try:
            await self.page.goto("https://chat.openai.com/", wait_until="networkidle")
            await asyncio.sleep(3)  # Wait for JS to load
            
            # Find and click the textarea
            textarea = self.page.locator("textarea[placeholder*='Message']")
            await textarea.wait_for(state="visible", timeout=30000)
            
            # Build the prompt
            prompt = self._build_ai_prompt(question, news_summary)
            await textarea.fill(prompt)
            await self.page.keyboard.press("Enter")
            
            # Wait for response to complete
            await self._wait_for_response_completion(timeout_seconds)
            await asyncio.sleep(5)  # Extra wait for final rendering
            
            # Extract last response
            response_text = await self._extract_last_response()
            if not response_text:
                return None, "Could not extract response from ChatGPT"
            
            # Parse probability from response
            probability = self._extract_probability(response_text)
            return probability, response_text
            
        except Exception as e:
            return None, f"Error during ChatGPT automation: {str(e)}"
    
    async def get_claude_probability(
        self,
        question: str,
        news_summary: str = "",
        timeout_seconds: int = 120
    ) -> Tuple[Optional[float], Optional[str]]:
        """
        Navigate to Claude.ai web, submit question with news context,
        extract probability estimate from response
        """
        if not self.browser:
            await self.start()
        
        try:
            await self.page.goto("https://claude.ai/", wait_until="networkidle")
            await asyncio.sleep(3)
            
            # Find textarea
            textarea = self.page.locator("div[contenteditable='true']")
            await textarea.wait_for(state="visible", timeout=30000)
            
            prompt = self._build_ai_prompt(question, news_summary)
            await textarea.fill(prompt)
            await self.page.keyboard.press("Enter")
            
            await self._wait_for_response_completion(timeout_seconds)
            await asyncio.sleep(5)
            
            response_text = await self._extract_last_claude_response()
            if not response_text:
                return None, "Could not extract response from Claude"
            
            probability = self._extract_probability(response_text)
            return probability, response_text
            
        except Exception as e:
            return None, f"Error during Claude automation: {str(e)}"
    
    def _build_ai_prompt(self, question: str, news_summary: str) -> str:
        """Build the prompt asking for probability estimate"""
        base = (
            f"I want you to estimate the real-world probability that the following statement is true:\n\n"
            f"QUESTION: {question}\n\n"
        )
        
        if news_summary:
            base += (
                f"Here are recent news articles about this topic for context:\n"
                f"---\n"
                f"{news_summary}\n"
                f"---\n\n"
            )
        
        base += (
            f"Please give me your best estimate of the probability (0-100%) that this outcome will happen. "
            f"At the end of your answer, please put your final probability estimate in this exact format:\n"
            f"PROBABILITY: XX%\n"
            f"where XX is your percentage between 0 and 100.\n"
        )
        
        return base
    
    async def _wait_for_response_completion(self, timeout_seconds: int):
        """Wait until the AI stops generating response"""
        # ChatGPT shows "Stop generating" button while generating
        # When done, shows the "Copy" button
        # Claude shows a glowing indicator while generating
        start_time = asyncio.get_event_loop().time()
        
        while asyncio.get_event_loop().time() - start_time < timeout_seconds:
            # Check if we can find a "Stop" button - if not, generation is done
            stop_buttons = await self.page.locator("button:has-text('Stop')").count()
            if stop_buttons == 0:
                await asyncio.sleep(2)  # Extra confirm
                stop_buttons_after = await self.page.locator("button:has-text('Stop')").count()
                if stop_buttons_after == 0:
                    return
            await asyncio.sleep(2)
        
        raise TimeoutError("Response generation took too long")
    
    async def _extract_last_response(self) -> Optional[str]:
        """Extract the last message from ChatGPT web interface"""
        # ChatGPT puts assistant messages in divs with data-message-author-role="assistant"
        messages = await self.page.locator("div[data-message-author-role='assistant']").all()
        if not messages:
            # Fallback selector
            messages = await self.page.locator(".markdown").all()
        if not messages:
            return None
        last = messages[-1]
        return await last.inner_text()
    
    async def _extract_last_claude_response(self) -> Optional[str]:
        """Extract last response from Claude.ai web interface"""
        # Claude puts assistant messages in specific containers
        messages = await self.page.locator(".claude-response-content").all()
        if not messages:
            messages = await self.page.locator(".prose").all()
        if not messages:
            return None
        last = messages[-1]
        return await last.inner_text()
    
    def _extract_probability(self, text: str) -> Optional[float]:
        """
        Extract probability from AI response using regex patterns
        Matches formats like: PROBABILITY: 65%, 65%, 65, 0.65
        """
        patterns = [
            r"PROBABILITY:\s*(\d+(?:\.\d+)?)\s*%",
            r"probability[:\s]+(\d+(?:\.\d+)?)\s*%",
            r"estimate[:\s]+(\d+(?:\.\d+)?)\s*%",
            r"(\d+(?:\.\d+)?)\s*percent",
            r"(\d+(?:\.\d+)?)\s*%",
        ]
        
        for pattern in patterns:
            matches = re.search(pattern, text, re.IGNORECASE)
            if matches:
                pct = float(matches.group(1))
                if 0 <= pct <= 100:
                    return pct / 100.0  # Normalize to 0-1
        
        # Try to find decimal 0.XX format
        decimal_patterns = [
            r"PROBABILITY:\s*(0\.\d+)",
            r"probability.*?(0\.\d+)",
        ]
        for pattern in decimal_patterns:
            matches = re.search(pattern, text, re.IGNORECASE)
            if matches:
                dec = float(matches.group(1))
                if 0 <= dec <= 1:
                    return dec
        
        return None


class MockBrowserAutomation:
    """Mock browser automation for MOCK_MODE"""
    
    async def start(self):
        pass
    
    async def stop(self):
        pass
    
    async def get_chatgpt_probability(
        self,
        question: str,
        news_summary: str = "",
        timeout_seconds: int = 120
    ) -> Tuple[Optional[float], Optional[str]]:
        mock_probability = 0.58
        mock_response = (
            f"Based on the recent news articles provided, the economic data suggests "
            f"there's a reasonably high likelihood that the Fed will cut rates by more "
            f"than 50 bps in Q2 2026. Inflation is falling faster than expected and "
            f"labor market cooling gives the Fed room to act aggressively.\n\n"
            f"PROBABILITY: {int(mock_probability * 100)}%\n"
        )
        return mock_probability, mock_response
    
    async def get_claude_probability(
        self,
        question: str,
        news_summary: str = "",
        timeout_seconds: int = 120
    ) -> Tuple[Optional[float], Optional[str]]:
        return await self.get_chatgpt_probability(question, news_summary, timeout_seconds)
