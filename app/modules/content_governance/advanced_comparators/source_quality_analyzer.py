"""
Source Quality Analyzer - Módulo 33
==================================
Analista de calidad de fuentes citadass.
Evalúa calidad de referencias/bibliografía entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import SourceQuality, AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class SourceQualityAnalyzer:
    """
    Analizador de calidad de fuentes.
    Evalúa la calidad de las referencias y bibliografía.
    """

    def __init__(self):
        self.high_quality_patterns = [
            r'academic', r'research', r'study', r'journal',
            r'official', r'documentation', r'amazon\.com', r'wikipedia'
        ]
        self.low_quality_patterns = [
            r'blog personal', r'opinión', r'sin fuente', r'así creo'
        ]

    def analyze(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Analiza calidad de fuentes.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_quality = self._assess_quality(new_content)

        if existing_content:
            existing_quality = self._assess_quality(existing_content)
            if new_quality.value > existing_quality.value:
                return AdvancedAnalysisResult(
                    status="new_better",
                    confidence=0.85,
                    score=new_quality.value / 3.0,
                    message=f"Nueva fuente de mayor calidad: {new_quality.value}",
                    details={
                        'new_quality': new_quality.value,
                        'existing_quality': existing_quality.value,
                        'action': 'prioritize_new'
                    }
                )
            elif existing_quality.value > new_quality.value:
                return AdvancedAnalysisResult(
                    status="existing_better",
                    confidence=0.85,
                    score=new_quality.value / 3.0,
                    message=f"Fuente existente de mayor calidad",
                    details={
                        'new_quality': new_quality.value,
                        'existing_quality': existing_quality.value,
                        'action': 'preserve_existing'
                    }
                )

        return AdvancedAnalysisResult(
            status="neutral",
            confidence=0.8,
            score=new_quality.value / 3.0,
            message=f"Calidad de fuente: {new_quality.name}",
            details={'quality': new_quality.name, 'action': 'proceed'}
        )

    def _assess_quality(self, content: str) -> SourceQuality:
        """Evalúa calidad de fuentes en el contenido."""
        content_lower = content.lower()

        high_count = sum(1 for p in self.high_quality_patterns if re.search(p, content_lower))
        low_count = sum(1 for p in self.low_quality_patterns if p in content_lower)

        if high_count > low_count + 1:
            return SourceQuality.HIGH
        elif low_count > high_count:
            return SourceQuality.LOW
        else:
            return SourceQuality.MEDIUM


def create_source_quality_analyzer() -> SourceQualityAnalyzer:
    """Factory function."""
    return SourceQualityAnalyzer()


__all__ = ['SourceQualityAnalyzer', 'create_source_quality_analyzer']
__module_id__ = 33