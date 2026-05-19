"""
Bias Detector - Módulo 34
=========================
Detector de sesgo o subjetividad.
Identifica sesgos en contenido nuevo vs existente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, Dict, Any
from . import BiasLevel, AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class AdvancedBiasDetector:
    """
    Detector de sesgo y subjetividad.
    Identifica contenido excesivo promocional o sesgado.
    """

    def __init__(self):
        self.promotional_keywords = [
            'increíble', 'milagroso', 'garantizado', '100%',
            'sin riesgo', 'fácil', 'rápido', 'ganancia segura'
        ]
        self.objective_keywords = [
            'estudio', 'investigación', 'datos', 'métricas',
            'resultados', 'analisis', 'comparación'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Detecta sesgo en el contenido.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            AdvancedAnalysisResult con detección
        """
        new_bias = self._assess_bias(new_content)

        if existing_content:
            existing_bias = self._assess_bias(existing_content)

            if new_bias.value > existing_bias.value + 1:
                return AdvancedAnalysisResult(
                    status="more_biased",
                    confidence=0.85,
                    score=new_bias.value / 3.0,
                    message="Nuevo contenido más sesgado",
                    details={
                        'new_bias': new_bias.name,
                        'existing_bias': existing_bias.name,
                        'action': 'flag_for_review'
                    },
                    recommendations=["Revisar contenido promocional"]
                )

        score_map = {'none': 0, 'low': 1, 'moderate': 2, 'high': 3}
        return AdvancedAnalysisResult(
            status="neutral",
            confidence=0.8,
            score=score_map.get(new_bias.name, 1) / 3.0,
            message=f"Nivel de sesgo: {new_bias.name}",
            details={'bias_level': new_bias.name, 'action': 'proceed'}
        )

    def _assess_bias(self, content: str) -> BiasLevel:
        """Evalúa nivel de sesgo."""
        content_lower = content.lower()

        promo_count = sum(1 for kw in self.promotional_keywords if kw in content_lower)
        obj_count = sum(1 for kw in self.objective_keywords if kw in content_lower)

        if promo_count > 2 and obj_count < promo_count:
            return BiasLevel.HIGH
        elif promo_count > 0:
            return BiasLevel.MODERATE
        elif obj_count > 2:
            return BiasLevel.NONE
        else:
            return BiasLevel.LOW


def create_advanced_bias_detector() -> AdvancedBiasDetector:
    """Factory function."""
    return AdvancedBiasDetector()


__all__ = ['AdvancedBiasDetector', 'create_advanced_bias_detector']
__module_id__ = 34