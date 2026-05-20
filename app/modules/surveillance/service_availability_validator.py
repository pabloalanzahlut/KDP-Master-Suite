"""
KDP_MASTER - Surveillance Module: Service Availability Validator
================================================================
Verifica que los servicios externos estén disponibles.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import socket
import threading
import time
import requests
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class ServiceStatus(Enum):
    UNKNOWN = "unknown"
    AVAILABLE = "available"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass
class ServiceCheck:
    name: str
    url: Optional[str]
    host: str
    port: int
    status: ServiceStatus
    latency_ms: float
    last_check: datetime
    consecutive_failures: int = 0


@dataclass
class ServiceAvailabilityConfig:
    check_interval: int = 60
    timeout: float = 5.0
    failure_threshold: int = 3
    recovery_threshold: int = 2
    max_latency_ms: float = 1000.0


class ServiceAvailabilityValidator:
    """
    Validador de disponibilidad de servicios.
    """

    DEFAULT_SERVICES = [
        {"name": "youtube", "host": "www.youtube.com", "port": 443},
        {"name": "google", "host": "www.google.com", "port": 443},
        {"name": "cloudflare", "host": "cloudflare.com", "port": 443},
    ]

    def __init__(self, config: Optional[ServiceAvailabilityConfig] = None):
        self.config = config or ServiceAvailabilityConfig()
        self._lock = threading.Lock()
        self._services: Dict[str, ServiceCheck] = {}
        self._callbacks: Dict[str, List[Callable]] = {
            'on_down': [],
            'on_recovery': [],
        }
        self._is_monitoring = False

    def add_service(self, name: str, host: str, port: int = 443, url: Optional[str] = None) -> None:
        """Agrega servicio a monitorear."""
        with self._lock:
            self._services[name] = ServiceCheck(
                name=name,
                url=url,
                host=host,
                port=port,
                status=ServiceStatus.UNKNOWN,
                latency_ms=0,
                last_check=datetime.now()
            )
        logger.info(f"Added service: {name} ({host}:{port})")

    def check_service(self, name: str) -> ServiceCheck:
        """Verifica estado de un servicio."""
        with self._lock:
            if name not in self._services:
                return None
            service = self._services[name]

        import time
        start = time.time()

        try:
            if service.url:
                response = requests.get(service.url, timeout=self.config.timeout, verify=True)
                latency = (time.time() - start) * 1000
                
                if response.status_code == 200:
                    status = ServiceStatus.AVAILABLE if latency < self.config.max_latency_ms else ServiceStatus.DEGRADED
                else:
                    status = ServiceStatus.UNAVAILABLE
            else:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.config.timeout)
                result = sock.connect_ex((service.host, service.port))
                sock.close()
                latency = (time.time() - start) * 1000
                
                status = ServiceStatus.AVAILABLE if result == 0 else ServiceStatus.UNAVAILABLE

            with self._lock:
                service.status = status
                service.latency_ms = latency
                service.last_check = datetime.now()
                
                if status == ServiceStatus.AVAILABLE:
                    service.consecutive_failures = 0
                else:
                    service.consecutive_failures += 1
                
                if service.consecutive_failures >= self.config.failure_threshold:
                    self._notify_callbacks('on_down', service)

            return service

        except Exception as e:
            latency = (time.time() - start) * 1000
            
            with self._lock:
                service.status = ServiceStatus.UNAVAILABLE
                service.latency_ms = latency
                service.last_check = datetime.now()
                service.consecutive_failures += 1
                
                if service.consecutive_failures >= self.config.failure_threshold:
                    self._notify_callbacks('on_down', service)

            logger.error(f"Service check failed for {name}: {e}")
            return service

    def check_all(self) -> Dict[str, ServiceCheck]:
        """Verifica todos los servicios."""
        results = {}
        for name in list(self._services.keys()):
            results[name] = self.check_service(name)
        return results

    def is_available(self, name: str) -> bool:
        """Verifica si servicio está disponible."""
        with self._lock:
            if name not in self._services:
                return False
            return self._services[name].status == ServiceStatus.AVAILABLE

    def register_callback(self, event: str, callback: Callable) -> None:
        """Registra callback."""
        if event in self._callbacks and callback not in self._callbacks[event]:
            self._callbacks[event].append(callback)

    def _notify_callbacks(self, event: str, service: ServiceCheck) -> None:
        for cb in self._callbacks.get(event, []):
            try:
                cb(service)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def start_monitoring(self) -> None:
        """Inicia monitoreo continuo."""
        if self._is_monitoring:
            return
        
        self._is_monitoring = True
        
        def loop():
            while self._is_monitoring:
                self.check_all()
                time.sleep(self.config.check_interval)
        
        t = threading.Thread(target=loop, daemon=True)
        t.start()
        logger.info("Service monitoring started")

    def stop_monitoring(self) -> None:
        """Detiene monitoreo."""
        self._is_monitoring = False
        logger.info("Service monitoring stopped")

    def get_stats(self) -> Dict:
        with self._lock:
            available = sum(1 for s in self._services.values() if s.status == ServiceStatus.AVAILABLE)
            unavailable = sum(1 for s in self._services.values() if s.status == ServiceStatus.UNAVAILABLE)
            return {
                "total_services": len(self._services),
                "available": available,
                "unavailable": unavailable,
                "services": {
                    name: {
                        "status": s.status.value,
                        "latency_ms": round(s.latency_ms, 2),
                        "failures": s.consecutive_failures
                    }
                    for name, s in self._services.items()
                }
            }


def create_service_validator(**kwargs) -> ServiceAvailabilityValidator:
    return ServiceAvailabilityValidator(ServiceAvailabilityConfig(**kwargs))