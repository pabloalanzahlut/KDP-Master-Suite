"""
Best Practices Evolution Detector - Módulo 47
=============================================
Detector de evolución de mejores prácticas.
Identifica cambios en mejores prácticas del sector.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class BestPracticesEvolutionDetector:
    """
    Detector de evolución de mejores prácticas.
    Identifica cambios en las mejores prácticas del sector.
    """

    def __init__(self):
        self.new_practice_keywords = [
            'nueva estrategia', 'nuevo método', 'actualizado',
            'mejor práctica', '2025', '2026', 'tendencia'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Detecta evolución de mejores prácticas.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_practices = sum(1 for kw in self.new_practice_keywords if kw in new_content.lower())

        if existing_content:
            existing_practices = sum(1 for kw in self.new_practice_keywords if kw in existing_content.lower())

            if new_practices > existing_practices:
                return AdvancedAnalysisResult(
                    status="practices_evolved",
                    confidence=0.8,
                    score=0.8,
                    message="Nuevas mejores prácticas detectadas",
                    details={
                        'new_practices_count': new_practices,
                        'existing_practices_count': existing_practices,
                        'action': 'update_recommended'
                    }
                )

        if new_practices > 0:
            return AdvancedAnalysisResult(
                status="has_new_practices",
                confidence=0.75,
                score=0.6,
                message="Contenido con nuevas prácticas",
                details={'practices_count': new_practices, 'action': 'review'}
            )

        return AdvancedAnalysisResult(
            status="no_new_practices",
            confidence=0.85,
            score=0.5,
            message="Sin nuevas mejores prácticas",
            details={'action': 'proceed'}
        )


def create_best_practices_evolution_detector() -> BestPracticesEvolutionDetector:
    """Factory function."""
    return BestPracticesEvolutionDetector()


__all__ = ['BestPracticesEvolutionDetector', 'create_best_practices_evolution_detector']
__module_id__ = 47