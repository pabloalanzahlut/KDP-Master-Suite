"""
Pause IA - Sensitive Content Auto-Pause
=======================================
Módulo PA16: IA pausa automáticamente si detecta contenido 
que requiere revisión manual.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SensitiveContentAlert:
    should_pause: bool
    content_type: str
    risk_level: str
    reason: str
    review_required: bool


class SensitiveContentAutoPause:
    """Auto-pausa por contenido sensible."""

    SENSITIVE_KEYWORDS = ['adult', 'violence', 'restricted', 'age_restricted']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def check(self, metadata: Dict) -> SensitiveContentAlert:
        if self.ai_client and self.ai_client.is_available():
            return self._check_with_ai(metadata)
        return self._check_fallback(metadata)

    def _check_with_ai(self, meta: Dict) -> SensitiveContentAlert:
        prompt = f"""Evalúa si el contenido requiere revisión:

Metadata: {meta}

Responde SOLO con JSON:
{{"should_pause": true/false, "type": "...", "risk": "low/medium/high", "reason": "...", "review": true/false}}"""

        try:
            result = self.ai_client.analyze(prompt, "sensitive_content")
            if result.success:
                data = result.metadata
                return SensitiveContentAlert(
                    should_pause=data.get('should_pause', False),
                    content_type=data.get('type', 'unknown'),
                    risk_level=data.get('risk', 'low'),
                    reason=data.get('reason', ''),
                    review_required=data.get('review', False)
                )
        except Exception as e:
            logger.warning(f"IA check failed: {e}")

        return self._check_fallback(meta)

    def _check_fallback(self, meta: Dict) -> SensitiveContentAlert:
        title = meta.get('title', '').lower()

        for keyword in self.SENSITIVE_KEYWORDS:
            if keyword in title:
                return SensitiveContentAlert(True, keyword, "high", f"Keyword sensible: {keyword}", True)

        return SensitiveContentAlert(False, "normal", "low", "Contenido estándar", False)


def get_sensitive_content_auto_pause(ai_client=None) -> SensitiveContentAutoPause:
    return SensitiveContentAutoPause(ai_client)