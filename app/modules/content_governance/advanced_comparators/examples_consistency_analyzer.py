"""
Examples Consistency Analyzer - Módulo 40
==========================================
Analista de consistencia de ejemplos/casos.
Compara calidad y relevancia de ejemplos entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class ExamplesConsistencyAnalyzer:
    """
    Analizador de consistencia de ejemplos.
    Compara la calidad de ejemplos entre versiones.
    """

    def __init__(self):
        self.example_patterns = [
            r'ejemplo:', r'caso:', r'como',
            r'por ejemplo', r'por ejemplo:'
        ]

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> AdvancedAnalysisResult:
        """
        Analiza consistencia de ejemplos.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_examples = self._count_examples(new_content)
        existing_examples = self._count_examples(existing_content)

        if new_examples > existing_examples:
            return AdvancedAnalysisResult(
                status="more_examples",
                confidence=0.8,
                score=0.8,
                message="Nuevo contenido con más ejemplos",
                details={
                    'new_examples': new_examples,
                    'existing_examples': existing_examples,
                    'action': 'update_recommended'
                }
            )
        elif new_examples == existing_examples:
            return AdvancedAnalysisResult(
                status="same_examples",
                confidence=0.85,
                score=0.6,
                message="Misma cantidad de ejemplos",
                details={'action': 'proceed'}
            )
        else:
            return AdvancedAnalysisResult(
                status="fewer_examples",
                confidence=0.75,
                score=0.4,
                message="Nuevo contenido con menos ejemplos",
                details={
                    'new_examples': new_examples,
                    'existing_examples': existing_examples,
                    'action': 'keep_existing'
                }
            )

    def _count_examples(self, content: str) -> int:
        """Cuenta ejemplos en el contenido."""
        count = 0
        for pattern in self.example_patterns:
            count += len(re.findall(pattern, content.lower()))
        return count


def create_examples_consistency_analyzer() -> ExamplesConsistencyAnalyzer:
    """Factory function."""
    return ExamplesConsistencyAnalyzer()


__all__ = ['ExamplesConsistencyAnalyzer', 'create_examples_consistency_analyzer']
__module_id__ = 40