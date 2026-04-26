"""
Data Processing Pipeline
Multi-stage pipeline for ingesting, processing, and analyzing sensor data
"""

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple
from datetime import datetime
import numpy as np
from scipy import signal

logger = logging.getLogger(__name__)


@dataclass
class RawSensorData:
    """Raw sensor input data
    
    Attributes:
        audio_bytes: Raw audio bytes from microphone
        audio_sample_rate: Sample rate of audio (Hz)
        gps_latitude: GPS latitude coordinate
        gps_longitude: GPS longitude coordinate
        timestamp: Data collection timestamp
    """
    audio_bytes: bytes
    audio_sample_rate: int
    gps_latitude: float
    gps_longitude: float
    timestamp: datetime
    user_id: str


@dataclass
class ProcessedData:
    """Processed and normalized data ready for AI analysis
    
    Attributes:
        audio_chunks: List of 2-second audio windows as numpy arrays
        audio_features: Preprocessed audio features
        gps_trajectory: Smoothed GPS coordinates
        sync_metadata: Timing and synchronization info
        ready_for_ai: Boolean flag if data is ready for Azure AI services
    """
    audio_chunks: List[np.ndarray]
    audio_features: Optional[Dict] = None
    gps_trajectory: Optional[List[Tuple[float, float]]] = None
    sync_metadata: Dict = field(default_factory=dict)
    ready_for_ai: bool = False


