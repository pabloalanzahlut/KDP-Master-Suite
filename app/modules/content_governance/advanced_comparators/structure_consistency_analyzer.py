"""
Structure Consistency Analyzer - Módulo 55
=========================================
Analista de consistencia de estructura.
Compara estructura organizacional entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class StructureConsistencyAnalyzer:
    """
    Analizador de consistencia de estructura.
    Compara la estructura organizacional entre versiones.
    """

    def __init__(self):
        self.structure_markers = [
            r'^\d+\.', r'^#{1,6}\s', r'^\[.*\]', r'^\(',
            r'capítulo', r'sección', r'parte'
        ]

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> AdvancedAnalysisResult:
        """
        Analiza consistencia de estructura.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_structure = self._analyze_structure(new_content)
        existing_structure = self._analyze_structure(existing_content)

        if new_structure['score'] > existing_structure['score'] + 0.3:
            return AdvancedAnalysisResult(
                status="better_structure",
                confidence=0.85,
                score=new_structure['score'],
                message="Nueva versión mejor estructurada",
                details={
                    'new_score': new_structure['score'],
                    'existing_score': existing_structure['score'],
                    'action': 'update'
                }
            )

        return AdvancedAnalysisResult(
            status="similar_structure",
            confidence=0.85,
            score=new_structure['score'],
            message="Estructuras similares",
            details={'action': 'proceed'}
        )

    def _analyze_structure(self, content: str) -> dict:
        """Analiza estructura del contenido."""
        structure_score = 0.0

        for marker in self.structure_markers:
            matches = re.findall(marker, content, re.MULTILINE)
            structure_score += min(len(matches) / 10.0, 0.3)

        paragraphs = content.split('\n\n')
        structure_score += min(len(paragraphs) / 20.0, 0.3)

        return {
            'score': min(structure_score, 1.0),
            'paragraphs': len(paragraphs)
        }


def create_structure_consistency_analyzer() -> StructureConsistencyAnalyzer:
    """Factory function."""
    return StructureConsistencyAnalyzer()


__all__ = ['StructureConsistencyAnalyzer', 'create_structure_consistency_analyzer']
__module_id__ = 55