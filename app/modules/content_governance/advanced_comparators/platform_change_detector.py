"""
Platform Change Detector - Módulo 38
====================================
Detector de cambios de plataforma.
Identifica si menciona cambios en plataformas (Amazon, YouTube, etc).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class PlatformChangeDetector:
    """
    Detector de cambios de plataforma.
    Identifica menciones a cambios en plataformas importantes.
    """

    def __init__(self):
        self.platform_keywords = {
            'amazon': ['amazon', 'kdp', 'kindle', 'aws'],
            'youtube': ['youtube', 'yt', 'video'],
            'google': ['google', 'ads', 'seo']
        }

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Detecta cambios de plataforma.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_changes = self._find_platform_changes(new_content)

        if existing_content:
            existing_changes = self._find_platform_changes(existing_content)
            new_only = new_changes - existing_changes

            if new_only:
                return AdvancedAnalysisResult(
                    status="platform_changes_detected",
                    confidence=0.85,
                    score=0.9,
                    message="Cambios de plataforma detectados",
                    details={
                        'new_changes': list(new_only),
                        'action': 'critical_update'
                    },
                    recommendations=["Actualizar por cambios en plataforma"]
                )

        return AdvancedAnalysisResult(
            status="no_platform_changes",
            confidence=0.9,
            score=0.5,
            message="Sin cambios de plataforma",
            details={'action': 'proceed'}
        )

    def _find_platform_changes(self, content: str) -> set:
        """Encuentra menciones a cambios de plataforma."""
        content_lower = content.lower()
        changes = set()

        for platform, keywords in self.platform_keywords.items():
            for kw in keywords:
                if kw in content_lower:
                    if any(w in content_lower for w in ['cambio', 'nuevo', 'actualización', '2024', '2025', '2026']):
                        changes.add(platform)

        return changes


def create_platform_change_detector() -> PlatformChangeDetector:
    """Factory function."""
    return PlatformChangeDetector()


__all__ = ['PlatformChangeDetector', 'create_platform_change_detector']
__module_id__ = 38