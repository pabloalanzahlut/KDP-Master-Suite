"""
Hash Validator - Módulo 1
=========================
Validador de existencia de archivo por hash SHA-256.
Evita descargar transcripción idéntica que ya existe.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional, Dict, Any
from . import calculate_sha256, ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class HashValidator:
    """
    Validador determinista por hash SHA-256.
    Protege contra descarga de archivos duplicados.
    """

    def __init__(self, storage_path: str = "outputs"):
        self.storage_path = storage_path

    def validate(
        self,
        new_file_path: str,
        existing_hashes: Optional[Dict[str, str]] = None
    ) -> ValidationResult:
        """
        Valida si el archivo nuevo ya existe por hash.

        Args:
            new_file_path: Ruta del archivo nuevo
            existing_hashes: Dict de {filename: hash} existente

        Returns:
            ValidationResult con resultado de validación
        """
        if not os.path.exists(new_file_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Archivo nuevo no encontrado",
                details={'file_path': new_file_path}
            )

        new_hash = calculate_sha256(new_file_path)
        if not new_hash:
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Error calculando hash del archivo nuevo",
                details={'file_path': new_file_path}
            )

        if existing_hashes is None:
            existing_hashes = self._scan_existing_hashes()

        filename = os.path.basename(new_file_path)
        if filename in existing_hashes:
            existing_hash = existing_hashes[filename]
            if new_hash == existing_hash:
                logger.info(f"HashValidator: Archivo idéntico detectado: {filename}")
                return ValidationResult(
                    status=ComparisonResult.IDENTICAL,
                    confidence=1.0,
                    message="Archivo idéntico ya existe",
                    details={
                        'filename': filename,
                        'hash': new_hash,
                        'action': 'skip_download'
                    }
                )
            else:
                logger.info(f"HashValidator: Archivo con mismo nombre pero diferente hash: {filename}")
                return ValidationResult(
                    status=ComparisonResult.DIFFERENT,
                    confidence=0.95,
                    message="Archivo con mismo nombre pero contenido diferente",
                    details={
                        'filename': filename,
                        'new_hash': new_hash,
                        'existing_hash': existing_hash,
                        'action': 'backup_before_overwrite'
                    }
                )

        logger.info(f"HashValidator: Nuevo archivo no existe: {filename}")
        return ValidationResult(
            status=ComparisonResult.NEW,
            confidence=1.0,
            message="Archivo nuevo no existe en almacenamiento",
            details={
                'filename': filename,
                'hash': new_hash,
                'action': 'proceed_download'
            }
        )

    def _scan_existing_hashes(self) -> Dict[str, str]:
        """Escanea almacenamiento existente y calcula hashes."""
        hashes = {}
        if not os.path.exists(self.storage_path):
            return hashes

        for root, dirs, files in os.walk(self.storage_path):
            for file in files:
                if file.endswith(('.txt', '.md', '.json')):
                    file_path = os.path.join(root, file)
                    file_hash = calculate_sha256(file_path)
                    if file_hash:
                        hashes[file] = file_hash

        logger.debug(f"HashValidator: Escaneados {len(hashes)} archivos")
        return hashes

    def register_hash(self, filename: str, file_hash: str) -> bool:
        """Registra hash de archivo en tracking."""
        registry_path = os.path.join(self.storage_path, '.hash_registry.json')
        import json
        registry = {}
        if os.path.exists(registry_path):
            try:
                with open(registry_path, 'r') as f:
                    registry = json.load(f)
            except:
                pass

        registry[filename] = file_hash

        try:
            with open(registry_path, 'w') as f:
                json.dump(registry, f)
            return True
        except Exception as e:
            logger.error(f"Error registrando hash: {e}")
            return False


def create_hash_validator(storage_path: str = "outputs") -> HashValidator:
    """Factory function."""
    return HashValidator(storage_path)


__all__ = ['HashValidator', 'create_hash_validator']
__module_id__ = 1