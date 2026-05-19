"""
KDP_MASTER - Surveillance Module 2: Proxy Rotator
==================================================
Cambia de nodo proxy si la latencia supera un umbral configurable.
Mantiene historial de rendimiento por proxy y selecciona el óptimo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import random
from typing import Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ProxyStatus(Enum):
    ACTIVE = "active"
    DEGRADED = "degraded"
    FAILED = "failed"
    INACTIVE = "inactive"


@dataclass
class ProxyNode:
    host: str
    port: int
    protocol: str = "http"
    username: Optional[str] = None
    password: Optional[str] = None
    status: ProxyStatus = ProxyStatus.INACTIVE
    avg_latency_ms: float = -1
    success_rate: float = 1.0
    last_used: Optional[datetime] = None
    consecutive_failures: int = 0
    total_requests: int = 0
    successful_requests: int = 0


@dataclass
class ProxyRotationResult:
    success: bool
    selected_proxy: Optional[ProxyNode]
    reason: str
    timestamp: datetime


@dataclass
class ProxyConfig:
    latency_threshold_ms: float = 1000.0
    min_success_rate: float = 0.8
    max_failures_before_disable: int = 5
    rotation_strategy: str = "lowest_latency"
    fallback_to_direct: bool = True
    health_check_interval_seconds: int = 300


class ProxyRotator:
    """
    Rotador de Proxy Automático
    Cambia de proxy automáticamente si la latencia supera el umbral.
    """

    DEFAULT_CONFIG = ProxyConfig()

    def __init__(self, config: Optional[ProxyConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._proxies: Dict[str, ProxyNode] = {}
        self._current_proxy: Optional[ProxyNode] = None
        self._last_rotation: Optional[datetime] = None
        self._rotation_count = 0

    def add_proxy(self, host: str, port: int, protocol: str = "http",
                  username: Optional[str] = None, password: Optional[str] = None) -> None:
        """Agrega un proxy a la lista."""
        proxy_id = f"{protocol}://{host}:{port}"
        with self._lock:
            self._proxies[proxy_id] = ProxyNode(
                host=host,
                port=port,
                protocol=protocol,
                username=username,
                password=password,
                status=ProxyStatus.INACTIVE
            )
            logger.info(f"Added proxy: {proxy_id}")

    def remove_proxy(self, host: str, port: int) -> bool:
        """Remueve un proxy de la lista."""
        proxy_id = f"{self._proxies.get(f'{host}:{port}', ProxyNode(host='', port=0)).protocol}://{host}:{port}"
        with self._lock:
            if proxy_id in self._proxies:
                del self._proxies[proxy_id]
                if self._current_proxy and self._current_proxy.host == host:
                    self._current_proxy = None
                return True
        return False

    def get_best_proxy(self) -> Optional[ProxyNode]:
        """Selecciona el mejor proxy basado en la estrategia configurada."""
        with self._lock:
            active_proxies = [p for p in self._proxies.values() 
                            if p.status != ProxyStatus.FAILED]

            if not active_proxies:
                return None

            if self.config.rotation_strategy == "lowest_latency":
                return min(active_proxies, key=lambda p: p.avg_latency_ms if p.avg_latency_ms > 0 else float('inf'))
            elif self.config.rotation_strategy == "highest_success":
                return max(active_proxies, key=lambda p: p.success_rate)
            elif self.config.rotation_strategy == "random":
                return random.choice(active_proxies)
            else:
                return active_proxies[0]

    def rotate(self, reason: str = "manual") -> ProxyRotationResult:
        """
        Rota al siguiente proxy disponible.

        Args:
            reason: Razón de la rotación (latency, failure, manual)

        Returns:
            ProxyRotationResult con el resultado
        """
        with self._lock:
            best_proxy = self.get_best_proxy()
            
            if best_proxy:
                self._current_proxy = best_proxy
                best_proxy.last_used = datetime.now()
                self._last_rotation = datetime.now()
                self._rotation_count += 1
                
                logger.info(f"Rotated to proxy: {best_proxy.host}:{best_proxy.port} (reason: {reason})")
                
                return ProxyRotationResult(
                    success=True,
                    selected_proxy=best_proxy,
                    reason=reason,
                    timestamp=datetime.now()
                )
            elif self.config.fallback_to_direct:
                logger.warning("No proxies available, falling back to direct connection")
                return ProxyRotationResult(
                    success=True,
                    selected_proxy=None,
                    reason="fallback_to_direct",
                    timestamp=datetime.now()
                )
            else:
                return ProxyRotationResult(
                    success=False,
                    selected_proxy=None,
                    reason="no_proxies_available",
                    timestamp=datetime.now()
                )

    def check_and_rotate_if_needed(self, current_latency_ms: float) -> ProxyRotationResult:
        """
        Verifica si la latencia actual requiere rotación.

        Args:
            current_latency_ms: Latencia actual medida

        Returns:
            ProxyRotationResult
        """
        if current_latency_ms > self.config.latency_threshold_ms:
            logger.warning(f"Latency {current_latency_ms}ms exceeds threshold {self.config.latency_threshold_ms}ms")
            return self.rotate(reason="high_latency")
        
        return ProxyRotationResult(
            success=True,
            selected_proxy=self._current_proxy,
            reason="latency_ok",
            timestamp=datetime.now()
        )

    def record_request(self, success: bool, latency_ms: float = -1) -> None:
        """Registra el resultado de una request al proxy actual."""
        with self._lock:
            if not self._current_proxy:
                return

            self._current_proxy.total_requests += 1
            if success:
                self._current_proxy.successful_requests += 1
                self._current_proxy.consecutive_failures = 0
            else:
                self._current_proxy.consecutive_failures += 1

            if latency_ms > 0:
                if self._current_proxy.avg_latency_ms < 0:
                    self._current_proxy.avg_latency_ms = latency_ms
                else:
                    self._current_proxy.avg_latency_ms = (
                        self._current_proxy.avg_latency_ms * 0.7 + latency_ms * 0.3
                    )

            if self._current_proxy.total_requests > 0:
                self._current_proxy.success_rate = (
                    self._current_proxy.successful_requests / self._current_proxy.total_requests
                )

            if (self._current_proxy.consecutive_failures >= self.config.max_failures_before_disable 
                or self._current_proxy.success_rate < self.config.min_success_rate):
                self._current_proxy.status = ProxyStatus.FAILED
                logger.warning(f"Proxy {self._current_proxy.host} marked as failed")

    def get_proxy_dict(self) -> Optional[Dict]:
        """Retorna el proxy actual en formato para requests."""
        if not self._current_proxy:
            return None
        
        proxy_dict = {
            self._current_proxy.protocol: f"{self._current_proxy.host}:{self._current_proxy.port}"
        }
        
        if self._current_proxy.username and self._current_proxy.password:
            proxy_dict['proxy_auth'] = f"{self._current_proxy.username}:{self._current_proxy.password}"
        
        return proxy_dict

    def get_status_summary(self) -> Dict:
        """Retorna resumen del estado del rotator."""
        with self._lock:
            return {
                "current_proxy": f"{self._current_proxy.host}:{self._current_proxy.port}" 
                                if self._current_proxy else None,
                "total_proxies": len(self._proxies),
                "active_proxies": len([p for p in self._proxies.values() if p.status == ProxyStatus.ACTIVE]),
                "failed_proxies": len([p for p in self._proxies.values() if p.status == ProxyStatus.FAILED]),
                "last_rotation": self._last_rotation.isoformat() if self._last_rotation else None,
                "rotation_count": self._rotation_count
            }

    def clear_proxies(self) -> None:
        """Limpia todos los proxies registrados."""
        with self._lock:
            self._proxies.clear()
            self._current_proxy = None
            logger.info("Cleared all proxies")


def create_proxy_rotator(config: Optional[ProxyConfig] = None) -> ProxyRotator:
    """Factory function para crear ProxyRotator."""
    return ProxyRotator(config=config)