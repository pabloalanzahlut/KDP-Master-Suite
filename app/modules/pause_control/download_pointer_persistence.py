"""
Pause Control - Download Pointer Persistence
=============================================
Módulo P2: Persistencia del puntero de descarga para resume bit-perfect.
Guarda el byte-offset exacto en archivos .part para garantizar reanudación precisa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import os
import json
import logging
import time
import hashlib
from pathlib import Path
from typing import Optional, Dict
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class DownloadPointer:
    """Representa el estado de una descarga en progreso."""
    url: str
    video_id: str
    channel: str
    file_path: str
    part_file_path: str
    total_bytes: int
    downloaded_bytes: int
    start_time: float
    last_update: float
    status: str  # downloading, paused, completed, failed
    retry_count: int = 0
    error_message: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


class DownloadPointerPersistence:
    """
    Gestor de persistencia de punteros de descarga.
    Asegura que cada descarga pueda reanudarse desde el punto exacto.
    """
    
    POINTER_DIR = "download_pointers"
    POINTER_FILE_EXT = ".dptr"
    
    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.pointer_dir = self.base_dir / self.POINTER_DIR
        self.pointer_dir.mkdir(exist_ok=True, parents=True)
        self._active_pointers: Dict[str, DownloadPointer] = {}
        self._load_existing_pointers()
    
    def _load_existing_pointers(self):
        """Carga punteros existentes del directorio."""
        if not self.pointer_dir.exists():
            return
        
        for ptr_file in self.pointer_dir.glob(f"*{self.POINTER_FILE_EXT}"):
            try:
                with open(ptr_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    pointer = self._deserialize_pointer(data)
                    if pointer.status == "downloading":
                        pointer.status = "paused"  # Marcar como pausado si hay descargando
                    self._active_pointers[pointer.video_id] = pointer
            except Exception as e:
                logger.warning(f"Error cargando puntero {ptr_file}: {e}")
    
    def _get_pointer_file(self, video_id: str) -> Path:
        """Obtiene la ruta del archivo de puntero para un video."""
        return self.pointer_dir / f"{video_id}{self.POINTER_FILE_EXT}"
    
    def _serialize_pointer(self, pointer: DownloadPointer) -> Dict:
        """Serializa un puntero a diccionario."""
        return {
            "url": pointer.url,
            "video_id": pointer.video_id,
            "channel": pointer.channel,
            "file_path": pointer.file_path,
            "part_file_path": pointer.part_file_path,
            "total_bytes": pointer.total_bytes,
            "downloaded_bytes": pointer.downloaded_bytes,
            "start_time": pointer.start_time,
            "last_update": pointer.last_update,
            "status": pointer.status,
            "retry_count": pointer.retry_count,
            "error_message": pointer.error_message,
            "metadata": pointer.metadata
        }
    
    def _deserialize_pointer(self, data: Dict) -> DownloadPointer:
        """Deserializa un diccionario a puntero."""
        return DownloadPointer(
            url=data.get("url", ""),
            video_id=data.get("video_id", ""),
            channel=data.get("channel", ""),
            file_path=data.get("file_path", ""),
            part_file_path=data.get("part_file_path", ""),
            total_bytes=data.get("total_bytes", 0),
            downloaded_bytes=data.get("downloaded_bytes", 0),
            start_time=data.get("start_time", 0.0),
            last_update=data.get("last_update", 0.0),
            status=data.get("status", "paused"),
            retry_count=data.get("retry_count", 0),
            error_message=data.get("error_message"),
            metadata=data.get("metadata", {})
        )
    
    def create_pointer(self, url: str, video_id: str, channel: str, 
                      file_path: str, total_bytes: int = 0) -> DownloadPointer:
        """
        Crea un nuevo puntero de descarga.
        
        Args:
            url: URL del video
            video_id: ID del video
            channel: Nombre del canal
            file_path: Ruta del archivo destino
            total_bytes: Tamaño total esperado (0 si se desconhece)
            
        Returns:
            DownloadPointer creado
        """
        part_file = f"{file_path}.part"
        pointer = DownloadPointer(
            url=url,
            video_id=video_id,
            channel=channel,
            file_path=file_path,
            part_file_path=part_file,
            total_bytes=total_bytes,
            downloaded_bytes=0,
            start_time=time.time(),
            last_update=time.time(),
            status="downloading"
        )
        
        self._active_pointers[video_id] = pointer
        self._save_pointer(pointer)
        
        logger.info(f"Puntero creado para video {video_id}: {downloaded_bytes}/{total_bytes} bytes")
        return pointer
    
    def update_progress(self, video_id: str, downloaded_bytes: int, 
                       total_bytes: Optional[int] = None) -> bool:
        """
        Actualiza el progreso de una descarga.
        
        Args:
            video_id: ID del video
            downloaded_bytes: Bytes descargados hasta ahora
            total_bytes: Total bytes (opcional, para actualizar si mudança)
            
        Returns:
            True si se actualizó correctamente
        """
        if video_id not in self._active_pointers:
            logger.warning(f"Puntero no encontrado para video {video_id}")
            return False
        
        pointer = self._active_pointers[video_id]
        pointer.downloaded_bytes = downloaded_bytes
        pointer.last_update = time.time()
        
        if total_bytes is not None and total_bytes > 0:
            pointer.total_bytes = total_bytes
        
        self._save_pointer(pointer)
        logger.debug(f"Progress updated for {video_id}: {downloaded_bytes}/{pointer.total_bytes}")
        return True
    
    def mark_completed(self, video_id: str) -> bool:
        """
        Marca una descarga como completada y limpia el puntero.
        
        Args:
            video_id: ID del video
            
        Returns:
            True si se completó correctamente
        """
        if video_id not in self._active_pointers:
            return False
        
        pointer = self._active_pointers[video_id]
        pointer.status = "completed"
        pointer.last_update = time.time()
        
        # Renombrar archivo .part a destino final
        if os.path.exists(pointer.part_file_path):
            try:
                if os.path.exists(pointer.file_path):
                    os.remove(pointer.file_path)
                os.rename(pointer.part_file_path, pointer.file_path)
            except Exception as e:
                logger.error(f"Error renombrando archivo: {e}")
        
        # Guardar como completado pero mantener para auditoría
        self._save_pointer(pointer)
        
        # Eliminar de activos
        del self._active_pointers[video_id]
        
        logger.info(f"Descarga completada para {video_id}")
        return True
    
    def mark_failed(self, video_id: str, error_message: str) -> bool:
        """
        Marca una descarga como fallida.
        
        Args:
            video_id: ID del video
            error_message: Mensaje de error
            
        Returns:
            True si se marcó correctamente
        """
        if video_id not in self._active_pointers:
            return False
        
        pointer = self._active_pointers[video_id]
        pointer.status = "failed"
        pointer.error_message = error_message
        pointer.last_update = time.time()
        
        self._save_pointer(pointer)
        logger.warning(f"Descarga fallida para {video_id}: {error_message}")
        return True
    
    def pause(self, video_id: str) -> bool:
        """
        Pausa una descarga guardando el estado actual.
        
        Args:
            video_id: ID del video
            
        Returns:
            True si se pausó correctamente
        """
        if video_id not in self._active_pointers:
            return False
        
        pointer = self._active_pointers[video_id]
        pointer.status = "paused"
        pointer.last_update = time.time()
        
        self._save_pointer(pointer)
        logger.info(f"Descarga pausada para {video_id}")
        return True
    
    def resume(self, video_id: str) -> bool:
        """
        Prepara una descarga para reanudarse.
        
        Args:
            video_id: ID del video
            
        Returns:
            True si está lista para reanudar
        """
        if video_id not in self._active_pointers:
            # Intentar cargar desde archivo
            ptr_file = self._get_pointer_file(video_id)
            if ptr_file.exists():
                try:
                    with open(ptr_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        pointer = self._deserialize_pointer(data)
                        self._active_pointers[video_id] = pointer
                except Exception as e:
                    logger.error(f"Error cargando puntero para reanudar: {e}")
                    return False
            else:
                return False
        
        pointer = self._active_pointers[video_id]
        pointer.status = "downloading"
        pointer.last_update = time.time()
        pointer.retry_count += 1
        
        self._save_pointer(pointer)
        logger.info(f"Descarga lista para reanudar {video_id} desde {pointer.downloaded_bytes} bytes")
        return True
    
    def get_resume_offset(self, video_id: str) -> int:
        """
        Obtiene el offset desde donde reanudar la descarga.
        
        Args:
            video_id: ID del video
            
        Returns:
            Bytes desde donde reanudar (0 si no hay puntero)
        """
        if video_id in self._active_pointers:
            return self._active_pointers[video_id].downloaded_bytes
        
        # Intentar cargar desde archivo
        ptr_file = self._get_pointer_file(video_id)
        if ptr_file.exists():
            try:
                with open(ptr_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get("downloaded_bytes", 0)
            except:
                pass
        
        return 0
    
    def get_active_pointer(self, video_id: str) -> Optional[DownloadPointer]:
        """Obtiene un puntero activo."""
        return self._active_pointers.get(video_id)
    
    def get_all_active(self) -> Dict[str, DownloadPointer]:
        """Obtiene todos los punteros activos."""
        return self._active_pointers.copy()
    
    def has_resume_data(self, video_id: str) -> bool:
        """Verifica si hay datos de reanudación para un video."""
        offset = self.get_resume_offset(video_id)
        if offset > 0:
            part_file = self._get_pointer_file(video_id).with_suffix('.part')
            if part_file.exists():
                file_size = part_file.stat().st_size
                return file_size >= offset
        return False
    
    def cleanup_completed(self, max_age_days: int = 7) -> int:
        """
        Limpia punteros de descargas completadas/mayores de X días.
        
        Args:
            max_age_days: Días máximos para mantener punteros
            
        Returns:
            Número de punteros eliminados
        """
        cleaned = 0
        cutoff_time = time.time() - (max_age_days * 86400)
        
        for ptr_file in self.pointer_dir.glob(f"*{self.POINTER_FILE_EXT}"):
            try:
                with open(ptr_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get("status") in ["completed", "failed"]:
                        if data.get("last_update", 0) < cutoff_time:
                            ptr_file.unlink()
                            cleaned += 1
            except Exception as e:
                logger.warning(f"Error limpiando {ptr_file}: {e}")
        
        logger.info(f"Limpiados {cleaned} punteros antiguos")
        return cleaned
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas de los punteros."""
        stats = {
            "active": len(self._active_pointers),
            "downloading": 0,
            "paused": 0,
            "total_bytes_downloaded": 0,
            "total_bytes_pending": 0
        }
        
        for ptr in self._active_pointers.values():
            if ptr.status == "downloading":
                stats["downloading"] += 1
            elif ptr.status == "paused":
                stats["paused"] += 1
            stats["total_bytes_downloaded"] += ptr.downloaded_bytes
            stats["total_bytes_pending"] += max(0, ptr.total_bytes - ptr.downloaded_bytes)
        
        return stats
    
    def _save_pointer(self, pointer: DownloadPointer):
        """Guarda un puntero a archivo."""
        ptr_file = self._get_pointer_file(pointer.video_id)
        try:
            with open(ptr_file, 'w', encoding='utf-8') as f:
                json.dump(self._serialize_pointer(pointer), f, indent=2)
        except Exception as e:
            logger.error(f"Error guardando puntero: {e}")


_global_persistence: Optional[DownloadPointerPersistence] = None


def get_download_pointer_persistence(base_dir: Optional[str] = None) -> DownloadPointerPersistence:
    """Obtiene la instancia global del gestor de punteros."""
    global _global_persistence
    if _global_persistence is None:
        _global_persistence = DownloadPointerPersistence(base_dir)
    return _global_persistence


def reset_download_pointer_persistence():
    """Reinicia la instancia global (para testing)."""
    global _global_persistence
    _global_persistence = None