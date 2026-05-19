"""
Regulatory Change Detector - Módulo 44
=====================================
Detector de cambios regulatorios/legaless.
Identifica menciones a cambios legales/normativos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class RegulatoryChangeDetector:
    """
    Detector de cambios regulatorios.
    Identifica menciones a cambios legales o normativos.
    """

    def __init__(self):
        self.legal_keywords = [
            'ley', 'regulación', 'norma', 'legal', 'fiscal',
            'GDPR', 'RGPD', 'tributario', 'compliance', 'actualización legal'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Detecta cambios regulatorios.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_changes = [kw for kw in self.legal_keywords if kw in new_content.lower()]

        if existing_content:
            existing_changes = [kw for kw in self.legal_keywords if kw in existing_content.lower()]
            new_only = [c for c in new_changes if c not in existing_changes]

            if new_only:
                return AdvancedAnalysisResult(
                    status="regulatory_changes",
                    confidence=0.95,
                    score=1.0,
                    message="Cambios regulatorios detectados - actualización crítica",
                    details={
                        'new_changes': new_only,
                        'action': 'mandatory_update'
                    },
                    recommendations=["Actualización legal obligatoria"]
                )

        if new_changes:
            return AdvancedAnalysisResult(
                status="has_legal_content",
                confidence=0.8,
                score=0.7,
                message="Contenido con referencias legales",
                details={'legal_terms': new_changes, 'action': 'review'}
            )

        return AdvancedAnalysisResult(
            status="no_regulatory_changes",
            confidence=0.9,
            score=0.5,
            message="Sin cambios regulatorios",
            details={'action': 'proceed'}
        )


def create_regulatory_change_detector() -> RegulatoryChangeDetector:
    """Factory function."""
    return RegulatoryChangeDetector()


__all__ = ['RegulatoryChangeDetector', 'create_regulatory_change_detector']
__module_id__ = 44