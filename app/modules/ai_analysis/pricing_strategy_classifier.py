"""
Módulo 98: Pricing Strategy Classifier
=======================================
Clasifica estrategias de precios mencionadas en el contenido.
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
class PricingStrategyResult:
    strategy: str
    confidence: float
    pricing_mentions: List[str]
    summary: str
    is_ai_generated: bool = False


class PricingStrategyClassifier:
    STRATEGIES = {
        'premium': ['premium', 'alto valor', 'high value', 'caro', 'expensive', 'luxury', 'lujo', 'exclusivo'],
        'economy': ['económico', 'economy', 'barato', 'cheap', 'asequible', 'affordable', 'budget', 'presupuesto'],
        'freemium': ['gratis', 'free', 'freemium', 'gratuito', 'sin costo', 'zero cost'],
        'subscription': ['suscripción', 'subscription', 'mensual', 'monthly', 'anual', 'annual', 'recurrente'],
        'one_time': ['una vez', 'one-time', 'pago único', 'one time', 'compra única']
    }

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._classification_count = 0

    def classify(self, text: str) -> PricingStrategyResult:
        self._classification_count += 1
        text_lower = text.lower()
        
        strategy_scores = {}
        for strategy, keywords in self.STRATEGIES.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            strategy_scores[strategy] = score
        
        if max(strategy_scores.values()) > 0:
            strategy = max(strategy_scores, key=strategy_scores.get)
            confidence = min(0.5 + strategy_scores[strategy] * 0.2, 1.0)
        else:
            strategy = 'no_detectado'
            confidence = 0.0
        
        mentions = [s for s, c in strategy_scores.items() if c > 0]
        
        return PricingStrategyResult(
            strategy=strategy,
            confidence=confidence,
            pricing_mentions=mentions,
            summary=f"Estrategia: {strategy} (confianza: {int(confidence*100)}%). Modelos: {', '.join(mentions) if mentions else 'No detectado'}",
            is_ai_generated=False
        )

    def classify_with_ai(self, text: str) -> PricingStrategyResult:
        if not self.ai_client or not self.ai_client.is_available():
            return self.classify(text)
        prompt = "Clasifica la estrategia de precios mencionada (premium/economy/freemium/subscription/one-time). Responde SOLO con JSON: {\"strategy\": \"...\", \"confidence\": 0.0-1.0, \"pricing_mentions\": [...]}"
        try:
            result = self.ai_client.analyze(text[:2000], "custom", prompt)
            if result.success and result.metadata:
                import json
                data = result.metadata
                if isinstance(data, str):
                    data = json.loads(data)
                return PricingStrategyResult(data.get('strategy','no_detectado'), data.get('confidence',0.5), data.get('pricing_mentions',[]), f"Estrategia: {data.get('strategy','no_detectado')}", True)
        except: pass
        return self.classify(text)

    def get_statistics(self) -> Dict:
        return {"total_classifications": self._classification_count, "model": "PricingStrategyClassifier v1.0"}


def create_pricing_strategy_classifier(ai_client=None) -> PricingStrategyClassifier:
    return PricingStrategyClassifier(ai_client=ai_client)


def get_pricing_strategy_classifier():
    return create_pricing_strategy_classifier()