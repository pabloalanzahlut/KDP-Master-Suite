"""
Copyright Flag Indicator - Módulo 26
=====================================
Indicador visual de protección de copyright en textos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


class CopyrightFlagIndicator:
    """
    Muestra indicadores visuales de restricciones de uso del contenido textual.
    Protecciones: Creative Commons, Copyright, Fair Use, etc.
    """

    COPYRIGHT_TYPES = {
        'cc_by': {
            'icon': '🔓',
            'color': '#22c55e',
            'label': 'CC BY',
            'description': 'Creative Commons - Attribution',
            'allowed': True
        },
        'cc_by_sa': {
            'icon': '🔓',
            'color': '#22c55e',
            'label': 'CC BY-SA',
            'description': 'Creative Commons - ShareAlike',
            'allowed': True
        },
        'cc_by_nc': {
            'icon': '⚠️',
            'color': '#f59e0b',
            'label': 'CC BY-NC',
            'description': 'Creative Commons - NonCommercial',
            'allowed': True
        },
        'cc_by_nc_sa': {
            'icon': '⚠️',
            'color': '#f59e0b',
            'label': 'CC BY-NC-SA',
            'description': 'Creative Commons - NonCommercial ShareAlike',
            'allowed': True
        },
        'cc_by_nd': {
            'icon': '🚫',
            'color': '#ef4444',
            'label': 'CC BY-ND',
            'description': 'Creative Commons - NoDerivatives',
            'allowed': False
        },
        'cc_by_nc_nd': {
            'icon': '🚫',
            'color': '#ef4444',
            'label': 'CC BY-NC-ND',
            'description': 'Creative Commons - NonCommercial NoDerivatives',
            'allowed': False
        },
        'all_rights_reserved': {
            'icon': '©️',
            'color': '#dc2626',
            'label': 'Copyright',
            'description': 'All Rights Reserved',
            'allowed': False
        },
        'public_domain': {
            'icon': '🌐',
            'color': '#3b82f6',
            'label': 'Public Domain',
            'description': 'Sin restricciones de copyright',
            'allowed': True
        },
        'unknown': {
            'icon': '❓',
            'color': '#94a3b8',
            'label': 'Unknown',
            'description': 'Estado de copyright desconocido',
            'allowed': None
        },
        'none': {
            'icon': '✓',
            'color': '#10b981',
            'label': 'Sin restricciones',
            'description': 'No se detectaron restricciones',
            'allowed': True
        }
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent

    def get_copyright_type(self, metadata: Dict) -> str:
        """
        Infiere el tipo de copyright desde metadatos.
        
        Args:
            metadata: Metadatos del contenido
            
        Returns:
            Tipo de copyright
        """
        if not metadata:
            return 'unknown'

        license_info = metadata.get('license', '')
        copyright_ = metadata.get('copyright', '')
        rights = metadata.get('rights', '')

        combined = f"{license_info} {copyright_} {rights}".lower()

        if 'cc by-nc-nd' in combined or 'cc-by-nc-nd' in combined:
            return 'cc_by_nc_nd'
        elif 'cc by-nd' in combined or 'cc-by-nd' in combined:
            return 'cc_by_nd'
        elif 'cc by-nc-sa' in combined or 'cc-by-nc-sa' in combined:
            return 'cc_by_nc_sa'
        elif 'cc by-nc' in combined or 'cc-by-nc' in combined:
            return 'cc_by_nc'
        elif 'cc by-sa' in combined or 'cc-by-sa' in combined:
            return 'cc_by_sa'
        elif 'cc by' in combined or 'cc-by' in combined:
            return 'cc_by'
        elif 'public domain' in combined or 'pd ' in combined:
            return 'public_domain'
        elif 'all rights reserved' in combined or '©' in combined:
            return 'all_rights_reserved'

        return 'none'

    def create_indicator(
        self,
        parent: tk.Widget,
        copyright_type: str,
        show_label: bool = True,
        size: int = 10
    ) -> tk.Widget:
        """
        Crea el indicador visual de copyright.
        
        Args:
            parent: Widget padre
            copyright_type: Tipo de copyright
            show_label: Si True muestra label completo
            size: Tamaño de fuente
            
        Returns:
            Widget del indicador
        """
        config = self.COPYRIGHT_TYPES.get(
            copyright_type,
            self.COPYRIGHT_TYPES['unknown']
        )

        container = tk.Frame(parent, bg='transparent')

        icon_label = tk.Label(
            container,
            text=config['icon'],
            font=('Segoe UI', size),
            fg=config['color'],
            bg='transparent'
        )
        icon_label.pack(side=tk.LEFT if show_label else tk.TOP)

        if show_label:
            text_label = tk.Label(
                container,
                text=config['label'],
                font=('Segoe UI', 8),
                fg=config['color'],
                bg='transparent'
            )
            text_label.pack(side=tk.LEFT, padx=(4, 0))

        return container

    def is_commercial_allowed(self, copyright_type: str) -> bool:
        """
        Verifica si el uso comercial está permitido.
        
        Args:
            copyright_type: Tipo de copyright
            
        Returns:
            True si uso comercial permitido
        """
        config = self.COPYRIGHT_TYPES.get(copyright_type, self.COPYRIGHT_TYPES['unknown'])
        return config.get('allowed', None)

    def get_warning_message(self, copyright_type: str) -> Optional[str]:
        """
        Retorna mensaje de advertencia para el tipo de copyright.
        
        Args:
            copyright_type: Tipo de copyright
            
        Returns:
            Mensaje de advertencia o None
        """
        config = self.COPYRIGHT_TYPES.get(copyright_type, self.COPYRIGHT_TYPES['unknown'])

        if config.get('allowed') is False:
            return f"⚠️ {config['label']}: {config['description']}"

        return None