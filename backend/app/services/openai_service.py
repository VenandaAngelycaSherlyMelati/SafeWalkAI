"""
Azure OpenAI Service Integration
AI-powered context analysis using GPT-4o
"""

import logging
from typing import Optional, Dict
import asyncio
import json

logger = logging.getLogger(__name__)


class OpenAIService:
    """
    Azure OpenAI Service untuk analisis konteks menggunakan GPT-4o
    """
    
    def __init__(
        self,
        api_key: str,
        endpoint: str,
        api_version: str = "2024-02-15-preview",
        deployment_name: str = "gpt-4o"
    ):
        """
        Initialize Azure OpenAI Service
        
        Args:
            api_key: Azure OpenAI API key
            endpoint: Azure OpenAI endpoint URL
            api_version: API version
            deployment_name: Model deployment name
        """
        self.api_key = api_key
        self.endpoint = endpoint
        self.api_version = api_version
        self.deployment_name = deployment_name
        
        try:
            from openai import AzureOpenAI
            
            self.client = AzureOpenAI(
                api_key=api_key,
                api_version=api_version,
                azure_endpoint=endpoint
            )
            logger.info(f"✅ Azure OpenAI Service initialized: {deployment_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Azure OpenAI: {str(e)}")
            raise
    
    async def analyze_situation_context(
        self,
        audio_transcript: str,
        location_data: Dict,
        time_of_day: str
    ) -> Dict:
        """
        Analyze situation using GPT-4o for context scoring
        
        Menganalisis konteks situasi untuk menentukan risk score
        
        Args:
            audio_transcript: Transcribed audio content
            location_data: Location coordinates and area info
            time_of_day: Time of day (morning, evening, night)
            
        Returns:
            Context analysis with risk score and recommendations
        """
        try:
            logger.debug("Analyzing situation context with GPT-4o...")
            
            prompt = self._build_analysis_prompt(
                audio_transcript,
                location_data,
                time_of_day
            )
            
            # Run in thread pool
            response = await asyncio.to_thread(
                self._get_gpt_analysis,
                prompt
            )
            
            analysis = self._parse_analysis_response(response)
            
            logger.debug(f"Context analysis complete: {analysis}")
            return analysis
            
        except Exception as e:
            logger.error(f"Context analysis failed: {str(e)}")
            return {
                "context_score": 0.5,
                "risk_assessment": "Unable to determine",
                "recommendations": []
            }
    
    def _build_analysis_prompt(
        self,
        audio_transcript: str,
        location_data: Dict,
        time_of_day: str
    ) -> str:
        """Build GPT-4o analysis prompt"""
        prompt = f"""
Analyze the safety context for a woman walking at night and provide a risk assessment.

Audio Transcript: {audio_transcript or \"[No audio data]\"}

Location:
- Coordinates: {location_data.get('latitude')}, {location_data.get('longitude')}
- Area Type: {location_data.get('area_type', 'unknown')}
- Nearby Amenities: {location_data.get('amenities', 'none')}

Time of Day: {time_of_day}

Based on the above information, provide:
1. Risk Score (0.0-1.0) indicating danger level
2. Key Safety Concerns
3. Recommendations for the user

Respond in JSON format:
{{
    \"risk_score\": <float>,
    \"safety_concerns\": [<list of concerns>],
    \"recommendations\": [<list of recommendations>],
    \"safe_actions\": [<list of recommended actions>]
}}
"""
        return prompt
    
    def _get_gpt_analysis(self, prompt: str) -> str:
        """
        Get analysis from GPT-4o (synchronous)
        
        Args:
            prompt: Analysis prompt
            
        Returns:
            GPT response
        """
        try:
            message = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a safety expert analyzing situations for women walking at night. Provide accurate risk assessments."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return message.choices[0].message.content
            
        except Exception as e:
            logger.error(f"GPT-4o call failed: {str(e)}")
            return "{}"
    
    def _parse_analysis_response(self, response: str) -> Dict:
        """
        Parse GPT-4o response
        
        Args:
            response: Raw response from GPT
            
        Returns:
            Parsed analysis dictionary
        """
        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            if json_match:
                analysis = json.loads(json_match.group())
                return {
                    "context_score": min(1.0, max(0.0, analysis.get("risk_score", 0.5))),
                    "safety_concerns": analysis.get("safety_concerns", []),
                    "recommendations": analysis.get("recommendations", []),
                    "safe_actions": analysis.get("safe_actions", [])
                }
            else:
                logger.warning("Could not extract JSON from GPT response")
                return {
                    "context_score": 0.5,
                    "safety_concerns": ["Unable to determine concerns"],
                    "recommendations": []
                }
                
        except Exception as e:
            logger.error(f"Failed to parse GPT response: {str(e)}")
            return {
                "context_score": 0.5,
                "safety_concerns": [],
                "recommendations": []
            }


# Singleton instance
_openai_service: Optional[OpenAIService] = None


def get_openai_service(
    api_key: str = None,
    endpoint: str = None,
    api_version: str = "2024-02-15-preview",
    deployment_name: str = "gpt-4o"
) -> OpenAIService:
    """Get or create OpenAI Service instance"""
    global _openai_service
    
    if _openai_service is None:
        if not api_key:
            from app.core.config import settings
            api_key = settings.AZURE_OPENAI_KEY
            endpoint = settings.AZURE_OPENAI_ENDPOINT
            api_version = settings.AZURE_OPENAI_API_VERSION
            deployment_name = settings.AZURE_OPENAI_DEPLOYMENT_NAME
        
        _openai_service = OpenAIService(
            api_key,
            endpoint,
            api_version,
            deployment_name
        )
    
    return _openai_service
