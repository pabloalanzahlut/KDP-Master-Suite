"""
Pause Control - FFmpeg Signal Manager
=====================================
Módulo P4: Gestor de señales para subprocesos FFmpeg.
Envía señales de terminación controlada a procesos de conversión de video.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import os
import signal
import subprocess
import logging
import time
import threading
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class ProcessState(Enum):
    """Estados posibles de un proceso FFmpeg."""
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class FFmpegProcess:
    """Representa un proceso FFmpeg gestionado."""
    pid: int
    process_name: str
    input_file: str
    output_file: str
    start_time: float
    state: ProcessState = ProcessState.RUNNING
    progress: float = 0.0
    exit_code: Optional[int] = None
    error_message: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


class FFmpegSignalManager:
    """
    Gestor de señales para procesos FFmpeg.
    Asegura terminación limpia de procesos de conversión de video.
    """
    
    def __init__(self):
        self._managed_processes: Dict[int, FFmpegProcess] = {}
        self._lock = threading.RLock()
        self._cleanup_callbacks: List[callable] = []
        self._graceful_timeout = 10.0  # segundos para cierre graceful
        self._force_kill_timeout = 5.0  # segundos adicionales para kill forzado
        
    def register_process(self, pid: int, process_name: str, 
                        input_file: str, output_file: str) -> FFmpegProcess:
        """
        Registra un proceso FFmpeg para gestión.
        
        Args:
            pid: PID del proceso
            process_name: Nombre descriptivo del proceso
            input_file: Archivo de entrada
            output_file: Archivo de salida
            
        Returns:
            FFmpegProcess creado
        """
        with self._lock:
            ffmpeg_proc = FFmpegProcess(
                pid=pid,
                process_name=process_name,
                input_file=input_file,
                output_file=output_file,
                start_time=time.time(),
                state=ProcessState.RUNNING
            )
            self._managed_processes[pid] = ffmpeg_proc
            logger.info(f"Proceso FFmpeg registrado: PID={pid}, name={process_name}")
            return ffmpeg_proc
    
    def unregister_process(self, pid: int) -> bool:
        """
        Desregistra un proceso (cuando termina naturalmente).
        
        Args:
            pid: PID del proceso
            
        Returns:
            True si se desregistró correctamente
        """
        with self._lock:
            if pid in self._managed_processes:
                del self._managed_processes[pid]
                logger.debug(f"Proceso desregistrado: PID={pid}")
                return True
            return False
    
    def terminate_process(self, pid: int, graceful: bool = True) -> Tuple[bool, str]:
        """
        Termina un proceso FFmpeg de forma controlada.
        
        Args:
            pid: PID del proceso a terminar
            graceful: Si True, intenta SIGTERM primero; si False, usa SIGKILL inmediatamente
            
        Returns:
            (éxito, mensaje)
        """
        with self._lock:
            if pid not in self._managed_processes:
                return False, f"Proceso {pid} no está siendo gestionado"
            
            ffmpeg_proc = self._managed_processes[pid]
            ffmpeg_proc.state = ProcessState.STOPPING
            
            logger.info(f"Iniciando terminación de proceso {pid}: graceful={graceful}")
            
            try:
                # Verificar si el proceso existe
                try:
                    proc = subprocess.Popen([], pid=pid)
                except:
                    pass
                
                if graceful:
                    # Enviar SIGTERM para cierre graceful
                    try:
                        os.kill(pid, signal.SIGTERM)
                        logger.debug(f"SIGTERM enviado a PID {pid}")
                        
                        # Esperar a que termine (con timeout)
                        start_wait = time.time()
                        while time.time() - start_wait < self._graceful_timeout:
                            try:
                                os.kill(pid, 0)  # Verificar si sigue vivo
                                time.sleep(0.1)
                            except OSError:
                                # Proceso terminó
                                ffmpeg_proc.state = ProcessState.STOPPED
                                self._execute_cleanup_callbacks(pid)
                                return True, "Proceso terminado gracefully"
                        
                        # Si llegamos aquí, el proceso no terminó a tiempo
                        logger.warning(f"Proceso {pid} no terminó con SIGTERM, forzando...")
                        
                    except OSError as e:
                        if "No such process" in str(e):
                            ffmpeg_proc.state = ProcessState.STOPPED
                            return True, "Proceso ya había terminado"
                
                # Cierre forzado con SIGKILL
                try:
                    os.kill(pid, signal.SIGKILL)
                    logger.warning(f"SIGKILL enviado a PID {pid}")
                    ffmpeg_proc.state = ProcessState.STOPPED
                    self._execute_cleanup_callbacks(pid)
                    return True, "Proceso terminado forzadamente"
                except OSError as e:
                    if "No such process" in str(e):
                        ffmpeg_proc.state = ProcessState.STOPPED
                        return True, "Proceso ya había terminado"
                    return False, f"Error en SIGKILL: {e}"
                    
            except Exception as e:
                ffmpeg_proc.state = ProcessState.FAILED
                ffmpeg_proc.error_message = str(e)
                logger.error(f"Error terminate_process({pid}): {e}")
                return False, str(e)
    
    def terminate_all(self, graceful: bool = True) -> Dict[int, Tuple[bool, str]]:
        """
        Termina todos los procesos FFmpeg gestionados.
        
        Args:
            graceful: Si True, intenta cierre graceful primero
            
        Returns:
            Diccionario de PID -> (éxito, mensaje)
        """
        with self._lock:
            results = {}
            pids = list(self._managed_processes.keys())
            
            for pid in pids:
                success, msg = self.terminate_process(pid, graceful)
                results[pid] = (success, msg)
            
            return results
    
    def get_process_info(self, pid: int) -> Optional[FFmpegProcess]:
        """Obtiene información de un proceso."""
        return self._managed_processes.get(pid)
    
    def get_all_processes(self) -> Dict[int, FFmpegProcess]:
        """Obtiene todos los procesos gestionados."""
        return self._managed_processes.copy()
    
    def get_running_count(self) -> int:
        """Obtiene el número de procesos en ejecución."""
        with self._lock:
            return sum(1 for p in self._managed_processes.values() 
                      if p.state == ProcessState.RUNNING)
    
    def register_cleanup_callback(self, callback: callable) -> None:
        """Registra un callback para ejecutar después de terminate."""
        self._cleanup_callbacks.append(callback)
    
    def _execute_cleanup_callbacks(self, pid: int):
        """Ejecuta los callbacks de cleanup."""
        for callback in self._cleanup_callbacks:
            try:
                callback(pid)
            except Exception as e:
                logger.error(f"Error en cleanup callback para PID {pid}: {e}")
    
    def is_process_running(self, pid: int) -> bool:
        """Verifica si un proceso está corriendo."""
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    
    def wait_for_completion(self, pid: int, timeout: float = 60.0) -> Tuple[bool, Optional[int]]:
        """
        Espera a que un proceso заверorne naturalmente.
        
        Args:
            pid: PID del proceso
            timeout: Tiempo máximo de espera en segundos
            
        Returns:
            (completó, código de salida)
        """
        try:
            start_time = time.time()
            while time.time() - start_time < timeout:
                if not self.is_process_running(pid):
                    if pid in self._managed_processes:
                        proc = self._managed_processes[pid]
                        proc.state = ProcessState.COMPLETED
                    return True, None
                time.sleep(0.5)
            
            # Timeout alcanzado
            return False, None
            
        except Exception as e:
            logger.error(f"Error esperando completado de PID {pid}: {e}")
            return False, None
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas de procesos gestionados."""
        with self._lock:
            stats = {
                "total": len(self._managed_processes),
                "running": 0,
                "stopping": 0,
                "stopped": 0,
                "completed": 0,
                "failed": 0
            }
            
            for proc in self._managed_processes.values():
                stats[proc.state.value] += 1
            
            return stats


_global_manager: Optional[FFmpegSignalManager] = None


def get_ffmpeg_signal_manager() -> FFmpegSignalManager:
    """Obtiene la instancia global del gestor de señales FFmpeg."""
    global _global_manager
    if _global_manager is None:
        _global_manager = FFmpegSignalManager()
    return _global_manager


def reset_ffmpeg_signal_manager() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_manager
    _global_manager = None