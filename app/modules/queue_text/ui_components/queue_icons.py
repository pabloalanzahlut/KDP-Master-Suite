"""
Queue Source Icons - Módulo 24
================================
Iconografía diferenciada por fuente de subtítulos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


class QueueSourceIcons:
    """
    Sistema de iconografía para identificar fuentes de subtítulos.
    YouTube CC, Vimeo SRT, archivo local TXT, etc.
    """

    SOURCE_CONFIG = {
        'youtube': {
            'icon': '▶',
            'color': '#ff0000',
            'label': 'YouTube CC',
            'tooltip': 'Subtítulos de YouTube'
        },
        'vimeo': {
            'icon': '🎬',
            'color': '#1ab7ea',
            'label': 'Vimeo SRT',
            'tooltip': 'Subtítulos de Vimeo'
        },
        'local_txt': {
            'icon': '📄',
            'color': '#64748b',
            'label': 'Archivo Local',
            'tooltip': 'Archivo de texto local'
        },
        'archive_org': {
            'icon': '🏛️',
            'color': '#f59e0b',
            'label': 'Archive.org',
            'tooltip': 'Subtítulos de Archive.org'
        },
        'caption_api': {
            'icon': '☁️',
            'color': '#3b82f6',
            'label': 'API Externa',
            'tooltip': 'Subtítulos de API externa'
        },
        'ocr_fallback': {
            'icon': '🔍',
            'color': '#8b5cf6',
            'label': 'OCR',
            'tooltip': 'Extraído por OCR de miniatura'
        },
        'unknown': {
            'icon': '❓',
            'color': '#94a3b8',
            'label': 'Desconocido',
            'tooltip': 'Fuente no identificada'
        }
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._icon_cache: Dict[str, tk.Label] = {}

    def get_icon_for_source(self, source: str) -> Dict[str, str]:
        """
        Retorna la configuración de icono para la fuente.
        
        Args:
            source: Tipo de fuente ('youtube', 'vimeo', etc.)
            
        Returns:
            Dict con icon, color, label, tooltip
        """
        return self.SOURCE_CONFIG.get(
            source.lower(),
            self.SOURCE_CONFIG['unknown']
        )

    def create_icon_label(
        self,
        parent: tk.Widget,
        source: str,
        size: int = 12
    ) -> tk.Label:
        """
        Crea un label con el icono de la fuente.
        
        Args:
            parent: Widget padre
            source: Tipo de fuente
            size: Tamaño de fuente del icono
            
        Returns:
            Label de tkinter con el icono
        """
        config = self.get_icon_for_source(source)

        label = tk.Label(
            parent,
            text=config['icon'],
            font=('Segoe UI', size),
            fg=config['color'],
            bg='transparent',
            cursor='hand2'
        )

        return label

    def create_source_badge(
        self,
        parent: tk.Widget,
        source: str,
        compact: bool = False
    ) -> tk.Frame:
        """
        Crea un badge completo con icono y label.
        
        Args:
            parent: Widget padre
            source: Tipo de fuente
            compact: Si True, muestra solo icono
            
        Returns:
            Frame con el badge
        """
        config = self.get_icon_for_source(source)

        badge = tk.Frame(parent, bg='transparent')

        icon_label = tk.Label(
            badge,
            text=config['icon'],
            font=('Segoe UI', 10 if compact else 12),
            fg=config['color'],
            bg='transparent'
        )
        icon_label.pack(side=tk.LEFT if compact else tk.TOP, padx=2)

        if not compact:
            text_label = tk.Label(
                badge,
                text=config['label'],
                font=('Segoe UI', 8),
                fg=config['color'],
                bg='transparent'
            )
            text_label.pack(side=tk.BOTTOM, pady=(2, 0))

        return badge

    def get_source_from_url(self, url: str) -> str:
        """
        Infiere la fuente desde la URL.
        
        Args:
            url: URL del recurso
            
        Returns:
            Tipo de fuente inferido
        """
        url_lower = url.lower()

        if 'youtube.com' in url_lower or 'youtu.be' in url_lower:
            return 'youtube'
        elif 'vimeo.com' in url_lower:
            return 'vimeo'
        elif 'archive.org' in url_lower:
            return 'archive_org'
        elif url.endswith('.txt') or url.endswith('.vtt') or url.endswith('.srt'):
            return 'local_txt'
        else:
            return 'unknown'

    def get_all_sources(self) -> List[str]:
        """Retorna lista de todas las fuentes disponibles."""
        return list(self.SOURCE_CONFIG.keys())