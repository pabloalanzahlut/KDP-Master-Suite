"""
Reference Currency Classifier - Módulo 45
=========================================
Clasificador de actualidad de referencias.
Verifica actualidad de referencias/citas en contenido.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class ReferenceCurrencyClassifier:
    """
    Clasificador de actualidad de referencias.
    Verifica si las referencias están actualizadas.
    """

    def __init__(self):
        self.old_years = ['2018', '2019', '2020', '2021', '2022']
        self.new_years = ['2024', '2025', '2026']

    def classify(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Clasifica actualidad de referencias.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con clasificación
        """
        new_currency = self._assess_currency(new_content)

        if existing_content:
            existing_currency = self._assess_currency(existing_content)

            if new_currency == 'current' and existing_currency != 'current':
                return AdvancedAnalysisResult(
                    status="more_current",
                    confidence=0.85,
                    score=0.9,
                    message="Referencias más actuales",
                    details={
                        'new_currency': new_currency,
                        'existing_currency': existing_currency,
                        'action': 'update_recommended'
                    }
                )

        return AdvancedAnalysisResult(
            status=new_currency,
            confidence=0.8,
            score=0.7 if new_currency == 'current' else 0.4,
            message=f"Referencias: {new_currency}",
            details={'currency': new_currency, 'action': 'proceed'}
        )

    def _assess_currency(self, content: str) -> str:
        """Evalúa actualidad de referencias."""
        content_lower = content.lower()

        new_count = sum(1 for year in self.new_years if year in content_lower)
        old_count = sum(1 for year in self.old_years if year in content_lower)

        if new_count > old_count:
            return 'current'
        elif old_count > 2:
            return 'outdated'
        else:
            return 'neutral'


def create_reference_currency_classifier() -> ReferenceCurrencyClassifier:
    """Factory function."""
    return ReferenceCurrencyClassifier()


__all__ = ['ReferenceCurrencyClassifier', 'create_reference_currency_classifier']
__module_id__ = 45