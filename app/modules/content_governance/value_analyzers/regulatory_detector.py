"""
Regulatory Detector - Módulo 19
================================
Detector de cambios normativos/legaless.
Identifica si nuevo contenido menciona cambios legales/normativos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import re
from typing import Optional, Dict, Any, List
from . import ValueDecision, ValueAnalysisResult, _load_ai_client

logger = logging.getLogger(__name__)


class RegulatoryDetector:
    """
    Detector de cambios normativos y legales.
    Identifica menciones a cambios regulatorios importantes.
    """

    def __init__(self):
        self.ai_client = _load_ai_client()
        self.regulatory_keywords = [
            'ley', 'regulación', 'norma', 'legal', 'compliance',
            'GDPR', 'RGPD', 'fiscal', 'impuesto', 'tributario',
            'política', 'términos', 'condiciones', 'tos',
            'actualización', 'cambio', 'nuevo', '2024', '2025', '2026'
        ]

    def detect(
        self,
        new_content: str,
        existing_content: Optional[str] = None
    ) -> ValueAnalysisResult:
        """
        Detecta cambios normativos en el contenido.

        Args:
            new_content: Contenido nuevo
            existing_content: Contenido existente (opcional)

        Returns:
            ValueAnalysisResult con detección de cambios regulatorios
        """
        new_changes = self._find_regulatory_changes(new_content)

        if existing_content:
            existing_changes = self._find_regulatory_changes(existing_content)
            new_only = [c for c in new_changes if c not in existing_changes]

            if new_only:
                return ValueAnalysisResult(
                    decision=ValueDecision.OVERWRITE,
                    confidence=0.90,
                    similarity_score=0.3,
                    incremental_value=1.0,
                    message="Cambios normativos detectados",
                    details={
                        'new_changes': new_only,
                        'all_changes': new_changes,
                        'action': 'critical_update'
                    },
                    reasoning=f"{len(new_only)} cambios normativos nuevos"
                )

        if new_changes:
            return ValueAnalysisResult(
                decision=ValueDecision.REVIEW,
                confidence=0.80,
                similarity_score=0.5,
                incremental_value=0.8,
                message="Contenido con referencias regulatorias",
                details={
                    'changes': new_changes,
                    'action': 'manual_review'
                },
                reasoning=f"{len(new_changes)} menciones regulatorias"
            )

        return ValueAnalysisResult(
            decision=ValueDecision.KEEP_BOTH,
            confidence=0.9,
            similarity_score=0.5,
            incremental_value=0.5,
            message="Sin cambios normativos detectados",
            details={'action': 'proceed_normal'},
            reasoning="Sin contenido regulatorio crítico"
        )

    def _find_regulatory_changes(self, content: str) -> List[str]:
        """Encuentra menciones a cambios regulatorios."""
        changes = []
        content_lower = content.lower()

        for keyword in self.regulatory_keywords:
            if keyword.lower() in content_lower:
                context = self._extract_context(content, keyword, 50)
                changes.append(f"{keyword}: {context}")

        return list(set(changes))[:10]

    def _extract_context(self, text: str, keyword: str, window: int) -> str:
        """Extrae contexto alrededor de una palabra clave."""
        idx = text.lower().find(keyword.lower())
        if idx == -1:
            return ""

        start = max(0, idx - window)
        end = min(len(text), idx + len(keyword) + window)

        return text[start:end].strip()


def create_regulatory_detector() -> RegulatoryDetector:
    """Factory function."""
    return RegulatoryDetector()


__all__ = ['RegulatoryDetector', 'create_regulatory_detector']
__module_id__ = 19