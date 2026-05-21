"""
Thread Isolator Module for KDP_MASTER Surveillance
Executes surveillance operations in isolated processes/threads.
"""

import multiprocessing
import threading
import queue
import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Optional, Callable, Dict
import traceback


class ProcessStatus(Enum):
    """Status of the isolated process/thread."""
    STOPPED = "stopped"
    RUNNING = "running"
    ERROR = "error"
    TIMEOUT = "timeout"


@dataclass
class ProcessMessage:
    """Message passed between processes."""
    id: str
    command: str
    data: Any
    timestamp: float = field(default_factory=time.time)
    reply_to: Optional[str] = None


@dataclass
class ProcessConfig:
    """Configuration for process isolation."""
    use_processes: bool = True  # Use multiprocessing vs threading
    max_queue_size: int = 1000
    timeout: float = 30.0
    restart_on_error: bool = True
    max_restarts: int = 3


class ThreadIsolator:
    """Isolates surveillance operations in separate processes or threads."""

    def __init__(self, config: Optional[ProcessConfig] = None):
        self.config = config or ProcessConfig()
        self._process: Optional[multiprocessing.Process] = None
        self._thread: Optional[threading.Thread] = None
        self._input_queue: Optional[multiprocessing.Queue] = None
        self._output_queue: Optional[multiprocessing.Queue] = None
        self._status = ProcessStatus.STOPPED
        self._restart_count = 0
        self._handlers: Dict[str, Callable] = {}
        self._lock = threading.Lock()

    def register_handler(self, command: str, handler: Callable[[Any], Any]):
        """Register a handler function for a command."""
        self._handlers[command] = handler

    def start(self):
        """Start the isolated process/thread."""
        with self._lock:
            if self._status == ProcessStatus.RUNNING:
                return
            
            self._input_queue = multiprocessing.Queue(maxsize=self.config.max_queue_size)
            self._output_queue = multiprocessing.Queue(maxsize=self.config.max_queue_size)
            
            if self.config.use_processes:
                self._process = multiprocessing.Process(
                    target=self._process_loop,
                    args=(self._input_queue, self._output_queue, self._handlers.copy()),
                    daemon=True
                )
                self._process.start()
            else:
                self._thread = threading.Thread(
                    target=self._thread_loop,
                    args=(self._input_queue, self._output_queue, self._handlers.copy()),
                    daemon=True
                )
                self._thread.start()
            
            self._status = ProcessStatus.RUNNING
            self._restart_count = 0

    def stop(self):
        """Stop the isolated process/thread."""
        with self._lock:
            if self._status != ProcessStatus.RUNNING:
                return
            
            # Send stop command
            if self._input_queue:
                try:
                    self._input_queue.put(ProcessMessage(id="stop", command="stop", data=None), timeout=1.0)
                except:
                    pass
            
            # Wait for termination
            if self.config.use_processes and self._process:
                self._process.join(timeout=self.config.timeout)
                if self._process.is_alive():
                    self._process.terminate()
                    self._process.join(timeout=1.0)
            elif self._thread:
                self._thread.join(timeout=self.config.timeout)
            
            self._status = ProcessStatus.STOPPED
            self._process = None
            self._thread = None
            self._input_queue = None
            self._output_queue = None

    def send_command(self, command: str, data: Any = None, timeout: float = 5.0) -> Optional[Any]:
        """Send a command to the isolated process and wait for response."""
        if self._status != ProcessStatus.RUNNING:
            return None
            
        message_id = f"msg_{int(time.time()*1000)}"
        message = ProcessMessage(
            id=message_id,
            command=command,
            data=data,
            reply_to=message_id
        )
        
        try:
            self._input_queue.put(message, timeout=1.0)
            
            # Wait for response
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    response = self._output_queue.get(timeout=0.1)
                    if response.id == message_id:
                        return response.data
                except queue.Empty:
                    continue
                    
            return None  # Timeout
        except Exception:
            return None

    def _process_loop(self, input_queue: multiprocessing.Queue, 
                     output_queue: multiprocessing.Queue,
                     handlers: Dict[str, Callable]):
        """Main loop for isolated process."""
        while True:
            try:
                message = input_queue.get(timeout=1.0)
                
                if message.command == "stop":
                    break
                
                # Process the message
                try:
                    handler = handlers.get(message.command)
                    if handler:
                        result = handler(message.data)
                    else:
                        result = f"No handler for command: {message.command}"
                    
                    response = ProcessMessage(
                        id=message.id,
                        command="result",
                        data=result,
                        reply_to=message.reply_to
                    )
                    output_queue.put(response, timeout=1.0)
                    
                except Exception as e:
                    error_result = {
                        "error": str(e),
                        "traceback": traceback.format_exc()
                    }
                    response = ProcessMessage(
                        id=message.id,
                        command="error",
                        data=error_result,
                        reply_to=message.reply_to
                    )
                    output_queue.put(response, timeout=1.0)
                    
            except Exception:
                break

    def _thread_loop(self, input_queue: multiprocessing.Queue,
                    output_queue: multiprocessing.Queue,
                    handlers: Dict[str, Callable]):
        """Main loop for isolated thread."""
        while True:
            try:
                message = input_queue.get(timeout=1.0)
                
                if message.command == "stop":
                    break
                
                # Process the message
                try:
                    handler = handlers.get(message.command)
                    if handler:
                        result = handler(message.data)
                    else:
                        result = f"No handler for command: {message.command}"
                    
                    response = ProcessMessage(
                        id=message.id,
                        command="result",
                        data=result,
                        reply_to=message.reply_to
                    )
                    output_queue.put(response, timeout=1.0)
                    
                except Exception as e:
                    error_result = {
                        "error": str(e),
                        "traceback": traceback.format_exc()
                    }
                    response = ProcessMessage(
                        id=message.id,
                        command="error",
                        data=error_result,
                        reply_to=message.reply_to
                    )
                    output_queue.put(response, timeout=1.0)
                    
            except Exception:
                break

    def get_status(self) -> ProcessStatus:
        """Get current status of the isolator."""
        return self._status

    def is_running(self) -> bool:
        """Check if the isolator is currently running."""
        return self._status == ProcessStatus.RUNNING


def create_thread_isolator(config: Optional[ProcessConfig] = None) -> ThreadIsolator:
    """Factory function to create a thread isolator."""
    return ThreadIsolator(config)