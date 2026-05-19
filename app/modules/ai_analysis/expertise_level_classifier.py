"""
Módulo 49: Expertise Level Classifier
====================================
Clasifica el nivel de expertise del contenido: Básico, Intermedio o Avanzado.
Usa Ollama para análisis cuando está disponible, con fallback local por análisis de vocabulario.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class ExpertiseResult:
    level: str
    confidence: float
    indicators: List[str]
    prerequisites: List[str]
    target_audience: str
    technical_score: float
    is_ai_generated: bool = False


class ExpertiseLevelClassifier:
    BASIC_INDICATORS = {
        'que es': 2, 'qué es': 2, 'introduccion': 2, 'introducción': 2,
        'conceptos basicos': 3, 'conceptos básicos': 3, 'basico': 3, 'básico': 3,
        'para principiantes': 3, 'beginner': 3, 'desde cero': 3, 'empezar': 2,
        'primeros pasos': 2, 'inicio': 2, 'empezando': 2, 'init': 2,
        'tutorial basico': 3, 'tutorial básico': 3, 'guia初学者': 2,
        'explicar': 1, 'definir': 1, 'definición': 1, 'definicion': 1
    }

    INTERMEDIATE_INDICATORS = {
        'estrategia': 2, 'optimizar': 2, 'optimization': 2,
        'mejorar': 2, 'improve': 2, 'avanzar': 2, 'nivel': 1,
        'intermedio': 3, 'intermediate': 3, 'proceso': 1,
        'implementar': 2, 'implement': 2, 'técnicas': 2, 'tecnicas': 2,
        'herramientas': 1, 'tools': 1, 'integrar': 2, 'combinar': 2,
        'aprofundir': 2, 'aprofundir': 2, 'mas alla': 2, 'más allá': 2
    }

    ADVANCED_INDICATORS = {
        'avanzado': 3, 'advanced': 3, 'experto': 3, 'expert': 3,
        'estrategia avanzada': 3, 'optimizacion avanzada': 3,
        'optimización avanzada': 3, 'sistema complejo': 3,
        'automatizacion': 2, 'automatización': 2, 'automation': 2,
        'script': 2, 'api': 3, 'backend': 2, 'algoritmo': 3,
        'procesamiento': 2, 'analytics': 2, 'metricas avanzadas': 3,
        'scalability': 3, 'escalabilidad': 3, 'framework': 2,
        'metodologia': 2, 'metodología': 2, 'research': 2,
        'experimento': 2, 'resultados': 1, 'analisis': 1, 'análisis': 1
    }

    TECHNICAL_TERMS = [
        'algoritmo', 'api', 'backend', 'database', 'sql', 'script',
        'automation', 'analytics', 'framework', 'methodology', 'system',
        'process', 'workflow', 'pipeline', 'integration', 'scalability',
        'metricas', 'métricas', 'kpi', 'roi', 'funnel', 'conversion',
        'algorithm', 'pipeline', 'architecture', 'infrastructure'
    ]

    PREREQUISITE_PATTERNS = [
        r'(?:antes|previo|necesitas)\s+(?:de\s+)?(?:tener|saber|conocer)',
        r'(?:para|tener|conocer)\s+(?:que|mínimo|minimo)',
        r'requisitos?:',
        r'prerrequisitos?:',
        r'necesitas\s+(?:tener|saber)',
        r'(?:debes|deberías)\s+saber',
        r'conocimiento\s+de',
        r'experiencia\s+en',
        r'antes\s+de\s+empezar'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str, title: str = "") -> ExpertiseResult:
        self._classification_count += 1

        text_lower = (title + " " + text).lower()
        words = re.findall(r'\b\w+\b', text_lower)

        basic_score = 0
        intermediate_score = 0
        advanced_score = 0

        for word, weight in self.BASIC_INDICATORS.items():
            if word in text_lower:
                basic_score += weight

        for word, weight in self.INTERMEDIATE_INDICATORS.items():
            if word in text_lower:
                intermediate_score += weight

        for word, weight in self.ADVANCED_INDICATORS.items():
            if word in text_lower:
                advanced_score += weight

        technical_count = sum(1 for term in self.TECHNICAL_TERMS if term in text_lower)
        technical_score = min(technical_count / 5, 1.0)

        total_score = basic_score + intermediate_score + advanced_score + (technical_score * 3)

        if advanced_score > basic_score and advanced_score > 2:
            level = 'avanzado'
            confidence = min(advanced_score / 10, 1.0)
            target_audience = 'Usuarios con experiencia previa en KDP'
        elif intermediate_score > basic_score and intermediate_score > 1:
            level = 'intermedio'
            confidence = min(intermediate_score / 8, 1.0)
            target_audience = 'Usuarios con conocimientos básicos de KDP'
        else:
            level = 'básico'
            confidence = min(max(basic_score / 8, 0.5), 1.0)
            target_audience = 'Principiantes sin experiencia en KDP'

        indicators = []
        if basic_score > 0:
            indicators.append("Contenido introductorio")
        if intermediate_score > 0:
            indicators.append("Contenido de nivel medio")
        if advanced_score > 0:
            indicators.append("Contenido especializado")
        if technical_score > 0.3:
            indicators.append("Alto contenido técnico")
        if technical_score > 0.6:
            indicators.append("Requiere conocimientos técnicos")

        prerequisites = self._extract_prerequisites(text)

        return ExpertiseResult(
            level=level,
            confidence=confidence,
            indicators=indicators,
            prerequisites=prerequisites,
            target_audience=target_audience,
            technical_score=technical_score,
            is_ai_generated=False
        )

    def _extract_prerequisites(self, text: str) -> List[str]:
        prerequisites = []
        for pattern in self.PREREQUISITE_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if len(match) > 10:
                    prerequisites.append(match[:100])

        return list(set(prerequisites))[:3]

    def classify_with_ai(self, text: str, title: str = "") -> ExpertiseResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text, title)

        prompt = """Eres un clasificador de nivel de expertise para contenido KDP.
Analiza el siguiente texto y determina el nivel: básico, intermedio o avanzado.

Considera: vocabulario técnico usado, profundidad de los conceptos,
y qué conocimientos previos necesita el lector.

Responde SOLO con JSON: {"level": "básico/intermedio/avanzado", "confidence": 0.0-1.0, "target_audience": "...", "technical_score": 0.0-1.0}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return ExpertiseResult(
                    level=data.get('level', 'básico'),
                    confidence=data.get('confidence', 0.5),
                    indicators=["AI Analysis"],
                    prerequisites=self._extract_prerequisites(text),
                    target_audience=data.get('target_audience', ''),
                    technical_score=data.get('technical_score', 0.5),
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI expertise classification failed, using fallback: {e}")

        return self.classify(text, title)

    def get_statistics(self) -> Dict:
        return {
            "total_classifications": self._classification_count,
            "model": "ExpertiseLevelClassifier v1.0"
        }


def create_expertise_level_classifier(ai_client=None) -> ExpertiseLevelClassifier:
    return ExpertiseLevelClassifier(ai_client=ai_client)


_global_classifier: Optional[ExpertiseLevelClassifier] = None


def get_expertise_level_classifier() -> ExpertiseLevelClassifier:
    global _global_classifier
    if _global_classifier is None:
        _global_classifier = create_expertise_level_classifier()
    return _global_classifier