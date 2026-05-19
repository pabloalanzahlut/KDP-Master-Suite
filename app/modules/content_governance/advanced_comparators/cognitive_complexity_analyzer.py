"""
Cognitive Complexity Analyzer - Módulo 43
========================================
Analista de complejidad cognitiva.
Compara nivel de complejidad entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class CognitiveComplexityAnalyzer:
    """
    Analizador de complejidad cognitiva.
    Compara el nivel de complejidad entre versiones.
    """

    def __init__(self):
        self.simple_indicators = ['básico', 'simple', 'fácil', 'para principiantes']
        self.complex_indicators = ['avanzado', 'complejo', 'técnico', 'profesional']

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> AdvancedAnalysisResult:
        """
        Analiza complejidad cognitiva.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_complexity = self._measure_complexity(new_content)
        existing_complexity = self._measure_complexity(existing_content)

        diff = new_complexity - existing_complexity

        if diff > 0.3:
            return AdvancedAnalysisResult(
                status="more_complex",
                confidence=0.85,
                score=new_complexity,
                message="Nuevo contenido más complejo",
                details={
                    'new_complexity': new_complexity,
                    'existing_complexity': existing_complexity,
                    'action': 'keep_both_levels'
                }
            )
        elif diff < -0.3:
            return AdvancedAnalysisResult(
                status="less_complex",
                confidence=0.85,
                score=new_complexity,
                message="Nuevo contenido más simple",
                details={
                    'new_complexity': new_complexity,
                    'existing_complexity': existing_complexity,
                    'action': 'keep_both_levels'
                }
            )
        else:
            return AdvancedAnalysisResult(
                status="similar_complexity",
                confidence=0.9,
                score=new_complexity,
                message="Complejidad similar",
                details={'action': 'proceed'}
            )

    def _measure_complexity(self, content: str) -> float:
        """Mide complejidad del contenido."""
        content_lower = content.lower()

        simple_count = sum(1 for ind in self.simple_indicators if ind in content_lower)
        complex_count = sum(1 for ind in self.complex_indicators if ind in content_lower)

        sentences = len(re.findall(r'[.!?]+', content))
        words = len(content.split())

        avg_sentence_length = words / max(sentences, 1)

        complexity = (complex_count - simple_count) / 10.0
        complexity += min(avg_sentence_length / 50.0, 0.5)

        return max(0.0, min(1.0, complexity))


def create_cognitive_complexity_analyzer() -> CognitiveComplexityAnalyzer:
    """Factory function."""
    return CognitiveComplexityAnalyzer()


__all__ = ['CognitiveComplexityAnalyzer', 'create_cognitive_complexity_analyzer']
__module_id__ = 43