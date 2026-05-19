"""
Metrics Updater Detector - Módulo 41
====================================
Detector de actualización de métricas/KPIs.
Identifica cambios en métricas mencionadas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class MetricsUpdaterDetector:
    """
    Detector de actualización de métricas.
    Identifica cambios en KPIs y métricas.
    """

    def __init__(self):
        self.metrics = ['ROI', 'CTR', 'ACOS', 'ROAS', 'conversión', 'visitas', 'ventas']

    def detect(
        self,
        new_content: str,
        existing_content: str
    ) -> AdvancedAnalysisResult:
        """
        Detecta actualizaciones de métricas.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_metrics = self._extract_metrics(new_content)
        existing_metrics = self._extract_metrics(existing_content)

        updated_metrics = []
        for metric in new_metrics:
            if metric in existing_metrics:
                if new_metrics[metric] != existing_metrics[metric]:
                    updated_metrics.append(f"{metric}: {existing_metrics[metric]} -> {new_metrics[metric]}")

        if updated_metrics:
            return AdvancedAnalysisResult(
                status="metrics_updated",
                confidence=0.9,
                score=0.9,
                message="Métricas actualizadas detectadas",
                details={
                    'updates': updated_metrics[:5],
                    'action': 'update_recommended'
                }
            )

        return AdvancedAnalysisResult(
            status="no_updates",
            confidence=0.9,
            score=0.5,
            message="Sin actualización de métricas",
            details={'action': 'proceed'}
        )

    def _extract_metrics(self, content: str) -> dict:
        """Extrae métricas del contenido."""
        import re
        metrics_found = {}

        for metric in self.metrics:
            pattern = rf'{metric}[:\s]+(\d+\.?\d*%?)'
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                metrics_found[metric] = matches[0]

        return metrics_found


def create_metrics_updater_detector() -> MetricsUpdaterDetector:
    """Factory function."""
    return MetricsUpdaterDetector()


__all__ = ['MetricsUpdaterDetector', 'create_metrics_updater_detector']
__module_id__ = 41