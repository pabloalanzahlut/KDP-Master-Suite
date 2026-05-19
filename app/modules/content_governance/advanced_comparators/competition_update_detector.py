"""
Competition Update Detector - Módulo 53
======================================
Detector de actualización de competencia.
Identifica menciones a cambios en competencia/mercado.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class CompetitionUpdateDetector:
    """
    Detector de actualizaciones de competencia.
    Identifica menciones a cambios en el mercado o competidores.
    """

    def __init__(self):
        self.competition_keywords = [
            'competencia', 'competidor', 'rival', 'alternativa',
            'kdp plus', 'other platforms', 'amazon', 'other'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Detecta actualizaciones de competencia.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_mentions = [kw for kw in self.competition_keywords if kw in new_content.lower()]

        if existing_content:
            existing_mentions = [kw for kw in self.competition_keywords if kw in existing_content.lower()]
            new_only = [m for m in new_mentions if m not in existing_mentions]

            if new_only:
                return AdvancedAnalysisResult(
                    status="competition_updates",
                    confidence=0.85,
                    score=0.8,
                    message="Actualizaciones de competencia detectadas",
                    details={
                        'updates': new_only,
                        'action': 'update_analysis'
                    },
                    recommendations=["Actualizar análisis de mercado"]
                )

        return AdvancedAnalysisResult(
            status="no_competition_updates",
            confidence=0.85,
            score=0.5,
            message="Sin actualizaciones de competencia",
            details={'action': 'proceed'}
        )


def create_competition_update_detector() -> CompetitionUpdateDetector:
    """Factory function."""
    return CompetitionUpdateDetector()


__all__ = ['CompetitionUpdateDetector', 'create_competition_update_detector']
__module_id__ = 53