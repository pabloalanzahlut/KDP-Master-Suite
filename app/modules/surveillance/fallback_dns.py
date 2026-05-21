"""
Fallback DNS Module for KDP_MASTER Surveillance
Provides DNS resolution with fallback servers when primary DNS fails.
"""

import socket
import time
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Callable
import logging


logger = logging.getLogger(__name__)


class DNSResult(Enum):
    """Result of DNS resolution attempt."""
    SUCCESS = "success"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class DNSQueryResult:
    """Result of a DNS query."""
    result: DNSResult
    ip_address: str = ""
    query_time: float = 0.0  # in seconds
    server_used: str = ""
    error_message: str = ""


@dataclass
class FallbackDNSConfig:
    """Configuration for fallback DNS resolver."""
    primary_servers: List[str] = None
    fallback_servers: List[str] = None
    timeout: float = 5.0
    retries: int = 2
    fallback_threshold: int = 2  # Switch to fallback after this many consecutive failures

    def __post_init__(self):
        if self.primary_servers is None:
            self.primary_servers = ["8.8.8.8", "8.8.4.4"]  # Google DNS
        if self.fallback_servers is None:
            self.fallback_servers = [
                "1.1.1.1",      # Cloudflare DNS
                "9.9.9.9",      # Quad9 DNS
                "208.67.222.222" # OpenDNS
            ]


class FallbackDNSResolver:
    """DNS resolver with fallback capabilities."""

    def __init__(self, config: Optional[FallbackDNSConfig] = None):
        self.config = config or FallbackDNSConfig()
        self._consecutive_failures = 0
        self._using_fallback = False
        self._last_query_time = 0.0
        self._stats = {
            "primary_queries": 0,
            "fallback_queries": 0,
            "failures": 0,
            "successes": 0
        }

    def resolve(self, hostname: str) -> DNSQueryResult:
        """Resolve a hostname using primary or fallback DNS servers."""
        start_time = time.time()
        
        # Determine which servers to use
        if self._should_use_fallback():
            servers = self.fallback_servers
            server_type = "fallback"
        else:
            servers = self.primary_servers
            server_type = "primary"
        
        # Try each server until one works
        for server_ip in servers:
            try:
                # Set timeout for this operation
                old_timeout = socket.getdefaulttimeout()
                socket.setdefaulttimeout(self.config.timeout)
                
                # Try to resolve the hostname
                result = socket.getaddrinfo(hostname, None, socket.AF_INET)
                ip_address = result[0][4][0]  # Extract IP address
                
                # Restore timeout
                socket.setdefaulttimeout(old_timeout)
                
                # Success!
                query_time = time.time() - start_time
                self._last_query_time = time.time()
                
                if server_type == "fallback":
                    self._stats["fallback_queries"] += 1
                else:
                    self._stats["primary_queries"] += 1
                self._stats["successes"] += 1
                self._consecutive_failures = 0  # Reset failure counter on success
                self._using_fallback = (server_type == "fallback")
                
                return DNSQueryResult(
                    result=DNSResult.SUCCESS,
                    ip_address=ip_address,
                    query_time=query_time,
                    server_used=server_ip,
                    error_message=""
                )
                
            except Exception as e:
                # Restore timeout in case of exception
                try:
                    socket.setdefaulttimeout(old_timeout)
                except:
                    pass
                
                logger.debug(f"DNS query to {server_ip} failed for {hostname}: {e}")
                continue  # Try next server
        
        # All servers failed
        query_time = time.time() - start_time
        self._last_query_time = time.time()
        self._consecutive_failures += 1
        self._stats["failures"] += 1
        if self._using_fallback:
            self._stats["fallback_queries"] += 1
        else:
            self._stats["primary_queries"] += 1
        
        return DNSQueryResult(
            result=DNSResult.FAILED,
            query_time=query_time,
            server_used=servers[0] if servers else "",
            error_message=f"Failed to resolve {hostname} after trying all {len(servers)} servers"
        )

    def _should_use_fallback(self) -> bool:
        """Determine if we should use fallback DNS servers."""
        return self._consecutive_failures >= self.config.fallback_threshold

    def is_using_fallback(self) -> bool:
        """Check if currently using fallback DNS servers."""
        return self._using_fallback

    def get_stats(self) -> dict:
        """Get DNS resolution statistics."""
        return {
            "primary_servers": self.config.primary_servers,
            "fallback_servers": self.config.fallback_servers,
            "primary_queries": self._stats["primary_queries"],
            "fallback_queries": self._stats["fallback_queries"],
            "failures": self._stats["failures"],
            "successes": self._stats["successes"],
            "using_fallback": self._using_fallback,
            "consecutive_failures": self._consecutive_failures
        }

    def reset_stats(self):
        """Reset DNS statistics."""
        self._stats = {
            "primary_queries": 0,
            "fallback_queries": 0,
            "failures": 0,
            "successes": 0
        }
        self._consecutive_failures = 0


def create_fallback_dns(config: Optional[FallbackDNSConfig] = None) -> FallbackDNSResolver:
    """Factory function to create a fallback DNS resolver."""
    return FallbackDNSResolver(config)