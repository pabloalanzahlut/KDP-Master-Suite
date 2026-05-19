"""
Methodology Consistency Detector - Módulo 59
=============================================
Detector de consistencia de metodología.
Verifica si metodología es consistente con KB.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class MethodologyConsistencyDetector:
    """
    Detector de consistencia de metodología.
    Verifica si la metodología es consistente con la KB.
    """

    def __init__(self):
        self.methodology_keywords = [
            'metodología', 'proceso', 'sistema', 'estrategia',
            'enfoque', 'marco', 'framework', 'procedimiento'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: str
    ) -> AdvancedAnalysisResult:
        """
        Detecta consistencia de metodología.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_methods = [kw for kw in self.methodology_keywords if kw in new_content.lower()]
        existing_methods = [kw for kw in self.methodology_keywords if kw in existing_content.lower()]

        if not new_methods or not existing_methods:
            return AdvancedAnalysisResult(
                status="no_methodology",
                confidence=0.8,
                score=0.5,
                message="Sin metodología detectada",
                details={'action': 'proceed'}
            )

        consistency = len([m for m in new_methods if m in existing_methods]) / max(len(new_methods), 1)

        if consistency >= 0.7:
            return AdvancedAnalysisResult(
                status="consistent_methodology",
                confidence=0.9,
                score=0.9,
                message="Metodología consistente con KB",
                details={
                    'consistency': consistency,
                    'action': 'proceed'
                }
            )
        else:
            return AdvancedAnalysisResult(
                status="inconsistent_methodology",
                confidence=0.8,
                score=0.4,
                message="Metodología diferente a KB",
                details={
                    'consistency': consistency,
                    'new_methods': new_methods,
                    'action': 'review'
                },
                recommendations=["Revisar metodología vs KB"]
            )


def create_methodology_consistency_detector() -> MethodologyConsistencyDetector:
    """Factory function."""
    return MethodologyConsistencyDetector()


__all__ = ['MethodologyConsistencyDetector', 'create_methodology_consistency_detector']
__module_id__ = 59