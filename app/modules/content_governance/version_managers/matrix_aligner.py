"""
Matrix Aligner - Módulo 30
==========================
Analista de consistencia con matriz KDP.
Verifica alineación con las 18 categorías maestras.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any
from . import VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class MatrixAligner:
    """
    Verificador de alineación con matriz KDP.
    Asegura que el contenido se alinee con categorías maestras.
    """

    def __init__(self):
        self.kdp_categories = {
            'amazon_ads': ['ads', 'publicidad', 'campaña', 'click', 'impresión'],
            'kdp publishing': ['publicar', 'kdp', 'ebook', 'libro', 'amazon'],
            'pricing': ['precio', 'precio', 'royalty', 'comisión', 'costo'],
            'marketing': ['marketing', 'promoción', 'marketing', 'estrategia'],
            'niches': ['nichos', 'categoría', 'tema', 'mercado'],
            ' seo': ['seo', 'busqueda', 'google', 'rank'],
            'tools': ['herramienta', 'software', 'app', 'kdp rocket', 'helium'],
        }

    def align(
        self,
        content: str,
        target_category: Optional[str] = None
    ) -> VersionManagementResult:
        """
        Verifica alineación con matriz KDP.

        Args:
            content: Contenido a verificar
            target_category: Categoría objetivo (opcional)

        Returns:
            VersionManagementResult con alineación
        """
        matched_categories = self._find_matches(content)

        if target_category:
            aligned = target_category in matched_categories
            return VersionManagementResult(
                status=ConsistencyStatus.CONSISTENT if aligned else ConsistencyStatus.NEEDS_REVIEW,
                confidence=0.85,
                message=f"Alineación con {target_category}: {aligned}",
                details={
                    'target': target_category,
                    'matched': matched_categories,
                    'action': 'proceed' if aligned else 'review_category'
                }
            )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.8,
            message="Categorías detectadas",
            details={
                'categories': list(matched_categories)[:3],
                'count': len(matched_categories),
                'action': 'classify_and_proceed'
            }
        )

    def _find_matches(self, content: str) -> set:
        """Encuentra categorías que coinciden."""
        content_lower = content.lower()
        matches = set()

        for category, keywords in self.kdp_categories.items():
            if any(kw in content_lower for kw in keywords):
                matches.add(category)

        return matches


def create_matrix_aligner() -> MatrixAligner:
    """Factory function."""
    return MatrixAligner()


__all__ = ['MatrixAligner', 'create_matrix_aligner']
__module_id__ = 30