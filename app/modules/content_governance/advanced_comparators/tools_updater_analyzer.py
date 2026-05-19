"""
Tools Updater Analyzer - Módulo 36
===================================
Analista de actualización de herramientas/software.
Detecta si menciona nuevas herramientas o versiones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import logging
import re
from typing import Optional, Dict, Any
from . import AdvancedAnalysisResult

logger = logging.getLogger(__name__)


class ToolsUpdaterAnalyzer:
    """
    Analizador de actualización de herramientas.
    Detecta menciones a nuevas versiones de herramientas.
    """

    def __init__(self):
        self.tools = ['helium 10', 'kdp rocket', 'publisher rocket',
                     'kindle', 'amazon', 'excel', 'python', 'tool']

    def analyze(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> AdvancedAnalysisResult:
        """
        Analiza actualizaciones de herramientas.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente

        Returns:
            AdvancedAnalysisResult con análisis
        """
        new_mentions = self._extract_tools(new_content)
        existing_mentions = self._extract_tools(existing_content) if existing_content else set()

        new_versions = new_mentions - existing_mentions

        if new_versions:
            return AdvancedAnalysisResult(
                status="tools_updated",
                confidence=0.9,
                score=0.8,
                message="Nuevas herramientas detectadas",
                details={
                    'new_tools': list(new_versions),
                    'existing_tools': list(existing_mentions),
                    'action': 'update_recommended'
                },
                recommendations=[f"Actualizar a: {', '.join(new_versions)}"]
            )

        return AdvancedAnalysisResult(
            status="no_updates",
            confidence=0.9,
            score=0.5,
            message="Sin actualizaciones de herramientas",
            details={'action': 'proceed'}
        )

    def _extract_tools(self, content: str) -> set:
        """Extrae menciones de herramientas."""
        content_lower = content.lower()
        tools_found = set()

        for tool in self.tools:
            if tool in content_lower:
                tools_found.add(tool)

        version_match = re.findall(r'(\w+)\s+(v\d+\.?\d*|2024|2025|2026)', content_lower)
        for tool, version in version_match:
            tools_found.add(f"{tool} {version}")

        return tools_found


def create_tools_updater_analyzer() -> ToolsUpdaterAnalyzer:
    """Factory function."""
    return ToolsUpdaterAnalyzer()


__all__ = ['ToolsUpdaterAnalyzer', 'create_tools_updater_analyzer']
__module_id__ = 36