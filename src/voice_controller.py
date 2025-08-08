"""
Voice controller for AutoBrowse AI.
Main entry point for voice-controlled browser automation.
"""

import asyncio
import sys
from typing import Optional

from .core.voice_processor import VoiceProcessor
from .core.browser_agent import BrowserAgent
from .utils.logger import logger
from .utils.config import config


class VoiceController:
    """Main controller for voice-controlled browser automation."""
    
    def __init__(self):
        """Initialize the voice controller."""
        self.voice_processor = VoiceProcessor()
        self.browser_agent: Optional[BrowserAgent] = None
        
        logger.info("🎙️ Voice controller initialized")
    
    async def run_voice_session(self) -> bool:
        """
        Run a complete voice-controlled session.
        
        Returns:
            True if session completed successfully
        """
        try:
            logger.info("🚀 Starting voice-controlled session...")
            
            # Process voice input
            task = await self.voice_processor.process_voice_input()
            
            if not task:
                logger.warning("⚠️ No valid task generated from voice input")
                return False
            
            print(f"\n📋 Generated Task:\n{task}\n")
            
            # Execute task with browser agent
            async with BrowserAgent().session() as agent:
                success = await agent.execute_task(task)
                
                if success:
                    logger.info("✅ Voice session completed successfully")
                    return True
                else:
                    logger.error("❌ Voice session failed")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Voice session failed with error: {e}")
            return False
    
    async def run_interactive_mode(self):
        """Run in interactive mode with multiple voice commands."""
        logger.info("🎮 Starting interactive mode...")
        print("\n🎮 Interactive Mode - Say 'exit' to quit")
        print("=" * 50)
        
        while True:
            try:
                print("\n🎤 Ready for voice input...")
                
                # Process voice input
                task = await self.voice_processor.process_voice_input()
                
                if not task:
                    print("⚠️ No valid input detected. Please try again.")
                    continue
                
                # Check for exit command
                if any(word in task.lower() for word in ['exit', 'quit', 'stop', 'end']):
                    print("👋 Exiting interactive mode...")
                    break
                
                print(f"\n📋 Task: {task}")
                
                # Execute task
                async with BrowserAgent().session() as agent:
                    success = await agent.execute_task(task)
                    
                    if success:
                        print("✅ Task completed successfully!")
                    else:
                        print("❌ Task failed. Please try again.")
                
                print("\n" + "=" * 50)
                
            except KeyboardInterrupt:
                print("\n👋 Interrupted by user. Exiting...")
                break
            except Exception as e:
                logger.error(f"❌ Error in interactive mode: {e}")
                print(f"❌ Error: {e}")
                print("Please try again.")
    
    async def run_demo_mode(self):
        """Run in demo mode with predefined tasks."""
        logger.info("🎬 Starting demo mode...")
        
        demo_tasks = [
            "Search for flights from New York to London next weekend",
            "Find cheap flights to Tokyo under $500",
            "Look for direct flights from Los Angeles to Paris"
        ]
        
        print("\n🎬 Demo Mode - Running predefined tasks")
        print("=" * 50)
        
        for i, demo_task in enumerate(demo_tasks, 1):
            try:
                print(f"\n🎯 Demo Task {i}: {demo_task}")
                
                # Convert demo task to browser task
                task = self.voice_processor.convert_to_task(demo_task)
                print(f"📋 Generated: {task}")
                
                # Execute task
                async with BrowserAgent().session() as agent:
                    success = await agent.execute_task(task)
                    
                    if success:
                        print(f"✅ Demo task {i} completed!")
                    else:
                        print(f"❌ Demo task {i} failed")
                
                # Wait between tasks
                if i < len(demo_tasks):
                    print("⏳ Waiting 3 seconds before next task...")
                    await asyncio.sleep(3)
                
            except Exception as e:
                logger.error(f"❌ Demo task {i} failed: {e}")
                print(f"❌ Demo task {i} error: {e}")
        
        print("\n🎬 Demo mode completed!")


async def main():
    """Main entry point for voice controller."""
    try:
        # Check configuration
        if not config.openai_api_key:
            print("❌ Error: OPENAI_API_KEY not found in environment variables")
            print("Please set your OpenAI API key in the .env file")
            sys.exit(1)
        
        controller = VoiceController()
        
        # Parse command line arguments
        if len(sys.argv) > 1:
            mode = sys.argv[1].lower()
            
            if mode == "interactive":
                await controller.run_interactive_mode()
            elif mode == "demo":
                await controller.run_demo_mode()
            elif mode == "single":
                success = await controller.run_voice_session()
                sys.exit(0 if success else 1)
            else:
                print(f"❌ Unknown mode: {mode}")
                print("Available modes: interactive, demo, single")
                sys.exit(1)
        else:
            # Default to single session
            success = await controller.run_voice_session()
            sys.exit(0 if success else 1)
            
    except KeyboardInterrupt:
        print("\n👋 Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
