"""
Branding Consistency Analyzer - Módulo 52
==========================================
Analista de consistencia de branding/voz.
Verifica consistencia de voz/tono con KB existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class BrandingConsistencyAnalyzer:
    """
    Analizador de consistencia de branding.
    Verifica consistencia de voz y tono.
    """

    def __init__(self):
        self.formal_tones = ['profesional', 'formal', 'técnico']
        self.informal_tones = ['fácil', 'simple', 'amigable', 'joven']

    def analyze(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Analiza consistencia de branding.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_tone = self._detect_tone(new_content)

        if existing_content:
            existing_tone = self._detect_tone(existing_content)

            if new_tone != existing_tone:
                return AdvancedAnalysisResult(
                    status="tone_mismatch",
                    confidence=0.8,
                    score=0.4,
                    message=f"Inconsistencia de tono: {new_tone} vs {existing_tone}",
                    details={
                        'new_tone': new_tone,
                        'existing_tone': existing_tone,
                        'action': 'review_tone'
                    },
                    recommendations=["Ajustar tono para consistencia"]
                )

        return AdvancedAnalysisResult(
            status="consistent_tone",
            confidence=0.85,
            score=0.9,
            message=f"Tono consistente: {new_tone}",
            details={'tone': new_tone, 'action': 'proceed'}
        )

    def _detect_tone(self, content: str) -> str:
        """Detecta tono del contenido."""
        content_lower = content.lower()

        formal_count = sum(1 for t in self.formal_tones if t in content_lower)
        informal_count = sum(1 for t in self.informal_tones if t in content_lower)

        if formal_count > informal_count:
            return 'formal'
        elif informal_count > formal_count:
            return 'informal'
        else:
            return 'neutral'


def create_branding_consistency_analyzer() -> BrandingConsistencyAnalyzer:
    """Factory function."""
    return BrandingConsistencyAnalyzer()


__all__ = ['BrandingConsistencyAnalyzer', 'create_branding_consistency_analyzer']
__module_id__ = 52