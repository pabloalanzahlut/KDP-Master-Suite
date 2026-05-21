"""
Network Connectivity Checker - Módulo 40 de URL Intelligence
===========================================================
Verifica conectividad básica de red antes de hacer requests costosos.
"http://ejemplo.com" → {"reachable": true, "response_time_ms": 150, "status_code": 200}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import time
from typing import Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ConnectivityStatus(Enum):
    REACHABLE = "reachable"
    UNREACHABLE = "unreachable"
    TIMEOUT = "timeout"
    DNS_ERROR = "dns_error"
    CONNECTION_REFUSED = "connection_refused"
    UNKNOWN_ERROR = "unknown_error"


# Alias for compatibility
NetworkStatus = ConnectivityStatus


@dataclass
class ConnectivityResult:
    url: str
    reachable: bool
    status: ConnectivityStatus
    response_time_ms: Optional[float] = None
    status_code: Optional[int] = None
    error_message: Optional[str] = None
    dns_resolved: bool = False
    ip_address: Optional[str] = None


class NetworkConnectivityChecker:
    """
    Verificador de conectividad de red.
    Hace ping básico o HEAD request para verificar si un host es alcanzable.
    """

    def __init__(self, timeout: float = 5.0, user_agent: str = "KDP-Master/1.0"):
        self.timeout = timeout
        self.user_agent = user_agent

    def check_connectivity(self, url: str) -> ConnectivityResult:
        """
        Verifica conectividad de red para una URL.

        Args:
            url: URL a verificar

        Returns:
            ConnectivityResult con estado de conectividad
        """
        start_time = time.time()
        
        if not url:
            return ConnectivityResult(
                url=url,
                reachable=False,
                status=ConnectivityStatus.UNKNOWN_ERROR,
                error_message="Empty URL"
            )
        
        try:
            import urllib.request
            import urllib.error
            import socket
            
            # Prepare request
            req = urllib.request.Request(
                url,
                headers={'User-Agent': self.user_agent},
                method='HEAD'  # Use HEAD to minimize bandwidth
            )
            
            # Attempt connection
            try:
                response = urllib.request.urlopen(req, timeout=self.timeout)
                response_time = (time.time() - start_time) * 1000
                
                return ConnectivityResult(
                    url=url,
                    reachable=True,
                    status=ConnectivityStatus.REACHABLE,
                    response_time_ms=round(response_time, 2),
                    status_code=response.getcode(),
                    dns_resolved=True
                )
                
            except urllib.error.HTTPError as e:
                response_time = (time.time() - start_time) * 1000
                # HTTP error still means host is reachable
                return ConnectivityResult(
                    url=url,
                    reachable=True,  # Host responded, so reachable
                    status=ConnectivityStatus.REACHABLE,
                    response_time_ms=round(response_time, 2),
                    status_code=e.code,
                    error_message=f"HTTP {e.code}: {e.reason}",
                    dns_resolved=True
                )
                
            except urllib.error.URLError as e:
                response_time = (time.time() - start_time) * 1000
                error_str = str(e.reason).lower()
                
                # Classify error type
                if 'timed out' in error_str or 'timeout' in error_str:
                    status = ConnectivityStatus.TIMEOUT
                elif 'nodename nor servname provided' in error_str or \
                     'failed to resolve' in error_str or \
                     'getaddrinfo failed' in error_str:
                    status = ConnectivityStatus.DNS_ERROR
                elif 'connection refused' in error_str or \
                     'connection reset' in error_str:
                    status = ConnectivityStatus.CONNECTION_REFUSED
                else:
                    status = ConnectivityStatus.UNKNOWN_ERROR
                
                return ConnectivityResult(
                    url=url,
                    reachable=False,
                    status=status,
                    response_time_ms=round(response_time, 2),
                    error_message=str(e.reason),
                    dns_resolved='failed to resolve' not in error_str and 'getaddrinfo failed' not in error_str
                )
                
            except socket.timeout:
                response_time = (time.time() - start_time) * 1000
                return ConnectivityResult(
                    url=url,
                    reachable=False,
                    status=ConnectivityStatus.TIMEOUT,
                    response_time_ms=round(response_time, 2),
                    error_message="Socket timeout",
                    dns_resolved=False
                )
                
            except socket.gaierror as e:
                response_time = (time.time() - start_time) * 1000
                return ConnectivityResult(
                    url=url,
                    reachable=False,
                    status=ConnectivityStatus.DNS_ERROR,
                    response_time_ms=round(response_time, 2),
                    error_message=f"DNS resolution failed: {e}",
                    dns_resolved=False
                )
                
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.warning(f"Unexpected error checking connectivity for {url}: {e}")
            return ConnectivityResult(
                url=url,
                reachable=False,
                status=ConnectivityStatus.UNKNOWN_ERROR,
                response_time_ms=round(response_time, 2),
                error_message=str(e),
                dns_resolved=False
            )

    def check_batch(self, urls: list) -> list:
        """Verifica conectividad para múltiples URLs."""
        return [self.check_connectivity(url) for url in urls]

    def is_reachable(self, url: str) -> bool:
        """Versión simple que solo retorna True/False."""
        result = self.check_connectivity(url)
        return result.reachable


def create_network_connectivity_checker(
    timeout: float = 5.0,
    user_agent: str = "KDP-Master/1.0"
) -> NetworkConnectivityChecker:
    """Factory function."""
    return NetworkConnectivityChecker(timeout=timeout, user_agent=user_agent)