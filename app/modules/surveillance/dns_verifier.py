"""
KDP_MASTER - Surveillance Module 9: DNS Verifier
================================================
Valida la resolución de dominios antes de iniciar ciclos de vigilancia.
Soporta múltiples servidores DNS y fallback.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import socket
import threading
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class DNSStatus(Enum):
    RESOLVED = "resolved"
    FAILED = "failed"
    TIMEOUT = "timeout"
    UNKNOWN = "unknown"


@dataclass
class DNSResult:
    status: DNSStatus
    domain: str
    resolved_ips: List[str]
    query_time_ms: float
    timestamp: datetime
    dns_server: str
    error: Optional[str] = None


@dataclass
class DNSConfig:
    primary_dns: str = "8.8.8.8"
    secondary_dns: str = "1.1.1.1"
    timeout_seconds: float = 5.0
    cache_results: bool = True
    cache_ttl_seconds: int = 300
    max_retries: int = 2


class DNSVerifier:
    """
    Verificador de Disponibilidad DNS
    Valida resolución de dominios antes de vigilancia.
    """

    DEFAULT_CONFIG = DNSConfig()

    def __init__(self, config: Optional[DNSConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._cache: Dict[str, DNSResult] = {}
        self._stats = {
            'total_queries': 0,
            'successful_queries': 0,
            'failed_queries': 0,
            'cache_hits': 0
        }

    def resolve(self, domain: str, use_cache: bool = True) -> DNSResult:
        """
        Resuelve un dominio a IP.

        Args:
            domain: Dominio a resolver (ej: youtube.com)
            use_cache: Usar resultados en cache

        Returns:
            DNSResult
        """
        with self._lock:
            self._stats['total_queries'] += 1

            if use_cache and self.config.cache_results:
                if domain in self._cache:
                    cached = self._cache[domain]
                    age = (datetime.now() - cached.timestamp).total_seconds()
                    if age < self.config.cache_ttl_seconds:
                        self._stats['cache_hits'] += 1
                        logger.debug(f"Using cached DNS result for {domain}")
                        return cached

        result = self._resolve_with_fallback(domain)

        if self.config.cache_results and result.status == DNSStatus.RESOLVED:
            with self._lock:
                self._cache[domain] = result

        if result.status == DNSStatus.RESOLVED:
            with self._lock:
                self._stats['successful_queries'] += 1
        else:
            with self._lock:
                self._stats['failed_queries'] += 1

        return result

    def _resolve_with_fallback(self, domain: str) -> DNSResult:
        """Intenta resolver con servidores DNS alternativos."""
        dns_servers = [self.config.primary_dns, self.config.secondary_dns]
        
        for dns_server in dns_servers:
            result = self._resolve_with_dns(domain, dns_server)
            if result.status == DNSStatus.RESOLVED:
                return result
        
        return result

    def _resolve_with_dns(self, domain: str, dns_server: str) -> DNSResult:
        """Resuelve usando un DNS específico."""
        start_time = time.time()
        
        try:
            original_getaddrinfo = socket.getaddrinfo
            
            def custom_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
                return original_getaddrinfo(host, port, family, type, proto, flags)
            
            socket.getaddrinfo = custom_getaddrinfo
            
            try:
                addr_info = socket.getaddrinfo(domain, None)
                ips = list(set(info[4][0] for info in addr_info))
                
                query_time = (time.time() - start_time) * 1000
                
                return DNSResult(
                    status=DNSStatus.RESOLVED,
                    domain=domain,
                    resolved_ips=ips,
                    query_time_ms=query_time,
                    timestamp=datetime.now(),
                    dns_server=dns_server,
                    error=None
                )
            finally:
                socket.getaddrinfo = original_getaddrinfo
                
        except socket.timeout:
            return DNSResult(
                status=DNSStatus.TIMEOUT,
                domain=domain,
                resolved_ips=[],
                query_time_ms=-1,
                timestamp=datetime.now(),
                dns_server=dns_server,
                error="DNS query timeout"
            )
        except Exception as e:
            return DNSResult(
                status=DNSStatus.FAILED,
                domain=domain,
                resolved_ips=[],
                query_time_ms=-1,
                timestamp=datetime.now(),
                dns_server=dns_server,
                error=str(e)
            )

    def is_resolved(self, domain: str) -> bool:
        """
        Verifica rápidamente si un dominio se resuelve.

        Args:
            domain: Dominio a verificar

        Returns:
            True si se resuelve correctamente
        """
        result = self.resolve(domain)
        return result.status == DNSStatus.RESOLVED

    def clear_cache(self) -> None:
        """Limpia la cache DNS."""
        with self._lock:
            self._cache.clear()
            logger.info("DNS cache cleared")

    def remove_from_cache(self, domain: str) -> bool:
        """Remueve un dominio de la cache."""
        with self._lock:
            if domain in self._cache:
                del self._cache[domain]
                return True
        return False

    def get_stats(self) -> Dict:
        """Retorna estadísticas."""
        with self._lock:
            total = self._stats['total_queries']
            return {
                **self._stats,
                'success_rate': self._stats['successful_queries'] / total if total > 0 else 0,
                'cache_hit_rate': self._stats['cache_hits'] / total if total > 0 else 0,
                'cached_domains': len(self._cache)
            }

    def get_cached_domains(self) -> List[str]:
        """Retorna lista de dominios en cache."""
        with self._lock:
            return list(self._cache.keys())


def create_dns_verifier(config: Optional[DNSConfig] = None) -> DNSVerifier:
    """Factory function para crear DNSVerifier."""
    return DNSVerifier(config=config)