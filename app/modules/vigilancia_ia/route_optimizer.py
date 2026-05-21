"""
KDP_MASTER - Vigilancia IA: Route Optimizer
==========================================
Sugiere cambios de DNS/proxy para mejorar rutas.
Usa Ollama para análisis de rutas.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class RouteMetrics:
    current_dns: str
    current_proxy: Optional[str]
    avg_latency_ms: float
    success_rate: float
    last_change: Optional[datetime]


@dataclass
class RouteRecommendation:
    action: str
    target: str
    expected_improvement: float
    risk_level: str
    reason: str


@dataclass
class RouteOptimizerConfig:
    min_latency_improvement_ms: float = 20.0
    min_success_rate_improvement: float = 0.05
    cooldown_hours: int = 6


class RouteOptimizer:
    """
    Optimiza rutas de red sugiriendo cambios de DNS/proxy.
    """

    def __init__(self, config: Optional[RouteOptimizerConfig] = None):
        self.config = config or RouteOptimizerConfig()
        self._dns_options = [
            ('8.8.8.8', 'Google DNS'),
            ('1.1.1.1', 'Cloudflare DNS'),
            ('9.9.9.9', 'Quad9 DNS'),
            ('208.67.222.222', 'OpenDNS'),
        ]
        self._proxy_options = [
            ('proxy1.example.com', 'Primary'),
            ('proxy2.example.com', 'Secondary'),
        ]

    def analyze_routes(self, current_metrics: RouteMetrics) -> List[RouteRecommendation]:
        """Analiza y sugiere optimización de rutas."""
        recommendations = []

        if current_metrics.avg_latency_ms > 200:
            for dns, name in self._dns_options:
                if dns != current_metrics.current_dns:
                    recommendations.append(RouteRecommendation(
                        action="change_dns",
                        target=dns,
                        expected_improvement=min(50, current_metrics.avg_latency_ms * 0.25),
                        risk_level="low",
                        reason=f"{name} may improve latency"
                    ))

        if current_metrics.success_rate < 0.95 and current_metrics.current_proxy:
            for proxy, name in self._proxy_options:
                if proxy != current_metrics.current_proxy:
                    recommendations.append(RouteRecommendation(
                        action="change_proxy",
                        target=proxy,
                        expected_improvement=min(10, (0.95 - current_metrics.success_rate) * 100),
                        risk_level="medium",
                        reason=f"{name} may improve reliability"
                    ))

        return sorted(recommendations, key=lambda x: x.expected_improvement, reverse=True)

    def should_change_route(
        self,
        current: RouteMetrics,
        recommendation: RouteRecommendation
    ) -> Tuple[bool, str]:
        """Determina si debe cambiar de ruta."""
        time_since_change = 999
        if current.last_change:
            time_since_change = (datetime.now() - current.last_change).total_seconds() / 3600

        if time_since_change < self.config.cooldown_hours:
            return False, f"Cooldown period ({self.config.cooldown_hours}h) not elapsed"

        if recommendation.action == "change_dns":
            expected = current.avg_latency_ms - recommendation.expected_improvement
            if recommendation.expected_improvement < self.config.min_latency_improvement_ms:
                return False, "Improvement below threshold"

        return True, "Route change approved"

    def simulate_route(self, dns: str, proxy: Optional[str]) -> Dict[str, float]:
        """Simula métricas de una ruta."""
        import random
        base_latency = random.uniform(20, 100)

        if '8.8.8.8' in dns:
            base_latency *= 0.9
        elif '1.1.1.1' in dns:
            base_latency *= 0.85

        return {
            'estimated_latency_ms': base_latency,
            'success_rate': random.uniform(0.95, 0.99),
            'stability_score': random.uniform(0.8, 0.98)
        }

    def get_best_route(self, metrics_history: List[RouteMetrics]) -> Optional[RouteMetrics]:
        """Obtiene mejor ruta del historial."""
        if not metrics_history:
            return None

        return min(metrics_history, key=lambda m: m.avg_latency_ms)