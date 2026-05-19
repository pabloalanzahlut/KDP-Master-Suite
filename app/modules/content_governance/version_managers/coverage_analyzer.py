"""
Coverage Analyzer - Módulo 27
=============================
Analista de cobertura temática comparativa.
Compara temas cubiertos entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class CoverageAnalyzer:
    """
    Analizador de cobertura temática.
    Compara qué temas cubre cada versión.
    """

    def __init__(self):
        self.topic_patterns = [
            r'\b(estrategia|método|técnica|proceso)\b',
            r'\b(herramienta|software|plataforma)\b',
            r'\b(marketing|ventas|publicidad)\b',
            r'\b(amazon|kdp|ads|seo)\b',
            r'\b(precio|costo|comisión|royalty)\b'
        ]

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> VersionManagementResult:
        """
        Analiza cobertura temática.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            VersionManagementResult con análisis
        """
        new_topics = self._extract_topics(new_content)
        existing_topics = self._extract_topics(existing_content)

        common = len(new_topics & existing_topics)
        new_only = len(new_topics - existing_topics)
        existing_only = len(existing_topics - new_topics)

        if new_only > common * 0.5:
            return VersionManagementResult(
                status=ConsistencyStatus.CONSISTENT,
                confidence=0.85,
                message="Nueva versión cubre temas adicionales",
                details={
                    'common': common,
                    'new_topics': list(new_topics - existing_topics)[:5],
                    'existing_only': list(existing_topics - new_topics)[:3],
                    'action': 'fuse_or_keep_both'
                }
            )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.9,
            message="Cobertura temática similar",
            details={'common': common, 'action': 'proceed'}
        )

    def _extract_topics(self, content: str) -> set:
        """Extrae temas del contenido."""
        topics = set()
        for pattern in self.topic_patterns:
            matches = re.findall(pattern, content.lower())
            topics.update(matches)
        return topics


def create_coverage_analyzer() -> CoverageAnalyzer:
    """Factory function."""
    return CoverageAnalyzer()


__all__ = ['CoverageAnalyzer', 'create_coverage_analyzer']
__module_id__ = 27