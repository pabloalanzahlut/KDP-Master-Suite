"""
KDP_MASTER - Vigilancia IA Module 4: Proxy Recommender
======================================================
Elige el proxy con menor latencia histórica para el canal actual.
Usa Ollama local para análisis de rendimiento de proxies.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import threading
import json
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)

try:
    from app.core.ollama_pool import OllamaPool
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("Ollama not available, using fallback proxy recommendation")


class ProxyRecommendationConfidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class ProxyRecommendation:
    recommended_proxy: Optional[str]  # Proxy identifier (host:port)
    confidence: ProxyRecommendationConfidence
    expected_latency_ms: float
    reasoning: str
    alternatives: List[Dict[str, Any]]  # List of alternative proxies with scores
    timestamp: datetime = field(default_factory=datetime.now)
    model_used: str = "fallback"


@dataclass
class ProxyRecommenderConfig:
    ollama_model: str = "deepseek-r1:1.5b"
    min_samples_per_proxy: int = 5
    update_interval_minutes: int = 10
    fallback_enabled: bool = True


class ProxyRecommender:
    """
    Recomendador de Proxy Inteligente
    Elige el proxy con menor latencia histórica para el canal actual.
    """

    def __init__(self, config: Optional[ProxyRecommenderConfig] = None):
        self.config = config or ProxyRecommenderConfig()
        self._lock = threading.RLock()
        self._proxy_stats: Dict[str, Dict[str, Any]] = {}  # proxy_id -> stats
        self._last_recommendation: Optional[ProxyRecommendation] = None
        self._last_update: Optional[datetime] = None
        self._is_analyzing = False
        self._ollama_pool = OllamaPool() if OLLAMA_AVAILABLE else None
        self._stats = {
            'total_recommendations': 0,
            'cache_hits': 0
        }

    def update_proxy_performance(self, proxy_id: str, latency_ms: float, 
                                success: bool, timestamp: Optional[datetime] = None) -> None:
        """
        Actualiza el rendimiento de un proxy.

        Args:
            proxy_id: Identificador del proxy (ej: "host:port")
            latency_ms: Latencia en milisegundos
            success: Si la petición fue exitosa
            timestamp: Momento de la medición (default: ahora)
        """
        if timestamp is None:
            timestamp = datetime.now()

        with self._lock:
            if proxy_id not in self._proxy_stats:
                self._proxy_stats[proxy_id] = {
                    'latencies': [],
                    'successes': 0,
                    'total_requests': 0,
                    'last_updated': timestamp
                }
            
            stats = self._proxy_stats[proxy_id]
            stats['latencies'].append(latency_ms)
            stats['total_requests'] += 1
            if success:
                stats['successes'] += 1
            stats['last_updated'] = timestamp
            
            # Keep only recent latencies (last 100)
            if len(stats['latencies']) > 100:
                stats['latencies'] = stats['latencies'][-100:]

    def get_recommendation(self) -> ProxyRecommendation:
        """
        Obtiene la recomendación de proxy basado en el rendimiento histórico.

        Returns:
            ProxyRecommendation con el proxy recomendado
        """
        with self._lock:
            # Check if we have enough data
            total_samples = sum(stats['total_requests'] for stats in self._proxy_stats.values())
            if total_samples < self.config.min_samples_per_proxy:
                return self._create_insufficient_data_recommendation()
            
            # Check if enough time has passed since last update
            if (self._last_update and 
                (datetime.now() - self._last_update).total_seconds() < 
                self.config.update_interval_minutes * 60):
                return self._last_recommendation or self._create_default_recommendation()

            self._is_analyzing = True

        try:
            # Try Ollama recommendation first
            if OLLAMA_AVAILABLE and self._ollama_pool:
                recommendation = self._recommend_with_ollama()
                if recommendation:
                    self._stats['total_recommendations'] += 1
                    self._last_recommendation = recommendation
                    self._last_update = datetime.now()
                    return recommendation
            
            # Fallback to heuristic recommendation
            recommendation = self._recommend_with_heuristics()
            self._stats['total_recommendations'] += 1
            self._last_recommendation = recommendation
            self._last_update = datetime.now()
            
            return recommendation
            
        except Exception as e:
            logger.error(f"Error in proxy recommendation: {e}")
            fallback_rec = self._create_fallback_recommendation(str(e))
            self._last_recommendation = fallback_rec
            self._last_update = datetime.now()
            return fallback_rec
        finally:
            with self._lock:
                self._is_analyzing = False

    def _recommend_with_ollama(self) -> Optional[ProxyRecommendation]:
        """Genera recomendación usando Ollama local."""
        try:
            # Prepare data for Ollama analysis
            proxy_data = []
            for proxy_id, stats in self._proxy_stats.items():
                if stats['total_requests'] >= self.config.min_samples_per_proxy:
                    avg_latency = sum(stats['latencies']) / len(stats['latencies'])
                    success_rate = stats['successes'] / stats['total_requests']
                    proxy_data.append({
                        'proxy_id': proxy_id,
                        'avg_latency_ms': avg_latency,
                        'success_rate': success_rate,
                        'total_requests': stats['total_requests']
                    })
            
            if not proxy_data:
                return None
            
            # Sort by latency ascending (lower is better)
            proxy_data.sort(key=lambda x: x['avg_latency_ms'])
            
            prompt = self._create_recommendation_prompt(proxy_data)
            
            # Query Ollama
            result = self._ollama_pool.query(
                prompt=prompt,
                model=self.config.ollama_model,
                format="json",
                options={
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "max_tokens": 500
                }
            )
            
            if result and 'response' in result:
                try:
                    # Parse JSON response from Ollama
                    response_text = result['response'].strip()
                    # Find JSON in response
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    if json_start >= 0 and json_end > json_start:
                        json_str = response_text[json_start:json_end]
                        rec_data = json.loads(json_str)
                        
                        return self._parse_ollama_recommendation(rec_data)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.warning(f"Failed to parse Ollama recommendation response: {e}")
            
            return None
            
        except Exception as e:
            logger.error(f"Ollama recommendation failed: {e}")
            return None

    def _create_recommendation_prompt(self, proxy_data: List[Dict[str, Any]]) -> str:
        """Crea el prompt para Ollama basado en los datos de proxies."""
        # Format proxy data for the prompt
        proxy_lines = []
        for proxy in proxy_data[:10]:  # Limit to top 10 to avoid too long prompt
            proxy_lines.append(
                f"- {proxy['proxy_id']}: "
                f"latency={proxy['avg_latency_ms']:.1f}ms, "
                f"success={proxy['success_rate']:.1%}, "
                f"samples={proxy['total_requests']}"
            )
        
        return f"""
