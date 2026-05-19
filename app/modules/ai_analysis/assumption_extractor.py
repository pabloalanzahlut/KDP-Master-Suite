"""
Módulo 82: Assumption Extractor
=================================
Extrae precondiciones y supuestos mencionados en el contenido.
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
class AssumptionItem:
    assumption: str
    category: str
    is_explicit: bool


@dataclass
class AssumptionExtractionResult:
    assumptions: List[AssumptionItem]
    total_count: int
    categories: List[str]
    summary: str
    is_ai_generated: bool = False


class AssumptionExtractor:
    ASSUMPTION_PATTERNS = [
        r'(?:asumimos|assuming|asume)\s+([^\.]+)',
        r'(?:si\s+tienes|if\s+you\s+have)\s+([^\.]+)',
        r'(?:se\s+supone|supposed)\s+([^\.]+)',
        r'(?:pre-requisito|prerequisite)\s*[:\-]?\s*([^\.]+)',
        r'(?:necesitas|tienes|have)\s+([^\.]+?)\s+para\s+empezar'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> AssumptionExtractionResult:
        self._extraction_count += 1
        assumptions = []
        categories = []
        
        for pattern in self.ASSUMPTION_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                assumption = match.group(1).strip() if match.lastindex else match.group(0).strip()
                assumptions.append(AssumptionItem(
                    assumption=assumption[:80],
                    category=self._categorize(assumption),
                    is_explicit='asumimos' in match.group(0).lower() or 'assuming' in match.group(0).lower()
                ))
        
        categories = list(set([a.category for a in assumptions]))
        
        return AssumptionExtractionResult(
            assumptions=assumptions[:10],
            total_count=len(assumptions),
            categories=categories[:5],
            summary=f"Se identificaron {len(assumptions)} supuestos/precondiciones",
            is_ai_generated=False
        )

    def _categorize(self, text: str) -> str:
        text_lower = text.lower()
        if any(w in text_lower for w in ['cuenta', 'cuenta', 'account', 'suscripción']):
            return 'cuenta'
        elif any(w in text_lower for w in ['herramienta', 'tool', 'software']):
            return 'herramienta'
        elif any(w in text_lower for w in ['dinero', 'money', 'inversión']):
            return 'financial'
        elif any(w in text_lower for w in ['experiencia', 'knowledge', 'conocimiento']):
            return 'conocimiento'
        return 'general'

    def extract_with_ai(self, text: str) -> AssumptionExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)
        prompt = """Identifica supuestos y precondiciones en el contenido.
Responde SOLO con JSON: {"assumptions": [{"assumption": "...", "category": "..."}]}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [AssumptionItem(a.get('assumption','')[:80], a.get('category','general'), False) for a in data.get('assumptions',[])]
                return AssumptionExtractionResult(items, len(items), list(set([a.category for a in items])), f"Se identificaron {len(items)} supuestos", True)
        except: pass
        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "AssumptionExtractor v1.0"}


def create_assumption_extractor(ai_client=None) -> AssumptionExtractor:
    return AssumptionExtractor(ai_client=ai_client)


def get_assumption_extractor():
    return create_assumption_extractor()