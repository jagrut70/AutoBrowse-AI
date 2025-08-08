"""
Test module for browser agent functionality.
"""

import os
import sys
import asyncio
from unittest.mock import Mock, patch, AsyncMock

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.browser_agent import BrowserAgent, FlightSearchAgent
from utils.config import config


async def test_browser_agent_initialization():
    """Test browser agent initialization."""
    print("🧪 Testing browser agent initialization...")
    
    try:
        agent = BrowserAgent(headless=True)
        
        # Check if agent was created successfully
        assert agent is not None, "Agent should not be None"
        assert hasattr(agent, 'llm'), "Agent should have LLM"
        assert hasattr(agent, 'browser'), "Agent should have browser"
        assert hasattr(agent, 'browser_config'), "Agent should have browser config"
        
        print("✅ Browser agent initialization test passed")
        return True
        
    except Exception as e:
        print(f"❌ Browser agent initialization test failed: {e}")
        return False


async def test_flight_search_agent_initialization():
    """Test flight search agent initialization."""
    print("🧪 Testing flight search agent initialization...")
    
    try:
        agent = FlightSearchAgent(headless=True)
        
        # Check if agent was created successfully
        assert agent is not None, "Agent should not be None"
        assert hasattr(agent, 'search_results'), "Agent should have search_results"
        assert isinstance(agent.search_results, list), "search_results should be a list"
        
        print("✅ Flight search agent initialization test passed")
        return True
        
    except Exception as e:
        print(f"❌ Flight search agent initialization test failed: {e}")
        return False


async def test_agent_session_context_manager():
    """Test agent session context manager."""
    print("🧪 Testing agent session context manager...")
    
    try:
        async with BrowserAgent(headless=True).session() as agent:
            # Check if agent is accessible within context
            assert agent is not None, "Agent should be accessible in context"
            assert hasattr(agent, 'execute_task'), "Agent should have execute_task method"
        
        print("✅ Agent session context manager test passed")
        return True
        
    except Exception as e:
        print(f"❌ Agent session context manager test failed: {e}")
        return False


@patch('core.browser_agent.Agent')
async def test_create_agent(mock_agent_class):
    """Test agent creation with mocked dependencies."""
    print("🧪 Testing agent creation...")
    
    try:
        # Mock the Agent class
        mock_agent = AsyncMock()
        mock_agent_class.return_value = mock_agent
        
        agent = BrowserAgent(headless=True)
        task = "Test task for browser automation"
        
        # Test agent creation
        result = await agent.create_agent(task)
        
        # Verify agent was created with correct parameters
        mock_agent_class.assert_called_once()
        assert result == mock_agent
        
        print("✅ Agent creation test passed")
        return True
        
    except Exception as e:
        print(f"❌ Agent creation test failed: {e}")
        return False


@patch('core.browser_agent.Agent')
async def test_execute_task(mock_agent_class):
    """Test task execution with mocked dependencies."""
    print("🧪 Testing task execution...")
    
    try:
        # Mock the Agent class
        mock_agent = AsyncMock()
        mock_agent.run = AsyncMock()
        mock_agent_class.return_value = mock_agent
        
        agent = BrowserAgent(headless=True)
        task = "Test task for browser automation"
        
        # Test task execution
        result = await agent.execute_task(task)
        
        # Verify task was executed
        assert result is True, "Task execution should return True on success"
        mock_agent.run.assert_called_once()
        
        print("✅ Task execution test passed")
        return True
        
    except Exception as e:
        print(f"❌ Task execution test failed: {e}")
        return False


async def test_flight_search_methods():
    """Test flight search methods."""
    print("🧪 Testing flight search methods...")
    
    try:
        agent = FlightSearchAgent(headless=True)
        
        # Test search_flights method
        from_city = "New York"
        to_city = "London"
        date = "2025-01-15"
        budget = 500
        airlines = ["American Airlines", "Delta"]
        
        # This should not raise an exception
        # Note: We're not actually executing the search, just testing the method signature
        assert hasattr(agent, 'search_flights'), "Agent should have search_flights method"
        assert hasattr(agent, 'search_multiple_sites'), "Agent should have search_multiple_sites method"
        
        print("✅ Flight search methods test passed")
        return True
        
    except Exception as e:
        print(f"❌ Flight search methods test failed: {e}")
        return False


async def test_agent_cleanup():
    """Test agent cleanup functionality."""
    print("🧪 Testing agent cleanup...")
    
    try:
        agent = BrowserAgent(headless=True)
        
        # Test close method
        await agent.close()
        
        # Should not raise an exception
        print("✅ Agent cleanup test passed")
        return True
        
    except Exception as e:
        print(f"❌ Agent cleanup test failed: {e}")
        return False


async def run_all_browser_tests():
    """Run all browser agent tests."""
    print("🚀 Starting Browser Agent Test Suite")
    print("=" * 50)
    
    tests = [
        ("Browser Agent Initialization", test_browser_agent_initialization),
        ("Flight Search Agent Initialization", test_flight_search_agent_initialization),
        ("Session Context Manager", test_agent_session_context_manager),
        ("Agent Creation", test_create_agent),
        ("Task Execution", test_execute_task),
        ("Flight Search Methods", test_flight_search_methods),
        ("Agent Cleanup", test_agent_cleanup),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} test...")
        try:
            if await test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Browser Agent Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All browser agent tests passed!")
        return True
    else:
        print("⚠️ Some browser agent tests failed.")
        return False


if __name__ == "__main__":
    success = asyncio.run(run_all_browser_tests())
    sys.exit(0 if success else 1)
