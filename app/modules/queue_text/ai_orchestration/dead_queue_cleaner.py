"""
Dead Queue Cleaner - IA Módulo 17
=================================
Sugiere limpiar colamuerta (>7 días, >90% probabilidad de fallo).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class DeadQueueCleaner:
    """Limpia ítems que llevan >7 días sin éxito."""

    MAX_DAYS = 7
    MAX_RETRIES = 3
    FAILURE_PROBABILITY_THRESHOLD = 0.9

    def get_dead_items(self, items: List[Dict]) -> List[Dict]:
        """Retorna ítems "muertos" que deberían eliminarse."""
        dead = []
        now = datetime.now()

        for item in items:
            queued_at = item.get('queued_at')
            if not queued_at:
                continue

            try:
                queued_date = datetime.fromisoformat(queued_at.replace('Z', '+00:00'))
                days_old = (now - queued_date).days

                retry_count = item.get('retry_count', 0)
                failure_prob = min(1.0, retry_count / self.MAX_RETRIES)

                if days_old > self.MAX_DAYS or failure_prob >= self.FAILURE_PROBABILITY_THRESHOLD:
                    item['death_reason'] = 'old' if days_old > self.MAX_DAYS else 'failed'
                    dead.append(item)
            except:
                continue

        return dead