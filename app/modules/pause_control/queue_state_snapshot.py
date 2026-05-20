"""
Pause Control - Queue State Snapshot
=====================================
Módulo P5: Snapshot de estado de cola.
Guarda automáticamente el índice actual, metadatos y progreso de la cola en JSON.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

import json
import logging
import os
import hashlib
import threading
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class SnapshotStatus(Enum):
    """Estado del snapshot."""
    ACTIVE = "active"
    RESTORED = "restored"
    OBSOLETE = "obsolete"


@dataclass
class QueueItem:
    """Un ítem en la cola de descarga."""
    url: str
    video_id: Optional[str] = None
    title: Optional[str] = None
    channel: Optional[str] = None
    status: str = "pending"  # pending, downloading, completed, failed, paused
    priority: int = 1
    retry_count: int = 0
    error_message: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class QueueStateSnapshot:
    """Representa el estado completo de la cola."""
    snapshot_id: str
    timestamp: float
    items: List[QueueItem]
    current_index: int
    completed_count: int
    failed_count: int
    total_items: int
    status: SnapshotStatus
    checksum: str
    version: str = "1.0"


class QueueStateSnapshotManager:
    """
    Gestor de snapshots del estado de la cola.
    Permite guardar y restaurar el estado completo de la cola de descargas.
    """
    
    SNAPSHOT_DIR = "queue_snapshots"
    SNAPSHOT_FILE = "latest_snapshot.json"
    MAX_SNAPSHOTS = 10
    
    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.snapshot_dir = self.base_dir / self.SNAPSHOT_DIR
        self.snapshot_dir.mkdir(exist_ok=True, parents=True)
        self.snapshot_file = self.snapshot_dir / self.SNAPSHOT_FILE
        self._current_snapshot: Optional[QueueStateSnapshot] = None
        self._lock = threading.RLock()
    
    def _generate_snapshot_id(self, items: List[QueueItem], current_index: int) -> str:
        """Genera un ID único para el snapshot basado en contenido."""
        content = f"{len(items)}-{current_index}-{datetime.now().isoformat()}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _calculate_checksum(self, items: List[QueueItem], current_index: int) -> str:
        """Calcula un checksum del estado actual."""
        content = json.dumps([
            {"url": item.url, "status": item.status, "priority": item.priority}
            for item in items[:current_index + 1]
        ], sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()
    
    def create_snapshot(self, items: List[QueueItem], current_index: int) -> QueueStateSnapshot:
        """
        Crea un snapshot del estado actual de la cola.
        
        Args:
            items: Lista de ítems en la cola
            current_index: Índice del ítem actual siendo procesado
            
        Returns:
            QueueStateSnapshot creado
        """
        with self._lock:
            # Calcular estadísticas
            completed_count = sum(1 for item in items if item.status == "completed")
            failed_count = sum(1 for item in items if item.status == "failed")
            
            # Crear snapshot
            snapshot = QueueStateSnapshot(
                snapshot_id=self._generate_snapshot_id(items, current_index),
                timestamp=datetime.now().timestamp(),
                items=items.copy(),
                current_index=current_index,
                completed_count=completed_count,
                failed_count=failed_count,
                total_items=len(items),
                status=SnapshotStatus.ACTIVE,
                checksum=self._calculate_checksum(items, current_index),
                version="1.0"
            )
            
            # Guardar a archivo
            self._save_snapshot(snapshot)
            
            self._current_snapshot = snapshot
            logger.info(f"Snapshot creado: ID={snapshot.snapshot_id}, "
                       f"progreso={current_index + 1}/{len(items)}, "
                       f"completados={completed_count}, fallidos={failed_count}")
            
            return snapshot
    
    def load_latest_snapshot(self) -> Optional[QueueStateSnapshot]:
        """
        Carga el último snapshot guardado.
        
        Returns:
            QueueStateSnapshot o None si no existe
        """
        with self._lock:
            if not self.snapshot_file.exists():
                logger.debug("No existe snapshot previo")
                return None
            
            try:
                with open(self.snapshot_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                snapshot = self._deserialize_snapshot(data)
                self._current_snapshot = snapshot
                logger.info(f"Snapshot cargado: ID={snapshot.snapshot_id}, "
                           f"progreso={snapshot.current_index + 1}/{snapshot.total_items}")
                return snapshot
                
            except Exception as e:
                logger.error(f"Error cargando snapshot: {e}")
                return None
    
    def restore_from_snapshot(self) -> Optional[Dict[str, Any]]:
        """
        Restaura el estado de la cola desde el último snapshot.
        
        Returns:
            Diccionario con keys: 'items', 'current_index', 'stats' o None si falla
        """
        snapshot = self.load_latest_snapshot()
        if not snapshot:
            return None
        
        # Verificar integridad
        current_checksum = self._calculate_checksum(snapshot.items, snapshot.current_index)
        if current_checksum != snapshot.checksum:
            logger.warning("Checksum no coincide, snapshot puede estar corrupto")
        
        snapshot.status = SnapshotStatus.RESTORED
        self._save_snapshot(snapshot)
        
        # Filtrar solo ítems pendientes y fallidos para reintentar
        pending_items = [
            item for item in snapshot.items 
            if item.status in ["pending", "paused", "failed"]
        ]
        
        logger.info(f"Snapshot restaurado: {len(pending_items)} ítems pendientes de {snapshot.total_items}")
        
        return {
            "items": pending_items,
            "current_index": 0,  # Reiniciar desde el inicio de pendientes
            "stats": {
                "total": snapshot.total_items,
                "completed": snapshot.completed_count,
                "failed": snapshot.failed_count,
                "pending": len(pending_items)
            },
            "snapshot_id": snapshot.snapshot_id
        }
    
    def update_progress(self, item_index: int, item_status: str, 
                       error_message: Optional[str] = None) -> bool:
        """
        Actualiza el progreso de un ítem específico.
        
        Args:
            item_index: Índice del ítem
            new_status: Nuevo estado del ítem
            error_message: Mensaje de error (si aplica)
            
        Returns:
            True si se actualizó correctamente
        """
        if not self._current_snapshot:
            logger.warning("No hay snapshot activo para actualizar")
            return False
        
        with self._lock:
            if 0 <= item_index < len(self._current_snapshot.items):
                item = self._current_snapshot.items[item_index]
                item.status = item_status
                if error_message:
                    item.error_message = error_message
                
                # Recalcular contadores
                self._current_snapshot.completed_count = sum(
                    1 for i in self._current_snapshot.items 
                    if i.status == "completed"
                )
                self._current_snapshot.failed_count = sum(
                    1 for i in self._current_snapshot.items 
                    if i.status == "failed"
                )
                
                # Actualizar checksum
                self._current_snapshot.checksum = self._calculate_checksum(
                    self._current_snapshot.items, 
                    self._current_snapshot.current_index
                )
                
                # Guardar cambios
                self._save_snapshot(self._current_snapshot)
                
                return True
            
            return False
    
    def get_current_snapshot(self) -> Optional[QueueStateSnapshot]:
        """Obtiene el snapshot actual en memoria."""
        return self._current_snapshot
    
    def has_active_snapshot(self) -> bool:
        """Verifica si hay un snapshot activo."""
        return self._current_snapshot is not None and self._current_snapshot.status == SnapshotStatus.ACTIVE
    
    def cleanup_old_snapshots(self, max_age_days: int = 7) -> int:
        """
        Limpia snapshots obsoletos.
        
        Args:
            max_age_days: Días máximos para mantener snapshots
            
        Returns:
            Número de snapshots eliminados
        """
        cleaned = 0
        cutoff_time = datetime.now().timestamp() - (max_age_days * 86400)
        
        for snapshot_file in self.snapshot_dir.glob("*.json"):
            try:
                if snapshot_file.name == self.SNAPSHOT_FILE.name:
                    continue  # No eliminar el latest
                
                mtime = snapshot_file.stat().st_mtime
                if mtime < cutoff_time:
                    snapshot_file.unlink()
                    cleaned += 1
                    
            except Exception as e:
                logger.warning(f"Error limpiando {snapshot_file}: {e}")
        
        logger.info(f"Limpiados {cleaned} snapshots antiguos")
        return cleaned
    
    def _save_snapshot(self, snapshot: QueueStateSnapshot):
        """Guarda un snapshot a archivo."""
        try:
            data = self._serialize_snapshot(snapshot)
            with open(self.snapshot_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error guardando snapshot: {e}")
    
    def _serialize_snapshot(self, snapshot: QueueStateSnapshot) -> Dict:
        """Serializa un snapshot a diccionario."""
        return {
            "snapshot_id": snapshot.snapshot_id,
            "timestamp": snapshot.timestamp,
            "items": [
                {
                    "url": item.url,
                    "video_id": item.video_id,
                    "title": item.title,
                    "channel": item.channel,
                    "status": item.status,
                    "priority": item.priority,
                    "retry_count": item.retry_count,
                    "error_message": item.error_message,
                    "metadata": item.metadata
                }
                for item in snapshot.items
            ],
            "current_index": snapshot.current_index,
            "completed_count": snapshot.completed_count,
            "failed_count": snapshot.failed_count,
            "total_items": snapshot.total_items,
            "status": snapshot.status.value,
            "checksum": snapshot.checksum,
            "version": snapshot.version
        }
    
    def _deserialize_snapshot(self, data: Dict) -> QueueStateSnapshot:
        """Deserializa un diccionario a snapshot."""
        items = [
            QueueItem(
                url=item["url"],
                video_id=item.get("video_id"),
                title=item.get("title"),
                channel=item.get("channel"),
                status=item.get("status", "pending"),
                priority=item.get("priority", 1),
                retry_count=item.get("retry_count", 0),
                error_message=item.get("error_message"),
                metadata=item.get("metadata", {})
            )
            for item in data.get("items", [])
        ]
        
        return QueueStateSnapshot(
            snapshot_id=data.get("snapshot_id", ""),
            timestamp=data.get("timestamp", 0.0),
            items=items,
            current_index=data.get("current_index", 0),
            completed_count=data.get("completed_count", 0),
            failed_count=data.get("failed_count", 0),
            total_items=data.get("total_items", 0),
            status=SnapshotStatus(data.get("status", "active")),
            checksum=data.get("checksum", ""),
            version=data.get("version", "1.0")
        )
    
    def get_stats(self) -> Dict:
        """Obtiene estadísticas de snapshots."""
        return {
            "has_active_snapshot": self.has_active_snapshot(),
            "current_snapshot_id": self._current_snapshot.snapshot_id if self._current_snapshot else None,
            "total_items": self._current_snapshot.total_items if self._current_snapshot else 0,
            "current_index": self._current_snapshot.current_index if self._current_snapshot else -1,
            "completed_count": self._current_snapshot.completed_count if self._current_snapshot else 0,
            "failed_count": self._current_snapshot.failed_count if self._current_snapshot else 0
        }


_global_manager: Optional[QueueStateSnapshotManager] = None


def get_queue_state_snapshot_manager(base_dir: Optional[str] = None) -> QueueStateSnapshotManager:
    """Obtiene la instancia global del gestor de snapshots."""
    global _global_manager
    if _global_manager is None:
        _global_manager = QueueStateSnapshotManager(base_dir)
    return _global_manager


def reset_queue_state_snapshot_manager() -> None:
    """Reinicia la instancia global (para testing)."""
    global _global_manager
    _global_manager = None