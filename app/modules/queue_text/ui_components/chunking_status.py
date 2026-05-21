"""
Chunking Status Visualizer - Módulo 25
=======================================
Visualizador de estado de chunking para ventanas de contexto Ollama.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)


class ChunkingStatusVisualizer:
    """
    Muestra cómo se dividirá el texto para las ventanas de contexto Ollama.
    Indica número de chunks, tamaño estimado y estado del proceso.
    """

    CHUNK_STATES = {
        'pending': {'color': '#64748b', 'icon': '⏳'},
        'splitting': {'color': '#8b5cf6', 'icon': '✂️'},
        'analyzing': {'color': '#06b6d4', 'icon': '🧠'},
        'ready': {'color': '#10b981', 'icon': '✅'},
        'error': {'color': '#ef4444', 'icon': '❌'},
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._max_chars_per_chunk = 2000

    def create_status_widget(
        self,
        parent: tk.Widget,
        chunk_data: Dict[str, any]
    ) -> tk.Frame:
        """
        Crea widget de estado de chunking.
        
        Args:
            parent: Widget padre
            chunk_data: Datos del chunking
            
        Returns:
            Frame con el visualizador
        """
        container = tk.Frame(parent, bg='transparent')

        word_count = chunk_data.get('word_count', 0)
        estimated_chunks = self._calculate_chunks(word_count)

        header = tk.Frame(container, bg='transparent')
        header.pack(fill=tk.X, pady=(0, 4))

        icon_label = tk.Label(
            header,
            text='🔀',
            font=('Segoe UI', 10),
            bg='transparent'
        )
        icon_label.pack(side=tk.LEFT)

        state = chunk_data.get('state', 'pending')
        state_config = self.CHUNK_STATES.get(state, self.CHUNK_STATES['pending'])

        status_label = tk.Label(
            header,
            text=f"{state_config['icon']} {estimated_chunks} chunks",
            font=('Segoe UI', 8, 'bold'),
            fg=state_config['color'],
            bg='transparent'
        )
        status_label.pack(side=tk.LEFT, padx=(4, 0))

        details_text = self._format_chunk_details(chunk_data)
        if details_text:
            details_label = tk.Label(
                container,
                text=details_text,
                font=('Segoe UI', 7),
                fg='#94a3b8',
                bg='transparent'
            )
            details_label.pack(fill=tk.X)

        return container

    def _calculate_chunks(self, word_count: int) -> int:
        """Calcula número estimado de chunks."""
        words_per_chunk = self._max_chars_per_chunk // 5
        return max(1, (word_count + words_per_chunk - 1) // words_per_chunk)

    def _format_chunk_details(self, chunk_data: Dict) -> str:
        """Formatea los detalles del chunking."""
        details = []

        if 'chunk_size' in chunk_data:
            details.append(f"~{chunk_data['chunk_size']} car/chunk")

        if 'overlap' in chunk_data:
            details.append(f"{chunk_data['overlap']} chars overlap")

        if 'estimated_tokens' in chunk_data:
            details.append(f"~{chunk_data['estimated_tokens']} tokens")

        return ' • '.join(details)

    def get_chunk_preview(self, text: str, max_preview: int = 3) -> List[str]:
        """
        Genera vista previa de los chunks.
        
        Args:
            text: Texto completo
            max_preview: Número máximo de preview
            
        Returns:
            Lista de snippets de cada chunk
        """
        chunks = self._split_into_chunks(text)
        preview = []

        for i, chunk in enumerate(chunks[:max_preview]):
            snippet = chunk[:100].replace('\n', ' ')
            preview.append(f"[{i+1}] {snippet}...")

        if len(chunks) > max_preview:
            preview.append(f"... +{len(chunks) - max_preview} más")

        return preview

    def _split_into_chunks(self, text: str) -> List[str]:
        """Divide el texto en chunks."""
        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + self._max_chars_per_chunk
            chunks.append(text[start:end])
            start = end

        return chunks if chunks else [text]

    def get_status_color(self, state: str) -> str:
        """Retorna el color para el estado."""
        return self.CHUNK_STATES.get(state, {}).get('color', '#64748b')