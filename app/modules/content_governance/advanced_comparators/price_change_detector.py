"""
Price Change Detector - Módulo 56
=================================
Detector de cambios de precios/costos.
Identifica actualizaciones de información de precios.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class PriceChangeDetector:
    """
    Detector de cambios de precios.
    Identifica actualizaciones en información de precios.
    """

    def __init__(self):
        self.price_patterns = [
            r'\$\d+\.\d+', r'\$\d+', r'USD\s*\d+',
            r'precio[:\s]+\$?\d+', r'costo[:\s]+\$?\d+',
            r'comisión[:\s]+\d+%|rroyalty[:\s]+\d+%'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: str
    ) -> AdvancedAnalysisResult:
        """
        Detecta cambios de precios.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_prices = self._extract_prices(new_content)
        existing_prices = self._extract_prices(existing_content)

        updated = []
        for price_type, new_val in new_prices.items():
            if price_type in existing_prices and new_val != existing_prices[price_type]:
                updated.append(f"{price_type}: {existing_prices[price_type]} -> {new_val}")

        if updated:
            return AdvancedAnalysisResult(
                status="price_changes",
                confidence=0.95,
                score=1.0,
                message="Cambios de precios detectados - actualización obligatoria",
                details={
                    'updates': updated,
                    'action': 'mandatory_update'
                }
            )

        return AdvancedAnalysisResult(
            status="no_price_changes",
            confidence=0.9,
            score=0.5,
            message="Sin cambios de precios",
            details={'action': 'proceed'}
        )

    def _extract_prices(self, content: str) -> dict:
        """Extrae precios del contenido."""
        prices = {}

        for pattern in self.price_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                prices[pattern[:20]] = matches[0]

        return prices


def create_price_change_detector() -> PriceChangeDetector:
    """Factory function."""
    return PriceChangeDetector()


__all__ = ['PriceChangeDetector', 'create_price_change_detector']
__module_id__ = 56