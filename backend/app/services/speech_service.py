"""
Azure AI Speech Service Integration
Keyword detection and speech-to-text using Azure Cognitive Services
"""

import logging
from typing import Optional, Tuple
from azure.cognitiveservices.speech import SpeechConfig, SpeechRecognizer
import asyncio

logger = logging.getLogger(__name__)


class SpeechService:
    """
    Azure AI Speech Service untuk deteksi keyword dan speech recognition
    """
    
    # Emergency keywords to detect
    EMERGENCY_KEYWORDS = {
        "tolong": 0.8,          # Help
        "help": 0.8,
        "bahaya": 0.85,         # Danger
        "danger": 0.85,
        "minta tolong": 0.9,    # Please help
        "call police": 0.9,
        "emergency": 0.85
    }
    
    MIN_CONFIDENCE_THRESHOLD = 0.7
    
    def __init__(self, api_key: str, region: str = "southeastasia"):
        """
        Initialize Speech Service
        
        Args:
            api_key: Azure Speech API key
            region: Azure region (default: southeastasia)
        """
        self.api_key = api_key
        self.region = region
        
        # Configure speech config
        self.speech_config = SpeechConfig(
            subscription=api_key,
            region=region
        )
        
        # Configure language
        self.speech_config.speech_recognition_language = "id-ID"  # Indonesian
        
        logger.info(f"✅ Speech Service initialized for region: {region}")
    
    async def detect_emergency_keywords(
        self,
        audio_data: bytes,
        sample_rate: int = 16000
    ) -> Tuple[bool, Optional[str], float]:
        """
        Detect emergency keywords in audio
        
        Mendeteksi kata kunci darurat seperti \"tolong\", \"bahaya\", \"help\"
        
        Args:
            audio_data: Raw audio bytes
            sample_rate: Audio sample rate (Hz)
            
        Returns:
            Tuple of (keyword_detected, keyword_name, confidence_score)
        """
        try:
            logger.debug(f"Analyzing audio for emergency keywords ({len(audio_data)} bytes)")
            
            # Run speech recognition in thread pool
            result = await asyncio.to_thread(
                self._recognize_speech,
                audio_data,
                sample_rate
            )
            
            if not result:
                return False, None, 0.0
            
            recognized_text = result.lower()
            logger.debug(f"Recognized text: {recognized_text}")
            
            # Check for emergency keywords
            max_confidence = 0.0
            detected_keyword = None
            
            for keyword, base_confidence in self.EMERGENCY_KEYWORDS.items():
                if keyword in recognized_text:
                    # Keyword found - use base confidence as detection confidence
                    if base_confidence > max_confidence:
                        max_confidence = base_confidence
                        detected_keyword = keyword
            
            if detected_keyword and max_confidence >= self.MIN_CONFIDENCE_THRESHOLD:
                logger.warning(f"🚨 Emergency keyword detected: '{detected_keyword}' "
                              f"(confidence: {max_confidence:.2f})")
                return True, detected_keyword, max_confidence
            
            return False, None, 0.0
            
        except Exception as e:
            logger.error(f"Keyword detection failed: {str(e)}")
            return False, None, 0.0
    
    def _recognize_speech(
        self,
        audio_data: bytes,
        sample_rate: int
    ) -> Optional[str]:
        """
        Recognize speech from audio bytes (synchronous)
        
        Args:
            audio_data: Raw audio bytes
            sample_rate: Sample rate
            
        Returns:
            Recognized text or None
        """
        try:
            # Create audio config from bytes
            import io
            from azure.cognitiveservices.speech import AudioConfig
            
            audio_stream = io.BytesIO(audio_data)
            audio_config = AudioConfig(stream=audio_stream)
            
            # Create recognizer
            recognizer = SpeechRecognizer(
                speech_config=self.speech_config,
                audio_config=audio_config
            )
            
            # Perform recognition
            result = recognizer.recognize_once()
            
            if result.reason == 1:  # SpeechRecognitionResultReason.RecognizedSpeech
                return result.text
            else:
                logger.debug(f"Speech not recognized: {result.reason}")
                return None
                
        except Exception as e:
            logger.error(f"Speech recognition failed: {str(e)}")
            return None
    
    async def get_audio_characteristics(
        self,
        audio_data: bytes
    ) -> dict:
        """
        Analyze audio characteristics (pitch, intensity, emotion)
        
        Returns dictionary with audio metrics
        """
        try:
            logger.debug("Analyzing audio characteristics...")
            
            import numpy as np
            from scipy import signal
            
            # Convert to numpy array
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32)
            
            # Normalize
            if np.max(np.abs(audio_array)) > 0:
                audio_array = audio_array / np.max(np.abs(audio_array))
            
            # Calculate metrics
            rms_energy = np.sqrt(np.mean(audio_array ** 2))
            zero_crossing_rate = np.mean(np.abs(np.diff(np.signbit(audio_array))))
            
            # Estimate emotion score based on characteristics
            # High energy + high zero-crossing = distress signal
            distress_score = min(1.0, (rms_energy * 0.6 + zero_crossing_rate * 0.4))
            
            characteristics = {
                "rms_energy": float(rms_energy),
                "zero_crossing_rate": float(zero_crossing_rate),
                "distress_score": float(distress_score),
                "duration_seconds": len(audio_array) / 16000  # Assuming 16kHz
            }
            
            logger.debug(f"Audio characteristics: {characteristics}")
            return characteristics
            
        except Exception as e:
            logger.error(f"Failed to analyze audio characteristics: {str(e)}")
            return {}


# Singleton instance
_speech_service: Optional[SpeechService] = None


def get_speech_service(api_key: str = None, region: str = "southeastasia") -> SpeechService:
    """Get or create Speech Service instance"""
    global _speech_service
    
    if _speech_service is None:
        if not api_key:
            from app.core.config import settings
            api_key = settings.AZURE_SPEECH_KEY
        
        _speech_service = SpeechService(api_key, region)
    
    return _speech_service
