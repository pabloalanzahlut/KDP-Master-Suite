"""
KDP_MASTER - Surveillance Module 4: Network Drop Detector
==========================================================
Detector de caída de red. Pausa la vigilancia automáticamente si se pierde
la conectividad y reanuda al recuperarla.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import socket
from typing import Optional, Callable, List
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class NetworkStatus(Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    RECONNECTING = "reconnecting"
    UNKNOWN = "unknown"


@dataclass
class NetworkDropEvent:
    status: NetworkStatus
    timestamp: datetime
    duration_seconds: Optional[float] = None
    recovery_time: Optional[datetime] = None
    check_count: int = 0


@dataclass
class NetworkConfig:
    check_interval_seconds: int = 10
    hosts_to_check: List[str] = None
    port_to_check: int = 443
    timeout_seconds: float = 3.0
    max_consecutive_failures: int = 3
    auto_reconnect: bool = True
    max_reconnect_attempts: int = 10
    pause_on_drop: bool = True


class NetworkDropDetector:
    """
    Detector de Caída de Red
    Detecta pérdida de conectividad y gestiona la recuperación.
    """

    DEFAULT_CONFIG = NetworkConfig(
        hosts_to_check=['8.8.8.8', '1.1.1.1', 'youtube.com']
    )

    def __init__(self, config: Optional[NetworkConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        if self.config.hosts_to_check is None:
            self.config.hosts_to_check = ['8.8.8.8', '1.1.1.1', 'youtube.com']
        
        self._lock = threading.Lock()
        self._status = NetworkStatus.UNKNOWN
        self._consecutive_failures = 0
        self._last_connected: Optional[datetime] = None
        self._last_check: Optional[datetime] = None
        self._drop_events: List[NetworkDropEvent] = []
        self._is_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._callbacks: List[Callable] = []
        self._pause_callback: Optional[Callable] = None
        self._resume_callback: Optional[Callable] = None

    def check_connectivity(self, host: Optional[str] = None) -> bool:
        """
        Verifica conectividad a un host.

        Args:
            host: Host a verificar (usa el primero de la lista si no se especifica)

        Returns:
            True si hay conectividad, False si no
        """
        target_host = host or (self.config.hosts_to_check[0] if self.config.hosts_to_check else '8.8.8.8')
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.config.timeout_seconds)
            result = sock.connect_ex((target_host, self.config.port_to_check))
            sock.close()
            return result == 0
        except Exception:
            return False

    def check_all_hosts(self) -> bool:
        """Verifica conectividad a todos los hosts configurados."""
        for host in self.config.hosts_to_check:
            if self.check_connectivity(host):
                return True
        return False

    def _update_status(self, new_status: NetworkStatus) -> None:
        """Actualiza el estado y registra eventos."""
        old_status = self._status
        
        if old_status != new_status:
            logger.info(f"Network status changed: {old_status.value} -> {new_status.value}")
            
            if old_status == NetworkStatus.CONNECTED and new_status == NetworkStatus.DISCONNECTED:
                drop_event = NetworkDropEvent(
                    status=NetworkStatus.DISCONNECTED,
                    timestamp=datetime.now(),
                    check_count=self._consecutive_failures
                )
                self._drop_events.append(drop_event)
                self._notify_callbacks(NetworkStatus.DISCONNECTED)
                
                if self.config.pause_on_drop and self._pause_callback:
                    logger.warning("Network dropped - pausing surveillance")
                    self._pause_callback()

            elif new_status == NetworkStatus.CONNECTED and old_status == NetworkStatus.DISCONNECTED:
                if self._drop_events:
                    self._drop_events[-1].recovery_time = datetime.now()
                    if self._drop_events[-1].timestamp:
                        self._drop_events[-1].duration_seconds = (
                            (self._drop_events[-1].recovery_time - self._drop_events[-1].timestamp).total_seconds()
                        )

                self._notify_callbacks(NetworkStatus.CONNECTED)
                
                if old_status == NetworkStatus.DISCONNECTED and self._resume_callback:
                    logger.info("Network recovered - resuming surveillance")
                    self._resume_callback()

        self._status = new_status
        self._last_check = datetime.now()

    def _notify_callbacks(self, status: NetworkStatus) -> None:
        """Notifica a todos los callbacks registrados."""
        for callback in self._callbacks:
            try:
                callback(status)
            except Exception as e:
                logger.error(f"Error in network callback: {e}")

    def get_status(self) -> NetworkStatus:
        """Retorna el estado actual de la red."""
        with self._lock:
            return self._status

    def start_monitoring(self) -> None:
        """Inicia el monitoreo continuo de red."""
        with self._lock:
            if self._is_monitoring:
                logger.warning("Network monitoring already running")
                return

            self._is_monitoring = True
            self._monitor_thread = threading.Thread(
                target=self._monitor_loop,
                daemon=True
            )
            self._monitor_thread.start()
            logger.info("Started network monitoring")

    def stop_monitoring(self) -> None:
        """Detiene el monitoreo de red."""
        with self._lock:
            self._is_monitoring = False
            if self._monitor_thread:
                self._monitor_thread.join(timeout=5)
            logger.info("Stopped network monitoring")

    def _monitor_loop(self) -> None:
        """Loop principal de monitoreo."""
        while self._is_monitoring:
            is_connected = self.check_all_hosts()
            
            with self._lock:
                if is_connected:
                    if self._status == NetworkStatus.DISCONNECTED:
                        self._update_status(NetworkStatus.RECONNECTING)
                    
                    self._consecutive_failures = 0
                    if self._status != NetworkStatus.CONNECTED:
                        self._update_status(NetworkStatus.CONNECTED)
                        self._last_connected = datetime.now()
                else:
                    self._consecutive_failures += 1
                    
                    if self._consecutive_failures >= self.config.max_consecutive_failures:
                        if self._status != NetworkStatus.DISCONNECTED:
                            self._update_status(NetworkStatus.DISCONNECTED)

            time.sleep(self.config.check_interval_seconds)

    def add_callback(self, callback: Callable) -> None:
        """Agrega callback para notificaciones de cambio de estado."""
        self._callbacks.append(callback)

    def set_pause_callback(self, callback: Callable) -> None:
        """Configura callback para pausar vigilancia."""
        self._pause_callback = callback

    def set_resume_callback(self, callback: Callable) -> None:
        """Configura callback para reanudar vigilancia."""
        self._resume_callback = callback

    def force_check(self) -> NetworkStatus:
        """Fuerza una verificación inmediata de conectividad."""
        is_connected = self.check_all_hosts()
        
        with self._lock:
            if is_connected:
                self._consecutive_failures = 0
                self._update_status(NetworkStatus.CONNECTED)
            else:
                self._consecutive_failures += 1
                if self._consecutive_failures >= self.config.max_consecutive_failures:
                    self._update_status(NetworkStatus.DISCONNECTED)
        
        return self._status

    def get_status_summary(self) -> dict:
        """Retorna resumen del estado."""
        with self._lock:
            return {
                "status": self._status.value,
                "consecutive_failures": self._consecutive_failures,
                "last_connected": self._last_connected.isoformat() if self._last_connected else None,
                "last_check": self._last_check.isoformat() if self._last_check else None,
                "is_monitoring": self._is_monitoring,
                "drop_events_count": len(self._drop_events),
                "total_downtime_seconds": sum(
                    e.duration_seconds for e in self._drop_events if e.duration_seconds
                )
            }


def create_network_drop_detector(config: Optional[NetworkConfig] = None) -> NetworkDropDetector:
    """Factory function para crear NetworkDropDetector."""
    return NetworkDropDetector(config=config)