"""
Text Pipeline Optimizer - IA Módulo 13
======================================
Reordena texto extraído para maximizar eficiencia.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class TextPipelineOptimizer:
    """Optimiza orden del pipeline agrupando por complejidad y tema."""

    def optimize_order(self, items: List[Dict]) -> List[Dict]:
        groups = {'simple': [], 'medium': [], 'complex': []}
        for item in items:
            complexity = item.get('complexity', 'medium')
            groups[complexity].append(item)
        return groups['simple'] + groups['medium'] + groups['complex']