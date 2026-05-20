"""
KDP_MASTER - Surveillance Module: Error 429 Handler
====================================================
Maneja errores de rate limit (429) automáticamente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import threading
import time
from typing import Optional, Dict, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class RateLimitState(Enum):
    NORMAL = "normal"
    LIMITED = "limited"
    COOLDOWN = "cooldown"


@dataclass
class RateLimitInfo:
    domain: str
    state: RateLimitState
    retry_after: Optional[datetime]
    remaining_requests: int
    reset_time: Optional[datetime]


@dataclass
class Error429HandlerConfig:
    default_backoff: int = 60
    max_backoff: int = 3600
    exponential_factor: float = 2.0
    max_retries: int = 5
    check_retry_after: bool = True


class Error429Handler:
    """
    Manejador de errores 429 (Too Many Requests).
    """

    def __init__(self, config: Optional[Error429HandlerConfig] = None):
        self.config = config or Error429HandlerConfig()
        self._lock = threading.Lock()
        self._limits: Dict[str, RateLimitInfo] = {}
        self._callbacks: Dict[str, list] = {
            'on_limit': [],
            'on_recovery': [],
        }
        self._retry_counts: Dict[str, int] = {}

    def handle_429(self, domain: str, retry_after: Optional[int] = None) -> bool:
        """
        Maneja respuesta 429.

        Args:
            domain: Dominio que限流
            retry_after: Segundos hasta retry (del header)

        Returns:
            True si debe reintentar
        """
        with self._lock:
            if domain not in self._retry_counts:
                self._retry_counts[domain] = 0
            
            self._retry_counts[domain] += 1
            
            if self._retry_counts[domain] > self.config.max_retries:
                logger.error(f"Max retries exceeded for {domain}")
                return False
            
            retry_seconds = retry_after or self.config.default_backoff
            
            backoff = retry_seconds
            if retry_after is None:
                backoff = int(self.config.default_backoff * (self.config.exponential_factor ** (self._retry_counts[domain] - 1)))
                backoff = min(backoff, self.config.max_backoff)
            
            self._limits[domain] = RateLimitInfo(
                domain=domain,
                state=RateLimitState.LIMITED,
                retry_after=datetime.now() + timedelta(seconds=backoff),
                remaining_requests=0,
                reset_time=datetime.now() + timedelta(seconds=backoff)
            )
            
            logger.warning(f"Rate limited by {domain}. Backoff: {backoff}s (attempt {self._retry_counts[domain]})")
            self._notify_callbacks('on_limit', domain, backoff)
            return True

    def should_wait(self, domain: str) -> tuple[bool, int]:
        """
        Verifica si debe esperar antes de request.

        Returns:
            (should_wait, wait_seconds)
        """
        with self._lock:
            if domain not in self._limits:
                return False, 0
            
            info = self._limits[domain]
            
            if info.retry_after and datetime.now() < info.retry_after:
                remaining = (info.retry_after - datetime.now()).total_seconds()
                return True, int(remaining)
            
            if info.state == RateLimitState.LIMITED:
                self._limits[domain].state = RateLimitState.COOLDOWN
            
            return False, 0

    def record_success(self, domain: str) -> None:
        """Registra éxito y limpia rate limit."""
        with self._lock:
            if domain in self._limits:
                prev_state = self._limits[domain].state
                del self._limits[domain]
                
                if domain in self._retry_counts:
                    self._retry_counts[domain] = 0
                
                if prev_state == RateLimitState.LIMITED:
                    logger.info(f"Rate limit recovered for {domain}")
                    self._notify_callbacks('on_recovery', domain)

    def is_limited(self, domain: str) -> bool:
        """Verifica si un dominio está limitado."""
        with self._lock:
            if domain not in self._limits:
                return False
            info = self._limits[domain]
            return info.state == RateLimitState.LIMITED and info.retry_after and datetime.now() < info.retry_after

    def get_wait_time(self, domain: str) -> int:
        """Retorna tiempo de espera en segundos."""
        should_wait, wait = self.should_wait(domain)
        return wait

    def register_callback(self, event: str, callback: Callable) -> None:
        """Registra callback."""
        if event in self._callbacks and callback not in self._callbacks[event]:
            self._callbacks[event].append(callback)

    def _notify_callbacks(self, event: str, domain: str, value: int = 0) -> None:
        for cb in self._callbacks.get(event, []):
            try:
                cb(domain, value)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def get_stats(self) -> Dict:
        with self._lock:
            limited = [d for d, info in self._limits.items() if info.state == RateLimitState.LIMITED]
            return {
                "limited_domains": len(limited),
                "limited_list": limited,
                "retry_counts": dict(self._retry_counts)
            }

    def reset(self, domain: Optional[str] = None) -> None:
        """Resetea rate limits."""
        with self._lock:
            if domain:
                self._limits.pop(domain, None)
                self._retry_counts.pop(domain, None)
            else:
                self._limits.clear()
                self._retry_counts.clear()


def create_429_handler(**kwargs) -> Error429Handler:
    return Error429Handler(Error429HandlerConfig(**kwargs))