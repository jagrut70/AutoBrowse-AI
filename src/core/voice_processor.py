"""
Voice processing module for AutoBrowse AI.
Handles audio recording, transcription, and natural language processing.
"""

import os
import re
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wavfile
import dateparser
from openai import OpenAI
from langchain_openai import ChatOpenAI

from ..utils.config import config
from ..utils.logger import logger


class VoiceProcessor:
    """Handles voice recording, transcription, and natural language processing."""
    
    def __init__(self):
        """Initialize the voice processor."""
        self.client = OpenAI(api_key=config.openai_api_key)
        self.llm = ChatOpenAI(
            model=config.model_name,
            temperature=config.temperature
        )
        self.audio_dir = Path("temp_audio")
        self.audio_dir.mkdir(exist_ok=True)
    
    def record_audio(self, duration: Optional[int] = None) -> str:
        """
        Record audio from microphone.
        
        Args:
            duration: Recording duration in seconds (default from config)
        
        Returns:
            Path to the recorded audio file
        
        Raises:
            RuntimeError: If audio recording fails
        """
        if duration is None:
            duration = config.recording_duration
        
        try:
            logger.info(f"🎤 Recording audio for {duration} seconds...")
            print(f"🎤 Recording for {duration} seconds... Speak now!")
            
            # Record audio
            audio = sd.rec(
                int(duration * config.sample_rate),
                samplerate=config.sample_rate,
                channels=1,
                dtype='int16'
            )
            sd.wait()
            
            # Save audio file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            wav_path = self.audio_dir / f"input_{timestamp}.wav"
            wavfile.write(str(wav_path), config.sample_rate, audio)
            
            logger.info(f"✅ Audio recorded successfully: {wav_path}")
            return str(wav_path)
            
        except Exception as e:
            logger.error(f"❌ Failed to record audio: {e}")
            raise RuntimeError(f"Audio recording failed: {e}")
    
    def transcribe_audio(self, wav_path: str) -> str:
        """
        Transcribe audio file using OpenAI Whisper API.
        
        Args:
            wav_path: Path to the audio file
        
        Returns:
            Transcribed text
        
        Raises:
            RuntimeError: If transcription fails
        """
        try:
            logger.info("🧠 Transcribing audio with Whisper API...")
            
            with open(wav_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            
            transcribed_text = transcript.text.strip()
            logger.info(f"📝 Transcription: {transcribed_text}")
            print(f"📝 You said: {transcribed_text}")
            
            return transcribed_text
            
        except Exception as e:
            logger.error(f"❌ Transcription failed: {e}")
            raise RuntimeError(f"Audio transcription failed: {e}")
    
    def normalize_dates(self, text: str) -> str:
        """
        Normalize date phrases in text to actual dates.
        
        Args:
            text: Input text containing date phrases
        
        Returns:
            Text with normalized dates
        """
        date_patterns = [
            r'\bnext weekend\b',
            r'\bthis weekend\b',
            r'\bnext\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\bthis\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\btomorrow\b',
            r'\btoday\b',
            r'\b(on\s+)?(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b'
        ]
        
        def replace_date(match):
            phrase = match.group(0)
            parsed_date = dateparser.parse(phrase)
            if parsed_date:
                return parsed_date.strftime('%A, %B %d')
            return phrase
        
        normalized_text = text
        for pattern in date_patterns:
            normalized_text = re.sub(pattern, replace_date, normalized_text, flags=re.IGNORECASE)
        
        logger.debug(f"Date normalization: '{text}' -> '{normalized_text}'")
        return normalized_text
    
    def convert_to_task(self, user_input: str) -> str:
        """
        Convert natural language input to browser automation task.
        
        Args:
            user_input: User's voice input
        
        Returns:
            Formatted task for browser automation
        """
        try:
            normalized_input = self.normalize_dates(user_input)
            
            prompt = f"""
You are an AI agent controlling a browser to search for flights on Google Flights: https://www.google.com/travel/flights

Your job is to convert the user's request below into exact, step-by-step browser actions. Be clear, precise, and avoid assumptions.

Mandatory steps:
1. Open the website
2. Wait for page to load
3. Click "From" box → enter departure city
4. Click "To" box → enter destination city
5. Click date picker → choose departure date
6. If round-trip → also choose return date
7. Click "Search"
8. Wait for flight results
9. If price is mentioned → apply price filter
10. Extract top 3 results: airline, price, stops, and times

Here is what the user said:
"{normalized_input}"

Return only the bullet-point steps. Do not explain anything. Do not add quotes or formatting.
"""
            
            task = self.llm.predict(prompt).strip()
            logger.info(f"✅ Task generated: {task}")
            return task
            
        except Exception as e:
            logger.error(f"❌ Failed to convert input to task: {e}")
            raise RuntimeError(f"Task conversion failed: {e}")
    
    def cleanup_audio_files(self):
        """Clean up temporary audio files."""
        try:
            for audio_file in self.audio_dir.glob("*.wav"):
                audio_file.unlink()
            logger.debug("🧹 Cleaned up temporary audio files")
        except Exception as e:
            logger.warning(f"⚠️ Failed to cleanup audio files: {e}")
    
    async def process_voice_input(self) -> Optional[str]:
        """
        Complete voice processing pipeline.
        
        Returns:
            Generated task or None if processing fails
        """
        try:
            # Record audio
            wav_path = self.record_audio()
            
            # Transcribe audio
            voice_text = self.transcribe_audio(wav_path)
            
            if not voice_text.strip():
                logger.warning("⚠️ No valid voice input detected")
                return None
            
            # Convert to task
            task = self.convert_to_task(voice_text)
            
            # Cleanup
            self.cleanup_audio_files()
            
            return task
            
        except Exception as e:
            logger.error(f"❌ Voice processing failed: {e}")
            self.cleanup_audio_files()
            return None
