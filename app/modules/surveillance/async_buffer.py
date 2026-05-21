"""
Async Buffer Module for KDP_MASTER Surveillance
Manages asynchronous request queuing and processing.
"""

import queue
import threading
import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, Callable
from datetime import datetime


class RequestStatus(Enum):
    """Status of a request in the buffer."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass
class RequestItem:
    """Item to be processed in the async buffer."""
    id: str
    data: Any
    priority: int = 0
    timestamp: float = field(default_factory=time.time)
    callback: Optional[Callable] = None
    timeout: float = 30.0


@dataclass
class BufferConfig:
    """Configuration for async buffer."""
    max_size: int = 1000
    num_workers: int = 4
    worker_timeout: float = 30.0
    retry_attempts: int = 3


class AsyncBuffer:
    """Asynchronous buffer for processing requests."""

    def __init__(self, config: Optional[BufferConfig] = None):
        self.config = config or BufferConfig()
        self._queue = queue.PriorityQueue(maxsize=self.config.max_size)
        self._workers = []
        self._running = False
        self._results: Dict[str, Any] = {}
        self._lock = threading.Lock()

    def start(self):
        """Start the worker threads."""
        if self._running:
            return
        self._running = True
        for i in range(self.config.num_workers):
            worker = threading.Thread(target=self._worker_loop, args=(i,))
            worker.daemon = True
            worker.start()
            self._workers.append(worker)

    def stop(self):
        """Stop the worker threads."""
        self._running = False
        for worker in self._workers:
            worker.join(timeout=1.0)
        self._workers.clear()

    def add_request(self, request: RequestItem) -> bool:
        """Add a request to the buffer."""
        try:
            # Lower priority number = higher priority
            self._queue.put((request.priority, request.timestamp, request), block=False)
            return True
        except queue.Full:
            return False

    def get_result(self, request_id: str, timeout: float = 5.0) -> Optional[Any]:
        """Get result for a request by ID."""
        start_time = time.time()
        while time.time() - start_time < timeout:
            with self._lock:
                if request_id in self._results:
                    return self._results.pop(request_id)
            time.sleep(0.1)
        return None

    def _worker_loop(self, worker_id: int):
        """Main loop for worker threads."""
        while self._running:
            try:
                priority, timestamp, request = self._queue.get(timeout=1.0)
                if not self._running:
                    break
                
                # Process the request
                try:
                    if request.callback:
                        result = request.callback(request.data)
                    else:
                        result = f"Processed request {request.id}"
                    
                    with self._lock:
                        self._results[request.id] = result
                        
                except Exception as e:
                    with self._lock:
                        self._results[request.id] = f"Error processing request {request.id}: {str(e)}"
                
                self._queue.task_done()
                
            except queue.Empty:
                continue
            except Exception:
                continue


def create_async_buffer(config: Optional[BufferConfig] = None) -> AsyncBuffer:
    """Factory function to create an async buffer."""
    return AsyncBuffer(config)