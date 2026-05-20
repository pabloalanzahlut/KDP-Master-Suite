"""
Load Balancer - Distributes requests between proxies
CRÍTICO - Módulo de infraestructura de red

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import random
import time
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class ProxyEndpoint:
    url: str
    weight: int = 1
    active: bool = True
    failure_count: int = 0
    last_used: float = 0.0
    avg_latency: float = 0.0


@dataclass
class LoadBalancerConfig:
    strategy: str = "round_robin"  # round_robin, weighted, least_connections
    max_failures: int = 3
    cooldown_seconds: float = 60.0
    health_check_interval: float = 30.0


class LoadBalancer:
    """
    Distribuye peticiones entre múltiples proxies/endpoints.
    Implementa estrategias: round_robin, weighted, least_connections.
    """

    def __init__(self, config: Optional[LoadBalancerConfig] = None):
        self.config = config or LoadBalancerConfig()
        self._endpoints: List[ProxyEndpoint] = []
        self._current_index = 0
        self._lock = logging.Lock()
        self._failure_history: deque = deque(maxlen=100)

    def add_endpoint(self, url: str, weight: int = 1) -> None:
        endpoint = ProxyEndpoint(url=url, weight=weight)
        self._endpoints.append(endpoint)
        logger.info(f"Proxy endpoint añadido: {url} (weight={weight})")

    def remove_endpoint(self, url: str) -> bool:
        for i, ep in enumerate(self._endpoints):
            if ep.url == url:
                del self._endpoints[i]
                logger.info(f"Proxy endpoint eliminado: {url}")
                return True
        return False

    def get_next_endpoint(self) -> Optional[ProxyEndpoint]:
        if not self._endpoints:
            return None

        active_endpoints = [ep for ep in self._endpoints if ep.active]
        if not active_endpoints:
            return None

        if self.config.strategy == "round_robin":
            return self._get_round_robin(active_endpoints)
        elif self.config.strategy == "weighted":
            return self._get_weighted(active_endpoints)
        elif self.config.strategy == "least_connections":
            return self._get_least_connections(active_endpoints)
        
        return active_endpoints[0]

    def _get_round_robin(self, endpoints: List[ProxyEndpoint]) -> ProxyEndpoint:
        ep = endpoints[self._current_index % len(endpoints)]
        self._current_index += 1
        return ep

    def _get_weighted(self, endpoints: List[ProxyEndpoint]) -> ProxyEndpoint:
        total_weight = sum(ep.weight for ep in endpoints)
        r = random.uniform(0, total_weight)
        cumulative = 0
        for ep in endpoints:
            cumulative += ep.weight
            if r <= cumulative:
                return ep
        return endpoints[0]

    def _get_least_connections(self, endpoints: List[ProxyEndpoint]) -> ProxyEndpoint:
        return min(endpoints, key=lambda ep: ep.failure_count)

    def record_failure(self, url: str) -> None:
        for ep in self._endpoints:
            if ep.url == url:
                ep.failure_count += 1
                if ep.failure_count >= self.config.max_failures:
                    ep.active = False
                    logger.warning(f"Proxy desactivado por demasiados fallos: {url}")
                break

    def record_success(self, url: str, latency: float) -> None:
        for ep in self._endpoints:
            if ep.url == url:
                ep.failure_count = 0
                ep.last_used = time.time()
                # Actualizar latencia promedio
                if ep.avg_latency == 0:
                    ep.avg_latency = latency
                else:
                    ep.avg_latency = (ep.avg_latency + latency) / 2
                break

    def get_active_count(self) -> int:
        return sum(1 for ep in self._endpoints if ep.active)

    def get_stats(self) -> Dict:
        return {
            "total_endpoints": len(self._endpoints),
            "active": self.get_active_count(),
            "strategy": self.config.strategy
        }


def create_load_balancer(proxies: List[str], strategy: str = "round_robin") -> LoadBalancer:
    config = LoadBalancerConfig(strategy=strategy)
    lb = LoadBalancer(config)
    for proxy in proxies:
        lb.add_endpoint(proxy)
    return lb