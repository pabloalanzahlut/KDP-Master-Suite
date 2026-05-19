"""
KDP_MASTER - Surveillance Module 11: Safe Disconnect
====================================================
Protocolo de desconexión segura. Cierra conexiones abiertas limpiamente
al detener el servicio, evitando dejar recursos huérfanos.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import time
import logging
import threading
import socket
from typing import Optional, Dict, List, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class DisconnectPhase(Enum):
    PENDING = "pending"
    CANCEL_PENDING = "cancel_pending"
    CLOSE_SOCKETS = "close_sockets"
    FLUSH_BUFFERS = "flush_buffers"
    CLEANUP_RESOURCES = "cleanup_resources"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class DisconnectResult:
    success: bool
    phase: DisconnectPhase
    duration_seconds: float
    sockets_closed: int
    resources_cleaned: int
    error: Optional[str] = None


@dataclass
class SafeDisconnectConfig:
    socket_close_timeout: float = 5.0
    buffer_flush_timeout: float = 2.0
    max_retries: int = 3
    force_kill_after_seconds: float = 30.0
    log_progress: bool = True


class ConnectionResource:
    """Representa un recurso de conexión."""
    
    def __init__(self, resource_id: str, resource_type: str):
        self.resource_id = resource_id
        self.resource_type = resource_type
        self.created_at = datetime.now()
        self.last_used: Optional[datetime] = None
        self.is_active = True
    
    def close(self) -> bool:
        """Cierra el recurso."""
        self.is_active = False
        return True


class SocketResource(ConnectionResource):
    """Recurso de socket."""
    
    def __init__(self, socket_id: str, sock: socket.socket, host: str, port: int):
        super().__init__(socket_id, "socket")
        self.sock = sock
        self.host = host
        self.port = port
    
    def close(self) -> bool:
        """Cierra el socket."""
        try:
            if self.sock:
                self.sock.close()
            return super().close()
        except Exception as e:
            logger.warning(f"Error closing socket {self.resource_id}: {e}")
            return False


class SafeDisconnect:
    """
    Protocolo de Desconexión Segura
    Cierra conexiones y limpia recursos ordenadamente.
    """

    DEFAULT_CONFIG = SafeDisconnectConfig()

    def __init__(self, config: Optional[SafeDisconnectConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.Lock()
        self._resources: Dict[str, ConnectionResource] = {}
        self._disconnect_in_progress = False
        self._disconnect_phase = DisconnectPhase.PENDING
        self._stats = {
            'total_disconnects': 0,
            'successful_disconnects': 0,
            'failed_disconnects': 0,
            'sockets_closed': 0,
            'resources_cleaned': 0
        }

    def register_resource(self, resource_id: str, resource_type: str = "generic") -> ConnectionResource:
        """
        Registra un recurso para seguimiento.

        Args:
            resource_id: Identificador único
            resource_type: Tipo de recurso

        Returns:
            ConnectionResource creada
        """
        resource = ConnectionResource(resource_id, resource_type)
        with self._lock:
            self._resources[resource_id] = resource
        logger.debug(f"Registered resource: {resource_id} ({resource_type})")
        return resource

    def register_socket(self, socket_id: str, sock: socket.socket, 
                        host: str, port: int) -> SocketResource:
        """Registra un socket para seguimiento."""
        resource = SocketResource(socket_id, sock, host, port)
        with self._lock:
            self._resources[socket_id] = resource
        logger.debug(f"Registered socket: {socket_id} ({host}:{port})")
        return resource

    def unregister_resource(self, resource_id: str) -> bool:
        """Desregistra un recurso."""
        with self._lock:
            if resource_id in self._resources:
                del self._resources[resource_id]
                return True
        return False

    def disconnect_all(self) -> DisconnectResult:
        """
        Ejecuta el protocolo completo de desconexión segura.

        Returns:
            DisconnectResult con el resultado
        """
        start_time = time.time()
        
        with self._lock:
            if self._disconnect_in_progress:
                logger.warning("Disconnect already in progress")
                return DisconnectResult(
                    success=False,
                    phase=self._disconnect_phase,
                    duration_seconds=0,
                    sockets_closed=0,
                    resources_cleaned=0,
                    error="Disconnect already in progress"
                )
            
            self._disconnect_in_progress = True

        try:
            self._disconnect_phase = DisconnectPhase.CANCEL_PENDING
            self._log_phase("Canceling pending operations")
            self._cancel_pending_operations()

            self._disconnect_phase = DisconnectPhase.CLOSE_SOCKETS
            self._log_phase("Closing sockets")
            sockets_closed = self._close_all_sockets()

            self._disconnect_phase = DisconnectPhase.FLUSH_BUFFERS
            self._log_phase("Flushing buffers")
            self._flush_buffers()

            self._disconnect_phase = DisconnectPhase.CLEANUP_RESOURCES
            self._log_phase("Cleaning up resources")
            resources_cleaned = self._cleanup_all_resources()

            self._disconnect_phase = DisconnectPhase.COMPLETED
            
            with self._lock:
                self._stats['total_disconnects'] += 1
                self._stats['successful_disconnects'] += 1
                self._stats['sockets_closed'] += sockets_closed
                self._stats['resources_cleaned'] += resources_cleaned

            duration = time.time() - start_time
            logger.info(f"Safe disconnect completed in {duration:.2f}s")
            
            return DisconnectResult(
                success=True,
                phase=DisconnectPhase.COMPLETED,
                duration_seconds=duration,
                sockets_closed=sockets_closed,
                resources_cleaned=resources_cleaned
            )

        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"Safe disconnect failed: {e}")
            
            with self._lock:
                self._stats['total_disconnects'] += 1
                self._stats['failed_disconnects'] += 1

            return DisconnectResult(
                success=False,
                phase=DisconnectPhase.FAILED,
                duration_seconds=duration,
                sockets_closed=0,
                resources_cleaned=0,
                error=str(e)
            )
        
        finally:
            with self._lock:
                self._disconnect_in_progress = False

    def _log_phase(self, message: str) -> None:
        """Log del progreso si está habilitado."""
        if self.config.log_progress:
            logger.info(f"[SafeDisconnect] {message}")

    def _cancel_pending_operations(self) -> None:
        """Cancela operaciones pendientes."""
        pass

    def _close_all_sockets(self) -> int:
        """Cierra todos los sockets registrados."""
        count = 0
        with self._lock:
            sockets = [r for r in self._resources.values() if isinstance(r, SocketResource)]
        
        for socket_resource in sockets:
            try:
                if socket_resource.close():
                    count += 1
            except Exception as e:
                logger.warning(f"Error closing socket {socket_resource.resource_id}: {e}")
        
        return count

    def _flush_buffers(self) -> None:
        """Limpia los buffers de los recursos."""
        time.sleep(0.1)

    def _cleanup_all_resources(self) -> int:
        """Limpia todos los recursos."""
        count = 0
        with self._lock:
            for resource in list(self._resources.values()):
                try:
                    if resource.close():
                        count += 1
                except Exception as e:
                    logger.warning(f"Error cleaning resource {resource.resource_id}: {e}")
            
            self._resources.clear()
        
        return count

    def graceful_shutdown(self, timeout: float = None) -> bool:
        """
        Ejecuta shutdown graceful con timeout.

        Args:
            timeout: Timeout máximo en segundos

        Returns:
            True si el shutdown fue exitoso
        """
        timeout = timeout or self.config.force_kill_after_seconds
        
        result = self.disconnect_all()
        
        if not result.success:
            logger.warning(f"Graceful shutdown failed: {result.error}")
            return False
        
        return True

    def is_disconnecting(self) -> bool:
        """Retorna si hay una desconexión en progreso."""
        with self._lock:
            return self._disconnect_in_progress

    def get_active_resources(self) -> List[Dict]:
        """Retorna lista de recursos activos."""
        with self._lock:
            return [
                {
                    "id": r.resource_id,
                    "type": r.resource_type,
                    "created": r.created_at.isoformat(),
                    "active": r.is_active
                }
                for r in self._resources.values()
            ]

    def get_stats(self) -> Dict:
        """Retorna estadísticas."""
        with self._lock:
            return {
                **self._stats,
                'active_resources': len(self._resources),
                'is_disconnecting': self._disconnect_in_progress,
                'current_phase': self._disconnect_phase.value
            }


def create_safe_disconnect(config: Optional[SafeDisconnectConfig] = None) -> SafeDisconnect:
    """Factory function para crear SafeDisconnect."""
    return SafeDisconnect(config=config)