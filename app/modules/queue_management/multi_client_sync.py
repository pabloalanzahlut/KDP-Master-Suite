"""
MultiClientSync - Módulo 27
===========================
Sincronización multi-cliente de operaciones de cola.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class SyncEvent(Enum):
    ITEM_ADDED = "item_added"
    ITEM_REMOVED = "item_removed"
    ITEM_UPDATED = "item_updated"
    QUEUE_CLEARED = "queue_cleared"


@dataclass
class SyncMessage:
    event: SyncEvent
    client_id: str
    timestamp: datetime
    data: Dict[str, Any]


class MultiClientSync:
    """
    Gestor de sincronización entre múltiples clientes.
    Permite mantener la cola sincronizada en tiempo real.
    """

    def __init__(self):
        self._clients: Dict[str, Dict[str, Any]] = {}
        self._subscribers: Dict[SyncEvent, List[Callable]] = {
            event: [] for event in SyncEvent
        }
        self._message_log: List[SyncMessage] = []
        self._max_log_size = 1000

    def register_client(self, client_id: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Registra un nuevo cliente.

        Args:
            client_id: ID único del cliente
            metadata: Metadatos del cliente
        """
        self._clients[client_id] = {
            "registered_at": datetime.now(),
            "metadata": metadata or {},
            "status": "active"
        }
        logger.info(f"Client registered: {client_id}")

    def unregister_client(self, client_id: str):
        """
        Desregistra un cliente.

        Args:
            client_id: ID del cliente
        """
        if client_id in self._clients:
            del self._clients[client_id]
            logger.info(f"Client unregistered: {client_id}")

    def broadcast_removal(
        self,
        client_id: str,
        video_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Difunde una eliminación a todos los clientes excepto al originador.

        Args:
            client_id: Cliente queoriginó la eliminación
            video_id: ID del video eliminado
            metadata: Metadatos adicionales

        Returns:
            Lista de clientes notificados
        """
        message = SyncMessage(
            event=SyncEvent.ITEM_REMOVED,
            client_id=client_id,
            timestamp=datetime.now(),
            data={"video_id": video_id, "metadata": metadata or {}}
        )

        self._log_message(message)
        self._notify_subscribers(SyncEvent.ITEM_REMOVED, message)

        notified = []
        for cid in self._clients:
            if cid != client_id:
                notified.append(cid)
                logger.debug(f"Notified client {cid} of removal: {video_id}")

        return notified

    def broadcast_addition(
        self,
        client_id: str,
        video_data: Dict[str, Any]
    ) -> List[str]:
        """
        Difunde una adición a todos los clientes.

        Args:
            client_id: Cliente que originó la adición
            video_data: Datos del video añadido

        Returns:
            Lista de clientes notificados
        """
        message = SyncMessage(
            event=SyncEvent.ITEM_ADDED,
            client_id=client_id,
            timestamp=datetime.now(),
            data=video_data
        )

        self._log_message(message)
        self._notify_subscribers(SyncEvent.ITEM_ADDED, message)

        notified = []
        for cid in self._clients:
            if cid != client_id:
                notified.append(cid)

        return notified

    def subscribe(self, event: SyncEvent, callback: Callable):
        """
        Suscribe un callback a un tipo de evento.

        Args:
            event: Tipo de evento
            callback: Función a llamar
        """
        self._subscribers[event].append(callback)

    def unsubscribe(self, event: SyncEvent, callback: Callable):
        """
        Desuscribe un callback.

        Args:
            event: Tipo de evento
            callback: Función a remover
        """
        if callback in self._subscribers[event]:
            self._subscribers[event].remove(callback)

    def get_active_clients(self) -> List[Dict[str, Any]]:
        """Retorna lista de clientes activos."""
        return [
            {
                "client_id": cid,
                "registered_at": info["registered_at"].isoformat(),
                "metadata": info["metadata"]
            }
            for cid, info in self._clients.items()
        ]

    def get_client_count(self) -> int:
        """Retorna número de clientes activos."""
        return len(self._clients)

    def get_recent_messages(self, count: int = 50) -> List[Dict[str, Any]]:
        """Retorna mensajes recientes."""
        messages = list(self._message_log)[-count:]
        return [
            {
                "event": m.event.value,
                "client_id": m.client_id,
                "timestamp": m.timestamp.isoformat(),
                "data": m.data
            }
            for m in reversed(messages)
        ]

    def _log_message(self, message: SyncMessage):
        """Registra un mensaje en el log."""
        self._message_log.append(message)
        if len(self._message_log) > self._max_log_size:
            self._message_log = self._message_log[-self._max_log_size:]

    def _notify_subscribers(self, event: SyncEvent, message: SyncMessage):
        """Notifica a los suscriptores de un evento."""
        for callback in self._subscribers[event]:
            try:
                callback(message)
            except Exception as e:
                logger.error(f"Subscriber callback error: {e}")


_singleton: Optional[MultiClientSync] = None


def get_multi_client_sync() -> MultiClientSync:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = MultiClientSync()
    return _singleton