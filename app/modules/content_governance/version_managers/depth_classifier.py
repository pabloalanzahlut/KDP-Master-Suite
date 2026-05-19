"""
Depth Classifier - Módulo 23
============================
Clasificador de nivel de profundidad.
Compara profundidad técnica entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any
from . import DepthLevel, VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class DepthClassifier:
    """
    Clasificador de profundidad técnica.
    Determina si el contenido es introductorio, intermedio, avanzado o experto.
    """

    def __init__(self):
        self.depth_indicators = {
            DepthLevel.INTRODUCTORY: ['básico', 'introducción', 'primero', 'qué es', 'cómo empezar', 'para principiantes'],
            DepthLevel.INTERMEDIATE: ['avanzar', 'mejorar', 'optimizar', 'segundo nivel', 'técnicas'],
            DepthLevel.ADVANCED: ['experto', 'profesional', 'estrategia', 'sistema', 'automatizar', 'escalar'],
            DepthLevel.EXPERT: ['avanzado', 'case study', 'análisis profundo', 'metodología', 'investigación'],
        }

    def classify(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> VersionManagementResult:
        """
        Clasifica profundidad del contenido.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            VersionManagementResult con clasificación de profundidad
        """
        new_depth = self._classify_depth(new_content)

        if existing_content:
            existing_depth = self._classify_depth(existing_content)

            if abs(self._depth_to_level(new_depth) - self._depth_to_level(existing_depth)) >= 2:
                return VersionManagementResult(
                    status=ConsistencyStatus.CONSISTENT,
                    confidence=0.85,
                    message=f"Profundidades diferentes",
                    details={
                        'new_depth': new_depth.value,
                        'existing_depth': existing_depth.value,
                        'action': 'keep_both_different_levels'
                    },
                    recommendations=[f"Conservar contenido para nivel {new_depth.value} y {existing_depth.value}"]
                )

            if new_depth == existing_depth:
                return VersionManagementResult(
                    status=ConsistencyStatus.CONSISTENT,
                    confidence=0.90,
                    message=f"Misma profundidad: {new_depth.value}",
                    details={
                        'depth': new_depth.value,
                        'action': 'fuse_or_overwrite'
                    }
                )

        return VersionManagementResult(
            status=ConsistencyStatus.NEEDS_REVIEW,
            confidence=0.8,
            message=f"Profundidad: {new_depth.value}",
            details={
                'depth': new_depth.value,
                'action': 'classify_and_proceed'
            }
        )

    def _classify_depth(self, content: str) -> DepthLevel:
        """Clasifica la profundidad del contenido."""
        content_lower = content.lower()
        scores = {dl: 0 for dl in DepthLevel}

        for depth, indicators in self.depth_indicators.items():
            for indicator in indicators:
                if indicator in content_lower:
                    scores[depth] += 1

        if max(scores.values()) == 0:
            return DepthLevel.INTERMEDIATE

        return max(scores, key=scores.get)

    def _depth_to_level(self, depth: DepthLevel) -> int:
        """Convierte profundidad a nivel numérico."""
        levels = {
            DepthLevel.INTRODUCTORY: 1,
            DepthLevel.INTERMEDIATE: 2,
            DepthLevel.ADVANCED: 3,
            DepthLevel.EXPERT: 4
        }
        return levels.get(depth, 2)


def create_depth_classifier() -> DepthClassifier:
    """Factory function."""
    return DepthClassifier()


__all__ = ['DepthClassifier', 'create_depth_classifier']
__module_id__ = 23