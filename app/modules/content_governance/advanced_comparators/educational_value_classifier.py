"""
Educational Value Classifier - Módulo 57
=======================================
Clasificador de valor educativo vs promocional.
Determina si contenido es educativo o promocional.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class EducationalValueClassifier:
    """
    Clasificador de valor educativo vs promocional.
    Determina la naturaleza del contenido.
    """

    def __init__(self):
        self.educational_keywords = [
            'explicar', 'enseñar', 'aprender', 'concepto',
            'ejemplo', 'tutorial', 'guía', 'cómo'
        ]
        self.promotional_keywords = [
            'comprar', 'venta', 'oferta', 'descuento',
            'promocional', 'especial', 'limited'
        ]

    def classify(
        self,
        content: str
    ) -> AdvancedAnalysisResult:
        """
        Clasifica valor educativo vs promocional.

        Args:
            content: Contenido a clasificar

        Returns:
            AdvancedAnalysisResult con clasificación
        """
        edu_count = sum(1 for kw in self.educational_keywords if kw in content.lower())
        promo_count = sum(1 for kw in self.promotional_keywords if kw in content.lower())

        if edu_count > promo_count + 1:
            return AdvancedAnalysisResult(
                status="educational",
                confidence=0.85,
                score=0.9,
                message="Contenido educativo",
                details={
                    'educational_score': edu_count,
                    'promotional_score': promo_count,
                    'action': 'preserve'
                }
            )
        elif promo_count > edu_count:
            return AdvancedAnalysisResult(
                status="promotional",
                confidence=0.85,
                score=0.4,
                message="Contenido promocional",
                details={
                    'educational_score': edu_count,
                    'promotional_score': promo_count,
                    'action': 'flag'
                },
                recommendations=["Marcar contenido promocional"]
            )
        else:
            return AdvancedAnalysisResult(
                status="mixed",
                confidence=0.7,
                score=0.6,
                message="Contenido mixto",
                details={'action': 'review'}
            )


def create_educational_value_classifier() -> EducationalValueClassifier:
    """Factory function."""
    return EducationalValueClassifier()


__all__ = ['EducationalValueClassifier', 'create_educational_value_classifier']
__module_id__ = 57