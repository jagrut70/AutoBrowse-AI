"""
Browser automation agent for AutoBrowse AI.
Handles web interactions and task execution.
"""

import asyncio
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager

from langchain_openai import ChatOpenAI
from browser_use import Agent, Browser, BrowserConfig

from ..utils.config import config
from ..utils.logger import logger


class BrowserAgent:
    """AI-powered browser automation agent."""
    
    def __init__(self, headless: Optional[bool] = None):
        """
        Initialize the browser agent.
        
        Args:
            headless: Whether to run browser in headless mode (default from config)
        """
        if headless is None:
            headless = config.is_headless
        
        self.llm = ChatOpenAI(
            model=config.model_name,
            temperature=config.temperature
        )
        
        self.browser_config = BrowserConfig(headless=headless)
        self.browser = Browser(config=self.browser_config)
        self.agent: Optional[Agent] = None
        
        logger.info(f"🚀 Browser agent initialized (headless: {headless})")
    
    async def create_agent(self, task: str) -> Agent:
        """
        Create a new browser agent with the given task.
        
        Args:
            task: The task to execute
        
        Returns:
            Configured agent instance
        """
        try:
            logger.info(f"🤖 Creating browser agent with task: {task[:100]}...")
            
            self.agent = Agent(
                task=task,
                llm=self.llm,
                browser=self.browser
            )
            
            logger.info("✅ Browser agent created successfully")
            return self.agent
            
        except Exception as e:
            logger.error(f"❌ Failed to create browser agent: {e}")
            raise RuntimeError(f"Agent creation failed: {e}")
    
    async def execute_task(self, task: str) -> bool:
        """
        Execute a browser automation task.
        
        Args:
            task: The task to execute
        
        Returns:
            True if task executed successfully, False otherwise
        """
        try:
            logger.info("🎯 Starting task execution...")
            
            # Create agent
            agent = await self.create_agent(task)
            
            # Execute task
            logger.info("🔄 Running browser automation...")
            await agent.run()
            
            logger.info("✅ Task executed successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Task execution failed: {e}")
            return False
    
    async def search_flights(self, 
                           from_city: str, 
                           to_city: str, 
                           date: str,
                           budget: Optional[float] = None,
                           airlines: Optional[List[str]] = None) -> bool:
        """
        Search for flights with specific criteria.
        
        Args:
            from_city: Departure city
            to_city: Destination city
            date: Travel date
            budget: Maximum budget (optional)
            airlines: Preferred airlines (optional)
        
        Returns:
            True if search completed successfully
        """
        try:
            # Build search criteria
            criteria = []
            if budget:
                criteria.append(f"max budget: ${budget}")
            if airlines:
                criteria.append(f"preferred airlines: {', '.join(airlines)}")
            
            criteria_text = f" ({', '.join(criteria)})" if criteria else ""
            
            task = f"""
Search for flights from {from_city} to {to_city} on {date}{criteria_text}.

Steps:
1. Go to Google Flights (https://www.google.com/travel/flights)
2. Enter departure city: {from_city}
3. Enter destination city: {to_city}
4. Select date: {date}
5. Click search
6. Extract top 3 flight options with:
   - Airline name
   - Flight number
   - Price
   - Departure/arrival times
   - Number of stops
   - Duration
7. If budget specified, filter results accordingly
8. If airlines specified, prioritize those airlines
"""
            
            return await self.execute_task(task)
            
        except Exception as e:
            logger.error(f"❌ Flight search failed: {e}")
            return False
    
    async def close(self):
        """Close the browser and cleanup resources."""
        try:
            if self.agent:
                # Browser cleanup is handled by the agent
                pass
            
            logger.info("🔒 Browser agent closed")
            
        except Exception as e:
            logger.warning(f"⚠️ Error during browser cleanup: {e}")
    
    @asynccontextmanager
    async def session(self):
        """Context manager for browser agent sessions."""
        try:
            yield self
        finally:
            await self.close()


class FlightSearchAgent(BrowserAgent):
    """Specialized agent for flight search operations."""
    
    def __init__(self, headless: Optional[bool] = None):
        """Initialize the flight search agent."""
        super().__init__(headless)
        self.search_results = []
    
    async def search_multiple_sites(self, 
                                  from_city: str, 
                                  to_city: str, 
                                  date: str,
                                  sites: List[str] = None) -> Dict[str, Any]:
        """
        Search for flights across multiple websites.
        
        Args:
            from_city: Departure city
            to_city: Destination city
            date: Travel date
            sites: List of websites to search (default: major travel sites)
        
        Returns:
            Dictionary with search results from each site
        """
        if sites is None:
            sites = [
                "https://www.google.com/travel/flights",
                "https://www.kayak.com/flights",
                "https://www.skyscanner.com/flights"
            ]
        
        results = {}
        
        for site in sites:
            try:
                logger.info(f"🔍 Searching {site}...")
                
                task = f"""
Search for flights from {from_city} to {to_city} on {date} at {site}.

Steps:
1. Navigate to {site}
2. Enter departure: {from_city}
3. Enter destination: {to_city}
4. Select date: {date}
5. Search for flights
6. Extract top 3 results with pricing and details
"""
                
                success = await self.execute_task(task)
                results[site] = {
                    "success": success,
                    "timestamp": asyncio.get_event_loop().time()
                }
                
            except Exception as e:
                logger.error(f"❌ Search failed for {site}: {e}")
                results[site] = {
                    "success": False,
                    "error": str(e),
                    "timestamp": asyncio.get_event_loop().time()
                }
        
        return results
