#!/usr/bin/env python3
"""
AutoBrowse AI - Main Entry Point
Intelligent browser automation system powered by AI.
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.voice_controller import main as voice_main
from src.flight_search import main as flight_main


def show_help():
    """Display help information."""
    print("""
🚀 AutoBrowse AI - Intelligent Browser Automation

Usage:
  python main.py voice [mode]     - Run voice-controlled browser automation
  python main.py flight [command] - Run programmatic flight search
  python main.py test             - Run test suite
  python main.py help             - Show this help

Voice Modes:
  single       - Single voice command (default)
  interactive  - Interactive mode with multiple commands
  demo         - Demo mode with predefined tasks

Flight Commands:
  demo         - Run demo flight searches
  search       - Search for specific flights

Examples:
  python main.py voice interactive
  python main.py voice demo
  python main.py flight demo
  python main.py flight search "New York" "London" "next weekend" 500

For more information, see README.md
""")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        show_help()
        return
    
    command = sys.argv[1].lower()
    
    if command == "help":
        show_help()
    elif command == "voice":
        # Remove 'voice' from argv and pass to voice controller
        sys.argv.pop(1)
        asyncio.run(voice_main())
    elif command == "flight":
        # Remove 'flight' from argv and pass to flight search
        sys.argv.pop(1)
        asyncio.run(flight_main())
    elif command == "test":
        print("🧪 Running test suite...")
        import subprocess
        result = subprocess.run([sys.executable, "tests/test_openai.py"])
        if result.returncode == 0:
            print("✅ Tests completed successfully!")
        else:
            print("❌ Some tests failed")
    else:
        print(f"❌ Unknown command: {command}")
        show_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
