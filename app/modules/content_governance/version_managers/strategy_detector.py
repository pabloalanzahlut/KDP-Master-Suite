"""
Strategy Detector - Módulo 28
=============================
Detector de cambios de enfoque estratégico.
Identifica cambios en estrategia/metodología entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any
from . import VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class StrategyDetector:
    """
    Detector de cambios estratégicos.
    Identifica si hay cambios de metodología o estrategia.
    """

    def __init__(self):
        self.strategy_keywords = [
            'estrategia', 'metodología', 'enfoque', 'método',
            'orgánico', 'pago', 'ads', 'publicidad',
            'automatizar', 'manual', 'escalar'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: str
    ) -> VersionManagementResult:
        """
        Detecta cambios de estrategia.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            VersionManagementResult con detección
        """
        new_strategies = set(w for w in self.strategy_keywords if w in new_content.lower())
        existing_strategies = set(w for w in self.strategy_keywords if w in existing_content.lower())

        different = new_strategies ^ existing_strategies

        if different:
            return VersionManagementResult(
                status=ConsistencyStatus.CONSISTENT,
                confidence=0.85,
                message="Cambio de estrategia detectado",
                details={
                    'new_strategies': list(new_strategies),
                    'changed': list(different),
                    'action': 'keep_both_as_alternatives'
                },
                recommendations=["Mantener ambas estrategias como alternativas"]
            )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.9,
            message="Estrategias consistentes",
            details={'action': 'proceed'}
        )


def create_strategy_detector() -> StrategyDetector:
    """Factory function."""
    return StrategyDetector()


__all__ = ['StrategyDetector', 'create_strategy_detector']
__module_id__ = 28