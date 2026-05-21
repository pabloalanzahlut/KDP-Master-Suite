"""
DNS Cache Cleaner Module for KDP_MASTER Surveillance
Clears DNS cache when DNS errors are detected.
"""

import os
import platform
import subprocess
import time
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable, List
import logging


logger = logging.getLogger(__name__)


class FlushResult(Enum):
    """Result of DNS cache flush operation."""
    SUCCESS = "success"
    FAILED = "failed"
    NOT_SUPPORTED = "not_supported"
    ERROR = "error"


@dataclass
class DNSCacheStats:
    """Statistics about DNS cache."""
    entries: int = 0
    hits: int = 0
    misses: int = 0
    flush_count: int = 0
    last_flush: float = 0.0


@dataclass
class DNSCacheCleanerConfig:
    """Configuration for DNS cache cleaner."""
    auto_flush_threshold: int = 5  # Flush after this many consecutive DNS errors
    flush_cooldown: float = 300.0  # Seconds to wait between automatic flushes
    dns_timeout: float = 5.0       # DNS query timeout for testing
    test_domains: List[str] = None  # Domains to test for DNS resolution

    def __post_init__(self):
        if self.test_domains is None:
            self.test_domains = [
                "google.com",
                "cloudflare.com",
                "github.com"
            ]


class DNSCacheCleaner:
    """Clears DNS cache when DNS issues are detected."""

    def __init__(self, config: Optional[DNSCacheCleanerConfig] = None):
        self.config = config or DNSCacheCleanerConfig()
        self._consecutive_errors = 0
        self._last_flush_time = 0.0
        self._stats = DNSCacheStats()
        self._platform_system = platform.system().lower()

    def check_dns_resolution(self, domain: Optional[str] = None) -> bool:
        """Check if DNS resolution is working for a domain."""
        test_domain = domain or (self.config.test_domains[0] if self.config.test_domains else "google.com")
        
        try:
            # Try to resolve the domain
            import socket
            socket.setdefaulttimeout(self.config.dns_timeout)
            socket.gethostbyname(test_domain)
            return True
        except Exception:
            return False
        finally:
            socket.setdefaulttimeout(None)  # Reset to default

    def should_flush_cache(self) -> bool:
        """Determine if DNS cache should be flushed."""
        current_time = time.time()
        
        # Check cooldown period
        if (current_time - self._last_flush_time) < self.config.flush_cooldown:
            return False
            
        # Check error threshold
        return self._consecutive_errors >= self.config.auto_flush_threshold

    def flush_dns_cache(self) -> FlushResult:
        """Flush the DNS cache."""
        try:
            system = self._platform_system
            
            if system == "windows":
                # Windows: ipconfig /flushdns
                result = subprocess.run(
                    ["ipconfig", "/flushdns"],
                    capture_output=True,
                    text=True,
                    timeout=10.0
                )
                if result.returncode == 0:
                    flush_result = FlushResult.SUCCESS
                else:
                    flush_result = FlushResult.FAILED
                    
            elif system == "darwin":  # macOS
                # Try different methods for macOS
                methods = [
                    ["sudo", "killall", "-HUP", "mDNSResponder"],
                    ["sudo", "dscacheutil", "-flushcache"]
                ]
                flush_result = FlushResult.FAILED
                for method in methods:
                    try:
                        result = subprocess.run(
                            method,
                            capture_output=True,
                            text=True,
                            timeout=10.0
                        )
                        if result.returncode == 0:
                            flush_result = FlushResult.SUCCESS
                            break
                    except Exception:
                        continue
                        
            elif system == "linux":
                # Linux: try various DNS caching services
                methods = [
                    ["sudo", "systemctl", "restart", "nscd"],
                    ["sudo", "/etc/init.d/nscd", "restart"],
                    ["sudo", "service", "nscd", "restart"],
                    ["sudo", "systemctl", "restart", "dnsmasq"],
                    ["sudo", "/etc/init.d/dnsmasq", "restart"],
                    ["sudo", "service", "dnsmasq", "restart"],
                    ["sudo", "systemctl", "restart", "bind9"],
                    ["sudo", "/etc/init.d/named", "restart"],
                    ["sudo", "service", "named", "restart"]
                ]
                flush_result = FlushResult.FAILED
                for method in methods:
                    try:
                        result = subprocess.run(
                            method,
                            capture_output=True,
                            text=True,
                            timeout=10.0
                        )
                        if result.returncode == 0:
                            flush_result = FlushResult.SUCCESS
                            break
                    except Exception:
                        continue
                        
                # If none worked, try resolvectl (modern systems)
                if flush_result == FlushResult.FAILED:
                    try:
                        result = subprocess.run(
                            ["sudo", "resolvectl", "flush-caches"],
                            capture_output=True,
                            text=True,
                            timeout=10.0
                        )
                        if result.returncode == 0:
                            flush_result = FlushResult.SUCCESS
                    except Exception:
                        pass
            else:
                flush_result = FlushResult.NOT_SUPPORTED
            
            # Update stats if successful
            if flush_result == FlushResult.SUCCESS:
                self._stats.flush_count += 1
                self._stats.last_flush = time.time()
                self._last_flush_time = time.time()
                self._consecutive_errors = 0  # Reset error counter after successful flush
                logger.info("DNS cache flushed successfully")
            else:
                logger.warning(f"Failed to flush DNS cache: {flush_result}")
                
            return flush_result
            
        except Exception as e:
            logger.error(f"Error flushing DNS cache: {e}")
            return FlushResult.ERROR

    def record_dns_error(self):
        """Record a DNS error for tracking."""
        self._consecutive_errors += 1
        logger.debug(f"DNS error recorded. Consecutive errors: {self._consecutive_errors}")

    def record_dns_success(self):
        """Record a DNS success, resetting error counter."""
        if self._consecutive_errors > 0:
            logger.debug(f"DNS success after {self._consecutive_errors} errors. Resetting counter.")
        self._consecutive_errors = 0

    def get_stats(self) -> dict:
        """Get DNS cache statistics."""
        return {
            "total_lookups": self._stats.hits + self._stats.misses,
            "hits": self._stats.hits,
            "misses": self._stats.misses,
            "flush_count": self._stats.flush_count,
            "last_flush": self._stats.last_flush,
            "consecutive_errors": self._consecutive_errors
        }

    def get_consecutive_errors(self) -> int:
        """Get current consecutive DNS error count."""
        return self._consecutive_errors


def get_dns_cache_cleaner(config: Optional[DNSCacheCleanerConfig] = None) -> DNSCacheCleaner:
    """Factory function to get a DNS cache cleaner (singleton-like)."""
    return DNSCacheCleaner(config)