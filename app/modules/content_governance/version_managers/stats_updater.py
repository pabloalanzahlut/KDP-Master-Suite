"""
Stats Updater - Módulo 24
=========================
Analista de actualización de estadísticas/datos.
Detecta si nuevo contenido actualiza datos numéricos/estadísticas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import VersionManagementResult, ConsistencyStatus

logger = logging.getLogger(__name__)


class StatsUpdater:
    """
    Detector de actualizaciones de estadísticas.
    Identifica si el nuevo contenido actualiza cifras o datos.
    """

    def __init__(self):
        self.stats_patterns = [
            r'\d+%', r'\d+\.\d+%',
            r'\$\d+', r'\$\d+\.\d+',
            r'\d+k\b', r'\d+M\b',
            r'\b\d{4}\b'
        ]

    def analyze(
        self,
        new_content: str,
        existing_content: str
    ) -> VersionManagementResult:
        """
        Analiza actualizaciones de estadísticas.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            VersionManagementResult con análisis
        """
        new_stats = self._extract_stats(new_content)
        existing_stats = self._extract_stats(existing_content)

        updated = self._find_updates(new_stats, existing_stats)

        if updated:
            return VersionManagementResult(
                status=ConsistencyStatus.CONSISTENT,
                confidence=0.90,
                message="Estadísticas actualizadas detectadas",
                details={
                    'updates': updated,
                    'count': len(updated),
                    'action': 'update_with_new_data'
                },
                recommendations=[f"Actualizar {len(updated)} estadísticas"]
            )

        return VersionManagementResult(
            status=ConsistencyStatus.CONSISTENT,
            confidence=0.85,
            message="Sin actualizaciones de estadísticas",
            details={'action': 'proceed'}
        )

    def _extract_stats(self, content: str) -> Dict[str, List[str]]:
        """Extrae estadísticas del contenido."""
        stats = {'percentages': [], 'money': [], 'years': []}

        for pattern in self.stats_patterns:
            matches = re.findall(pattern, content)
            if '%' in pattern:
                stats['percentages'].extend(matches)
            elif '$' in pattern:
                stats['money'].extend(matches)
            else:
                stats['years'].extend(matches)

        return stats

    def _find_updates(self, new_stats: Dict, existing_stats: Dict) -> List[str]:
        """Encuentra diferencias en estadísticas."""
        updates = []

        for key in ['percentages', 'money', 'years']:
            new_set = set(new_stats.get(key, []))
            old_set = set(existing_stats.get(key, []))

            diff = new_set - old_set
            if diff:
                updates.extend(list(diff)[:5])

        return updates


def create_stats_updater() -> StatsUpdater:
    """Factory function."""
    return StatsUpdater()


__all__ = ['StatsUpdater', 'create_stats_updater']
__module_id__ = 24