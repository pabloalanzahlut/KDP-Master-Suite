"""
KDP_MASTER - Surveillance Module 17: Priority Queue
==================================================
Gestor de Prioridades de Cola: Permite definir qué canales se vigilan primero 
en la cola basado en importancia, frecuencia de actualización, etc.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import threading
import heapq
from typing import Optional, Dict, Any, List, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class PriorityLevel(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class QueuedItem:
    id: str
    data: Any
    priority: PriorityLevel
    priority_value: int  # For heapq (lower = higher priority)
    created_at: datetime = field(default_factory=datetime.now)
    scheduled_for: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class QueueConfig:
    max_size: int = 10000
    enable_aging: bool = True  # Increase priority of old items
    aging_factor: float = 0.1  # How much to increase priority per hour
    enable_deduplication: bool = True
    persistence_enabled: bool = False


class PriorityQueue:
    """
    Gestor de Prioridades de Cola
    Ordena elementos por prioridad y gestiona reinicios y reintentos.
    """

    def __init__(self, config: Optional[QueueConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.RLock()
        self._queue: List[Tuple[int, float, QueuedItem]] = []  # (priority, timestamp, item)
        self._item_map: Dict[str, QueuedItem] = {}
        self._stats = {
            'total_enqueued': 0,
            'total_dequeued': 0,
            'by_priority': {level: 0 for level in PriorityLevel},
            'avg_wait_time': 0.0
        }
        self._wait_times: List[float] = []

    def enqueue(self, item_id: str, data: Any, 
                priority: PriorityLevel = PriorityLevel.MEDIUM,
                delay_seconds: float = 0,
                metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Agrega un elemento a la cola de prioridad.

        Args:
            item_id: Identificador único
            data: Datos a procesar
            priority: Nivel de prioridad
            delay_seconds: Segundos de retraso antes de procesar
            metadata: Información adicional

        Returns:
            True si se enqueue correctamente, False si falló
        """
        with self._lock:
            # Check if already exists (if deduplication enabled)
            if self.config.enable_deduplication and item_id in self._item_map:
                logger.debug(f"Item {item_id} already in queue, skipping")
                return False
            
            # Check queue size limit
            if len(self._queue) >= self.config.max_size:
                logger.warning("Queue at maximum size, dropping lowest priority item")
                self._dequeue_lowest_priority()
            
            # Calculate effective priority (lower number = higher priority)
            priority_map = {
                PriorityLevel.LOW: 3,
                PriorityLevel.MEDIUM: 2,
                PriorityLevel.HIGH: 1,
                PriorityLevel.CRITICAL: 0
            }
            priority_value = priority_map[priority]
            
            # Apply aging if enabled
            if self.config.enable_aging and delay_seconds > 0:
                # Reduce priority value (increase priority) for delayed items
                priority_value = max(0, priority_value - int(delay_seconds / 3600 * self.config.aging_factor))
            
            scheduled_time = datetime.now() + timedelta(seconds=delay_seconds) if delay_seconds > 0 else None
            
            item = QueuedItem(
                id=item_id,
                data=data,
                priority=priority,
                priority_value=priority_value,
                scheduled_for=scheduled_time,
                metadata=metadata or {}
            )
            
            # Add to queue and map
            heapq.heappush(self._queue, (priority_value, time.time(), item))
            self._item_map[item_id] = item
            
            self._stats['total_enqueued'] += 1
            self._stats['by_priority'][priority] += 1
            
            logger.debug(f"Enqueued item {item_id} with priority {priority.name}")
            return True

    def dequeue(self, timeout: Optional[float] = None) -> Optional[QueuedItem]:
        """
        Extrae el siguiente elemento de mayor prioridad de la cola.

        Args:
            timeout: Tiempo máximo de espera en segundos

        Returns:
            QueuedItem o None si timeout/cola vacía
        """
        start_time = time.time()
        
        while True:
            with self._lock:
                # Clean up expired items first
                self._cleanup_expired()
                
                if not self._queue:
                    if timeout is not None:
                        elapsed = time.time() - start_time
                        if elapsed >= timeout:
                            return None
                        # Wait a bit and try again
                        time.sleep(0.1)
                        continue
                    return None
                
                # Get the highest priority item
                priority_value, enqueue_time, item = heapq.heappop(self._queue)
                
                # Check if it's still valid (might have been cancelled/updated)
                if item.id not in self._item_map:
                    continue  # Item was removed, try next
                
                # Remove from map
                del self._item_map[item.id]
                
                # Check if it's time to process this item
                if item.scheduled_for and datetime.now() < item.scheduled_for:
                    # Not time yet, put it back
                    wait_time = (item.scheduled_for - datetime.now()).total_seconds()
                    if timeout is not None:
                        elapsed = time.time() - start_time
                        if elapsed + wait_time > timeout:
                            # Put it back and return None due to timeout
                            heapq.heappush(self._queue, (priority_value, enqueue_time, item))
                            self._item_map[item.id] = item
                            return None
                    # Sleep and retry later
                    time.sleep(min(wait_time, 1.0))
                    continue
                
                # Item is ready to process
                wait_time = time.time() - enqueue_time
                self._wait_times.append(wait_time)
                # Keep only last 100 wait times for averaging
                if len(self._wait_times) > 100:
                    self._wait_times = self._wait_times[-100:]
                
                self._stats['total_dequeued'] += 1
                self._update_avg_wait_time()
                
                logger.debug(f"Dequeued item {item.id} (waited {wait_time:.2f}s)")
                return item
            
            # Small sleep to prevent busy waiting when timeout is None
            if timeout is None:
                time.sleep(0.01)

    def _cleanup_expired(self) -> None:
        """Elimina elementos expirados de la cola."""
        # Implementation would check for expired items based on some criteria
        pass

    def _dequeue_lowest_priority(self) -> None:
        """Elimina el elemento de menor prioridad para hacer espacio."""
        if not self._queue:
            return
        
        # Find item with lowest priority (highest priority_value)
        lowest_priority_idx = 0
        lowest_priority_value = self._queue[0][0]
        
        for i, (priority_value, _, item) in enumerate(self._queue):
            if priority_value > lowest_priority_value:
                lowest_priority_value = priority_value
                lowest_priority_idx = i
        
        # Remove the item
        _, _, item = self._queue.pop(lowest_priority_idx)
        heapq.heapify(self._queue)  # Re-heapify after arbitrary removal
        
        if item.id in self._item_map:
            del self._item_map[item.id]
        
        logger.debug(f"Dropped lowest priority item {item.id}")

    def _update_avg_wait_time(self) -> None:
        """Actualiza el tiempo promedio de espera."""
        if self._wait_times:
            self._stats['avg_wait_time'] = sum(self._wait_times) / len(self._wait_times)

    def peek(self) -> Optional[QueuedItem]:
        """Mira el próximo elemento sin sacarlo de la cola."""
        with self._lock:
            self._cleanup_expired()
            if not self._queue:
                return None
            _, _, item = self._queue[0]
            # Verify it's still valid
            if item.id in self._item_map:
                return item
        return None

    def remove_item(self, item_id: str) -> bool:
        """Remueve un elemento específico de la cola."""
        with self._lock:
            if item_id not in self._item_map:
                return False
            
            # Mark as removed (will be filtered out when dequeued)
            del self._item_map[item_id]
            # Note: Item stays in heap until dequeued, but will be ignored
            logger.debug(f"Removed item {item_id} from queue")
            return True

    def get_queue_size(self) -> int:
        """Obtiene el tamaño actual de la cola."""
        with self._lock:
            return len(self._item_map)

    def is_empty(self) -> bool:
        """Verifica si la cola está vacía."""
        with self._lock:
            self._cleanup_expired()
            return len(self._item_map) == 0

    def get_stats(self) -> Dict:
        """Obtiene estadísticas de la cola."""
        with self._lock:
            return {
                **self._stats,
                'current_size': self.get_queue_size(),
                'is_empty': self.is_empty()
            }

    def reset(self) -> None:
        """Resetea la cola."""
        with self._lock:
            self._queue.clear()
            self._item_map.clear()
            self._stats = {
                'total_enqueued': 0,
                'total_dequeued': 0,
                'by_priority': {level: 0 for level in PriorityLevel},
                'avg_wait_time': 0.0
            }
            self._wait_times.clear()
            logger.info("Priority queue reset")


def create_priority_queue(config: Optional[QueueConfig] = None) -> PriorityQueue:
    """Factory function para crear PriorityQueue."""
    return PriorityQueue(config=config)