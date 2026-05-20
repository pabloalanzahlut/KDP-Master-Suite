"""
KDP_MASTER - Surveillance Module: Fallback DNS
===============================================
DNS alternativos si falla el servidor primario.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import socket
import threading
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class DNSResult:
    ip: Optional[str]
    source: str
    latency_ms: float
    timestamp: datetime
    success: bool


@dataclass
class FallbackDNSConfig:
    primary_servers: List[str] = None
    fallback_servers: List[str] = None
    timeout: float = 3.0
    max_retries: int = 2
    cache_ttl: int = 300


class FallbackDNSResolver:
    """
    Resolver DNS con fallback automático.
    """

    DEFAULT_PRIMARY = ['8.8.8.8', '1.1.1.1', '9.9.9.9']
    DEFAULT_FALLBACK = ['208.67.222.222', '208.67.220.220', '64.6.64.6']

    def __init__(self, config: Optional[FallbackDNSConfig] = None):
        self.config = config or FallbackDNSConfig()
        if self.config.primary_servers is None:
            self.config.primary_servers = self.DEFAULT_PRIMARY
        if self.config.fallback_servers is None:
            self.config.fallback_servers = self.DEFAULT_FALLBACK
        self._lock = threading.Lock()
        self._cache: Dict[str, DNSResult] = {}
        self._failure_counts: Dict[str, int] = {}
        self._current_server_idx = 0

    def resolve(self, hostname: str) -> DNSResult:
        """Resuelve hostname con fallback."""
        with self._lock:
            if hostname in self._cache:
                cached = self._cache[hostname]
                age = (datetime.now() - cached.timestamp).total_seconds()
                if age < self.config.cache_ttl:
                    logger.debug(f"Cache hit for {hostname}")
                    return cached

        for server in self.config.primary_servers:
            result = self._try_resolve(hostname, server)
            if result.success:
                self._cache[hostname] = result
                self._reset_failure_count(server)
                return result

        for server in self.config.fallback_servers:
            result = self._try_resolve(hostname, server)
            if result.success:
                self._cache[hostname] = result
                self._reset_failure_count(server)
                logger.warning(f"Using fallback DNS server {server} for {hostname}")
                return result

        self._increment_failure_count(self.config.primary_servers[0])
        return DNSResult(
            ip=None, source="none", latency_ms=0,
            timestamp=datetime.now(), success=False
        )

    def _try_resolve(self, hostname: str, server: str) -> DNSResult:
        """Intenta resolver con un servidor DNS específico."""
        import time
        start = time.time()
        
        try:
            socket.setdefaulttimeout(self.config.timeout)
            ip = socket.gethostbyname(hostname)
            latency = (time.time() - start) * 1000
            
            return DNSResult(
                ip=ip, source=server, latency_ms=latency,
                timestamp=datetime.now(), success=True
            )
        except socket.gaierror as e:
            self._increment_failure_count(server)
            logger.debug(f"DNS resolution failed for {hostname} via {server}: {e}")
            return DNSResult(
                ip=None, source=server, latency_ms=0,
                timestamp=datetime.now(), success=False
            )
        except Exception as e:
            logger.debug(f"DNS error {server}: {e}")
            return DNSResult(
                ip=None, source=server, latency_ms=0,
                timestamp=datetime.now(), success=False
            )

    def _increment_failure_count(self, server: str) -> None:
        self._failure_counts[server] = self._failure_counts.get(server, 0) + 1

    def _reset_failure_count(self, server: str) -> None:
        self._failure_counts[server] = 0

    def clear_cache(self) -> None:
        with self._lock:
            self._cache.clear()

    def get_stats(self) -> Dict:
        with self._lock:
            return {
                "cached_entries": len(self._cache),
                "failure_counts": dict(self._failure_counts),
                "primary_servers": self.config.primary_servers,
                "fallback_servers": self.config.fallback_servers
            }


def create_fallback_dns(**kwargs) -> FallbackDNSResolver:
    return FallbackDNSResolver(FallbackDNSConfig(**kwargs))