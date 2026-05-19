"""
Algorithm Change Detector - Módulo 50
====================================
Detector de cambios de algoritmo/SEO.
Identifica menciones a cambios de algoritmos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class AlgorithmChangeDetector:
    """
    Detector de cambios de algoritmo.
    Identifica menciones a cambios en algoritmos de búsqueda.
    """

    def __init__(self):
        self.algorithm_keywords = [
            'algoritmo', 'google', 'amazon a9', 'seo',
            'actualización', 'cambio', 'nuevo algoritmo'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Detecta cambios de algoritmo.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_mentions = [kw for kw in self.algorithm_keywords if kw in new_content.lower()]

        if existing_content:
            existing_mentions = [kw for kw in self.algorithm_keywords if kw in existing_content.lower()]
            new_only = [m for m in new_mentions if m not in existing_mentions]

            if new_only:
                return AdvancedAnalysisResult(
                    status="algorithm_changes",
                    confidence=0.95,
                    score=1.0,
                    message="Cambios de algoritmo detectados - actualización crítica",
                    details={
                        'changes': new_only,
                        'action': 'mandatory_update'
                    },
                    recommendations=["Actualización por cambio de algoritmo"]
                )

        if new_mentions:
            return AdvancedAnalysisResult(
                status="has_algorithm_content",
                confidence=0.8,
                score=0.7,
                message="Contenido con menciones de algoritmo",
                details={'mentions': new_mentions, 'action': 'review'}
            )

        return AdvancedAnalysisResult(
            status="no_algorithm_changes",
            confidence=0.9,
            score=0.5,
            message="Sin cambios de algoritmo",
            details={'action': 'proceed'}
        )


def create_algorithm_change_detector() -> AlgorithmChangeDetector:
    """Factory function."""
    return AlgorithmChangeDetector()


__all__ = ['AlgorithmChangeDetector', 'create_algorithm_change_detector']
__module_id__ = 50