"""
Data Integrity Checker - Verifies .txt files are readable
CRÍTICO - Módulo de validación de datos

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import logging
import hashlib
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class IntegrityCheckResult:
    is_valid: bool
    file_path: str
    size_bytes: int
    checksum: str
    issues: List[str]


class DataIntegrityChecker:
    """
    Verifica integridad de archivos de datos (texto).
    """

    MIN_VALID_SIZE = 10
    MAX_CORRUPT_PATTERNS = ['\x00' * 10, '\xff' * 10]

    def check_file(self, file_path: str) -> IntegrityCheckResult:
        try:
            if not os.path.exists(file_path):
                return IntegrityCheckResult(False, file_path, 0, "", ["File not found"])

            size = os.path.getsize(file_path)
            
            if size < self.MIN_VALID_SIZE:
                return IntegrityCheckResult(False, file_path, size, "", ["File too small"])

            # Calcular checksum
            with open(file_path, 'rb') as f:
                checksum = hashlib.md5(f.read()).hexdigest()

            # Verificar encoding
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read(4096)
            except UnicodeDecodeError:
                return IntegrityCheckResult(False, file_path, size, checksum, ["Invalid UTF-8"])

            return IntegrityCheckResult(True, file_path, size, checksum, [])

        except Exception as e:
            return IntegrityCheckResult(False, file_path, 0, "", [str(e)])

    def check_directory(self, dir_path: str, extensions: List[str] = ['.txt', '.vtt', '.json']) -> List[IntegrityCheckResult]:
        results = []
        for root, _, files in os.walk(dir_path):
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    result = self.check_file(os.path.join(root, file))
                    results.append(result)
        return results


def get_data_integrity_checker() -> DataIntegrityChecker:
    return DataIntegrityChecker()