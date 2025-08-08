"""
Configuration management for AutoBrowse AI.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for AutoBrowse AI."""
    
    def __init__(self):
        self.openai_api_key = self._get_required_env("OPENAI_API_KEY")
        self.log_level = self._get_env("LOG_LEVEL", "INFO")
        self.headless_mode = self._get_env("HEADLESS_MODE", "false").lower() == "true"
        self.recording_duration = int(self._get_env("RECORDING_DURATION", "6"))
        self.sample_rate = int(self._get_env("SAMPLE_RATE", "44100"))
        self.model_name = self._get_env("OPENAI_MODEL", "gpt-4o")
        self.temperature = float(self._get_env("TEMPERATURE", "0.2"))
    
    def _get_required_env(self, key: str) -> str:
        """Get a required environment variable."""
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Missing required environment variable: {key}")
        return value
    
    def _get_env(self, key: str, default: str) -> str:
        """Get an environment variable with a default value."""
        return os.getenv(key, default)
    
    @property
    def is_headless(self) -> bool:
        """Check if browser should run in headless mode."""
        return self.headless_mode
    
    @property
    def openai_config(self) -> dict:
        """Get OpenAI configuration."""
        return {
            "api_key": self.openai_api_key,
            "model": self.model_name,
            "temperature": self.temperature
        }


# Global configuration instance
config = Config()
