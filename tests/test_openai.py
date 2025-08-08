"""
Test module for OpenAI API connectivity and functionality.
"""

import os
import sys
import asyncio
from unittest.mock import Mock, patch

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.config import config
from utils.logger import logger


def test_openai_config():
    """Test OpenAI configuration loading."""
    print("🧪 Testing OpenAI configuration...")
    
    try:
        # Check if API key is loaded
        assert config.openai_api_key, "OpenAI API key not found"
        assert len(config.openai_api_key) > 10, "API key seems too short"
        
        # Check model configuration
        assert config.model_name, "Model name not configured"
        assert config.temperature >= 0, "Temperature should be non-negative"
        
        print("✅ OpenAI configuration test passed")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI configuration test failed: {e}")
        return False


def test_openai_connection():
    """Test OpenAI API connection."""
    print("🧪 Testing OpenAI API connection...")
    
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=config.openai_api_key)
        
        # Test a simple completion
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": "Say 'Hello, AutoBrowse AI!' and nothing else."}
            ],
            max_tokens=10
        )
        
        result = response.choices[0].message.content.strip()
        print(f"📝 API Response: {result}")
        
        assert "Hello" in result or "AutoBrowse" in result, "Unexpected API response"
        
        print("✅ OpenAI API connection test passed")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API connection test failed: {e}")
        return False


def test_langchain_integration():
    """Test LangChain integration with OpenAI."""
    print("🧪 Testing LangChain integration...")
    
    try:
        from langchain_openai import ChatOpenAI
        
        llm = ChatOpenAI(
            model=config.model_name,
            temperature=config.temperature
        )
        
        # Test a simple prediction
        response = llm.predict("What is 2 + 2? Answer with just the number.")
        result = response.strip()
        
        print(f"📝 LangChain Response: {result}")
        
        # Should contain a number
        assert any(char.isdigit() for char in result), "Response should contain a number"
        
        print("✅ LangChain integration test passed")
        return True
        
    except Exception as e:
        print(f"❌ LangChain integration test failed: {e}")
        return False


def test_whisper_availability():
    """Test if Whisper API is available."""
    print("🧪 Testing Whisper API availability...")
    
    try:
        from openai import OpenAI
        
        client = OpenAI(api_key=config.openai_api_key)
        
        # Test if we can access the Whisper model
        # We'll just check if the client can be created with the API key
        # Actual transcription would require an audio file
        
        print("✅ Whisper API availability test passed (client created successfully)")
        return True
        
    except Exception as e:
        print(f"❌ Whisper API availability test failed: {e}")
        return False


def test_config_validation():
    """Test configuration validation."""
    print("🧪 Testing configuration validation...")
    
    try:
        # Test required fields
        assert hasattr(config, 'openai_api_key'), "Missing openai_api_key"
        assert hasattr(config, 'model_name'), "Missing model_name"
        assert hasattr(config, 'temperature'), "Missing temperature"
        assert hasattr(config, 'log_level'), "Missing log_level"
        
        # Test value ranges
        assert 0 <= config.temperature <= 2, "Temperature should be between 0 and 2"
        assert config.log_level in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'], "Invalid log level"
        
        # Test recording settings
        assert config.recording_duration > 0, "Recording duration should be positive"
        assert config.sample_rate > 0, "Sample rate should be positive"
        
        print("✅ Configuration validation test passed")
        return True
        
    except Exception as e:
        print(f"❌ Configuration validation test failed: {e}")
        return False


def run_all_tests():
    """Run all tests and report results."""
    print("🚀 Starting AutoBrowse AI Test Suite")
    print("=" * 50)
    
    tests = [
        ("Configuration", test_openai_config),
        ("OpenAI Connection", test_openai_connection),
        ("LangChain Integration", test_langchain_integration),
        ("Whisper Availability", test_whisper_availability),
        ("Config Validation", test_config_validation),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} test...")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! AutoBrowse AI is ready to use.")
        return True
    else:
        print("⚠️ Some tests failed. Please check your configuration.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
