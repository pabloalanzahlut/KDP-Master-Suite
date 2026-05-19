"""
Módulo 90: Specific Recommendation Extractor
============================================
Extrae recomendaciones específicas y consejos concretos.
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
class RecommendationItem:
    recommendation: str
    specificity: str
    context: str


@dataclass
class RecommendationExtractionResult:
    recommendations: List[RecommendationItem]
    total_count: int
    specific_count: int
    general_count: int
    summary: str
    is_ai_generated: bool = False


class SpecificRecommendationExtractor:
    SPECIFIC_PATTERNS = [
        r'(?:recomiendo|recomendamos|recommend)\s+(?:que|usar|utilizar)\s+([^\.]+)',
        r'(?:consejo|tip|truco)\s+(?:es|key)\s+([^\.]+)',
        r'(?:haz|do|make)\s+([^\.]+?)\s+(?:para|to)',
        r'(?:ajusta|configura|set)\s+([^\.]+)'
    ]
    GENERAL_PATTERNS = [
        r'(?:considera|consider|piensa|think)',
        r'(?:podrías|could|might)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> RecommendationExtractionResult:
        self._extraction_count += 0
        recommendations = []
        specific = 0
        general = 0
        
        for pattern in self.SPECIFIC_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                recommendations.append(RecommendationItem(
                    recommendation=match.group(0)[:80],
                    specificity='specific',
                    context=text[max(0, match.start()-20):match.end()+30].strip()
                ))
                specific += 1
        
        for pattern in self.GENERAL_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                general += 1
        
        return RecommendationExtractionResult(
            recommendations=recommendations[:10],
            total_count=len(recommendations) + general,
            specific_count=specific,
            general_count=general,
            summary=f"Se identificaron {len(recommendations)} recomendaciones específicas, {general} generales",
            is_ai_generated=False
        )

    def extract_with_ai(self, text: str) -> RecommendationExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)
        prompt = "Extrae recomendaciones y consejos específicos del contenido. Responde SOLO con JSON: {\"recommendations\": [{\"recommendation\": \"...\", \"specificity\": \"specific/general\"}]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [RecommendationItem(r.get('recommendation','')[:80], r.get('specificity','general'), '') for r in data.get('recommendations',[])]
                return RecommendationExtractionResult(items, len(items), len([i for i in items if i.specificity=='specific']), len([i for i in items if i.specificity=='general']), f"Se identificaron {len(items)} recomendaciones", True)
        except: pass
        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "SpecificRecommendationExtractor v1.0"}


def create_specific_recommendation_extractor(ai_client=None) -> SpecificRecommendationExtractor:
    return SpecificRecommendationExtractor(ai_client=ai_client)


def get_specific_recommendation_extractor():
    return create_specific_recommendation_extractor()