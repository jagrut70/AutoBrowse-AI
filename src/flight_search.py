"""
Programmatic flight search for AutoBrowse AI.
Non-voice interface for flight search automation.
"""

import asyncio
import sys
from typing import Optional, List, Dict, Any

from .core.browser_agent import FlightSearchAgent
from .core.flight_parser import FlightParser, FlightInfo
from .utils.logger import logger
from .utils.config import config


class FlightSearchController:
    """Controller for programmatic flight search."""
    
    def __init__(self):
        """Initialize the flight search controller."""
        self.agent = FlightSearchAgent()
        self.parser = FlightParser()
        
        logger.info("✈️ Flight search controller initialized")
    
    async def search_flights(self,
                           from_city: str,
                           to_city: str,
                           date: str,
                           budget: Optional[float] = None,
                           airlines: Optional[List[str]] = None,
                           max_stops: Optional[int] = None) -> List[FlightInfo]:
        """
        Search for flights with specified criteria.
        
        Args:
            from_city: Departure city
            to_city: Destination city
            date: Travel date
            budget: Maximum budget
            airlines: Preferred airlines
            max_stops: Maximum number of stops
        
        Returns:
            List of matching flights
        """
        try:
            logger.info(f"🔍 Searching flights: {from_city} → {to_city} on {date}")
            
            # Build search criteria
            criteria = []
            if budget:
                criteria.append(f"Budget: ${budget}")
            if airlines:
                criteria.append(f"Airlines: {', '.join(airlines)}")
            if max_stops is not None:
                criteria.append(f"Max stops: {max_stops}")
            
            if criteria:
                logger.info(f"📋 Search criteria: {', '.join(criteria)}")
            
            # Execute search
            success = await self.agent.search_flights(
                from_city=from_city,
                to_city=to_city,
                date=date,
                budget=budget,
                airlines=airlines
            )
            
            if not success:
                logger.error("❌ Flight search failed")
                return []
            
            # For now, return empty list since we don't have actual flight data
            # In a real implementation, you'd extract flight data from the browser
            logger.info("✅ Flight search completed")
            return []
            
        except Exception as e:
            logger.error(f"❌ Flight search error: {e}")
            return []
    
    async def search_multiple_sites(self,
                                  from_city: str,
                                  to_city: str,
                                  date: str,
                                  sites: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Search for flights across multiple websites.
        
        Args:
            from_city: Departure city
            to_city: Destination city
            date: Travel date
            sites: List of websites to search
        
        Returns:
            Dictionary with results from each site
        """
        try:
            logger.info(f"🌐 Multi-site search: {from_city} → {to_city} on {date}")
            
            results = await self.agent.search_multiple_sites(
                from_city=from_city,
                to_city=to_city,
                date=date,
                sites=sites
            )
            
            logger.info(f"✅ Multi-site search completed. Results from {len(results)} sites")
            return results
            
        except Exception as e:
            logger.error(f"❌ Multi-site search error: {e}")
            return {}
    
    async def demo_search(self):
        """Run a demo flight search."""
        logger.info("🎬 Running demo flight search...")
        
        demo_searches = [
            {
                "from_city": "New York",
                "to_city": "London",
                "date": "next weekend",
                "budget": 800
            },
            {
                "from_city": "Los Angeles",
                "to_city": "Tokyo",
                "date": "next month",
                "airlines": ["American Airlines", "Delta"]
            },
            {
                "from_city": "Chicago",
                "to_city": "Paris",
                "date": "summer",
                "max_stops": 1
            }
        ]
        
        print("\n🎬 Demo Flight Search")
        print("=" * 50)
        
        for i, search in enumerate(demo_searches, 1):
            try:
                print(f"\n🎯 Demo Search {i}:")
                print(f"   From: {search['from_city']}")
                print(f"   To: {search['to_city']}")
                print(f"   Date: {search['date']}")
                
                if 'budget' in search:
                    print(f"   Budget: ${search['budget']}")
                if 'airlines' in search:
                    print(f"   Airlines: {', '.join(search['airlines'])}")
                if 'max_stops' in search:
                    print(f"   Max stops: {search['max_stops']}")
                
                # Execute search
                flights = await self.search_flights(**search)
                
                if flights:
                    print(f"   ✅ Found {len(flights)} flights")
                    for flight in flights[:3]:  # Show top 3
                        print(f"      - {flight.airline}: ${flight.price}")
                else:
                    print("   ⚠️ No flights found")
                
                # Wait between searches
                if i < len(demo_searches):
                    print("   ⏳ Waiting 2 seconds...")
                    await asyncio.sleep(2)
                
            except Exception as e:
                logger.error(f"❌ Demo search {i} failed: {e}")
                print(f"   ❌ Error: {e}")
        
        print("\n🎬 Demo completed!")
    
    async def close(self):
        """Close the controller and cleanup resources."""
        try:
            await self.agent.close()
            logger.info("🔒 Flight search controller closed")
        except Exception as e:
            logger.warning(f"⚠️ Error during cleanup: {e}")


async def main():
    """Main entry point for flight search."""
    try:
        # Check configuration
        if not config.openai_api_key:
            print("❌ Error: OPENAI_API_KEY not found in environment variables")
            print("Please set your OpenAI API key in the .env file")
            sys.exit(1)
        
        controller = FlightSearchController()
        
        # Parse command line arguments
        if len(sys.argv) > 1:
            command = sys.argv[1].lower()
            
            if command == "demo":
                await controller.demo_search()
            elif command == "search" and len(sys.argv) >= 5:
                # Format: python flight_search.py search "from" "to" "date" [budget] [airlines]
                from_city = sys.argv[2]
                to_city = sys.argv[3]
                date = sys.argv[4]
                
                budget = None
                airlines = None
                
                if len(sys.argv) > 5:
                    try:
                        budget = float(sys.argv[5])
                    except ValueError:
                        pass
                
                if len(sys.argv) > 6:
                    airlines = sys.argv[6].split(',')
                
                flights = await controller.search_flights(
                    from_city=from_city,
                    to_city=to_city,
                    date=date,
                    budget=budget,
                    airlines=airlines
                )
                
                if flights:
                    print(f"\n✅ Found {len(flights)} flights:")
                    for flight in flights:
                        print(f"   {flight.airline}: ${flight.price}")
                else:
                    print("❌ No flights found")
                    
            else:
                print("❌ Invalid command")
                print("Usage:")
                print("  python flight_search.py demo")
                print("  python flight_search.py search \"from\" \"to\" \"date\" [budget] [airlines]")
                sys.exit(1)
        else:
            # Default to demo
            await controller.demo_search()
            
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
    finally:
        if 'controller' in locals():
            await controller.close()


if __name__ == "__main__":
    asyncio.run(main())
