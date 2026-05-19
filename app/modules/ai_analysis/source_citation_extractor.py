"""
Módulo 71: Source Citation Extractor
=====================================
Extrae referencias bibliográficas, fuentes citadas y menciones a estudios.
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
class SourceCitation:
    source_type: str
    title: str
    author: Optional[str]
    date: Optional[str]
    url: Optional[str]
    context: str


@dataclass
class SourceCitationResult:
    citations: List[SourceCitation]
    total_count: int
    verified_sources: int
    urls_found: int
    summary: str
    is_ai_generated: bool = False


class SourceCitationExtractor:
    CITATION_PATTERNS = [
        r'(?:según|segun|according\s+to|per)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'(?:fuente|source)\s*[:\-]?\s*([^\.]+)',
        r'(?:investigación|research|study)\s+([A-Z][a-z]+(?:\s+[a-z]+)?)',
        r'(?:libro|book)\s+"([^"]+)"',
        r'(?:artículo|article)\s+"([^"]+)"',
        r'(?:documento|document)\s+"([^"]+)"'
    ]

    URL_PATTERN = r'https?://[^\s]+'

    SOURCE_TYPES = {
        'academic': ['investigación', 'research', 'study', 'journal', 'paper', 'tesis'],
        'book': ['libro', 'book', 'ebook', 'publicación', 'publication'],
        'article': ['artículo', 'article', 'blog', 'post', 'noticia', 'news'],
        'official': ['oficial', 'official', 'documentación', 'documentation', 'amazon', 'google'],
        'video': ['video', 'youtube', 'conferencia', 'talk', 'webinar']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str, max_citations: int = 10) -> SourceCitationResult:
        self._extraction_count += 1

        citations = []
        urls_found = 0
        text_lower = text.lower()

        urls = re.findall(self.URL_PATTERN, text)
        urls_found = len(urls)

        for pattern in self.CITATION_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                title = match.group(1) if match.lastindex else match.group(0)
                source_type = self._classify_source(text_lower, match.start())

                citations.append(SourceCitation(
                    source_type=source_type,
                    title=title[:80],
                    author=None,
                    date=None,
                    url=None,
                    context=text[max(0, match.start()-30):match.end()+30].strip()
                ))

        verified = sum(1 for c in citations if c.url or c.source_type in ['official', 'academic'])

        summary = f"Se identificaron {len(citations)} fuentes. {verified} verificables, {urls_found} URLs."

        return SourceCitationResult(
            citations=citations[:max_citations],
            total_count=len(citations),
            verified_sources=verified,
            urls_found=urls_found,
            summary=summary,
            is_ai_generated=False
        )

    def _classify_source(self, text: str, position: int) -> str:
        context = text[max(0, position-50):position+50]
        for s_type, keywords in self.SOURCE_TYPES.items():
            if any(kw in context for kw in keywords):
                return s_type
        return 'general'

    def extract_with_ai(self, text: str, max_citations: int = 10) -> SourceCitationResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text, max_citations)

        prompt = f"""Eres un extractor de citas y fuentes. Identifica referencias bibliográficas,
fuentes citadas y menciones a estudios en el siguiente contenido.

Responde SOLO con JSON: {{"citations": [{{"source_type": "...", "title": "...", "author": "...", "date": "..."}}], "urls_found": N}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                cits = data.get('citations', [])
                cit_items = []
                for c in cits[:max_citations]:
                    cit_items.append(SourceCitation(
                        source_type=c.get('source_type', 'general'),
                        title=c.get('title', '')[:80],
                        author=c.get('author'),
                        date=c.get('date'),
                        url=None,
                        context=''
                    ))

                return SourceCitationResult(
                    citations=cit_items,
                    total_count=len(cit_items),
                    verified_sources=0,
                    urls_found=data.get('urls_found', 0),
                    summary=f"Se identificaron {len(cit_items)} fuentes con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI source extraction failed: {e}")

        return self.extract(text, max_citations)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "SourceCitationExtractor v1.0"
        }


def create_source_citation_extractor(ai_client=None) -> SourceCitationExtractor:
    return SourceCitationExtractor(ai_client=ai_client)


_global_extractor: Optional[SourceCitationExtractor] = None


def get_source_citation_extractor() -> SourceCitationExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_source_citation_extractor()
    return _global_extractor