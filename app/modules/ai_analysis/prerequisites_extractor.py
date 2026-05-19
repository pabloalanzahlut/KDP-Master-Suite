"""
Módulo 68: Prerequisites Extractor
==================================
Identifica conocimientos previos, requisitos y precondiciones mencionadas en el contenido.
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
class PrerequisiteItem:
    requirement: str
    category: str
    importance: str
    description: str


@dataclass
class PrerequisitesExtractionResult:
    prerequisites: List[PrerequisiteItem]
    total_count: int
    required: List[str]
    recommended: List[str]
    summary: str
    is_ai_generated: bool = False


class PrerequisitesExtractor:
    REQUIRED_PATTERNS = [
        r'(?:necesitas|necesario|requiere|necesario)\s+(?:tener|debes|debes)',
        r'(?:requisito|requirement)\s*[:\-]?\s*([^\.]+)',
        r'(?:obligatorio|obligatoria|mandatorio)',
        r'(?:sin\s+esto|no\s+puedes)\s+([^\.]+)',
        r'(?:debes|deberías)\s+tener',
        r'(?:imprescindible|esencial)\s+'
    ]

    RECOMMENDED_PATTERNS = [
        r'(?:recomendado|recomendable|aconsejable)',
        r'(?:ideal|idealmente|óptimo)',
        r'(?:sería\s+bueno|good\s+to\s+have)',
        r'(?:opcional|optional)',
        r'(?:beneficioso|ventajoso)',
        r'(?:si\s+tienes|if\s+you\s+have)'
    ]

    CATEGORIES = {
        'cuenta': ['cuenta', 'account', 'registro', 'suscrito'],
        'herramienta': ['herramienta', 'tool', 'software', 'app', 'plataforma'],
        'conocimiento': ['conocimiento', 'knowledge', 'saber', 'experiencia'],
        'equipo': ['computadora', 'pc', 'laptop', 'dispositivo'],
        'finanzi': ['dinero', 'money', 'presupuesto', 'inversión', 'capital'],
        'tiempo': ['tiempo', 'time', 'horas', 'días', 'dedicación']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str) -> PrerequisitesExtractionResult:
        self._extraction_count += 1

        prerequisites = []
        required = []
        recommended = []

        for pattern in self.REQUIRED_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                req_text = match.group(0)[:100]
                category = self._categorize(req_text)
                prerequisites.append(PrerequisiteItem(
                    requirement=req_text,
                    category=category,
                    importance='required',
                    description=req_text
                ))
                required.append(req_text)

        for pattern in self.RECOMMENDED_PATTERNS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                rec_text = match.group(0)[:100]
                if rec_text not in [p.requirement for p in prerequisites]:
                    category = self._categorize(rec_text)
                    prerequisites.append(PrerequisiteItem(
                        requirement=rec_text,
                        category=category,
                        importance='recommended',
                        description=rec_text
                    ))
                    recommended.append(rec_text)

        summary = f"Se identificaron {len(prerequisites)} requisitos. {len(required)} obligatorios, {len(recommended)} recomendados."

        return PrerequisitesExtractionResult(
            prerequisites=prerequisites[:15],
            total_count=len(prerequisites),
            required=required[:5],
            recommended=recommended[:5],
            summary=summary,
            is_ai_generated=False
        )

    def _categorize(self, text: str) -> str:
        text_lower = text.lower()
        for category, keywords in self.CATEGORIES.items():
            if any(kw in text_lower for kw in keywords):
                return category
        return 'general'

    def extract_with_ai(self, text: str) -> PrerequisitesExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text)

        prompt = """Eres un extractor de requisitos previos. Identifica conocimientos, herramientas
y condiciones necesarias antes de seguir el contenido.

Responde SOLO con JSON: {"prerequisites": [{"requirement": "...", "category": "...", "importance": "required/recommended"}], "required": [...], "recommended": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                prereqs = data.get('prerequisites', [])
                prereq_items = []
                for p in prereqs:
                    prereq_items.append(PrerequisiteItem(
                        requirement=p.get('requirement', '')[:100],
                        category=p.get('category', 'general'),
                        importance=p.get('importance', 'recommended'),
                        description=p.get('requirement', '')
                    ))

                return PrerequisitesExtractionResult(
                    prerequisites=prereq_items[:15],
                    total_count=len(prereq_items),
                    required=data.get('required', [])[:5],
                    recommended=data.get('recommended', [])[:5],
                    summary=f"Se identificaron {len(prereq_items)} requisitos con IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI prerequisites extraction failed: {e}")

        return self.extract(text)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "PrerequisitesExtractor v1.0"
        }


def create_prerequisites_extractor(ai_client=None) -> PrerequisitesExtractor:
    return PrerequisitesExtractor(ai_client=ai_client)


_global_extractor: Optional[PrerequisitesExtractor] = None


def get_prerequisites_extractor() -> PrerequisitesExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_prerequisites_extractor()
    return _global_extractor