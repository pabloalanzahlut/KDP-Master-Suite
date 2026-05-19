"""
Módulo 74: Content Structure Analyzer
======================================
Evalúa la organización y estructura del contenido (introducción, desarrollo, conclusión).
Usa Ollama cuando está disponible, con fallback local por análisis de secciones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class StructureSection:
    name: str
    start_position: int
    end_position: int
    word_count: int
    quality_score: float


@dataclass
class ContentStructureResult:
    structure_score: float
    has_introduction: bool
    has_development: bool
    has_conclusion: bool
    sections: List[StructureSection]
    issues: List[str]
    summary: str
    is_ai_generated: bool = False


class ContentStructureAnalyzer:
    SECTION_PATTERNS = {
        'introducción': [
            r'introducci[óón]|introducción|intro|presentaci[óón]|presentación',
            r'qu[éú]s\s+es|what\s+is|overview|about',
            r'ante\s+todo|first\s+of\s+all|en\s+primer\s+lugar'
        ],
        'desarrollo': [
            r'desarrollo|development|cuerpo|body|contenido|content',
            r'parte\s+principal|main\s+part|puntos?\s+(?:clave|claves)',
            r'ahora\s+bien|ahora|moving\s+on'
        ],
        'conclusión': [
            r'conclusi[óón]|conclusión|resumen|summary|recap',
            r'para\s+terminar|to\s+conclude|finalmente|in\s+conclusion',
            r'en\s+resumen|in\s+summary|para\s+finalizar'
        ]
    }

    STRUCTURE_INDICATORS = {
        'headings': ['#', '##', 'título', 'title', 'heading', 'sección', 'section'],
        'numbered': ['1.', '2.', '3.', 'primero', 'segundo', 'tercero'],
        'bullets': ['•', '-', '*', '·', '○', '▸']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analysis_count = 0

    def analyze(self, text: str) -> ContentStructureResult:
        self._analysis_count += 1

        sections = []
        has_intro = False
        has_development = False
        has_conclusion = False

        text_lower = text.lower()
        words = text.split()

        for section_type, patterns in self.SECTION_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    position = match.start()
                    section_words = len(text[position:position+500].split())
                    quality = self._assess_section_quality(text[position:position+500])

                    sections.append(StructureSection(
                        name=section_type,
                        start_position=position,
                        end_position=position + 500,
                        word_count=section_words,
                        quality_score=quality
                    ))

                    if section_type == 'introducción':
                        has_intro = True
                    elif section_type == 'desarrollo':
                        has_development = True
                    elif section_type == 'conclusión':
                        has_conclusion = True
                    break

        structure_score = 0
        if has_intro:
            structure_score += 0.25
        if has_development:
            structure_score += 0.50
        if has_conclusion:
            structure_score += 0.25

        indicator_score = 0
        for ind_type, indicators in self.STRUCTURE_INDICATORS.items():
            if any(ind in text for ind in indicators):
                indicator_score += 0.1

        final_score = min(structure_score + indicator_score, 1.0)

        issues = []
        if not has_intro:
            issues.append("Falta introducción")
        if not has_development:
            issues.append("Falta desarrollo/contenido principal")
        if not has_conclusion:
            issues.append("Falta conclusión o resumen")

        summary = f"Estructura: {final_score:.0%}. Intro: {has_intro}, Desarrollo: {has_development}, Conclusión: {has_conclusion}."

        return ContentStructureResult(
            structure_score=final_score,
            has_introduction=has_intro,
            has_development=has_development,
            has_conclusion=has_conclusion,
            sections=sections[:5],
            issues=issues,
            summary=summary,
            is_ai_generated=False
        )

    def _assess_section_quality(self, section_text: str) -> float:
        word_count = len(section_text.split())
        if word_count < 50:
            return 0.3
        elif word_count < 100:
            return 0.6
        else:
            return 0.9

    def analyze_with_ai(self, text: str) -> ContentStructureResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.analyze(text)

        prompt = """Eres un analizador de estructura de contenido. Evalúa si el siguiente contenido
tiene una estructura clara: introducción, desarrollo y conclusión.

Responde SOLO con JSON: {"structure_score": 0.0-1.0, "has_introduction": true/false, "has_development": true/false, "has_conclusion": true/false, "issues": [...]}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                return ContentStructureResult(
                    structure_score=data.get('structure_score', 0.5),
                    has_introduction=data.get('has_introduction', False),
                    has_development=data.get('has_development', False),
                    has_conclusion=data.get('has_conclusion', False),
                    sections=[],
                    issues=data.get('issues', []),
                    summary=f"Estructura: {data.get('structure_score', 0.5)*100:.0f}% según IA",
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI structure analysis failed: {e}")

        return self.analyze(text)

    def get_statistics(self) -> Dict:
        return {
            "total_analyses": self._analysis_count,
            "model": "ContentStructureAnalyzer v1.0"
        }


def create_content_structure_analyzer(ai_client=None) -> ContentStructureAnalyzer:
    return ContentStructureAnalyzer(ai_client=ai_client)


_global_analyzer: Optional[ContentStructureAnalyzer] = None


def get_content_structure_analyzer() -> ContentStructureAnalyzer:
    global _global_analyzer
    if _global_analyzer is None:
        _global_analyzer = create_content_structure_analyzer()
    return _global_analyzer