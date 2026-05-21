"""
Server Failure Predictor - IA Módulo 6
======================================
Predice fallos de servidor origen para CC.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class ServerFailurePredictor:
    """
    Analiza patrones de errores recientes de dominios específicos.
    """

    def __init__(self):
        self._domain_errors: Dict[str, List[datetime]] = defaultdict(list)
        self._failure_threshold = 5

    def record_error(self, domain: str, error_type: str) -> None:
        """Registra error para el dominio."""
        self._domain_errors[domain].append(datetime.now())

    def predict_failure_probability(self, domain: str) -> Dict:
        """Predice probabilidad de fallo."""
        errors = self._domain_errors.get(domain, [])

        recent_errors = [
            e for e in errors
            if (datetime.now() - e) < timedelta(hours=1)
        ]

        prob = min(1.0, len(recent_errors) / self._failure_threshold)

        return {
            'domain': domain,
            'failure_probability': prob,
            'recent_errors': len(recent_errors),
            'recommendation': 'avoid' if prob > 0.7 else 'caution' if prob > 0.3 else 'safe'
        }

    def get_unstable_domains(self) -> List[str]:
        """Retorna dominios con alta probabilidad de fallo."""
        unstable = []
        for domain in self._domain_errors:
            pred = self.predict_failure_probability(domain)
            if pred['recommendation'] in ['avoid', 'caution']:
                unstable.append(domain)
        return unstable