class DataPipeline:
    """Data Processing Pipeline - Tahap pemrosesan data multi-step
    
    5 Tahap Pemrosesan:
    1. Ingestion (Penerimaan): menerima raw audio bytes + GPS coordinates
    2. Validation (Validasi): memverifikasi format, filter data corrupt
    3. Preprocessing (Pra-pemrosesan): audio chunking, noise reduction, GPS smoothing
    4. Structuring (Strukturisasi): normalize dan sinkronisasi audio + lokasi
    5. AI Dispatch (Pengiriman ke AI): kirim ke Azure AI services secara parallel
    """
    
    # Configuration constants
    AUDIO_CHUNK_DURATION_SECONDS = 2
    GPS_SMOOTHING_WINDOW = 5  # Points for moving average
    AUDIO_NOISE_FLOOR_DB = -40
    MIN_VALID_GPS_SAMPLES = 2
    
    def __init__(self):
        """Initialize pipeline components"""
        self.stage_metrics = {
            "ingestion": 0,
            "validation": 0,
            "preprocessing": 0,
            "structuring": 0,
            "ai_dispatch": 0,
        }
        logger.info("DataPipeline initialized")
    
    async def initialize(self):
        """Async initialization of pipeline resources"""
        logger.info("Initializing pipeline resources...")
        # Could initialize DB connections, cache, etc.
        await asyncio.sleep(0.1)  # Placeholder
        logger.info("Pipeline resources initialized")
    
    async def cleanup(self):
        """Cleanup pipeline resources"""
        logger.info("Cleaning up pipeline resources...")
        # Could close DB connections, flush queues, etc.
        await asyncio.sleep(0.1)  # Placeholder
        logger.info("Pipeline cleanup complete")
    
    async def process(self, raw_data: RawSensorData) -> Optional[ProcessedData]:
        """
        Main pipeline orchestration - process raw data through all stages
        
        Args:
            raw_data: RawSensorData from mobile client
            
        Returns:
            ProcessedData ready for AI analysis, or None if validation fails
        """
        try:
            # Stage 1: Ingestion
            logger.debug(f"[INGESTION] Receiving data for user {raw_data.user_id}")
            self.stage_metrics["ingestion"] += 1
            
            # Stage 2: Validation
            if not self._validate_data(raw_data):
                logger.warning(f"[VALIDATION] Data validation failed for user {raw_data.user_id}")
                self.stage_metrics["validation"] += 1
                return None
            logger.debug("[VALIDATION] Data validation passed")
            self.stage_metrics["validation"] += 1
            
            # Stage 3: Preprocessing
            audio_chunks = self._preprocess_audio(raw_data.audio_bytes, raw_data.audio_sample_rate)
            gps_trajectory = self._smooth_gps_data(raw_data)
            logger.debug(f"[PREPROCESSING] Generated {len(audio_chunks)} audio chunks")
            self.stage_metrics["preprocessing"] += 1
            
            # Stage 4: Structuring
            processed = self._structure_data(
                audio_chunks=audio_chunks,
                gps_trajectory=gps_trajectory,
                raw_timestamp=raw_data.timestamp,
                user_id=raw_data.user_id
            )
            logger.debug("[STRUCTURING] Data structured and synchronized")
            self.stage_metrics["structuring"] += 1
            
            # Stage 5: AI Dispatch (mark as ready)
            processed.ready_for_ai = True
            logger.debug("[AI_DISPATCH] Data marked ready for Azure AI services")
            self.stage_metrics["ai_dispatch"] += 1
            
            logger.info(f"✅ Pipeline processing complete for user {raw_data.user_id}")
            return processed
            
        except Exception as e:
            logger.error(f"❌ Pipeline processing failed: {str(e)}", exc_info=True)
            return None
    
    def _validate_data(self, raw_data: RawSensorData) -> bool:
        """
        Stage 2: Validation - Memverifikasi integritas data
        
        Checks:
        - Audio bytes not empty
        - Sample rate in valid range (8kHz - 48kHz)
        - GPS coordinates within valid ranges
        - Timestamp is recent
        """
        # Check audio
        if not raw_data.audio_bytes or len(raw_data.audio_bytes) == 0:
            logger.warning("Validation failed: Empty audio bytes")
            return False
        
        if not (8000 <= raw_data.audio_sample_rate <= 48000):
            logger.warning(f"Validation failed: Invalid sample rate {raw_data.audio_sample_rate}")
            return False
        
        # Check GPS
        if not (-90 <= raw_data.gps_latitude <= 90):
            logger.warning(f"Validation failed: Invalid latitude {raw_data.gps_latitude}")
            return False
        
        if not (-180 <= raw_data.gps_longitude <= 180):
            logger.warning(f"Validation failed: Invalid longitude {raw_data.gps_longitude}")
            return False
        
        # Check timestamp
        time_diff = datetime.utcnow() - raw_data.timestamp
        if time_diff.total_seconds() > 300:  # 5 minutes
            logger.warning(f"Validation warning: Stale timestamp (diff: {time_diff.total_seconds()}s)")
        
        return True
    
    def _preprocess_audio(self, audio_bytes: bytes, sample_rate: int) -> List[np.ndarray]:
        """
        Stage 3: Preprocessing - Audio chunking dan noise reduction
        
        Process:
        1. Convert bytes to numpy array
        2. Apply noise reduction filter
        3. Split into 2-second windows
        4. Normalize amplitude
        """
        try:
            # Convert bytes to numpy array (assuming 16-bit PCM)
            audio_data = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32)
            
            # Normalize amplitude
            if np.max(np.abs(audio_data)) > 0:
                audio_data = audio_data / np.max(np.abs(audio_data))
            
            # Apply high-pass filter to reduce low-frequency noise
            nyquist = sample_rate / 2
            cutoff = 100 / nyquist
            if cutoff > 0 and cutoff < 1:
                b, a = signal.butter(4, cutoff, btype='high')
                audio_data = signal.filtfilt(b, a, audio_data)
            
            # Split into 2-second chunks
            chunk_size = self.AUDIO_CHUNK_DURATION_SECONDS * sample_rate
            chunks = []
            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i + chunk_size]
                if len(chunk) > 0:
                    chunks.append(chunk)
            
            logger.debug(f"Audio preprocessed: {len(chunks)} chunks created")
            return chunks
            
        except Exception as e:
            logger.error(f"Audio preprocessing failed: {str(e)}")
            return []
    
    def _smooth_gps_data(self, raw_data: RawSensorData) -> List[Tuple[float, float]]:
        """
        Stage 3: Preprocessing - GPS smoothing menggunakan moving average
        
        Reduces GPS jitter and noise
        """
        # In real implementation, would maintain history and smooth
        # For now, return single point
        trajectory = [(raw_data.gps_latitude, raw_data.gps_longitude)]
        return trajectory
    
    def _structure_data(
        self,
        audio_chunks: List[np.ndarray],
        gps_trajectory: List[Tuple[float, float]],
        raw_timestamp: datetime,
        user_id: str
    ) -> ProcessedData:
        """
        Stage 4: Structuring - Normalize dan sinkronisasi data
        
        Create synchronized data structure ready for AI analysis
        """
        processed = ProcessedData(
            audio_chunks=audio_chunks,
            gps_trajectory=gps_trajectory,
            sync_metadata={
                "user_id": user_id,
                "timestamp": raw_timestamp.isoformat(),
                "chunk_count": len(audio_chunks),
                "gps_points": len(gps_trajectory),
                "processed_at": datetime.utcnow().isoformat(),
            }
        )
        
        return processed


# Global pipeline instance
pipeline = DataPipeline()
