"""
Roadmap Relevance Predictor - Módulo 60
========================================
Predictor de relevancia para roadmap.
Evalúa relevancia para roadmap del proyecto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class RoadmapRelevancePredictor:
    """
    Predictor de relevancia para roadmap.
    Evalúa la relevancia del contenido para el roadmap del proyecto.
    """

    def __init__(self):
        self.roadmap_keywords = [
            'Q1', 'Q2', 'Q3', 'Q4', '2024', '2025', '2026',
            'objetivo', 'plan', 'estrategia', ' roadmap'
        ]

    def predict(
        self,
        content: str,
        current_quarter: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Predice relevancia para roadmap.

        Args:
            content: Contenido a analizar
            current_quarter: Trimestre actual

        Returns:
            AdvancedAnalysisResult con predicción
        """
        keyword_count = sum(1 for kw in self.roadmap_keywords if kw in content.lower())

        if keyword_count >= 3:
            return AdvancedAnalysisResult(
                status="high_roadmap_relevance",
                confidence=0.85,
                score=0.9,
                message="Alta relevancia para roadmap",
                details={
                    'keyword_count': keyword_count,
                    'action': 'prioritize'
                },
                recommendations=["Contenido alineado con roadmap - priorizar"]
            )
        elif keyword_count >= 1:
            return AdvancedAnalysisResult(
                status="medium_roadmap_relevance",
                confidence=0.75,
                score=0.6,
                message="Relevancia media para roadmap",
                details={'keyword_count': keyword_count, 'action': 'consider'}
            )
        else:
            return AdvancedAnalysisResult(
                status="low_roadmap_relevance",
                confidence=0.8,
                score=0.3,
                message="Baja relevancia para roadmap",
                details={'action': 'proceed'}
            )


def create_roadmap_relevance_predictor() -> RoadmapRelevancePredictor:
    """Factory function."""
    return RoadmapRelevancePredictor()


__all__ = ['RoadmapRelevancePredictor', 'create_roadmap_relevance_predictor']
__module_id__ = 60