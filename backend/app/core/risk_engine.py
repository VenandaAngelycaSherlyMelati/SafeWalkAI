"""
Risk Scoring Engine
Calculates safety risk score (0.0-1.0) based on multiple data sources
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk level classification"""
    SAFE = "safe"          # Score: 0.0 - 0.30
    CAUTION = "caution"    # Score: 0.30 - 0.50
    WARNING = "warning"    # Score: 0.50 - 0.72
    DANGER = "danger"      # Score: 0.72 - 1.00


@dataclass
class RiskInput:
    """Input data for risk scoring
    
    Attributes:
        audio_score: Voice pattern risk (0.0-1.0) - presence of danger keywords, distress signals
        visual_score: Environmental risk (0.0-1.0) - from computer vision analysis
        context_score: Behavioral risk (0.0-1.0) - user activity context, time, day
        location_score: Location risk (0.0-1.0) - crime statistics, street safety rating
    """
    audio_score: float
    visual_score: float
    context_score: float
    location_score: float
    
    def validate(self) -> bool:
        """Validate input scores are within valid range"""
        scores = [self.audio_score, self.visual_score, self.context_score, self.location_score]
        for score in scores:
            if not (0.0 <= score <= 1.0):
                logger.warning(f"Invalid score detected: {score}. Must be between 0.0 and 1.0")
                return False
        return True


@dataclass
class RiskResult:
    """Risk scoring result
    
    Attributes:
        final_score: Weighted risk score (0.0-1.0)
        risk_level: Categorical risk assessment
        component_scores: Individual component scores used in calculation
        should_trigger_emergency: Boolean flag if score exceeds danger threshold
        confidence: Confidence level of the assessment (0.0-1.0)
        details: Additional analysis details
    """
    final_score: float
    risk_level: RiskLevel
    component_scores: dict = field(default_factory=dict)
    should_trigger_emergency: bool = False
    confidence: float = 1.0
    details: Optional[str] = None


class RiskScoringEngine:
    """Risk Scoring Engine untuk mengidentifikasi tingkat bahaya perjalanan malam hari
    
    Menggunakan weighted combination dari 4 komponen:
    - Audio Score (35%): Deteksi kata kunci bahaya, nada suara
    - Visual Score (25%): Analisis lingkungan dari computer vision
    - Context Score (20%): Konteks perilaku, waktu, lokasi
    - Location Score (20%): Statistik kriminalitas area
    """
    
    # Weight configuration for each component
    WEIGHTS = {
        "audio": 0.35,
        "visual": 0.25,
        "context": 0.20,
        "location": 0.20,
    }
    
    # Thresholds for risk levels
    DANGER_THRESHOLD = 0.72      # Trigger emergency
    WARNING_THRESHOLD = 0.50     # Send alert to family
    CAUTION_THRESHOLD = 0.30     # Inform user to be cautious
    
    def calculate_risk(
        self,
        risk_input: RiskInput,
        danger_threshold: float = DANGER_THRESHOLD
    ) -> RiskResult:
        """
        Calculate overall risk score from input components
        
        Args:
            risk_input: RiskInput dataclass with 4 scores
            danger_threshold: Threshold above which emergency is triggered
            
        Returns:
            RiskResult with final score and classification
            
        Raises:
            ValueError: If input validation fails
        """
        # Validate input
        if not risk_input.validate():
            raise ValueError("Invalid risk input: scores must be between 0.0 and 1.0")
        
        # Calculate weighted score
        final_score = (
            risk_input.audio_score * self.WEIGHTS["audio"] +
            risk_input.visual_score * self.WEIGHTS["visual"] +
            risk_input.context_score * self.WEIGHTS["context"] +
            risk_input.location_score * self.WEIGHTS["location"]
        )
        
        # Ensure final score is in valid range
        final_score = max(0.0, min(1.0, final_score))
        
        # Determine risk level
        risk_level = self._classify_risk_level(final_score)
        
        # Check if emergency should be triggered
        should_trigger = final_score >= danger_threshold
        
        # Create result
        result = RiskResult(
            final_score=round(final_score, 3),
            risk_level=risk_level,
            component_scores={
                "audio": risk_input.audio_score,
                "visual": risk_input.visual_score,
                "context": risk_input.context_score,
                "location": risk_input.location_score,
            },
            should_trigger_emergency=should_trigger,
            confidence=0.95,  # Can be adjusted based on data quality
            details=self._generate_details(risk_input, final_score)
        )
        
        # Log result
        logger.info(
            f"Risk assessment complete: score={final_score:.2f}, "
            f"level={risk_level.value}, emergency={should_trigger}"
        )
        
        return result
    
    def _classify_risk_level(self, score: float) -> RiskLevel:
        """Classify score into risk level category"""
        if score >= self.DANGER_THRESHOLD:
            return RiskLevel.DANGER
        elif score >= self.WARNING_THRESHOLD:
            return RiskLevel.WARNING
        elif score >= self.CAUTION_THRESHOLD:
            return RiskLevel.CAUTION
        else:
            return RiskLevel.SAFE
    
    def _generate_details(self, risk_input: RiskInput, final_score: float) -> str:
        """Generate detailed analysis message"""
        details = []
        
        # Audio analysis
        if risk_input.audio_score > 0.6:
            details.append("🎤 Terdeteksi pola suara mencurigakan")
        
        # Visual analysis
        if risk_input.visual_score > 0.6:
            details.append("👁️ Lingkungan terlihat tidak aman")
        
        # Context analysis
        if risk_input.context_score > 0.6:
            details.append("⏰ Waktu dan konteks menunjukkan risiko tinggi")
        
        # Location analysis
        if risk_input.location_score > 0.6:
            details.append("📍 Area ini memiliki tingkat kejahatan tinggi")
        
        return " | ".join(details) if details else "Kondisi aman untuk saat ini"
    
    def adjust_for_emergency_context(
        self,
        base_score: float,
        has_explicit_keyword: bool = False
    ) -> float:
        """
        Adjust score if emergency keywords explicitly detected
        
        Args:
            base_score: Original calculated risk score
            has_explicit_keyword: If emergency keyword (tolong, help, bahaya) detected
            
        Returns:
            Adjusted risk score
        """
        if has_explicit_keyword:
            # Immediately escalate to danger
            logger.warning("⚠️ Emergency keyword detected - escalating to DANGER level")
            return 0.95
        
        return base_score


# Global risk engine instance
risk_engine = RiskScoringEngine()
