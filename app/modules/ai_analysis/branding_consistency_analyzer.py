"""
Módulo 87: Branding Consistency Analyzer
=======================================
Verifica si el contenido mantiene voz/tono consistente (branding).
Usa Ollama cuando está disponible.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class BrandingConsistencyResult:
    consistency_score: float
    is_consistent: bool
    tone_variations: List[str]
    summary: str
    is_ai_generated: bool = False


class BrandingConsistencyAnalyzer:
    TONE_KEYWORDS = {
        'professional': ['profesional', 'professional', 'serio', 'formal'],
        'casual': ['casual', 'friendly', 'amigable', 'personal'],
        'authoritative': ['experto', 'expert', 'autoridad', 'authoritative', 'maestro'],
        'motivational': ['motivacional', 'motivational', 'inspirador', 'inspirational']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> BrandingConsistencyResult:
        self._analysis_count += 1
        text_lower = text.lower()
        
        tone_counts = {}
        for tone, keywords in self.TONE_KEYWORDS.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            tone_counts[tone] = count
        
        unique_tones = sum(1 for c in tone_counts.values() if c > 0)
        
        if unique_tones <= 1:
            consistency = 0.9
        elif unique_tones == 2:
            consistency = 0.7
        else:
            consistency = 0.4
        
        variations = [t for t, c in tone_counts.items() if c > 0]
        
        return BrandingConsistencyResult(
            consistency_score=consistency,
            is_consistent=consistency >= 0.6,
            tone_variations=variations,
            summary=f"Consistencia: {int(consistency*100)}%. Tonos: {', '.join(variations) if variations else 'Uniforme'}",
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> BrandingConsistencyResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)
        prompt = "Evalúa la consistencia de marca/tono del contenido. Responde SOLO con JSON: {\"consistency_score\": 0.0-1.0, \"is_consistent\": true/false, \"tone_variations\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return BrandingConsistencyResult(data.get('consistency_score',0.7), data.get('is_consistent',True), data.get('tone_variations',[]), f"Consistencia: {int(data.get('consistency_score',0.7)*100)}%", True)
        except: pass
        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {"total_analyses": self._analysis_count, "model": "BrandingConsistencyAnalyzer v1.0"}


def create_branding_consistency_analyzer(ai_client=None) -> BrandingConsistencyAnalyzer:
    return BrandingConsistencyAnalyzer(ai_client=ai_client)


def get_branding_consistency_analyzer():
    return create_branding_consistency_analyzer()