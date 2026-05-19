"""
RecycleBinManager - Módulo 28
============================
Gestor de papelera de reciclaje con expiración.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class RecycledItem:
    item_id: str
    video_id: str
    video_data: Dict[str, Any]
    deleted_at: str  # ISO format string
    expires_at: str  # ISO format string
    restored: bool = False


class RecycleBinManager:
    """
    Gestor de papelera de reciclaje.
    Mantiene elementos eliminados por 24 horas para posible restauración.
    """

    DEFAULT_EXPIRATION_HOURS = 24

    def __init__(self, storage_dir: Optional[str] = None, expiration_hours: int = DEFAULT_EXPIRATION_HOURS):
        self.expiration_hours = expiration_hours

        if storage_dir:
            self.storage_dir = Path(storage_dir)
        else:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            self.storage_dir = Path(base_dir) / "data" / "recycle_bin"

        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.storage_file = self.storage_dir / "recycle_bin.jsonl"
        self._items: Dict[str, RecycledItem] = {}
        self._load_items()

    def add(
        self,
        video_id: str,
        video_data: Dict[str, Any]
    ) -> str:
        """
        Añade un elemento a la papelera.

        Args:
            video_id: ID del video
            video_data: Datos completos del video

        Returns:
            ID del item en la papelera
        """
        item_id = f"recycled_{video_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        now = datetime.now().isoformat()
        expires = (datetime.now() + timedelta(hours=self.expiration_hours)).isoformat()

        item = RecycledItem(
            item_id=item_id,
            video_id=video_id,
            video_data=video_data,
            deleted_at=now,
            expires_at=expires
        )

        self._items[item_id] = item
        self._save_item(item)
        logger.info(f"Item added to recycle bin: {item_id}")

        return item_id

    def restore(self, item_id: str) -> Optional[Dict[str, Any]]:
        """
        Restaura un elemento de la papelera.

        Args:
            item_id: ID del item

        Returns:
            Datos del video restaurado o None
        """
        if item_id not in self._items:
            logger.warning(f"Item not found in recycle bin: {item_id}")
            return None

        item = self._items[item_id]
        item.restored = True

        self._update_item(item)
        logger.info(f"Item restored from recycle bin: {item_id}")

        return item.video_data

    def get_item(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Obtiene un item de la papelera."""
        if item_id not in self._items:
            return None

        item = self._items[item_id]
        return {
            "item_id": item.item_id,
            "video_id": item.video_id,
            "video_data": item.video_data,
            "deleted_at": item.deleted_at,
            "expires_at": item.expires_at,
            "time_remaining": str(datetime.fromisoformat(item.expires_at) - datetime.now())
        }

    def get_all_items(self) -> List[Dict[str, Any]]:
        """Obtiene todos los items no expirados."""
        now = datetime.now()
        items = []

        for item_id, item in self._items.items():
            if not item.restored and datetime.fromisoformat(item.expires_at) > now:
                items.append({
                    "item_id": item_id,
                    "video_id": item.video_id,
                    "video_data": item.video_data,
                    "deleted_at": item.deleted_at,
                    "expires_at": item.expires_at,
                    "time_remaining": str(datetime.fromisoformat(item.expires_at) - now)
                })

        return sorted(items, key=lambda x: x["deleted_at"], reverse=True)

    def clean_expired(self) -> int:
        """
        Limpia todos los elementos expirados.

        Returns:
            Número de elementos eliminados
        """
        now = datetime.now()
        expired_ids = [
            item_id for item_id, item in self._items.items()
            if item.expires_at <= now
        ]

        for item_id in expired_ids:
            del self._items[item_id]
            self._remove_from_storage(item_id)

        logger.info(f"Cleaned {len(expired_ids)} expired items from recycle bin")
        return len(expired_ids)

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas."""
        now = datetime.now()
        active = sum(1 for i in self._items.values() if not i.restored and datetime.fromisoformat(i.expires_at) > now)
        expired = sum(1 for i in self._items.values() if datetime.fromisoformat(i.expires_at) <= now)

        return {
            "total_items": len(self._items),
            "active_items": active,
            "expired_items": expired,
            "expiration_hours": self.expiration_hours
        }

    def _load_items(self):
        """Carga items desde el archivo."""
        if not self.storage_file.exists():
            return

        with open(self.storage_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        data = json.loads(line)
                        item = RecycledItem(
                            item_id=data["item_id"],
                            video_id=data["video_id"],
                            video_data=data["video_data"],
                            deleted_at=datetime.fromisoformat(data["deleted_at"]).isoformat(),
                            expires_at=datetime.fromisoformat(data["expires_at"]).isoformat(),
                            restored=data.get("restored", False)
                        )
                        self._items[item.item_id] = item
                    except Exception as e:
                        logger.error(f"Failed to load item: {e}")

    def _save_item(self, item: RecycledItem):
        """Guarda un item al archivo."""
        with open(self.storage_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(item)) + "\n")

    def _update_item(self, item: RecycledItem):
        """Actualiza un item en el archivo."""
        self._rewrite_storage()

    def _remove_from_storage(self, item_id: str):
        """Elimina un item del archivo."""
        self._rewrite_storage()

    def _rewrite_storage(self):
        """Reescribe el archivo completo."""
        with open(self.storage_file, "w", encoding="utf-8") as f:
            for item in self._items.values():
                f.write(json.dumps(asdict(item)) + "\n")


_singleton: Optional[RecycleBinManager] = None


def get_recycle_bin_manager() -> RecycleBinManager:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = RecycleBinManager()
    return _singleton