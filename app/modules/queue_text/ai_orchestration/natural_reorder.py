"""
Natural Reorder Assistant - IA Módulo 14
========================================
"Asistente de reordenamiento natural" para texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict, List

logger = logging.getLogger(__name__)


class NaturalReorderAssistant:
    """
    Procesa comandos naturales como "Mueve los tutoriales al inicio".
    """

    def __init__(self):
        self._command_patterns = {
            r'mueve.*tutoriales.*inicio': ('topic', 'tutorial', 'start'),
            r'mueve.*tutoriales.*final': ('topic', 'tutorial', 'end'),
            r'prioriza.*(urgente|importante)': ('urgency', 'high', 'start'),
            r'mueve.*(fiscalidad|finanzas).*inicio': ('topic', 'fiscalidad', 'start'),
        }

    def parse_command(self, command: str) -> Dict:
        """Parsea comando natural."""
        command = command.lower()
        for pattern, action in self._command_patterns.items():
            if re.search(pattern, command):
                return {'action': 'reorder', 'type': action[0], 'value': action[1], 'position': action[2]}
        return {'action': 'unknown'}

    def apply_reorder(self, items: List[Dict], command: Dict) -> List[Dict]:
        """Aplica reordenamiento según comando."""
        if command['action'] == 'unknown':
            return items

        if command['type'] == 'topic':
            matching = [i for i in items if command['value'] in i.get('title', '').lower()]
            others = [i for i in items if i not in matching]
            return matching + others if command['position'] == 'start' else others + matching

        return items