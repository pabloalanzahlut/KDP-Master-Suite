"""
KDP_MASTER - Surveillance Module 13: Async Buffer
==================================================
Buffer de Peticiones Asíncrono: Cola peticiones de red para procesarlas 
sin bloquear el hilo principal.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import threading
import queue
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class RequestStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class RequestItem:
    id: str
    func: Callable
    args: tuple = field(default_factory=tuple)
    kwargs: dict = field(default_factory=dict)
    priority: int = 0  # Lower number = higher priority
    created_at: datetime = field(default_factory=datetime.now)
    timeout: float = 30.0
    callback: Optional[Callable] = None
    status: RequestStatus = RequestStatus.PENDING
    result: Any = None
    error: Optional[str] = None


@dataclass
class BufferConfig:
    max_size: int = 1000
    num_workers: int = 4
    worker_timeout: float = 5.0
    enable_prioritization: bool = True
    duplicate_detection: bool = True
    max_retries: int = 3


class AsyncBuffer:
    """
    Buffer de Peticiones Asíncrono
    Cola peticiones de red para procesarlas sin bloquear el hilo principal.
    """

    DEFAULT_CONFIG = BufferConfig()

    def __init__(self, config: Optional[BufferConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.RLock()
        self._queue = queue.PriorityQueue() if self.config.enable_prioritization else queue.Queue()
        self._workers: List[threading.Thread] = []
        self._results: Dict[str, RequestItem] = {}
        self._stop_event = threading.Event()
        self._is_running = False
        self._stats = {
            'total_requests': 0,
            'completed_requests': 0,
            'failed_requests': 0,
            'cancelled_requests': 0,
            'avg_wait_time': 0.0,
            'avg_process_time': 0.0
        }
        self._duplicate_cache: set = set() if self.config.duplicate_detection else None

    def submit_request(self, func: Callable, *args, 
                       priority: int = 0,
                       timeout: float = 30.0,
                       callback: Optional[Callable] = None,
                       request_id: Optional[str] = None,
                       **kwargs) -> str:
        """
        Envía una petición para procesamiento asíncrono.

        Args:
            func: Función a ejecutar
            *args: Argumentos posicionales
            priority: Prioridad (0 = más alta)
            timeout: Timeout en segundos
            callback: Función de callback al completar
            request_id: ID único (generado si no se proporciona)
            **kwargs: Argumentos nombrados

        Returns:
            ID de la petición
        """
        if not request_id:
            request_id = f"req_{int(time.time() * 1000000)}_{threading.get_ident()}"
        
        # Check for duplicates if enabled
        if self.config.duplicate_detection and self._duplicate_cache is not None:
            # Create a simple hash of the request for duplicate detection
            request_hash = hash((func.__name__, args, tuple(sorted(kwargs.items()))))
            if request_hash in self._duplicate_cache:
                logger.debug(f"Duplicate request detected: {request_id}")
                return request_id  # Return ID but don't add to queue
            self._duplicate_cache.add(request_hash)
            # Limit cache size
            if len(self._duplicate_cache) > 10000:
                # Clear half when too large
                items = list(self._duplicate_cache)
                self._duplicate_cache.clear()
                self._duplicate_cache.update(items[len(items)//2:])

        request = RequestItem(
            id=request_id,
            func=func,
            args=args,
            kwargs=kwargs,
            priority=priority,
            timeout=timeout,
            callback=callback
        )

        with self._lock:
            self._stats['total_requests'] += 1
            if self.config.enable_prioritization:
                self._queue.put((priority, time.time(), request))
            else:
                self._queue.put(request)
        
        logger.debug(f"Request submitted: {request_id}")
        return request_id

    def get_result(self, request_id: str, timeout: Optional[float] = None) -> Any:
        """
        Obtiene el resultado de una petición.

        Args:
            request_id: ID de la petición
            timeout: Tiempo máximo de espera

        Returns:
            Resultado de la petición o None si timeout/error
        """
        start_time = time.time()
        while True:
            with self._lock:
                if request_id in self._results:
                    item = self._results[request_id]
                    if item.status == RequestStatus.COMPLETED:
                        return item.result
                    elif item.status == RequestStatus.FAILED:
                        raise Exception(item.error or "Request failed")
                    elif item.status == RequestStatus.CANCELLED:
                        raise Exception("Request cancelled")
            
            if timeout and (time.time() - start_time) > timeout:
                raise TimeoutError(f"Timeout waiting for request {request_id}")
            
            time.sleep(0.01)  # Small sleep to avoid busy waiting

    def start_workers(self) -> None:
        """Inicia los workers para procesar la cola."""
        with self._lock:
            if self._is_running:
                logger.warning("AsyncBuffer workers already running")
                return
            
            self._is_running = True
            self._stop_event.clear()
            
            for i in range(self.config.num_workers):
                worker = threading.Thread(
                    target=self._worker_loop,
                    args=(i,),
                    daemon=True
                )
                worker.start()
                self._workers.append(worker)
            
            logger.info(f"Started {self.config.num_workers} async buffer workers")

    def stop_workers(self, wait: bool = True) -> None:
        """Detiene los workers."""
        with self._lock:
            if not self._is_running:
                return
            
            self._is_running = False
            self._stop_event.set()
        
        if wait:
            for worker in self._workers:
                worker.join(timeout=self.config.worker_timeout)
        
        self._workers.clear()
        logger.info("AsyncBuffer workers stopped")

    def _worker_loop(self, worker_id: int) -> None:
        """Loop principal de un worker."""
        logger.debug(f"Worker {worker_id} started")
        
        while not self._stop_event.is_set():
            try:
                # Get request from queue with timeout
                try:
                    if self.config.enable_prioritization:
                        _, _, request = self._queue.get(timeout=1.0)
                    else:
                        request = self._queue.get(timeout=1.0)
                except queue.Empty:
                    continue
                
                # Process the request
                self._process_request(request, worker_id)
                
                # Mark task as done
                self._queue.task_done()
                
            except Exception as e:
                logger.error(f"Worker {worker_id} error: {e}")
        
        logger.debug(f"Worker {worker_id} stopped")

    def _process_request(self, request: RequestItem, worker_id: int) -> None:
        """Procesa una petición individual."""
        start_time = time.time()
        wait_time = start_time - request.created_at.timestamp()
        
        request.status = RequestStatus.PROCESSING
        logger.debug(f"Worker {worker_id} processing request {request.id}")
        
        try:
            # Execute with timeout
            result = self._execute_with_timeout(request.func, request.timeout, 
                                              request.args, request.kwargs)
            
            request.result = result
            request.status = RequestStatus.COMPLETED
            
            process_time = time.time() - start_time
            self._update_stats(wait_time, process_time, success=True)
            
            logger.debug(f"Worker {worker_id} completed request {request.id} in {process_time:.2f}s")
            
        except Exception as e:
            request.error = str(e)
            request.status = RequestStatus.FAILED
            
            process_time = time.time() - start_time
            self._update_stats(wait_time, process_time, success=False)
            
            logger.warning(f"Worker {worker_id} failed request {request.id}: {e}")
        
        finally:
            # Store result for retrieval
            with self._lock:
                self._results[request.id] = request
                
                # Call callback if provided
                if request.callback:
                    try:
                        request.callback(request)
                    except Exception as e:
                        logger.error(f"Error in request callback: {e}")

    def _execute_with_timeout(self, func: Callable, timeout: float, 
                             args: tuple, kwargs: dict) -> Any:
        """Ejecuta una función con timeout."""
        result = [None]
        exception = [None]
        
        def target():
            try:
                result[0] = func(*args, **kwargs)
            except Exception as e:
                exception[0] = e
        
        thread = threading.Thread(target=target)
        thread.daemon = True
        thread.start()
        thread.join(timeout=timeout)
        
        if thread.is_alive():
            # Thread is still running - timeout occurred
            raise TimeoutError(f"Function execution timed out after {timeout}s")
        
        if exception[0]:
            raise exception[0]
        
        return result[0]

    def _update_stats(self, wait_time: float, process_time: float, success: bool) -> None:
        """Actualiza estadísticas."""
        with self._lock:
            if success:
                self._stats['completed_requests'] += 1
            else:
                self._stats['failed_requests'] += 1
            
            # Update running averages
            total = self._stats['completed_requests'] + self._stats['failed_requests']
            if total > 0:
                self._stats['avg_wait_time'] = (
                    (self._stats['avg_wait_time'] * (total - 1) + wait_time) / total
                )
                self._stats['avg_process_time'] = (
                    (self._stats['avg_process_time'] * (total - 1) + process_time) / total
                )

    def cancel_request(self, request_id: str) -> bool:
        """Cancela una petición pendiente."""
        with self._lock:
            if request_id in self._results:
                item = self._results[request_id]
                if item.status == RequestStatus.PENDING:
                    item.status = RequestStatus.CANCELLED
                    self._stats['cancelled_requests'] += 1
                    return True
            # Also check if it's in the queue (more complex, simplified for now)
        return False

    def get_queue_size(self) -> int:
        """Obtiene el tamaño actual de la cola."""
        with self._lock:
            return self._queue.qsize()

    def get_stats(self) -> Dict:
        """Obtiene estadísticas del buffer."""
        with self._lock:
            return {
                **self._stats,
                'queue_size': self.get_queue_size(),
                'is_running': self._is_running,
                'worker_count': len(self._workers)
            }

    def clear_completed(self, max_age_hours: float = 24) -> int:
        """Limpia resultados completados antiguos."""
        cutoff = datetime.now() - timedelta(hours=max_age_hours)
        removed = 0
        
        with self._lock:
            to_remove = []
            for req_id, item in self._results.items():
                if (item.status in [RequestStatus.COMPLETED, RequestStatus.FAILED, RequestStatus.CANCELLED] 
                    and item.created_at < cutoff):
                    to_remove.append(req_id)
            
            for req_id in to_remove:
                del self._results[req_id]
                removed += 1
        
        return removed


def create_async_buffer(config: Optional[BufferConfig] = None) -> AsyncBuffer:
    """Factory function para crear AsyncBuffer."""
    return AsyncBuffer(config=config)