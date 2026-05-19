"""
Info Density Compare - Módulo 18
=================================
Analista de densidad informativa comparativa.
Compara información por palabra entre versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any
from . import ValueDecision, ValueAnalysisResult

logger = logging.getLogger(__name__)


class InfoDensityComparator:
    """
    Comparador de densidad informativa.
    Evalúa cuántos conceptos clave hay por palabra en cada contenido.
    """

    def __init__(self):
        self.concept_patterns = [
            r'\b(estrategia|método|técnica|proceso| paso|fase|etapa)\b',
            r'\b(herramienta|software|plataforma|sistema|API)\b',
            r'\b(métrica|KPI|indicador|benchmark|ROI)\b',
            r'\b(precio|costo|comisión|ingreso|beneficio)\b',
            r'\b(amazon|kdp|ads|seo|marketing|ventas)\b'
        ]

    def compare(
        self,
        new_content: str,
        existing_content: str
    ) -> ValueAnalysisResult:
        """
        Compara densidad informativa entre contenidos.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            ValueAnalysisResult con comparación de densidad
        """
        new_density = self._calculate_density(new_content)
        existing_density = self._calculate_density(existing_content)

        return self._create_comparison(new_density, existing_density)

    def _calculate_density(self, content: str) -> Dict[str, Any]:
        """Calcula densidad informativa del contenido."""
        words = content.split()
        word_count = len(words)

        if word_count == 0:
            return {'density': 0, 'concepts': 0, 'word_count': 0}

        concept_count = 0
        for pattern in self.concept_patterns:
            concept_count += len(re.findall(pattern, content.lower()))

        density = concept_count / word_count if word_count > 0 else 0

        return {
            'density': density,
            'concepts': concept_count,
            'word_count': word_count,
            'density_percentage': round(density * 100, 2)
        }

    def _create_comparison(
        self,
        new_density: Dict,
        existing_density: Dict
    ) -> ValueAnalysisResult:
        """Crea resultado de comparación."""
        new_score = new_density['density']
        existing_score = existing_density['density']

        ratio = new_score / existing_score if existing_score > 0 else 1.0

        if ratio > 1.5:
            return ValueAnalysisResult(
                decision=ValueDecision.OVERWRITE,
                confidence=0.85,
                similarity_score=0.3,
                incremental_value=new_score,
                message="Nueva versión tiene mayor densidad informativa",
                details={
                    'new_density': new_density,
                    'existing_density': existing_density,
                    'ratio': round(ratio, 2),
                    'action': 'update_with_denser'
                },
                reasoning=f"Densidad: {new_density['density_percentage']:.1f}% vs {existing_density['density_percentage']:.1f}%"
            )
        elif ratio < 0.67:
            return ValueAnalysisResult(
                decision=ValueDecision.KEEP_BOTH,
                confidence=0.80,
                similarity_score=0.7,
                incremental_value=new_score,
                message="Contenido existente tiene mayor densidad",
                details={
                    'new_density': new_density,
                    'existing_density': existing_density,
                    'ratio': round(ratio, 2),
                    'action': 'preserve_denser'
                },
                reasoning=f"Mejor densidad: {existing_density['density_percentage']:.1f}%"
            )
        else:
            return ValueAnalysisResult(
                decision=ValueDecision.FUSE,
                confidence=0.70,
                similarity_score=0.5,
                incremental_value=0.5,
                message="Densidades similares",
                details={
                    'new_density': new_density,
                    'existing_density': existing_density,
                    'ratio': round(ratio, 2),
                    'action': 'fuse_contents'
                },
                reasoning=f"Densidades comparables: {new_density['density_percentage']:.1f}% vs {existing_density['density_percentage']:.1f}%"
            )


def create_info_density_comparator() -> InfoDensityComparator:
    """Factory function."""
    return InfoDensityComparator()


__all__ = ['InfoDensityComparator', 'create_info_density_comparator']
__module_id__ = 18