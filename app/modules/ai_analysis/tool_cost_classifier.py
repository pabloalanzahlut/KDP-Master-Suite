"""
Módulo 84: Tool Cost Classifier
=================================
Clasifica herramientas mencionadas como gratis o de pago.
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
class ToolCostItem:
    tool_name: str
    cost_type: str
    price_info: Optional[str]


@dataclass
class ToolCostClassificationResult:
    tools: List[ToolCostItem]
    free_count: int
    paid_count: int
    free_tools: List[str]
    paid_tools: List[str]
    summary: str
    is_ai_generated: bool = False


class ToolCostClassifier:
    FREE_KEYWORDS = ['free', 'gratis', 'gratuito', 'libre', 'open source', 'sin costo', 'zero cost', 'freeware']
    PAID_KEYWORDS = ['paid', 'pago', 'de pago', 'premium', 'pro', 'subscription', 'mensual', 'anual', 'price', 'precio', '$', 'USD', 'cost']

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> ToolCostClassificationResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        tool_patterns = [
            'Canva', 'ChatGPT', 'Midjourney', 'DALL-E', 'Photoshop', 'Illustrator',
            'Helium 10', 'Jungle Scout', 'AMZ', 'Kindle', 'KDP', 'Notion', 'Airtable',
            'Google', 'YouTube', 'Facebook', 'Instagram', 'WordPress', 'Elementor'
        ]
        
        tools = []
        free_tools = []
        paid_tools = []
        
        for tool in tool_patterns:
            if tool.lower() in text_lower:
                context = text_lower[max(0, text_lower.find(tool.lower())-50):text_lower.find(tool.lower())+50]
                
                is_free = any(kw in context for kw in self.FREE_KEYWORDS)
                is_paid = any(kw in context for kw in self.PAID_KEYWORDS)
                
                if is_free and not is_paid:
                    cost_type = 'free'
                    free_tools.append(tool)
                elif is_paid:
                    cost_type = 'paid'
                    paid_tools.append(tool)
                else:
                    cost_type = 'unknown'
                
                tools.append(ToolCostItem(tool_name=tool, cost_type=cost_type, price_info=None))
        
        return ToolCostClassificationResult(
            tools=tools[:10],
            free_count=len(free_tools),
            paid_count=len(paid_tools),
            free_tools=free_tools[:5],
            paid_tools=paid_tools[:5],
            summary=f"Herramientas: {len(tools)}. {len(free_tools)} gratis, {len(paid_tools)} de pago",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> ToolCostClassificationResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = """Clasifica las herramientas mencionadas como gratis o de pago.
Responde SOLO con JSON: {"tools": [{"tool_name": "...", "cost_type": "free/paid/unknown"}], "free_count": N, "paid_count": N}"""
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                items = [ToolCostItem(t.get('tool_name',''), t.get('cost_type','unknown'), None) for t in data.get('tools',[])]
                return ToolCostClassificationResult(
                    items, data.get('free_count',0), data.get('paid_count',0),
                    [t.tool_name for t in items if t.cost_type=='free'],
                    [t.tool_name for t in items if t.cost_type=='paid'],
                    f"Se identificaron {len(items)} herramientas", True
                )
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "ToolCostClassifier v1.0"}


def create_tool_cost_classifier(ai_client=None) -> ToolCostClassifier:
    return ToolCostClassifier(ai_client=ai_client)


def get_tool_cost_classifier():
    return create_tool_cost_classifier()