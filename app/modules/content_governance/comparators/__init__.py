"""
Content Governance - Comparators Module
========================================
Módulos 1-10: Validación determinista de archivos.
Protección contra sobrescritura accidental.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import hashlib
import os
import re
import time
import logging
from typing import Optional, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ComparisonResult(Enum):
    IDENTICAL = "identical"
    DIFFERENT = "different"
    NEW = "new"
    CORRUPTED = "corrupted"
    ERROR = "error"


class FileLockStatus(Enum):
    LOCKED = "locked"
    UNLOCKED = "unlocked"
    EXPIRED = "expired"


@dataclass
class ValidationResult:
    status: ComparisonResult
    confidence: float
    message: str
    details: Dict[str, Any]
    timestamp: Optional[str] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class LockResult:
    status: FileLockStatus
    lock_file_path: Optional[str]
    message: str
    expires_at: Optional[str] = None


def calculate_sha256(file_path: str) -> Optional[str]:
    """Calcula hash SHA-256 de un archivo."""
    try:
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        logger.error(f"Error calculando hash: {e}")
        return None


def extract_video_id(url: str) -> Optional[str]:
    """Extrae video ID de URL de YouTube."""
    patterns = [
        r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com/v/([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def sanitize_filename(filename: str) -> str:
    """Sanitiza nombre de archivo para sistema operativo."""
    invalid_chars = r'[<>:"|?*]'
    sanitized = re.sub(invalid_chars, '_', filename)
    sanitized = sanitized.strip('. ')
    if not sanitized:
        sanitized = "unnamed_file"
    return sanitized[:255]


__all__ = [
    'ComparisonResult',
    'FileLockStatus',
    'ValidationResult',
    'LockResult',
    'calculate_sha256',
    'extract_video_id',
    'sanitize_filename'
]

__version__ = '1.0.0'