"""
Service Availability Validator Module for KDP_MASTER Surveillance
Checks if required services are available and responding.
"""

import socket
import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Callable
import threading
import logging


logger = logging.getLogger(__name__)


class ServiceStatus(Enum):
    """Status of a service."""
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    DEGRADED = "degraded"
    UNKNOWN = "unknown"


@dataclass
class ServiceCheck:
    """A service check configuration."""
    name: str
    host: str
    port: int
    timeout: float = 5.0
    check_interval: float = 30.0
    expected_response: Optional[str] = None


@dataclass
class ServiceStatusResult:
    """Result of a service status check."""
    name: str
    status: ServiceStatus
    response_time: float = 0.0
    last_check: float = field(default_factory=time.time)
    error_message: str = ""
    consecutive_failures: int = 0


@dataclass
class ServiceAvailabilityConfig:
    """Configuration for service availability validator."""
    services: List[ServiceCheck] = None
    failure_threshold: int = 3  # Number of failures before marking unavailable
    degraded_threshold: float = 2.0  # Response time threshold for degraded status
    callback: Optional[Callable[[str, ServiceStatus], None]] = None

    def __post_init__(self):
        if self.services is None:
            self.services = []


class ServiceAvailabilityValidator:
    """Validates availability of required services."""

    def __init__(self, config: Optional[ServiceAvailabilityConfig] = None):
        self.config = config or ServiceAvailabilityConfig()
        self._status_cache: Dict[str, ServiceStatusResult] = {}
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()

    def add_service(self, name: str, host: str, port: int, timeout: float = 5.0):
        """Add a service to monitor."""
        service = ServiceCheck(
            name=name,
            host=host,
            port=port,
            timeout=timeout
        )
        self.config.services.append(service)

    def start_monitoring(self):
        """Start monitoring services."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop monitoring services."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def get_stats(self) -> dict:
        """Get service availability statistics."""
        return {
            "total_services": len(self.config.services),
            "services": [s.name for s in self.config.services]
        }

    def check_service(self, service: ServiceCheck) -> ServiceStatusResult:
        """Check availability of a single service."""
        start_time = time.time()
        try:
            # Try to connect to the service
            sock = socket.create_connection(
                (service.host, service.port), 
                timeout=service.timeout
            )
            response_time = time.time() - start_time
            sock.close()
            
            # Determine status based on response time
            if response_time > self.config.degraded_threshold:
                status = ServiceStatus.DEGRADED
            else:
                status = ServiceStatus.AVAILABLE
            
            result = ServiceStatusResult(
                name=service.name,
                status=status,
                response_time=response_time,
                consecutive_failures=0
            )
            
        except Exception as e:
            response_time = time.time() - start_time
            result = ServiceStatusResult(
                name=service.name,
                status=ServiceStatus.UNAVAILABLE,
                response_time=response_time,
                error_message=str(e)
            )
            
            # Update consecutive failures
            with self._lock:
                if service.name in self._status_cache:
                    result.consecutive_failures = self._status_cache[service.name].consecutive_failures + 1
            
            # Check if we should trigger callback
            if result.consecutive_failures >= self.config.failure_threshold:
                if self.config.callback:
                    try:
                        self.config.callback(service.name, result.status)
                    except Exception as e:
                        logger.error(f"Error in service status callback: {e}")
        
        # Update cache
        with self._lock:
            self._status_cache[service.name] = result
        
        return result

    def check_all_services(self) -> Dict[str, ServiceStatusResult]:
        """Check availability of all configured services."""
        results = {}
        for service in self.config.services:
            results[service.name] = self.check_service(service)
        return results

    def get_service_status(self, service_name: str) -> Optional[ServiceStatusResult]:
        """Get cached status of a service."""
        with self._lock:
            return self._status_cache.get(service_name)

    def get_all_status(self) -> Dict[str, ServiceStatusResult]:
        """Get cached status of all services."""
        with self._lock:
            return self._status_cache.copy()

    def is_service_available(self, service_name: str) -> bool:
        """Check if a service is available."""
        result = self.get_service_status(service_name)
        if result is None:
            return False
        return result.status == ServiceStatus.AVAILABLE

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            self.check_all_services()
            # Sleep for the minimum check interval
            if self.config.services:
                min_interval = min(s.check_interval for s in self.config.services)
                time.sleep(min_interval)
            else:
                time.sleep(30.0)


def create_service_validator(config: Optional[ServiceAvailabilityConfig] = None) -> ServiceAvailabilityValidator:
    """Factory function to create a service availability validator."""
    return ServiceAvailabilityValidator(config)