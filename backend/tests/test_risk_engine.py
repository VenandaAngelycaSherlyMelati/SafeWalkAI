"""
Test Suite for Risk Scoring Engine
"""

import pytest
from app.core.risk_engine import (
    RiskScoringEngine,
    RiskInput,
    RiskResult,
    RiskLevel
)


class TestRiskScoringEngine:
    """Test cases for Risk Scoring Engine"""
    
    @pytest.fixture
    def engine(self):
        """Create risk engine instance"""
        return RiskScoringEngine()
    
    def test_valid_risk_input(self):
        """Test valid risk input validation"""
        risk_input = RiskInput(
            audio_score=0.5,
            visual_score=0.4,
            context_score=0.3,
            location_score=0.6
        )
        assert risk_input.validate() is True
    
    def test_invalid_risk_input_out_of_range(self):
        """Test invalid risk input - out of range"""
        risk_input = RiskInput(
            audio_score=1.5,  # > 1.0
            visual_score=0.4,
            context_score=0.3,
            location_score=0.6
        )
        assert risk_input.validate() is False
    
    def test_calculate_risk_safe_zone(self, engine):
        """Test risk calculation in safe zone"""
        risk_input = RiskInput(
            audio_score=0.1,
            visual_score=0.1,
            context_score=0.1,
            location_score=0.1
        )
        
        result = engine.calculate_risk(risk_input)
        
        assert result.risk_level == RiskLevel.SAFE
        assert result.should_trigger_emergency is False
        assert result.final_score < 0.3
    
    def test_calculate_risk_danger_zone(self, engine):
        """Test risk calculation in danger zone"""
        risk_input = RiskInput(
            audio_score=0.9,
            visual_score=0.85,
            context_score=0.8,
            location_score=0.9
        )
        
        result = engine.calculate_risk(risk_input)
        
        assert result.risk_level == RiskLevel.DANGER
        assert result.should_trigger_emergency is True
        assert result.final_score >= engine.DANGER_THRESHOLD
    
    def test_calculate_risk_weights(self, engine):
        """Test weighted combination calculation"""
        # Set specific values to verify weights
        risk_input = RiskInput(
            audio_score=1.0,   # 35% weight
            visual_score=0.0,  # 25% weight
            context_score=0.0, # 20% weight
            location_score=0.0 # 20% weight
        )
        
        result = engine.calculate_risk(risk_input)
        
        # Expected: 1.0 * 0.35 = 0.35
        assert abs(result.final_score - 0.35) < 0.01
    
    def test_emergency_keyword_escalation(self, engine):
        """Test emergency keyword escalation"""
        base_score = 0.5
        adjusted_score = engine.adjust_for_emergency_context(
            base_score,
            has_explicit_keyword=True
        )
        
        assert adjusted_score > 0.9
        assert adjusted_score >= engine.DANGER_THRESHOLD
    
    def test_result_has_component_scores(self, engine):
        """Test that result includes component scores"""
        risk_input = RiskInput(
            audio_score=0.6,
            visual_score=0.5,
            context_score=0.4,
            location_score=0.7
        )
        
        result = engine.calculate_risk(risk_input)
        
        assert result.component_scores["audio"] == 0.6
        assert result.component_scores["visual"] == 0.5
        assert result.component_scores["context"] == 0.4
        assert result.component_scores["location"] == 0.7


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
