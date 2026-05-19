"""
Módulo 60: Innovation Detector
=============================
Detecta si el contenido presenta ideas nuevas/innovadoras o es contenido derivado/repetido.
Usa Ollama cuando está disponible, con fallback local por análisis de patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class InnovationResult:
    innovation_score: float
    is_innovative: bool
    novel_concepts: List[str]
    common_concepts: List[str]
    originality_percentage: float
    insights: List[str]
    is_ai_generated: bool = False


class InnovationDetector:
    NOVELTY_INDICATORS = [
        'nuevo', 'nueva', 'novedoso', 'innovador', 'innovación', 'innovacion',
        'reciente', 'updated', 'actualizado', '2024', '2025', '2026',
        'reciente', 'recientes', 'último', 'ultimo', 'latest',
        'breakthrough', 'first', 'único', 'unico', 'exclusive',
        'secret', 'secreto', 'hidden', 'desconocido', 'descubrimiento'
    ]

    DERIVED_PATTERNS = [
        r'(?:todo\s+el\s+mundo|everyone)\s+(?:sabe|knows)',
        r'(?: básico|basic)\s+de\s+siempre',
        r'(?:típico|tipico|usual|common)\s+de\s+(\w+)',
        r'(?: como\s+siempre|like\s+usual)',
        r'(?:se\s+sabe|is\s+known)\s+desde\s+(\w+)',
        r'\b(old\b|antiguo|viejo)\b(?!\s+(?:método|method|manera))'
    ]

    FRAMEWORK_KEYWORDS = ['framework', 'método', 'method', 'sistema', 'system', 'proceso', 'process', 'estrategia']
    COMMON_TOPICS = ['keyword', 'marketing', 'seo', 'cover', 'precio', 'price', 'reviews']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._detection_count = 0

    def detect(self, text: str) -> InnovationResult:
        self._detection_count += 1

        text_lower = text.lower()

        novelty_score = 0
        novel_concepts = []

        for indicator in self.NOVELTY_INDICATORS:
            if indicator in text_lower:
                novelty_score += 1
                if indicator not in novel_concepts:
                    novel_concepts.append(indicator)

        for pattern in self.DERIVED_PATTERNS:
            if re.search(pattern, text_lower):
                novelty_score -= 1

        common_concepts = []
        for topic in self.COMMON_TOPICS:
            if topic in text_lower:
                common_concepts.append(topic)

        framework_count = sum(1 for fw in self.FRAMEWORK_KEYWORDS if fw in text_lower)

        original_pct = min(max((novelty_score * 15 + framework_count * 5), 10), 95)

        innovation_score = original_pct / 100
        is_innovative = original_pct >= 60

        insights = []
        if is_innovative:
            insights.append(f"Contenido con {original_pct}% originalidad detectada")
        if novelty_score > 2:
            insights.append(f"{novelty_score} indicadores de innovación encontrados")
        if framework_count > 0:
            insights.append(f"{framework_count} frameworks/métodos únicos")

        return InnovationResult(
            innovation_score=innovation_score,
            is_innovative=is_innovative,
            novel_concepts=novel_concepts[:5],
            common_concepts=common_concepts[:5],
            originality_percentage=original_pct,
            insights=insights,
            is_ai_generated=False
        )

    def detect_with_ai(self, text: str) -> InnovationResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.detect(text)

        prompt = """Eres un detector de innovación. Analiza si el siguiente contenido presenta
ideas nuevas/innovadoras o es contenido derivado/repetido.

Responde SOLO con JSON: {"innovation_score": 0.0-1.0, "is_innovative": true/false, "novel_concepts": [...], "originality_percentage": 0-100}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return InnovationResult(
                    innovation_score=data.get('innovation_score', 0.5),
                    is_innovative=data.get('is_innovative', False),
                    novel_concepts=data.get('novel_concepts', [])[:5],
                    common_concepts=[],
                    originality_percentage=data.get('originality_percentage', 50),
                    insights=["AI Analysis"],
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI innovation detection failed, using fallback: {e}")

        return self.detect(text)

    def get_statistics(self) -> Dict:
        return {
            "total_detections": self._detection_count,
            "model": "InnovationDetector v1.0"
        }


def create_innovation_detector(ai_client=None) -> InnovationDetector:
    return InnovationDetector(ai_client=ai_client)


_global_detector: Optional[InnovationDetector] = None


def get_innovation_detector() -> InnovationDetector:
    global _global_detector
    if _global_detector is None:
        _global_detector = create_innovation_detector()
    return _global_detector