"""
Temporal Relevance Predictor - Módulo 20
=========================================
Predictor de relevancia temporal.
Analiza si contenido existente pierde relevancia con el tiempo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from . import ValueDecision, ValueAnalysisResult

logger = logging.getLogger(__name__)


class TemporalRelevancePredictor:
    """
    Predictor de relevancia temporal.
    Evalúa si el contenido sigue siendo relevante.
    """

    def __init__(self):
        self.expired_indicators = [
            '2020', '2021', '2022', '2023',
            'año pasado', 'hace 2 años', 'antiguo',
            'obsoleto', 'deprecated', 'ya no',
            'black friday', 'cyber monday',
            'temporada', 'promoción especial'
        ]

    def predict(
        self,
        content: str,
        content_date: Optional[str] = None,
        current_date: Optional[str] = None
    ) -> ValueAnalysisResult:
        """
        Predice relevancia temporal del contenido.

        Args:
            content: Contenido a analizar
            content_date: Fecha de creación del contenido
            current_date: Fecha actual

        Returns:
            ValueAnalysisResult con predicción de relevancia
        """
        age_days = self._calculate_age(content_date, current_date)
        expired_indicators = self._find_expired_indicators(content)

        return self._create_prediction(age_days, expired_indicators)

    def _calculate_age(
        self,
        content_date: Optional[str],
        current_date: Optional[str]
    ) -> int:
        """Calcula edad del contenido en días."""
        if current_date:
            try:
                current = datetime.fromisoformat(current_date.replace('Z', '+00:00'))
            except:
                current = datetime.now()
        else:
            current = datetime.now()

        if content_date:
            try:
                content_dt = datetime.fromisoformat(content_date.replace('Z', '+00:00'))
                return (current - content_dt).days
            except:
                pass

        return 0

    def _find_expired_indicators(self, content: str) -> List[str]:
        """Encuentra indicadores de contenido expirado."""
        content_lower = content.lower()
        found = []

        for indicator in self.expired_indicators:
            if indicator.lower() in content_lower:
                found.append(indicator)

        return found

    def _create_prediction(
        self,
        age_days: int,
        expired_indicators: List[str]
    ) -> ValueAnalysisResult:
        """Crea predicción de relevancia."""
        relevance_score = 1.0

        if age_days > 730:
            relevance_score -= 0.5
        elif age_days > 365:
            relevance_score -= 0.3

        if len(expired_indicators) > 2:
            relevance_score -= 0.4
        elif len(expired_indicators) > 0:
            relevance_score -= 0.2

        relevance_score = max(0.0, min(1.0, relevance_score))

        if relevance_score < 0.5:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=0.85,
                similarity_score=0.3,
                incremental_value=relevance_score,
                message="Contenido puede haber perdido relevancia",
                details={
                    'age_days': age_days,
                    'expired_indicators': expired_indicators,
                    'relevance_score': relevance_score,
                    'action': 'archive_or_update'
                },
                reasoning=f"Relevancia: {relevance_score:.0%} - {len(expired_indicators)} indicadores de expiración"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.85,
                similarity_score=0.7,
                incremental_value=relevance_score,
                message="Contenido mantiene relevancia",
                details={
                    'age_days': age_days,
                    'relevance_score': relevance_score,
                    'action': 'proceed'
                },
                reasoning=f"Relevancia: {relevance_score:.0%}"
            )


def create_temporal_relevance_predictor() -> TemporalRelevancePredictor:
    """Factory function."""
    return TemporalRelevancePredictor()


__all__ = ['TemporalRelevancePredictor', 'create_temporal_relevance_predictor']
__module_id__ = 20