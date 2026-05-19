"""
Módulo 47: Action Extractor
==========================
Extrae pasos accionables y recomendaciones concretas del contenido.
Usa Ollama para análisis cuando está disponible, con fallback local por análisis de patrones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ActionStep:
    step_number: int
    action_text: str
    action_type: str
    priority: str
    is_conditional: bool


@dataclass
class ActionExtractionResult:
    actions: List[ActionStep]
    total_steps: int
    high_priority_count: int
    categories: List[str]
    summary: str
    is_ai_generated: bool = False


class ActionExtractor:
    ACTION_PATTERNS = {
        'high': [
            r'(?:primer|1[°º])\s+(?:paso|acción|cosa|elemento)',
            r'debes\s+(?:hacer|crear|definir|establecer)',
            r'important(?:e|isimo)\s+(?:hacer|crear|tener)',
            r'necesitas\s+(?:hacer|crear|tener)',
            r'obligatorio',
            r'fundamental',
            r'esencial'
        ],
        'medium': [
            r'(?:segundo|2[°º])\s+(?:paso|acción|cosa|elemento)',
            r'(?:tercer|3[°º])\s+(?:paso|acción|cosa|elemento)',
            r'(?:cuarto|4[°º])\s+(?:paso|acción|cosa|elemento)',
            r'puedes\s+(?:hacer|probar|intentar)',
            r'recomiendo\s+(?:hacer|probar|usar)',
            r'sería\s+(?:bueno|ideal|útil)'
        ],
        'low': [
            r'(?:quinto|5[°º])\s+(?:paso|acción|cosa|elemento)',
            r'(?:sexto|6[°º])\s+(?:paso|acción|cosa|elemento)',
            r'opcional',
            r'si\s+(?:tienes|quieres|tienes)',
            r'como\s+(?:extra|opcional)'
        ]
    }

    CATEGORY_KEYWORDS = {
        'investigacion': ['investigar', 'research', 'buscar', 'analizar', 'estudiar'],
        'creacion': ['crear', 'generar', 'hacer', 'escribir', 'diseñar', 'build', 'create'],
        'optimizacion': ['optimizar', 'mejorar', 'ajustar', 'perfeccionar', 'optimize'],
        'marketing': ['promocionar', 'market', 'vender', 'publicitar', 'ads'],
        'monetizacion': ['monetizar', 'ganar', 'ingresos', 'money', 'revenue', 'profit'],
        'automatizacion': ['automatizar', 'automatizar', 'sistema', 'automation', 'process']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._extraction_count = 0

    def extract(self, text: str, max_actions: int = 10) -> ActionExtractionResult:
        self._extraction_count += 1

        text_lower = text.lower()
        sentences = re.split(r'[.!?\n]+', text)

        actions = []
        step_num = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue

            priority = 'low'
            for p_level, patterns in self.ACTION_PATTERNS.items():
                for pattern in patterns:
                    if re.search(pattern, sentence, re.IGNORECASE):
                        priority = p_level
                        break
                if priority != 'low':
                    break

            action_type = self._categorize_action(sentence)
            is_conditional = bool(re.search(r'si\s+[,¿?]', sentence))

            if priority != 'low' or action_type:
                step_num += 1
                actions.append(ActionStep(
                    step_number=step_num,
                    action_text=sentence[:150],
                    action_type=action_type or 'general',
                    priority=priority,
                    is_conditional=is_conditional
                ))

            if step_num >= max_actions:
                break

        if not actions:
            imperative_sentences = [s.strip() for s in sentences if s.strip() and re.match(r'^(?:Debes|Puedes|Primero| Segundo|Action|Haz|Comm) ', s, re.IGNORECASE)]
            for i, sentence in enumerate(imperative_sentences[:max_actions], 1):
                actions.append(ActionStep(
                    step_number=i,
                    action_text=sentence[:150],
                    action_type='general',
                    priority='medium',
                    is_conditional=False
                ))

        high_priority = sum(1 for a in actions if a.priority == 'high')

        categories = self._extract_categories(text_lower)

        summary = f"Se identificaron {len(actions)} pasos accionables. {high_priority} de alta prioridad."

        return ActionExtractionResult(
            actions=actions,
            total_steps=len(actions),
            high_priority_count=high_priority,
            categories=categories,
            summary=summary,
            is_ai_generated=False
        )

    def _categorize_action(self, sentence: str) -> str:
        sentence_lower = sentence.lower()
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            if any(kw in sentence_lower for kw in keywords):
                return category
        return 'general'

    def _extract_categories(self, text: str) -> List[str]:
        categories = []
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                categories.append(category)
        return categories[:3]

    def extract_with_ai(self, text: str, max_actions: int = 10) -> ActionExtractionResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.extract(text, max_actions)

        prompt = f"""Eres un extractor de pasos accionables. Analiza el siguiente texto e identifica
los {max_actions} pasos concretos que el lector debería seguir.

Para cada paso indica: número, acción a realizar, tipo (investigación/creación/optimización/marketing/monetización/automatización), y prioridad (alta/media/baja).

Responde SOLO con JSON: {{"actions": [{{"step_number": 1, "action_text": "...", "action_type": "...", "priority": "high/medium/low"}}], "summary": "..."}}"""

        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)

                actions_data = data.get('actions', [])
                actions = []
                for i, a in enumerate(actions_data[:max_actions], 1):
                    actions.append(ActionStep(
                        step_number=i,
                        action_text=a.get('action_text', '')[:150],
                        action_type=a.get('action_type', 'general'),
                        priority=a.get('priority', 'medium'),
                        is_conditional=False
                    ))

                high_priority = sum(1 for a in actions if a.priority == 'high')

                return ActionExtractionResult(
                    actions=actions,
                    total_steps=len(actions),
                    high_priority_count=high_priority,
                    categories=self._extract_categories(text.lower()),
                    summary=data.get('summary', f'Se identificaron {len(actions)} pasos'),
                    is_ai_generated=True
                )
        except Exception as e:
            logger.warning(f"AI action extraction failed, using fallback: {e}")

        return self.extract(text, max_actions)

    def get_statistics(self) -> Dict:
        return {
            "total_extractions": self._extraction_count,
            "model": "ActionExtractor v1.0"
        }


def create_action_extractor(ai_client=None) -> ActionExtractor:
    return ActionExtractor(ai_client=ai_client)


_global_extractor: Optional[ActionExtractor] = None


def get_action_extractor() -> ActionExtractor:
    global _global_extractor
    if _global_extractor is None:
        _global_extractor = create_action_extractor()
    return _global_extractor