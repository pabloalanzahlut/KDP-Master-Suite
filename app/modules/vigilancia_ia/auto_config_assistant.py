"""
KDP_MASTER - Vigilancia IA: Auto Config Assistant
==============================================
Configura proxy automáticamente basado en contexto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import socket
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ProxyConfig:
    host: str
    port: int
    protocol: str
    username: Optional[str]
    password: Optional[str]
    priority: int
    avg_latency_ms: float
    success_rate: float


@dataclass
class AutoConfigResult:
    recommended_config: Optional[ProxyConfig]
    alternatives: List[ProxyConfig]
    reasoning: str
    confidence: float
    timestamp: datetime


@dataclass
class AutoConfigConfig:
    min_success_rate: float = 0.8
    max_latency_ms: float = 500.0
    test_timeout_seconds: float = 5.0
    preferred_protocol: str = "https"


class AutoConfigAssistant:
    """
    Asistente de configuración automática de proxy.
    """

    def __init__(self, config: Optional[AutoConfigConfig] = None):
        self.config = config or AutoConfigConfig()
        self._proxy_history: Dict[str, Dict] = {}

    def analyze_and_recommend(
        self,
        available_proxies: List[Dict],
        current_latency: float,
        failure_history: List[Dict]
    ) -> AutoConfigResult:
        """Analiza y recomienda configuración óptima."""
        if not available_proxies:
            return AutoConfigResult(
                recommended_config=None,
                alternatives=[],
                reasoning="No hay proxies disponibles",
                confidence=0.0,
                timestamp=datetime.now()
            )
        
        scored_proxies = []
        for proxy in available_proxies:
            score = self._calculate_proxy_score(
                proxy, current_latency, failure_history
            )
            proxy['score'] = score
            scored_proxies.append(proxy)
        
        scored_proxies.sort(key=lambda x: x['score'], reverse=True)
        
        best = scored_proxies[0] if scored_proxies else None
        alternatives = scored_proxies[1:4] if len(scored_proxies) > 1 else []
        
        recommended = None
        if best and best['score'] > 0.5:
            recommended = ProxyConfig(
                host=best.get('host', ''),
                port=best.get('port', 8080),
                protocol=best.get('protocol', 'http'),
                username=best.get('username'),
                password=best.get('password'),
                priority=best.get('priority', 1),
                avg_latency_ms=best.get('latency_ms', 0),
                success_rate=best.get('success_rate', 0)
            )
        
        reasoning = self._generate_reasoning(best, alternatives, failure_history)
        confidence = best['score'] if best else 0.0
        
        return AutoConfigResult(
            recommended_config=recommended,
            alternatives=[
                ProxyConfig(
                    host=p.get('host', ''),
                    port=p.get('port', 8080),
                    protocol=p.get('protocol', 'http'),
                    username=p.get('username'),
                    password=p.get('password'),
                    priority=p.get('priority', 1),
                    avg_latency_ms=p.get('latency_ms', 0),
                    success_rate=p.get('success_rate', 0)
                )
                for p in alternatives
            ],
            reasoning=reasoning,
            confidence=confidence,
            timestamp=datetime.now()
        )

    def _calculate_proxy_score(
        self,
        proxy: Dict,
        current_latency: float,
        failure_history: List[Dict]
    ) -> float:
        """Calcula score de un proxy."""
        latency_score = 1.0 - (current_latency / 1000)
        latency_score = max(0, min(1, latency_score))
        
        success_rate = proxy.get('success_rate', 0.5)
        
        failure_count = sum(
            1 for f in failure_history
            if f.get('proxy') == proxy.get('host')
        )
        failure_penalty = min(0.5, failure_count * 0.1)
        
        priority = proxy.get('priority', 1)
        priority_score = 1.0 / priority if priority > 0 else 0.5
        
        score = (
            latency_score * 0.3 +
            success_rate * 0.4 +
            priority_score * 0.1 +
            (1 - failure_penalty) * 0.2
        )
        
        return score

    def _generate_reasoning(
        self,
        best: Optional[Dict],
        alternatives: List[Dict],
        failure_history: List[Dict]
    ) -> str:
        """Genera razonamiento para la recomendación."""
        if not best:
            return "No se encontró proxy مناسب"
        
        reasons = []
        
        if best.get('latency_ms', 0) < self.config.max_latency_ms:
            reasons.append(f"Latencia acceptable: {best.get('latency_ms', 0):.0f}ms")
        
        if best.get('success_rate', 0) > self.config.min_success_rate:
            reasons.append(f"Tasa de éxito: {best.get('success_rate', 0)*100:.0f}%")
        
        if not reasons:
            reasons.append("Mejor opción disponible")
        
        return "; ".join(reasons)

    def test_proxy(self, host: str, port: int) -> Dict:
        """Prueba un proxy."""
        start = datetime.now()
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.config.test_timeout_seconds)
            result = sock.connect_ex((host, port))
            sock.close()
            
            latency = (datetime.now() - start).total_seconds() * 1000
            
            return {
                'reachable': result == 0,
                'latency_ms': latency,
                'error': None if result == 0 else f"Error code: {result}"
            }
        except Exception as e:
            return {
                'reachable': False,
                'latency_ms': 0,
                'error': str(e)
            }

    def get_recommendations_text(self, result: AutoConfigResult) -> str:
        """Formatea recomendaciones como texto."""
        if not result.recommended_config:
            return "⚠️ No hay configuración recomendada disponible."
        
        lines = [
            f"✅ **Proxy Recomendado**: {result.recommended_config.host}:{result.recommended_config.port}",
            f"📊 Confianza: {result.confidence*100:.0f}%",
            f"💡 {result.reasoning}",
            ""
        ]
        
        if result.alternatives:
            lines.append("🔄 **Alternativas**:")
            for alt in result.alternatives:
                lines.append(f"   - {alt.host}:{alt.port} (latencia: {alt.avg_latency_ms:.0f}ms)")
        
        return "\n".join(lines)


def create_auto_config_assistant(**kwargs) -> AutoConfigAssistant:
    return AutoConfigAssistant(AutoConfigConfig(**kwargs))