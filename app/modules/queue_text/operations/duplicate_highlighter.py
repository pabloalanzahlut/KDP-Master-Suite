"""
Exact Duplicate Highlighter - Módulo 37
=========================================
Resaltado de duplicados exactos por hash de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Dict, List, Set, Optional
import hashlib
import logging

logger = logging.getLogger(__name__)


class ExactDuplicateHighlighter:
    """
    Marca visualmente URLs con contenido textual idéntico.
    """

    def __init__(self):
        self._hash_cache: Dict[str, str] = {}
        self._duplicates: Dict[str, List[str]] = {}

    def compute_hash(self, content: str) -> str:
        """Calcula SHA-256 del contenido."""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def find_duplicates(self, items: List[Dict]) -> Dict[str, List[str]]:
        """
        Encuentra duplicados exactos.
        
        Args:
            items: Lista de ítems
            
        Returns:
            Dict con hash -> [item_ids]
        """
        self._duplicates = {}

        for item in items:
            content = item.get('content', '')
            item_id = item.get('id', '')

            if not content:
                continue

            content_hash = self.compute_hash(content)

            if content_hash not in self._duplicates:
                self._duplicates[content_hash] = []

            self._duplicates[content_hash].append(item_id)

        return self._duplicates

    def get_duplicate_ids(self) -> Set[str]:
        """Retorna IDs de ítems duplicados."""
        duplicate_ids = set()
        for ids in self._duplicates.values():
            if len(ids) > 1:
                duplicate_ids.update(ids[1:])
        return duplicate_ids

    def highlight_duplicate(self, widget: tk.Widget) -> None:
        """Aplica estilo de duplicado al widget."""
        widget.config(fg='#f59e0b', font=('Segoe UI', 9, 'bold'))

    def create_duplicate_indicator(self, parent: tk.Widget) -> tk.Label:
        """Crea indicador visual de duplicado."""
        return tk.Label(
            parent,
            text='🔁',
            font=('Segoe UI', 10),
            fg='#f59e0b',
            cursor='hand2'
        )