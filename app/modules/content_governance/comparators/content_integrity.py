"""
Content Integrity Validator - Módulo 4
=======================================
Validador de integridad de contenido por hash.
Detecta corrupción silenciosa antes de sobrescribir.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
import json
from typing import Optional, Dict, Any
from datetime import datetime
from . import calculate_sha256, ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class ContentIntegrityValidator:
    """
    Validador de integridad de archivos.
    Detecta corrupción o modificaciones no autorizadas.
    """

    def __init__(self, integrity_db_path: str = "data/integrity_db.json"):
        self.integrity_db_path = integrity_db_path
        self.integrity_db = self._load_integrity_db()

    def _load_integrity_db(self) -> Dict[str, Any]:
        """Carga base de datos de integridad."""
        if os.path.exists(self.integrity_db_path):
            try:
                with open(self.integrity_db_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Error cargando integrity DB: {e}")
        return {}

    def _save_integrity_db(self) -> bool:
        """Guarda base de datos de integridad."""
        try:
            os.makedirs(os.path.dirname(self.integrity_db_path), exist_ok=True)
            with open(self.integrity_db_path, 'w', encoding='utf-8') as f:
                json.dump(self.integrity_db, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Error guardando integrity DB: {e}")
            return False

    def validate(self, file_path: str) -> ValidationResult:
        """
        Valida integridad de archivo comparando con hash registrado.

        Args:
            file_path: Ruta del archivo a validar

        Returns:
            ValidationResult con resultado de validación
        """
        if not os.path.exists(file_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Archivo no encontrado",
                details={'file_path': file_path}
            )

        current_hash = calculate_sha256(file_path)
        if not current_hash:
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Error calculando hash",
                details={'file_path': file_path}
            )

        filename = os.path.basename(file_path)

        if filename in self.integrity_db:
            registered_hash = self.integrity_db[filename]['hash']
            if current_hash == registered_hash:
                logger.info(f"ContentIntegrity: Archivo intacto: {filename}")
                return ValidationResult(
                    status=ComparisonResult.IDENTICAL,
                    confidence=1.0,
                    message="Integridad verificada - archivo intacto",
                    details={
                        'filename': filename,
                        'hash': current_hash,
                        'registered_at': self.integrity_db[filename].get('registered_at'),
                        'action': 'proceed'
                    }
                )
            else:
                logger.warning(f"ContentIntegrity: Corrupción detectada: {filename}")
                return ValidationResult(
                    status=ComparisonResult.CORRUPTED,
                    confidence=1.0,
                    message="Archivo corrupto - hash no coincide",
                    details={
                        'filename': filename,
                        'current_hash': current_hash,
                        'registered_hash': registered_hash,
                        'registered_at': self.integrity_db[filename].get('registered_at'),
                        'action': 'quarantine_and_backup'
                    }
                )

        logger.info(f"ContentIntegrity: Nuevo archivo - registrando: {filename}")
        return ValidationResult(
            status=ComparisonResult.NEW,
            confidence=1.0,
            message="Nuevo archivo - registrar para futuras verificaciones",
            details={
                'filename': filename,
                'hash': current_hash,
                'action': 'register_and_proceed'
            }
        )

    def register(self, file_path: str) -> bool:
        """Registra hash de archivo para integridad."""
        if not os.path.exists(file_path):
            return False

        file_hash = calculate_sha256(file_path)
        if not file_hash:
            return False

        filename = os.path.basename(file_path)
        self.integrity_db[filename] = {
            'hash': file_hash,
            'registered_at': datetime.now().isoformat(),
            'file_path': file_path
        }
        return self._save_integrity_db()

    def unregister(self, filename: str) -> bool:
        """Elimina archivo del registro de integridad."""
        if filename in self.integrity_db:
            del self.integrity_db[filename]
            return self._save_integrity_db()
        return True


def create_content_integrity_validator(
    integrity_db_path: str = "data/integrity_db.json"
) -> ContentIntegrityValidator:
    """Factory function."""
    return ContentIntegrityValidator(integrity_db_path)


__all__ = ['ContentIntegrityValidator', 'create_content_integrity_validator']
__module_id__ = 4