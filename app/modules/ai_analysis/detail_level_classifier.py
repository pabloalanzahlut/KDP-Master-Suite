"""
Módulo 93: Detail Level Classifier
==================================
Clasifica el nivel de detalle del contenido (introductorio/intermedio/avanzado).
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
class DetailLevelResult:
    level: str
    confidence: float
    indicators: List[str]
    summary: str
    is_ai_generated: bool = False


class DetailLevelClassifier:
    INTRODUCTORY_KEYWORDS = ['básico', 'basic', 'introducción', 'introduction', 'principiante', 'beginner', 'fundamentos', 'fundamentals', 'primeros pasos', 'first steps', 'empezar', 'getting started']
    INTERMEDIATE_KEYWORDS = ['intermedio', 'intermediate', 'medio', 'medium', 'avanzado pero', 'advanced but', 'conocimiento previo', 'previous knowledge', 'continuar', 'continue']
    ADVANCED_KEYWORDS = ['avanzado', 'advanced', 'experto', 'expert', 'profesional', 'professional', 'complejo', 'complex', 'detallado', 'detailed', 'exhaustivo', 'exhaustive']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> DetailLevelResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        intro_count = sum(1 for kw in self.INTRODUCTORY_KEYWORDS if kw in text_lower)
        inter_count = sum(1 for kw in self.INTERMEDIATE_KEYWORDS if kw in text_lower)
        adv_count = sum(1 for kw in self.ADVANCED_KEYWORDS if kw in text_lower)
        
        indicators = []
        if intro_count > 0: indicators.append('introductorio')
        if inter_count > 0: indicators.append('intermedio')
        if adv_count > 0: indicators.append('avanzado')
        
        if adv_count > intro_count and adv_count > inter_count:
            level = 'avanzado'
            confidence = min(0.5 + adv_count * 0.15, 1.0)
        elif inter_count > intro_count:
            level = 'intermedio'
            confidence = min(0.5 + inter_count * 0.15, 1.0)
        else:
            level = 'introductorio'
            confidence = min(0.5 + intro_count * 0.15, 1.0)
        
        return DetailLevelResult(
            level=level,
            confidence=confidence,
            indicators=indicators,
            summary=f"Nivel: {level} (confianza: {int(confidence*100)}%). Indicadores: {', '.join(indicators) if indicators else 'Ninguno'}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> DetailLevelResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = "Clasifica el nivel de detalle del contenido (introductorio/intermedio/avanzado). Responde SOLO con JSON: {\"level\": \"introductorio/intermedio/avanzado\", \"confidence\": 0.0-1.0, \"indicators\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return DetailLevelResult(data.get('level','introductorio'), data.get('confidence',0.5), data.get('indicators',[]), f"Nivel: {data.get('level','introductorio')}", True)
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "DetailLevelClassifier v1.0"}


def create_detail_level_classifier(ai_client=None) -> DetailLevelClassifier:
    return DetailLevelClassifier(ai_client=ai_client)


def get_detail_level_classifier():
    return create_detail_level_classifier()