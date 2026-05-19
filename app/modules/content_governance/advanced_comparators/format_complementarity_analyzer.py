"""
Format Complementarity Analyzer - Módulo 49
==========================================
Analista de complementariedad de formatos.
Determina si diferentes formatos se complementan.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class FormatComplementarityAnalyzer:
    """
    Analizador de complementariedad de formatos.
    Determina si diferentes formatos se complementan.
    """

    def __init__(self):
        self.formats = {
            'video': ['video', 'youtube', 'webinar', 'grabación'],
            'texto': ['artículo', 'blog', 'pdf', 'libro'],
            'audio': ['podcast', 'audio', 'entrevista']
        }

    def analyze(
        self,
        new_format: str,
        existing_formats: list
    ) -> AdvancedAnalysisResult:
        """
        Analiza complementariedad de formatos.

        Args:
            new_format: Formato del nuevo contenido
            existing_formats: Formatos existentes

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_type = self._detect_format_type(new_format)

        if new_type in existing_formats:
            return AdvancedAnalysisResult(
                status="duplicate_format",
                confidence=0.85,
                score=0.3,
                message="Mismo formato existente",
                details={
                    'new_format': new_type,
                    'existing_formats': existing_formats,
                    'action': 'review_need'
                }
            )

        return AdvancedAnalysisResult(
            status="complementary_format",
            confidence=0.9,
            score=0.9,
            message="Formato complementario",
            details={
                'new_format': new_type,
                'existing_formats': existing_formats,
                'action': 'add'
            }
        )

    def _detect_format_type(self, content: str) -> str:
        """Detecta tipo de formato."""
        content_lower = content.lower()

        for format_type, keywords in self.formats.items():
            if any(kw in content_lower for kw in keywords):
                return format_type

        return 'unknown'


def create_format_complementarity_analyzer() -> FormatComplementarityAnalyzer:
    """Factory function."""
    return FormatComplementarityAnalyzer()


__all__ = ['FormatComplementarityAnalyzer', 'create_format_complementarity_analyzer']
__module_id__ = 49