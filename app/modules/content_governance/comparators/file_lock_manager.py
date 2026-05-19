"""
File Lock Manager - Módulo 6
============================
Sistema de lock file por transcripción.
Previene escritura concurrente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import time
import logging
from typing import Optional
from datetime import datetime, timedelta
from . import FileLockStatus, LockResult

logger = logging.getLogger(__name__)


class FileLockManager:
    """
    Gestor de locks para prevenir escritura concurrente.
    """

    def __init__(self, lock_dir: str = "data/locks", lock_timeout_minutes: int = 30):
        self.lock_dir = lock_dir
        self.lock_timeout = timedelta(minutes=lock_timeout_minutes)
        os.makedirs(lock_dir, exist_ok=True)

    def _get_lock_path(self, resource_id: str) -> str:
        """Genera ruta del archivo de lock."""
        return os.path.join(self.lock_dir, f"{resource_id}.lock")

    def acquire_lock(self, resource_id: str, owner: str = "unknown") -> LockResult:
        """
        Adquiere lock para un recurso.

        Args:
            resource_id: Identificador único del recurso (ej: video_id)
            owner: Identificador del proceso que adquiere el lock

        Returns:
            LockResult con resultado
        """
        lock_path = self._get_lock_path(resource_id)

        if os.path.exists(lock_path):
            if self._is_lock_expired(lock_path):
                logger.warning(f"FileLock: Lock expirado para {resource_id}, eliminando")
                self._remove_lock(lock_path)
            else:
                with open(lock_path, 'r') as f:
                    lock_info = f.read()
                logger.warning(f"FileLock: Recurso bloqueado: {resource_id}")
                return LockResult(
                    status=FileLockStatus.LOCKED,
                    lock_file_path=lock_path,
                    message="Recurso actualmente bloqueado por otro proceso",
                    expires_at=self._get_lock_expiry(lock_path)
                )

        lock_data = f"{owner}|{datetime.now().isoformat()}|{(datetime.now() + self.lock_timeout).isoformat()}"
        try:
            with open(lock_path, 'w') as f:
                f.write(lock_data)
            logger.info(f"FileLock: Lock adquirido para {resource_id}")
            return LockResult(
                status=FileLockStatus.UNLOCKED,
                lock_file_path=lock_path,
                message="Lock adquirido exitosamente",
                expires_at=(datetime.now() + self.lock_timeout).isoformat()
            )
        except Exception as e:
            logger.error(f"FileLock: Error adquiriendo lock: {e}")
            return LockResult(
                status=FileLockStatus.UNLOCKED,
                lock_file_path=None,
                message=f"Error: {str(e)}"
            )

    def release_lock(self, resource_id: str, owner: Optional[str] = None) -> bool:
        """Libera lock de un recurso."""
        lock_path = self._get_lock_path(resource_id)
        if not os.path.exists(lock_path):
            return True

        if owner:
            try:
                with open(lock_path, 'r') as f:
                    lock_data = f.read()
                lock_owner = lock_data.split('|')[0]
                if lock_owner != owner:
                    logger.warning(f"FileLock: No se puede liberar, owner diferente")
                    return False
            except:
                pass

        return self._remove_lock(lock_path)

    def _remove_lock(self, lock_path: str) -> bool:
        """Elimina archivo de lock."""
        try:
            os.remove(lock_path)
            return True
        except Exception as e:
            logger.error(f"FileLock: Error eliminando lock: {e}")
            return False

    def _is_lock_expired(self, lock_path: str) -> bool:
        """Verifica si lock expiró."""
        try:
            with open(lock_path, 'r') as f:
                lock_data = f.read()
            expiry_str = lock_data.split('|')[2]
            expiry = datetime.fromisoformat(expiry_str)
            return datetime.now() > expiry
        except:
            return True

    def _get_lock_expiry(self, lock_path: str) -> Optional[str]:
        """Obtiene fecha de expiración del lock."""
        try:
            with open(lock_path, 'r') as f:
                lock_data = f.read()
            return lock_data.split('|')[2]
        except:
            return None

    def cleanup_expired_locks(self) -> int:
        """Limpia locks expirados."""
        cleaned = 0
        for file in os.listdir(self.lock_dir):
            if not file.endswith('.lock'):
                continue
            lock_path = os.path.join(self.lock_dir, file)
            if self._is_lock_expired(lock_path):
                if self._remove_lock(lock_path):
                    cleaned += 1
        logger.info(f"FileLock: Limpiados {cleaned} locks expirados")
        return cleaned


def create_file_lock_manager(
    lock_dir: str = "data/locks",
    lock_timeout_minutes: int = 30
) -> FileLockManager:
    """Factory function."""
    return FileLockManager(lock_dir, lock_timeout_minutes)


__all__ = ['FileLockManager', 'create_file_lock_manager']
__module_id__ = 6