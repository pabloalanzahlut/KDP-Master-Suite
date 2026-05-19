"""
Módulo 102: Cross Reference Finder
=================================
Encuentra referencias cruzadas a otros contenidos.
Usa Ollama cuando está disponible.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CrossReferenceResult:
    references: List[str]
    total_count: int
    internal_links: int
    external_links: int
    summary: str
    is_ai_generated: bool = False


class CrossReferenceFinder:
    REFERENCE_PATTERNS = [
        r'(?:véase|see|ver)\s+([^\.]+)',
        r'(?:consulta|consult|check)\s+([^\.]+)',
        r'(?:en\s+este\s+artículo|in\s+this\s+article)\s+([^\.]+)',
        r'(?:parte\s+\d+|part\s+\d+)',
        r'(?:capítulo|chapter)\s+\d+',
        r'http[s]?://(?:www\.)?([^\s]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._finding_count = 0

    def find(self, text: str) -> CrossReferenceResult:
        self._finding_count += 1
        references = []
        internal = 0
        external = 0
        
        for pattern in self.REFERENCE_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                ref = match.group(0)[:60]
                references.append(ref)
                if 'http' in ref.lower():
                    external += 1
                else:
                    internal += 1
        
        return CrossReferenceResult(
            references=references[:10],
            total_count=len(references),
            internal_links=internal,
            external_links=external,
            summary=f"Se encontraron {len(references)} referencias ({internal} internas, {external} externas)",
            is_ai_generated=False
        )

    def find_with_ai(self, text: str) -> CrossReferenceResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.find(text)
        prompt = "Encuentra referencias cruzadas a otros contenidos (enlaces, partes, capítulos). Responde SOLO con JSON: {\"references\": [...], \"internal_links\": N, \"external_links\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return CrossReferenceResult(data.get('references',[]), len(data.get('references',[])), data.get('internal_links',0), data.get('external_links',0), f"Encontradas: {len(data.get('references',[]))} referencias", True)
        except: pass
        return self.find(text)

    def get_statistics(self) -> Dict:
        return {"total_findings": self._finding_count, "model": "CrossReferenceFinder v1.0"}


def create_cross_reference_finder(ai_client=None) -> CrossReferenceFinder:
    return CrossReferenceFinder(ai_client=ai_client)


def get_cross_reference_finder():
    return create_cross_reference_finder()