"""
Language Color Mapper - Módulo 27
=================================
Agrupación visual por idioma detectado del texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Dict, Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)


class LanguageColorMapper:
    """
    Sistema de colores para identificar idiomas visualmente.
    YouTube CC, Vimeo SRT, archivo local TXT, etc.
    """

    LANGUAGE_COLORS = {
        'es': {'color': '#f97316', 'bg': '#fff7ed', 'label': 'Español', 'flag': '🇪🇸'},
        'en': {'color': '#3b82f6', 'bg': '#eff6ff', 'label': 'English', 'flag': '🇺🇸'},
        'pt': {'color': '#22c55e', 'bg': '#f0fdf4', 'label': 'Português', 'flag': '🇧🇷'},
        'fr': {'color': '#8b5cf6', 'bg': '#f5f3ff', 'label': 'Français', 'flag': '🇫🇷'},
        'de': {'color': '#ef4444', 'bg': '#fef2f2', 'label': 'Deutsch', 'flag': '🇩🇪'},
        'it': {'color': '#10b981', 'bg': '#ecfdf5', 'label': 'Italiano', 'flag': '🇮🇹'},
        'ru': {'color': '#ec4899', 'bg': '#fdf2f8', 'label': 'Русский', 'flag': '🇷🇺'},
        'zh': {'color': '#f59e0b', 'bg': '#fffbeb', 'label': '中文', 'flag': '🇨🇳'},
        'ja': {'color': '#dc2626', 'bg': '#fef2f2', 'label': '日本語', 'flag': '🇯🇵'},
        'ko': {'color': '#06b6d4', 'bg': '#ecfeff', 'label': '한국어', 'flag': '🇰🇷'},
        'ar': {'color': '#14b8a6', 'bg': '#f0fdfa', 'label': 'العربية', 'flag': '🇸🇦'},
        'hi': {'color': '#a855f7', 'bg': '#faf5ff', 'label': 'हिन्दी', 'flag': '🇮🇳'},
        'nl': {'color': '#84cc16', 'bg': '#f7fee7', 'label': 'Nederlands', 'flag': '🇳🇱'},
        'pl': {'color': '#f43f5e', 'bg': '#fff1f2', 'label': 'Polski', 'flag': '🇵🇱'},
        'tr': {'color': '#0ea5e9', 'bg': '#f0f9ff', 'label': 'Türkçe', 'flag': '🇹🇷'},
        'unknown': {'color': '#94a3b8', 'bg': '#f8fafc', 'label': 'Unknown', 'flag': '🌐'},
        'multi': {'color': '#6366f1', 'bg': '#eef2ff', 'label': 'Multilingual', 'flag': '🌍'},
    }

    LANGUAGE_GROUPS = {
        'spanish': ['es', 'ca', 'gl', 'eu'],
        'english': ['en'],
        'portuguese': ['pt', 'br'],
        'french': ['fr', 'be', 'ch'],
        'german': ['de', 'at', 'ch'],
        'italian': ['it'],
        'slavic': ['ru', 'uk', 'pl', 'cs'],
        'asian': ['zh', 'ja', 'ko', 'vi', 'th'],
        'arabic': ['ar', 'he', 'fa'],
        'indic': ['hi', 'bn', 'ta', 'te'],
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent

    def get_language_config(self, language_code: str) -> Dict:
        """
        Retorna la configuración de color para el idioma.
        
        Args:
            language_code: Código de idioma (2 letras)
            
        Returns:
            Dict con color, bg, label, flag
        """
        return self.LANGUAGE_COLORS.get(
            language_code.lower()[:2],
            self.LANGUAGE_COLORS['unknown']
        )

    def get_color_for_language(self, language_code: str) -> str:
        """Retorna el color del idioma."""
        config = self.get_language_config(language_code)
        return config.get('color', '#94a3b8')

    def get_background_for_language(self, language_code: str) -> str:
        """Retorna el color de fondo para el idioma."""
        config = self.get_language_config(language_code)
        return config.get('bg', '#f8fafc')

    def create_language_badge(
        self,
        parent: tk.Widget,
        language_code: str,
        show_flag: bool = True,
        show_label: bool = False
    ) -> tk.Frame:
        """
        Crea un badge visual del idioma.
        
        Args:
            parent: Widget padre
            language_code: Código de idioma
            show_flag: Mostrar bandera
            show_label: Mostrar nombre del idioma
            
        Returns:
            Frame con el badge
        """
        config = self.get_language_config(language_code)

        badge = tk.Frame(parent, bg=config['bg'], padx=6, pady=2)

        if show_flag:
            flag_label = tk.Label(
                badge,
                text=config['flag'],
                font=('Segoe UI', 10),
                bg=config['bg']
            )
            flag_label.pack(side=tk.LEFT)

        if show_label:
            text_label = tk.Label(
                badge,
                text=config['label'],
                font=('Segoe UI', 8, 'bold'),
                fg=config['color'],
                bg=config['bg']
            )
            text_label.pack(side=tk.LEFT, padx=(4, 0))

        return badge

    def get_group_for_language(self, language_code: str) -> Optional[str]:
        """
        Retorna el grupo lingüístico del idioma.
        
        Args:
            language_code: Código de idioma
            
        Returns:
            Nombre del grupo o None
        """
        lang = language_code.lower()[:2]

        for group, languages in self.LANGUAGE_GROUPS.items():
            if lang in languages:
                return group

        return None

    def get_all_languages(self) -> List[str]:
        """Retorna lista de todos los idiomas soportados."""
        return list(self.LANGUAGE_COLORS.keys())