"""
Módulo 94: Comparison Extractor
================================
Extrae comparaciones y análisis comparativos del contenido.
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
class ComparisonItem:
    item_a: str
    item_b: str
    comparison_type: str
    context: str


@dataclass
class ComparisonExtractionResult:
    comparisons: List[ComparisonItem]
    total_count: int
    pros_cons_count: int
    feature_comparison_count: int
    summary: str
    is_ai_generated: bool = False


class ComparisonExtractor:
    COMPARISON_PATTERNS = [
        r'(?:versus|vs\.?|vs)\s+([^\.]+)',
        r'(?:comparación|comparison)\s+(?:entre|de)\s+([^\.]+)',
        r'(?:diferencia|difference)\s+(?:entre|with)\s+([^\.]+)',
        r'(?:pros|y|vs)\s+([^\.]+?)\s+(?:pros|cons)',
        r'(?:vs\.?|versus)\s+([^\.]+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> ComparisonExtractionResult:
        self._extraction_count += 1
        comparisons = []
        pros_cons = 0
        feature_comp = 0
        
        text_lower = text.lower()
        
        if 'pros' in text_lower and 'cons' in text_lower:
            pros_cons += 1
            comparisons.append(ComparisonItem("Pros", "Cons", "pros_cons", text[:60]))
        
        if any(k in text_lower for k in ['versus', 'vs', 'versus']):
            feature_comp += 1
            comparisons.append(ComparisonItem("A", "B", "feature_comparison", text[:60]))
        
        for pattern in self.COMPARISON_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                comparisons.append(ComparisonItem(
                    item_a=match.group(0)[:30],
                    item_b=match.group(0)[30:60] if len(match.group(0)) > 30 else "",
                    comparison_type="explicit",
                    context=text[max(0, match.start()-20):match.end()+30].strip()
                ))
        
        return ComparisonExtractionResult(
            comparisons=comparisons[:10],
            total_count=len(comparisons),
            pros_cons_count=pros_cons,
            feature_comparison_count=feature_comp,
            summary=f"Se identificaron {len(comparisons)} comparaciones ({pros_cons} pros/cons, {feature_comp} comparaciones de características)",
            is_ai_generated=False
        )

    def extract_with_ai(self, text: str) -> ComparisonExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)
        prompt = "Extrae comparaciones y análisis comparativos del contenido. Responde SOLO con JSON: {\"comparisons\": [{\"item_a\": \"...\", \"item_b\": \"...\", \"comparison_type\": \"pros_cons/feature_comparison/explicit\"}], \"pros_cons_count\": N, \"feature_comparison_count\": N}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [ComparisonItem(c.get('item_a',''), c.get('item_b',''), c.get('comparison_type','unknown'), '') for c in data.get('comparisons',[])]
                return ComparisonExtractionResult(items, len(items), data.get('pros_cons_count',0), data.get('feature_comparison_count',0), f"Se extrajeron {len(items)} comparaciones", True)
        except: pass
        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {"total_extractions": self._extraction_count, "model": "ComparisonExtractor v1.0"}


def create_comparison_extractor(ai_client=None) -> ComparisonExtractor:
    return ComparisonExtractor(ai_client=ai_client)


def get_comparison_extractor():
    return create_comparison_extractor()