"""
Módulo 59: Thematic Completeness Analyzer
=========================================
Analiza la cobertura y completitud temática del contenido.
Usa Ollama cuando está disponible, con fallback local por análisis de temas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CompletenessResult:
    completeness_score: float
    covered_topics: List[str]
    missing_topics: List[str]
    coverage_percentage: float
    depth_analysis: str
    recommendations: List[str]
    is_ai_generated: bool = False


class ThematicCompletenessAnalyzer:
    CORE_TOPICS = {
        'kdp_publishing': ['kdp', 'kindle', 'publishing', 'publicar', 'ebook', 'libro digital'],
        'marketing': ['marketing', 'promoción', 'promocion', 'ventas', 'publicidad', 'ads'],
        'keywords': ['keyword', 'keywords', 'palabras clave', 'search terms'],
        'cover_design': ['cover', 'portada', 'diseño', 'design', 'cubierta'],
        'pricing': ['precio', 'pricing', 'precio', 'royalty', 'royalties'],
        'reviews': ['reviews', 'reseñas', 'resenas', 'calificaciones', 'rating']
    }

    ADVANCED_TOPICS = ['estrategia', 'analytics', 'automatización', 'seo', 'funnel', 'conversión']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> CompletenessResult:
        self._analysis_count += 1

        text_lower = text.lower()
        covered_topics = []
        missing_topics = []

        for topic, keywords in self.CORE_TOPICS.items():
            if any(kw in text_lower for kw in keywords):
                covered_topics.append(topic)
            else:
                missing_topics.append(topic)

        coverage_pct = (len(covered_topics) / len(self.CORE_TOPICS)) * 100

        advanced_count = sum(1 for t in self.ADVANCED_TOPICS if t in text_lower)
        depth_score = min(advanced_count / 3, 1.0)

        completeness = (coverage_pct * 0.6 + depth_score * 40) / 100
        completeness_score = min(completeness, 1.0)

        recommendations = []
        if coverage_pct < 50:
            recommendations.append("Falta cobertura de temas básicos")
        if missing_topics:
            recommendations.append(f"Considera agregar: {', '.join(missing_topics[:3])}")
        if depth_score < 0.3:
            recommendations.append("Contenido superficial - considera profundidad")

        depth_analysis = f"Cobertura: {coverage_pct:.0f}% de temas core. Profundidad: {depth_score:.1f}/1.0"

        return CompletenessResult(
            completeness_score=completeness_score,
            covered_topics=covered_topics,
            missing_topics=missing_topics,
            coverage_percentage=coverage_pct,
            depth_analysis=depth_analysis,
            recommendations=recommendations[:3],
            is_ai_generated=False
        )

    def analyze_with_ai(self, text: str) -> CompletenessResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)

        prompt = """Eres un analizador de completitud temática. Evalúa qué tan completo es el siguiente contenido
identificando: temas cubiertos, temas faltantes, y nivel de profundidad.

Responde SOLO con JSON: {"completeness_score": 0.0-1.0, "covered_topics": [...], "missing_topics": [...], "depth_analysis": "...", "recommendations": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return CompletenessResult(
                    completeness_score=data.get('completeness_score', 0.5),
                    covered_topics=data.get('covered_topics', []),
                    missing_topics=data.get('missing_topics', []),
                    coverage_percentage=data.get('completeness_score', 0.5) * 100,
                    depth_analysis=data.get('depth_analysis', ''),
                    recommendations=data.get('recommendations', [])[:3],
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI completeness analysis failed, using fallback: {e}")

        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {
            "total_analyses": self._analysis_count,
            "model": "ThematicCompletenessAnalyzer v1.0"
        }


def create_thematic_completeness_analyzer(ai_client=None) -> ThematicCompletenessAnalyzer:
    return ThematicCompletenessAnalyzer(ai_client=ai_client)


_global_analyzer: Optional[ThematicCompletenessAnalyzer] = None


def get_thematic_completeness_analyzer() -> ThematicCompletenessAnalyzer:
    global _global_analyzer
    if _global_analyzer is None:
        _global_analyzer = create_thematic_completeness_analyzer()
    return _global_analyzer