"""
Pause Control - Temporary File Integrity Monitor
================================================
Módulo P7: Monitor de integridad de archivos temporales.
Verifica que los archivos .part no sean modificados por otros procesos mientras están en pausa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import os
import hashlib
import logging
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class FileStatus(Enum):
    """Estado de integridad de un archivo."""
    INTACT = "intact"
    MODIFIED = "modified"
    DELETED = "deleted"
    CORRUPTED = "corrupted"
    UNKNOWN = "unknown"


@dataclass
class FileIntegrityRecord:
    """Registro de integridad de un archivo."""
    file_path: str
    file_size: int
    file_hash: str
    last_check_time: float
    status: FileStatus
    previous_hash: str
    modification_count: int = 0
    error_message: Optional[str] = None


class TempFileIntegrityMonitor:
    """
    Monitor de integridad de archivos temporales.
    Verifica que los archivos .part no sean corrompidos por otros procesos durante la pausa.
    """
    
    def __init__(self):
        self._monitored_files: Dict[str, FileIntegrityRecord] = {}
        self._lock = threading.RLock()
        self._check_interval = 5.0  # Segundos entre verificaciones
        self._running = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._on_integrity_error_callback: Optional[callable] = None
        
    def register_file(self, file_path: str) -> bool:
        """
        Registra un archivo temporal para monitoreo.
        
        Args:
            file_path: Ruta del archivo a monitorear
            
        Returns:
            True si se registró correctamente
        """
        with self._lock:
            path = Path(file_path)
            
            if not path.exists():
                logger.warning(f"Archivo no existe: {file_path}")
                return False
            
            # Calcular hash inicial
            try:
                file_hash = self._calculate_file_hash(file_path)
                file_size = path.stat().st_size
                
                record = FileIntegrityRecord(
                    file_path=file_path,
                    file_size=file_size,
                    file_hash=file_hash,
                    last_check_time=time.time(),
                    status=FileStatus.INTACT,
                    previous_hash=file_hash,
                    modification_count=0
                )
                
                self._monitored_files[file_path] = record
                logger.info(f"Archivo registrado para monitoreo: {file_path} ({file_size} bytes)")
                return True
                
            except Exception as e:
                logger.error(f"Error registrando archivo {file_path}: {e}")
                return False
    
    def unregister_file(self, file_path: str) -> bool:
        """
        Desregistra un archivo del monitoreo.
        
        Args:
            file_path: Ruta del archivo
            
        Returns:
            True si se desregistró correctamente
        """
        with self._lock:
            if file_path in self._monitored_files:
                del self._monitored_files[file_path]
                logger.debug(f"Archivo desregistrado del monitoreo: {file_path}")
                return True
            return False
    
    def check_file_integrity(self, file_path: str) -> Tuple[FileStatus, Optional[str]]:
        """
        Verifica la integridad de un archivo específico.
        
        Args:
            file_path: Ruta del archivo a verificar
            
        Returns:
            (status, mensaje)
        """
        with self._lock:
            if file_path not in self._monitored_files:
                return FileStatus.UNKNOWN, "Archivo no está siendo monitoreado"
            
            record = self._monitored_files[file_path]
            path = Path(file_path)
            
            try:
                # Verificar si el archivo existe
                if not path.exists():
                    record.status = FileStatus.DELETED
                    record.error_message = "Archivo eliminado"
                    return FileStatus.DELETED, "Archivo fue eliminado por otro proceso"
                
                # Verificar tamaño
                current_size = path.stat().st_size
                if current_size != record.file_size:
                    record.status = FileStatus.MODIFIED
                    record.modification_count += 1
                    record.previous_hash = record.file_hash
                    record.file_size = current_size
                    record.file_hash = self._calculate_file_hash(file_path)
                    record.last_check_time = time.time()
                    return FileStatus.MODIFIED, f"Tamaño modificado: {record.file_size} -> {current_size}"
                
                # Calcular hash actual
                current_hash = self._calculate_file_hash(file_path)
                
                if current_hash != record.file_hash:
                    record.status = FileStatus.MODIFIED
                    record.modification_count += 1
                    record.previous_hash = record.file_hash
                    record.file_hash = current_hash
                    record.last_check_time = time.time()
                    return FileStatus.MODIFIED, "Contenido modificado por otro proceso"
                
                # Archivo intacto
                record.status = FileStatus.INTACT
                record.last_check_time = time.time()
                return FileStatus.INTACT, "Archivo íntegro"
                
            except Exception as e:
                record.status = FileStatus.CORRUPTED
                record.error_message = str(e)
                logger.error(f"Error verificando integridad de {file_path}: {e}")
                return FileStatus.CORRUPTED, str(e)
    
    def check_all_files(self) -> Dict[str, Tuple[FileStatus, str]]:
        """
        Verifica la integridad de todos los archivos monitoreados.
        
        Returns:
            Diccionario de file_path -> (status, mensaje)
        """
        results = {}
        with self._lock:
            file_paths = list(self._monitored_files.keys())
        
        for file_path in file_paths:
            results[file_path] = self.check_file_integrity(file_path)
        
        return results
    
    def start_monitoring(self, interval: Optional[float] = None) -> None:
        """
        Inicia el monitoreo continuo enbackground.
        
        Args:
            interval: Intervalo entre verificaciones en segundos (opcional)
        """
        if self._running:
            logger.warning("Monitoreo ya está en ejecución")
            return
        
        if interval:
            self._check_interval = interval
        
        self._running = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        logger.info(f"Monitoreo iniciado (intervalo: {self._check_interval}s)")
    
    def stop_monitoring(self) -> None:
        """Detiene el monitoreo continuo."""
        self._running = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
        logger.info("Monitoreo detenido")
    
    def _monitor_loop(self):
        """Loop de monitoreo enbackground."""
        while self._running:
            try:
                # Verificar todos los archivos
                results = self.check_all_files()
                
                # Verificar si hay problemas
                problems = {
                    path: status for path, (status, _) in results.items()
                    if status != FileStatus.INTACT
                }
                
                if problems:
                    logger.warning(f"Problemas detectados en {len(problems)} archivos")
                    
                    # Notificar si hay callback
                    if self._on_integrity_error_callback:
                        for path, status in problems.items():
                            try:
                                self._on_integrity_error_callback(path, status)
                            except Exception as e:
                                logger.error(f"Error en callback de integridad: {e}")
                
            except Exception as e:
                logger.error(f"Error en loop de monitoreo: {e}")
            
            time.sleep(self._check_interval)
    
    def register_error_callback(self, callback: callable) -> None:
        """
        Registra un callback para errores de integridad.
        
        Args:
            callback: Función a llamar (file_path, status)
        """
        self._on_integrity_error_callback = callback
    
    def get_file_record(self, file_path: str) -> Optional[FileIntegrityRecord]:
        """Obtiene el registro de un archivo."""
        return self._monitored_files.get(file_path)
    
    def get_all_records(self) -> Dict[str, FileIntegrityRecord]:
        """Obtiene todos los registros."""
        return self._monitored_files.copy()
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas del monitor."""
        with self._lock:
            status_counts = {status.value: 0 for status in FileStatus}
            for record in self._monitored_files.values():
                status_counts[record.status.value] += 1
            
            return {
                "monitored_files": len(self._monitored_files),
                "status_counts": status_counts,
                "is_monitoring": self._running,
                "check_interval": self._check_interval
            }
    
    def get_modified_files(self) -> List[str]:
        """Obtiene lista de archivos modificados."""
        with self._lock:
            return [
                path for path, record in self._monitored_files.items()
                if record.status == FileStatus.MODIFIED
            ]
    
    def reset_file_status(self, file_path: str) -> bool:
        """
        Resetea el estado de un archivo a intacto (después de verificar manualmente).
        
        Args:
            file_path: Ruta del archivo
            
        Returns:
            True si se reseteó correctamente
        """
        with self._lock:
            if file_path not in self._monitored_files:
                return False
            
            record = self._monitored_files[file_path]
            
            # Recalcular hash y tamaño actuales
            try:
                path = Path(file_path)
                record.file_size = path.stat().st_size
                record.file_hash = self._calculate_file_hash(file_path)
                record.status = FileStatus.INTACT
                record.error_message = None
                logger.info(f"Estado de archivo reseteado: {file_path}")
                return True
            except Exception as e:
                logger.error(f"Error reseteando estado de {file_path}: {e}")
                return False
    
    def _calculate_file_hash(self, file_path: str, chunk_size: int = 8192) -> str:
        """
        Calcula el hash SHA-256 de un archivo.
        
        Args:
            file_path: Ruta del archivo
            chunk_size: Tamaño de chunk para lectura
            
        Returns:
            Hash SHA-256 en hexadecimal
        """
        sha256 = hashlib.sha256()
        
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                sha256.update(chunk)
        
        return sha256.hexdigest()
    
    def cleanup_records(self, max_age_hours: int = 24) -> int:
        """
        Limpia registros antiguos de archivos que ya no existen.
        
        Args:
            max_age_hours: Horas máximas de antigüedad
            
        Returns:
            Número de registros eliminados
        """
        cleaned = 0
        cutoff_time = time.time() - (max_age_hours * 3600)
        
        with self._lock:
            paths_to_remove = []
            
            for path, record in self._monitored_files.items():
                if not Path(path).exists() and record.last_check_time < cutoff_time:
                    paths_to_remove.append(path)
            
            for path in paths_to_remove:
                del self._monitored_files[path]
                cleaned += 1
        
        logger.info(f"Limpiados {cleaned} registros antiguos")
        return cleaned


_global_monitor: Optional[TempFileIntegrityMonitor] = None


def get_temp_file_integrity_monitor() -> TempFileIntegrityMonitor:
    """Obtiene la instancia global del monitor."""
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = TempFileIntegrityMonitor()
    return _global_monitor


def reset_temp_file_integrity_monitor() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_monitor
    _global_monitor = None