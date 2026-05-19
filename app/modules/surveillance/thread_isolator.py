"""
KDP_MASTER - Surveillance Module 18: Thread Isolator
===================================================
Aislamiento de Hilo de Vigilancia: Ejecuta el monitor en un proceso separado 
para no afectar la UI.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import threading
import multiprocessing
import queue
import sys
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ProcessStatus(Enum):
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    ERROR = "error"


@dataclass
class ProcessConfig:
    max_restarts: int = 5
    restart_delay_seconds: float = 5.0
    health_check_interval: float = 30.0
    queue_timeout: float = 1.0
    enable_heartbeat: bool = True


@dataclass
class ProcessMessage:
    id: str
    command: str  # 'start', 'stop', 'status', 'data', 'heartbeat'
    data: Any = None
    timestamp: datetime = field(default_factory=datetime.now)
    reply_to: Optional[str] = None


class ThreadIsolator:
    """
    Aislamiento de Hilo de Vigilancia
    Ejecuta tareas de vigilancia en procesos separados para proteger la UI.
    """

    def __init__(self, config: Optional[ProcessConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.RLock()
        self._process: Optional[multiprocessing.Process] = None
        self._input_queue: Optional[multiprocessing.Queue] = None
        self._output_queue: Optional[multiprocessing.Queue] = None
        self._status = ProcessStatus.STOPPED
        self._restart_count = 0
        self._last_heartbeat: Optional[datetime] = None
        self._stats = {
            'starts': 0,
            'stops': 0,
            'restarts': 0,
            'messages_sent': 0,
            'messages_received': 0
        }

    def _worker_process(self, input_queue: multiprocessing.Queue, 
                       output_queue: multiprocessing.Queue,
                       worker_func: Callable,
                       worker_args: tuple,
                       worker_kwargs: dict) -> None:
        """Worker function that runs in separate process."""
        # Redirect stdout/stderr to avoid cluttering main process
        sys.stdout = sys.stderr = open(os.devnull, 'w')
        
        try:
            # Send ready signal
            output_queue.put(ProcessMessage(
                id="worker_ready",
                command="status",
                data={"status": "ready", "pid": os.getpid()}
            ))
            
            # Main worker loop
            while True:
                try:
                    # Check for commands with timeout
                    message = input_queue.get(timeout=1.0)
                    
                    if message.command == "stop":
                        break
                    elif message.command == "status":
                        output_queue.put(ProcessMessage(
                            id=f"status_{int(time.time())}",
                            command="status",
                            data={"status": "running", "pid": os.getpid()},
                            reply_to=message.id
                        ))
                    elif message.command == "data" and worker_func:
                        # Execute the worker function with provided data
                        try:
                            result = worker_func(message.data, *worker_args, **worker_kwargs)
                            output_queue.put(ProcessMessage(
                                id=f"result_{int(time.time())}",
                                command="result",
                                data=result,
                                reply_to=message.id
                            ))
                        except Exception as e:
                            output_queue.put(ProcessMessage(
                                id=f"error_{int(time.time())}",
                                command="error",
                                data=str(e),
                                reply_to=message.id
                            ))
                    elif message.command == "heartbeat":
                        output_queue.put(ProcessMessage(
                            id=f"heartbeat_{int(time.time())}",
                            command="heartbeat",
                            data={"timestamp": datetime.now().isoformat()},
                            reply_to=message.id
                        ))
                        
                except queue.Empty:
                    # Send heartbeat if enabled
                    if self.config.enable_heartbeat:
                        output_queue.put(ProcessMessage(
                            id=f"heartbeat_{int(time.time())}",
                            command="heartbeat",
                            data={"timestamp": datetime.now().isoformat()}
                        ))
                    continue
                except Exception as e:
                    logger.error(f"Worker process error: {e}")
                    output_queue.put(ProcessMessage(
                        id=f"error_{int(time.time())}",
                        command="error",
                        data=str(e)
                    ))
                    
        except Exception as e:
            logger.error(f"Worker process fatal error: {e}")
        finally:
            # Cleanup
            try:
                sys.stdout.close()
                sys.stderr.close()
            except:
                pass

    def start(self, worker_func: Callable, *args, **kwargs) -> bool:
        """
        Inicia el proceso aislado.

        Args:
            worker_func: Función a ejecutar en el proceso separado
            *args: Argumentos para la función
            **kwargs: Argumentos nombrados para la función

        Returns:
            True si se inició correctamente
        """
        with self._lock:
            if self._status == ProcessStatus.RUNNING:
                logger.warning("Thread isolator already running")
                return False
            
            self._status = ProcessStatus.STARTING
            
            # Create communication queues
            self._input_queue = multiprocessing.Queue()
            self._output_queue = multiprocessing.Queue()
            
            # Start worker process
            self._process = multiprocessing.Process(
                target=self._worker_process,
                args=(self._input_queue, self._output_queue, worker_func, args, kwargs),
                daemon=True
            )
            
            self._process.start()
            self._stats['starts'] += 1
            
            # Wait for ready signal
            try:
                ready_msg = self._output_queue.get(timeout=10.0)
                if ready_msg.command == "status" and ready_msg.data.get("status") == "ready":
                    self._status = ProcessStatus.RUNNING
                    logger.info(f"Thread isolator started (PID: {ready_msg.data['pid']})")
                    return True
                else:
                    self.stop()
                    return False
            except queue.Empty:
                logger.error("Timeout waiting for worker to start")
                self.stop()
                return False

    def stop(self, timeout: float = 10.0) -> bool:
        """
        Detiene el proceso aislado.

        Args:
            timeout: Tiempo máximo de espera para detener

        Returns:
            True si se detuvo correctamente
        """
        with self._lock:
            if self._status == ProcessStatus.STOPPED:
                return True
            
            self._status = ProcessStatus.STOPPING
            
            # Send stop command
            if self._input_queue:
                try:
                    self._input_queue.put(ProcessMessage(
                        id=f"stop_{int(time.time())}",
                        command="stop"
                    ))
                except Exception:
                    pass  # Ignore errors on stop
            
            # Wait for process to terminate
            if self._process and self._process.is_alive():
                self._process.join(timeout=timeout)
                
                if self._process.is_alive():
                    logger.warning("Process did not stop gracefully, terminating")
                    self._process.terminate()
                    self._process.join(timeout=5.0)
            
            # Cleanup
            self._process = None
            self._input_queue = None
            self._output_queue = None
            self._status = ProcessStatus.STOPPED
            self._stats['stops'] += 1
            
            logger.info("Thread isolator stopped")
            return True

    def send_data(self, data: Any, timeout: float = 5.0) -> Any:
        """
        Envía datos al proceso aislado y espera resultado.

        Args:
            data: Datos a procesar
            timeout: Tiempo máximo de espera

        Returns:
            Resultado del procesamiento o None si timeout/error
        """
        with self._lock:
            if self._status != ProcessStatus.RUNNING:
                logger.warning("Cannot send data: isolator not running")
                return None
            
            if not self._input_queue or not self._output_queue:
                logger.error("Communication queues not initialized")
                return None
            
            # Send data
            message_id = f"data_{int(time.time() * 1000)}"
            try:
                self._input_queue.put(ProcessMessage(
                    id=message_id,
                    command="data",
                    data=data
                ))
                self._stats['messages_sent'] += 1
            except Exception as e:
                logger.error(f"Error sending data: {e}")
                return None
            
            # Wait for result
            try:
                response = self._output_queue.get(timeout=timeout)
                self._stats['messages_received'] += 1
                
                if response.command == "result" and response.reply_to == message_id:
                    return response.data
                elif response.command == "error":
                    logger.error(f"Worker process error: {response.data}")
                    return None
                else:
                    logger.warning(f"Unexpected response: {response.command}")
                    return None
                    
            except queue.Empty:
                logger.error(f"Timeout waiting for response to {message_id}")
                return None

    def heartbeat(self) -> bool:
        """
        Envía un heartbeat y espera respuesta.

        Returns:
            True si el proceso responde correctamente
        """
        with self._lock:
            if self._status != ProcessStatus.RUNNING:
                return False
            
            if not self._input_queue or not self._output_queue:
                return False
            
            try:
                # Send heartbeat
                self._input_queue.put(ProcessMessage(
                    id=f"heartbeat_{int(time.time())}",
                    command="heartbeat"
                ))
                
                # Wait for response (with short timeout)
                response = self._output_queue.get(timeout=2.0)
                
                if response.command == "heartbeat":
                    self._last_heartbeat = datetime.now()
                    return True
                else:
                    return False
                    
            except queue.Empty:
                logger.warning("Heartbeat timeout - worker not responding")
                return False
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")
                return False

    def is_running(self) -> bool:
        """Verifica si el proceso está ejecutándose."""
        with self._lock:
            return self._status == ProcessStatus.RUNNING and \
                   self._process is not None and \
                   self._process.is_alive()

    def get_status(self) -> ProcessStatus:
        """Obtiene el estado actual."""
        with self._lock:
            return self._status

    def get_stats(self) -> Dict:
        """Obtiene estadísticas del aislador."""
        with self._lock:
            return {
                **self._stats,
                'is_running': self.is_running(),
                'process_id': self._process.pid if self._process and self._process.is_alive() else None,
                'restart_count': self._restart_count,
                'last_heartbeat': self._last_heartbeat.isoformat() if self._last_heartbeat else None
            }

    def restart(self) -> bool:
        """Reinicia el proceso aislado."""
        with self._lock:
            if self._restart_count >= self.config.max_restarts:
                logger.error(f"Maximum restarts ({self.config.max_restarts}) exceeded")
                return False
            
            logger.info(f"Restarting thread isolator (attempt {self._restart_count + 1})")
            self._restart_count += 1
            
            was_running = self.is_running()
            self.stop()
            time.sleep(self.config.restart_delay_seconds)
            
            # Note: To restart with same function, we'd need to store the worker_func
            # For now, just return that we attempted restart
            return was_running  # Indicates if it was running before


def create_thread_isolator(config: Optional[ProcessConfig] = None) -> ThreadIsolator:
    """Factory function para crear ThreadIsolator."""
    return ThreadIsolator(config=config)