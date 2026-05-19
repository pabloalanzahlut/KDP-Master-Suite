"""
Perspective Detector - Módulo 22
================================
Detector de perspectivas múltiples.
Identifica si nuevo contenido ofrece perspectiva diferente al existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import PerspectiveType, VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class PerspectiveDetector:
    """
    Detector de perspectiva del contenido.
    Identifica si el contenido está desde perspectiva de vendedor/comprador/experto.
    """

    def __init__(self):
        self.perspective_indicators = {
            PerspectiveType.SELLER: ['vender', 'producto', 'lanzar', 'publicar', 'crear', 'business', 'estrategia'],
            PerspectiveType.BUYER: ['comprar', 'leer', 'buscar', 'necesitar', 'resolver', 'problema', 'beneficio'],
            PerspectiveType.EXPERT: ['avanzado', 'técnico', 'optimizar', 'escalar', 'automatizar', 'sistema'],
            PerspectiveType.BEGINNER: ['principiante', 'básico', 'primero', 'iniciar', 'empezar', 'cómo'],
        }

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> VersionManagementResult:
        """
        Detecta perspectiva del contenido.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            VersionManagementResult con detección de perspectiva
        """
        new_perspective = self._detect_perspective(new_content)

        if existing_content:
            existing_perspective = self._detect_perspective(existing_content)

            if new_perspective != existing_perspective:
                return VersionManagementResult(
                    status=ConsistencyStatus.CONSISTENT,
                    confidence=0.80,
                    message=f"Perspectiva diferente detectada",
                    details={
                        'new_perspective': new_perspective.value,
                        'existing_perspective': existing_perspective.value,
                        'action': 'keep_both_different_perspectives'
                    },
                    recommendations=["Mantener ambas perspectivas"]
                )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.85,
            message=f"Perspectiva: {new_perspective.value}",
            details={
                'perspective': new_perspective.value,
                'action': 'proceed'
            }
        )

    def _detect_perspective(self, content: str) -> PerspectiveType:
        """Detecta la perspectiva del contenido."""
        content_lower = content.lower()
        scores = {pt: 0 for pt in PerspectiveType}

        for perspective, indicators in self.perspective_indicators.items():
            for indicator in indicators:
                if indicator in content_lower:
                    scores[perspective] += 1

        if max(scores.values()) == 0:
            return PerspectiveType.MIXED

        return max(scores, key=scores.get)


def create_perspective_detector() -> PerspectiveDetector:
    """Factory function."""
    return PerspectiveDetector()


__all__ = ['PerspectiveDetector', 'create_perspective_detector']
__module_id__ = 22