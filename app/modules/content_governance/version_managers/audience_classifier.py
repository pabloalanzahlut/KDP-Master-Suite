"""
Audience Classifier - Módulo 29
===============================
Clasificador de audiencia objetivo.
Determina si nuevas versiones apuntan a audiencia diferente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any
from . import VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class AudienceClassifier:
    """
    Clasificador de audiencia objetivo.
    Determina a quién está dirigido el contenido.
    """

    def __init__(self):
        self.audience_indicators = {
            'beginner': ['principiante', 'básico', 'cómo empezar', 'para nuevos', 'tutorial'],
            'intermediate': ['mejorar', 'avanzar', 'segundo nivel', 'optimizar'],
            'expert': ['experto', 'avanzado', 'estrategia', 'pro', 'profesional']
        }

    def classify(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> VersionManagementResult:
        """
        Clasifica audiencia objetivo.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            VersionManagementResult con clasificación
        """
        new_audience = self._classify(new_content)

        if existing_content:
            existing_audience = self._classify(existing_content)

            if new_audience != existing_audience:
                return VersionManagementResult(
                    status=ConsistencyStatus.CONSISTENT,
                    confidence=0.85,
                    message=f"Different audience: {new_audience} vs {existing_audience}",
                    details={
                        'new_audience': new_audience,
                        'existing_audience': existing_audience,
                        'action': 'keep_both_for_different_audiences'
                    }
                )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.9,
            message=f"Audiencia: {new_audience}",
            details={'audience': new_audience, 'action': 'proceed'}
        )

    def _classify(self, content: str) -> str:
        """Clasifica audiencia del contenido."""
        content_lower = content.lower()

        for audience, indicators in self.audience_indicators.items():
            if any(ind in content_lower for ind in indicators):
                return audience

        return 'intermediate'


def create_audience_classifier() -> AudienceClassifier:
    """Factory function."""
    return AudienceClassifier()


__all__ = ['AudienceClassifier', 'create_audience_classifier']
__module_id__ = 29