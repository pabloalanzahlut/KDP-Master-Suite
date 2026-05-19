"""
Módulo 78: Alternative Extractor
================================
Identifica opciones alternativas y comparativas mencionadas.
Usa Ollama cuando está disponible, fallback local.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AlternativeItem:
    option: str
    alternative_to: str
    comparison_type: str
    context: str


@dataclass
class AlternativeExtractionResult:
    alternatives: List[AlternativeItem]
    total_count: int
    comparison_types: List[str]
    summary: str
    is_ai_generated: bool = False


class AlternativeExtractor:
    COMPARISON_PATTERNS = [
        r'(?:vs|vrs|versus|vs\.|comparado\s+con)\s+([^\.,]+)',
        r'(?:alternativa|alternative)\s+(?:a|de)\s+([^\.,]+)',
        r'(?:opción|option)\s+(?:vs|en\s+lugar)\s+([^\.,]+)',
        r'(?:mejor|mejor)\s+que\s+([^\.,]+)',
        r'(?:diferencia|difference)\s+(?:entre|entre)\s+([^\.]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> AlternativeExtractionResult:
        self._extraction_count += 1
        alternatives = []
        comparison_types = []
        
        for pattern in self.COMPARISON_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                option = match.group(1).strip() if match.lastindex else match.group(0).strip()
                alternatives.append(AlternativeItem(
                    option=option[:50],
                    alternative_to=option,
                    comparison_type=self._classify_comparison(match.group(0)),
                    context=text[max(0, match.start()-20):match.end()+30].strip()
                ))
                if match.lastindex:
                    comparison_types.append(self._classify_comparison(match.group(0)))
        
        return AlternativeExtractionResult(
            alternatives=alternatives[:10],
            total_count=len(alternatives),
            comparison_types=list(set(comparison_types))[:5],
            summary=f"Se identificaron {len(alternatives)} alternativas/comparativas",
            is_ai_generated=False
        )

    def _classify_comparison(self, text: str) -> str:
        text_lower = text.lower()
        if 'vs' in text_lower or 'versus' in text_lower:
            return 'vs'
        elif 'mejor' in text_lower:
            return 'better'
        elif 'alternativa' in text_lower:
            return 'alternative'
        return 'general'

    def extract_with_ai(self, text: str) -> AlternativeExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)
        prompt = """Identifica alternativas y comparaciones en el contenido.
Responde SOLO con JSON: {"alternatives": [{"option": "...", "comparison_type": "vs/better/alternative"}]}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [AlternativeItem(a.get('option','')[:50], a.get('option',''), a.get('comparison_type','general'),'') for a in data.get('alternatives',[])]
                return AlternativeExtractionResult(alternatives=items[:10], total_count=len(items), comparison_types=[], summary=f"Se identificaron {len(items)} alternativas", is_ai_generated=True)
        except: pass
        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "AlternativeExtractor v1.0"}


def create_alternative_extractor(ai_client=None) -> AlternativeExtractor:
    return AlternativeExtractor(ai_client=ai_client)


def get_alternative_extractor():
    return create_alternative_extractor()