"""
Text Queue Risk Summary - IA Módulo 7
=====================================
Calcula score de riesgo para la cola completa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class TextQueueRiskSummary:
    """
    Calcula score de riesgo (fallos, rate-limit, espacio) para la cola.
    """

    def __init__(self):
        self._risk_weights = {
            'failed_count': 0.3,
            'rate_limit_risk': 0.25,
            'space_risk': 0.25,
            'unstable_domains': 0.2
        }

    def calculate_risk(self, queue_data: Dict) -> Dict:
        """
        Calcula riesgo total de la cola.
        
        Args:
            queue_data: Datos de la cola
            
        Returns:
            Dict con score de riesgo y detalles
        """
        failed_count = queue_data.get('failed_count', 0)
        total_count = queue_data.get('total_count', 1)

        failed_risk = min(1.0, failed_count / max(1, total_count * 0.1))

        rate_limit_risk = queue_data.get('rate_limit_risk', 0.0)
        space_risk = queue_data.get('space_risk', 0.0)
        unstable_risk = min(1.0, len(queue_data.get('unstable_domains', [])) / 5)

        total_risk = (
            failed_risk * self._risk_weights['failed_count'] +
            rate_limit_risk * self._risk_weights['rate_limit_risk'] +
            space_risk * self._risk_weights['space_risk'] +
            unstable_risk * self._risk_weights['unstable_domains']
        )

        if total_risk > 0.7:
            level = 'high'
            icon = '🔴'
        elif total_risk > 0.4:
            level = 'medium'
            icon = '🟡'
        else:
            level = 'low'
            icon = '🟢'

        return {
            'risk_score': round(total_risk, 2),
            'risk_level': level,
            'icon': icon,
            'breakdown': {
                'failed_risk': failed_risk,
                'rate_limit_risk': rate_limit_risk,
                'space_risk': space_risk,
                'unstable_risk': unstable_risk
            },
            'recommendations': self._get_recommendations(total_risk, queue_data)
        }

    def _get_recommendations(self, risk: float, data: Dict) -> List[str]:
        """Genera recomendaciones según riesgo."""
        recs = []

        if risk > 0.7:
            recs.append("Considera pausar la cola y resolver errores")
            recs.append("Verifica espacio en disco")

        if data.get('rate_limit_risk', 0) > 0.5:
            recs.append("Reduce velocidad de requests")

        if data.get('unstable_domains'):
            recs.append(f"Evita dominios: {', '.join(data['unstable_domains'][:3])}")

        return recs