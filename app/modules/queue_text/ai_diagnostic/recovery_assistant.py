"""
Smart Recovery Assistant - IA Módulo 35
======================================
Recuperación inteligente post-fallo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class SmartRecoveryAssistant:
    """Reconstruye orden óptimo de reintentos tras fallo masivo."""

    def analyze_failure(self, failed_items: List[Dict], error: str) -> Dict:
        """Analiza causa raíz del fallo."""
        error_lower = error.lower()

        if 'rate limit' in error_lower or '429' in error_lower:
            cause = 'rate_limit'
            action = 'wait_and_retry'
            wait_time = 300
        elif 'timeout' in error_lower:
            cause = 'timeout'
            action = 'retry_with_increase'
            wait_time = 60
        elif 'network' in error_lower:
            cause = 'network'
            action = 'check_connection'
            wait_time = 30
        elif 'unavailable' in error_lower or '404' in error_lower:
            cause = 'unavailable'
            action = 'skip_or_retry'
            wait_time = 0
        else:
            cause = 'unknown'
            action = 'manual_review'
            wait_time = 0

        return {
            'cause': cause,
            'action': action,
            'wait_time': wait_time,
            'items_affected': len(failed_items),
            'recovery_plan': self._create_recovery_plan(failed_items, action)
        }

    def _create_recovery_plan(self, items: List[Dict], action: str) -> List[Dict]:
        """Crea plan de recuperación."""
        plan = []
        for item in items:
            plan.append({
                'id': item.get('id'),
                'action': action,
                'retry_after': item.get('retry_count', 0) + 1
            })
        return plan

    def suggest_retry_order(self, items: List[Dict]) -> List[Dict]:
        """Sugiere orden de reintentos."""
        return sorted(items, key=lambda x: x.get('retry_count', 0))