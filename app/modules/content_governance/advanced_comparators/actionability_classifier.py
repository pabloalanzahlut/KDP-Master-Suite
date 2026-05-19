"""
Actionability Classifier - Módulo 35
===================================
Clasificador de accionabilidad.
Compara qué tan accionable/práctico es el contenido.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import ActionabilityLevel, AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class ActionabilityClassifier:
    """
    Clasificador de accionabilidad.
    Evalúa si el contenido es práctico y accionable.
    """

    def __init__(self):
        self.actionable_patterns = [
            r'paso \d+', r'pasos:', r'instrucciones',
            r'cómo hacer', r'tutorial', r'guía',
            r'clicks? ', r'clic', r'botón', r'menú'
        ]

    def classify(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Clasifica accionabilidad del contenido.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            AdvancedAnalysisResult con clasificación
        """
        new_level = self._classify_actionability(new_content)

        if existing_content:
            existing_level = self._classify_actionability(existing_content)

            if new_level.value > existing_level.value:
                return AdvancedAnalysisResult(
                    status="new_more_actionable",
                    confidence=0.85,
                    score=new_level.value / 3.0,
                    message="Nuevo contenido más accionable",
                    details={
                        'new_level': new_level.name,
                        'existing_level': existing_level.name,
                        'action': 'update_recommended'
                    }
                )

        score_map = {'high': 1.0, 'moderate': 0.6, 'low': 0.3}
        return AdvancedAnalysisResult(
            status="neutral",
            confidence=0.8,
            score=score_map.get(new_level.name, 0.5),
            message=f"Nivel de accionabilidad: {new_level.name}",
            details={'level': new_level.name, 'action': 'proceed'}
        )

    def _classify_actionability(self, content: str) -> ActionabilityLevel:
        """Clasifica nivel de accionabilidad."""
        import re

        actionable_count = 0
        for pattern in self.actionable_patterns:
            if re.search(pattern, content.lower()):
                actionable_count += 1

        if actionable_count >= 3:
            return ActionabilityLevel.HIGH
        elif actionable_count >= 1:
            return ActionabilityLevel.MODERATE
        else:
            return ActionabilityLevel.LOW


def create_actionability_classifier() -> ActionabilityClassifier:
    """Factory function."""
    return ActionabilityClassifier()


__all__ = ['ActionabilityClassifier', 'create_actionability_classifier']
__module_id__ = 35