Analyze the following proxy performance data to recommend the best proxy for use.

PROXY PERFORMANCE DATA:
{chr(10).join(proxy_lines)}

RECOMMENDATION TASK:
Based on this data, recommend:
1. The single best proxy to use (proxy_id from the list)
2. Confidence in the recommendation (low/medium/high)
3. Expected latency of the recommended proxy in milliseconds
4. Reasoning for the choice
5. Up to 3 alternative proxies with their expected latency and success rate

Respond ONLY with a JSON object in this exact format:
{{
    "recommended_proxy": "string (proxy_id or null if none suitable)",
    "confidence": "low|medium|high",
    "expected_latency_ms": float,
    "reasoning": "string explanation",
    "alternatives": [
        {{"proxy_id": "string", "expected_latency_ms": float, "success_rate": float}},
        {{"proxy_id": "string", "expected_latency_ms": float, "success_rate": float}},
        {{"proxy_id": "string", "expected_latency_ms": float, "success_rate": float}}
    ]
}}

Consider these factors:
- Lower latency is better
- Higher success rate is better
- Consistency of performance (fewer outliers)
- Recent performance vs historical
- Balance between latency and success rate

If no proxy meets minimum criteria (e.g., too high latency or too low success rate), 
set recommended_proxy to null and suggest alternatives or direct connection.
"""

    def _parse_ollama_recommendation(self, data: Dict[str, Any]) -> ProxyRecommendation:
        """Parsea la recomendación de Ollama a nuestro formato."""
        try:
            confidence_map = {
                'low': ProxyRecommendationConfidence.LOW,
                'medium': ProxyRecommendationConfidence.MEDIUM,
                'high': ProxyRecommendationConfidence.HIGH
            }
            
            confidence_str = data.get('confidence', 'low').lower()
            confidence = confidence_map.get(confidence_str, ProxyRecommendationConfidence.LOW)
            
            # Validate recommended_proxy
            recommended_proxy = data.get('recommended_proxy')
            if recommended_proxy == "" or recommended_proxy is None:
                recommended_proxy = None
            
            # Parse alternatives
            alternatives = []
            for alt in data.get('alternatives', []):
                if isinstance(alt, dict):
                    alt_proxy = alt.get('proxy_id')
                    if alt_proxy:
                        alternatives.append({
                            'proxy_id': str(alt_proxy),
                            'expected_latency_ms': float(alt.get('expected_latency_ms', 0.0)),
                            'success_rate': float(alt.get('success_rate', 0.0))
                        })
            
            return ProxyRecommendation(
                recommended_proxy=recommended_proxy,
                confidence=confidence,
                expected_latency_ms=float(max(0, data.get('expected_latency_ms', 0.0))),
                reasoning=str(data.get('reasoning', 'Based on proxy performance analysis'))[:200],
                alternatives=alternatives[:3],  # Max 3 alternatives
                timestamp=datetime.now(),
                model_used=self.config.ollama_model
            )
        except Exception as e:
            logger.error(f"Error parsing Ollama recommendation: {e}")
            return self._create_fallback_recommendation(str(e))

    def _recommend_with_heuristics(self) -> ProxyRecommendation:
        """Recomendación basada en heurísticas cuando Ollama no está disponible."""
        # Calculate score for each proxy: lower latency and higher success rate is better
        proxy_scores = []
        for proxy_id, stats in self._proxy_stats.items():
            if stats['total_requests'] >= self.config.min_samples_per_proxy:
                avg_latency = sum(stats['latencies']) / len(stats['latencies'])
                success_rate = stats['successes'] / stats['total_requests']
                
                # Normalize latency: lower is better, we want to minimize latency
                # Normalize success rate: higher is better
                # We'll use a weighted score: success_rate * (1 / (latency + 1)) to avoid division by zero
                # Latency in seconds for better scaling
                latency_sec = avg_latency / 1000.0
                score = success_rate * (1.0 / (latency_sec + 0.1))  # Add 0.1 to avoid extreme values
                
                proxy_scores.append((proxy_id, avg_latency, success_rate, score))
        
        if not proxy_scores:
            return self._create_insufficient_data_recommendation()
        
        # Sort by score descending (higher is better)
        proxy_scores.sort(key=lambda x: x[3], reverse=True)
        
        best_proxy_id, best_latency, best_success, _ = proxy_scores[0]
        
        # Determine confidence based on data quality and score separation
        total_samples = sum(stats['total_requests'] for stats in self._proxy_stats.values())
        if total_samples >= 100:
            confidence = ProxyRecommendationConfidence.HIGH
        elif total_samples >= 50:
            confidence = ProxyRecommendationConfidence.MEDIUM
        else:
            confidence = ProxyRecommendationConfidence.LOW
        
        # If the best proxy is not significantly better than second, lower confidence
        if len(proxy_scores) >= 2:
            _, second_latency, second_success, second_score = proxy_scores[1]
            if second_score > 0:
                score_ratio = proxy_scores[0][3] / second_score
                if score_ratio < 1.5:  # Not much better than second
                    if confidence == ProxyRecommendationConfidence.HIGH:
                        confidence = ProxyRecommendationConfidence.MEDIUM
                    elif confidence == ProxyRecommendationConfidence.MEDIUM:
                        confidence = ProxyRecommendationConfidence.LOW
        
        # Generate reasoning
        reasoning = self._generate_heuristic_reasoning(proxy_scores)
        
        # Prepare alternatives (top 3 excluding the best)
        alternatives = []
        for proxy_id, latency, success, _ in proxy_scores[1:4]:  # Next 3 best
            alternatives.append({
                'proxy_id': proxy_id,
                'expected_latency_ms': latency,
                'success_rate': success
            })
        
        return ProxyRecommendation(
            recommended_proxy=best_proxy_id,
            confidence=confidence,
            expected_latency_ms=best_latency,
            reasoning=reasoning,
            alternatives=alternatives,
            timestamp=datetime.now(),
            model_used="heuristic_fallback"
        )

    def _generate_heuristic_reasoning(self, proxy_scores: List[Tuple]) -> str:
        """Genera explicación para la recomendación heurística."""
        if not proxy_scores:
            return "No proxy data available for recommendation."
        
        best_id, best_latency, best_success, _ = proxy_scores[0]
        reasoning = f"Recommending proxy {best_id} with {best_latency:.1f}ms latency and {best_success:.1%} success rate. "
        
        if len(proxy_scores) >= 2:
            second_id, second_latency, second_success, _ = proxy_scores[1]
            reasoning += f"Alternative: {second_id} ({second_latency:.1f}ms, {second_success:.1%} success). "
        
        total_proxies = len(self._proxy_stats)
        adequate_proxies = len(proxy_scores)
        reasoning += f"Based on {adequate_proxies}/{total_proxies} proxies with sufficient data."
        
        return reasoning

    def _create_insufficient_data_recommendation(self) -> ProxyRecommendation:
        """Crea recomendación cuando hay datos insuficientes."""
        return ProxyRecommendation(
            recommended_proxy=None,
            confidence=ProxyRecommendationConfidence.LOW,
            expected_latency_ms=0.0,
            reasoning="Insufficient proxy performance data for recommendation.",
            alternatives=[],
            timestamp=datetime.now(),
            model_used="insufficient_data_fallback"
        )

    def _create_default_recommendation(self) -> ProxyRecommendation:
        """Crea recomendación por defecto."""
        return ProxyRecommendation(
            recommended_proxy=None,
            confidence=ProxyRecommendationConfidence.LOW,
            expected_latency_ms=0.0,
            reasoning="Using default recommendation (no proxy).",
            alternatives=[],
            timestamp=datetime.now(),
            model_used="default_fallback"
        )

    def _create_fallback_recommendation(self, error_msg: str) -> ProxyRecommendation:
        """Crea recomendación de fallback cuando hay errores."""
        return ProxyRecommendation(
            recommended_proxy=None,
            confidence=ProxyRecommendationConfidence.LOW,
            expected_latency_ms=0.0,
            reasoning=f"Error in recommendation: {error_msg[:50]}... Using no proxy.",
            alternatives=[],
            timestamp=datetime.now(),
            model_used="error_fallback"
        )

    def get_proxy_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de todos los proxies."""
        with self._lock:
            result = {}
            for proxy_id, stats in self._proxy_stats.items():
                if stats['latencies']:
                    avg_latency = sum(stats['latencies']) / len(stats['latencies'])
                else:
                    avg_latency = 0.0
                success_rate = stats['successes'] / max(stats['total_requests'], 1)
                result[proxy_id] = {
                    'avg_latency_ms': avg_latency,
                    'success_rate': success_rate,
                    'total_requests': stats['total_requests'],
                    'last_updated': stats['last_updated'].isoformat() if stats['last_updated'] else None
                }
            return result

    def get_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas del recomendador."""
        with self._lock:
            return {
                **self._stats,
                'proxy_count': len(self._proxy_stats),
                'adequate_proxies': len([p for p in self._proxy_stats.values() if p['total_requests'] >= self.config.min_samples_per_proxy]),
                'last_recommendation': self._last_recommendation.__dict__ if self._last_recommendation else None,
                'last_update': self._last_update.isoformat() if self._last_update else None,
                'is_analyzing': self._is_analyzing
            }

    def reset(self) -> None:
        """Resetea el recomendador."""
        with self._lock:
            self._proxy_stats.clear()
            self._last_recommendation = None
            self._last_update = None
            self._stats = {
                'total_recommendations': 0,
                'cache_hits': 0
            }
            logger.info("Proxy Recommender reset")


def create_proxy_recommender(config: Optional[ProxyRecommenderConfig] = None) -> ProxyRecommender:
    """Factory function para crear ProxyRecommender."""
    return ProxyRecommender(config=config)