"""
Módulo 65: Case Study Extractor
================================
Identifica casos de estudio, ejemplos reales y testimonios mencionados en el contenido.
Usa Ollama cuando está disponible, con fallback local por patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CaseStudyItem:
    title: str
    case_type: str
    summary: str
    outcome: Optional[str]
    context: str


@dataclass
class CaseStudyExtractionResult:
    case_studies: List[CaseStudyItem]
    total_cases: int
    real_examples: int
    testimonials: int
    summary: str
    is_ai_generated: bool = False


class CaseStudyExtractor:
    CASE_STUDY_PATTERNS = [
        r'(?:caso\s+de\s+estudio|case\s+study)\s*[:\-]?\s*([^\.]+)',
        r'(?:ejemplo\s+real|real\s+example)\s*[:\-]?\s*([^\.]+)',
        r'(?:cliente|client)\s+([^\.]+?)\s+(?:logr[oó]|consigui[oó]|gan[oó])',
        r'(?:empresa|business)\s+([^\.]+?)\s+(?:increment[oó]|aument[oó]|mejor[oó])',
        r'(?:persona|person)\s+([^\.]+?)\s+(?:gan[oó]|logr[oó]|conseguir)'
    ]

    TESTIMONIAL_PATTERNS = [
        r'(?:testimonio|testimonial|review)\s*[:\-]?\s*([^\.]+)',
        r'(?:"([^"]+)")\s+(?:dijo|dice|afirm[oó])',
        r'(?:según|segun)\s+([^\.]+?)\s*,\s*(?:dijo|dice)',
        r'(?:cliente|cliente)\s+(?:satisfecho|contento|feliz)\s*[:\-]?'
    ]

    OUTCOME_PATTERNS = [
        r'(?:result[oó]|resultado)\s+(?:fue|fue\s+de)\s*([^\.]+)',
        r'(?:logr[oó]|consegui[oó])\s+([^\.]+?)(?:\.|$)',
        r'(?:increment[oó]|aument[oó])\s+(?:en\s+)?(\d+\s*%?)',
        r'(?:gan[oó]|gener[oó])\s+(?:más|mas)?\s*(\$?\d+)'
    ]

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str, max_cases: int = 10) -> CaseStudyExtractionResult:
        self._extraction_count += 1

        case_studies = []
        real_examples = 0
        testimonials = 0

        for pattern in self.CASE_STUDY_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                case_text = match.group(0)[:100]
                outcome = self._extract_outcome(text, match.start())
                case_studies.append(CaseStudyItem(
                    title=case_text[:50],
                    case_type='case_study',
                    summary=case_text,
                    outcome=outcome,
                    context=text[max(0, match.start()-20):match.end()+20].strip()
                ))
                real_examples += 1

        for pattern in self.TESTIMONIAL_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                test_text = match.group(0)[:100]
                case_studies.append(CaseStudyItem(
                    title=test_text[:50],
                    case_type='testimonial',
                    summary=test_text,
                    outcome=None,
                    context=text[max(0, match.start()-20):match.end()+20].strip()
                ))
                testimonials += 1

        summary = f"Se identificaron {len(case_studies)} casos. {real_examples} ejemplos reales, {testimonials} testimonios."

        return CaseStudyExtractionResult(
            case_studies=case_studies[:max_cases],
            total_cases=len(case_studies),
            real_examples=real_examples,
            testimonials=testimonials,
            summary=summary,
            is_ai_generated=False
        )

    def _extract_outcome(self, text: str, position: int) -> Optional[str]:
        context = text[max(0, position):min(len(text), position+100)]
        for pattern in self.OUTCOME_PATTERNS:
            match = re.search(pattern, context, re.IGNORECASE)
            if match:
                return match.group(0)[:80]
        return None

    def extract_with_ai(self, text: str, max_cases: int = 10) -> CaseStudyExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text, max_cases)

        prompt = f"""Eres un extractor de casos de estudio. Identifica ejemplos reales, casos y testimonios
mencionados en el siguiente contenido.

Responde SOLO con JSON: {{"case_studies": [{{"title": "...", "case_type": "case_study/testimonial", "outcome": "..."}}], "real_examples": N, "testimonials": N}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                
                cases = data.get('case_studies', [])
                case_items = []
                for c in cases[:max_cases]:
                    case_items.append(CaseStudyItem(
                        title=c.get('title', '')[:50],
                        case_type=c.get('case_type', 'case_study'),
                        summary=c.get('title', ''),
                        outcome=c.get('outcome'),
                        context=''
                    ))
                
                return CaseStudyExtractionResult(
                    case_studies=case_items,
                    total_cases=len(case_items),
                    real_examples=data.get('real_examples', 0),
                    testimonials=data.get('testimonials', 0),
                    summary=f"Se identificaron {len(case_items)} casos con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI case study extraction failed: {e}")

        return self.extract(text, max_cases)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "CaseStudyExtractor v1.0"
        }


def create_case_study_extractor(ai_client=None) -> CaseStudyExtractor:
    return CaseStudyExtractor(ai_client=ai_client)


_global_extractor: Optional[CaseStudyExtractor] = None


def get_case_study_extractor() -> CaseStudyExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_case_study_extractor()
    return _global_extractor