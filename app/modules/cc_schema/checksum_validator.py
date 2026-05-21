"""
Checksum Validator Module for KDP_MASTER CC Schema
Validates file checksums against manifests for data integrity verification.
"""

import logging
import hashlib
import os
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


logger = logging.getLogger(__name__)


class ValidationStatus(Enum):
    """Status of checksum validation."""
    VALID = "valid"
    INVALID = "invalid"
    MISSING = "missing"
    CORRUPTED = "corrupted"
    PENDING = "pending"
    ERROR = "error"


@dataclass
class FileChecksum:
    """Checksum information for a file."""
    file_path: str
    algorithm: str
    expected_checksum: str
    actual_checksum: Optional[str] = None
    file_size: int = 0
    status: ValidationStatus = ValidationStatus.PENDING


@dataclass
class ManifestEntry:
    """An entry in a checksum manifest."""
    file_path: str
    checksum: str
    algorithm: str = "sha256"
    file_size: int = 0
    last_modified: Optional[float] = None


@dataclass
class ManifestResult:
    """Result of manifest validation."""
    total_files: int
    valid_files: int
    invalid_files: int
    missing_files: int
    status: ValidationStatus
    entries: List[FileChecksum]
    validation_time_ms: float = 0.0


class ChecksumManifestValidator:
    """Validates file checksums against a manifest."""

    def __init__(self, default_algorithm: str = "sha256"):
        self.default_algorithm = default_algorithm
        self._history: List[ManifestResult] = []

    def load_manifest(self, manifest_path: str) -> List[ManifestEntry]:
        """Load a checksum manifest from file."""
        entries = []
        if not os.path.exists(manifest_path):
            return entries

        with open(manifest_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    checksum = parts[0]
                    file_path = parts[1]
                    algorithm = parts[2] if len(parts) > 2 else self.default_algorithm
                    entries.append(ManifestEntry(
                        file_path=file_path,
                        checksum=checksum,
                        algorithm=algorithm
                    ))
        return entries

    def calculate_checksum(self, file_path: str, algorithm: str = "sha256") -> str:
        """Calculate checksum for a file."""
        if not os.path.exists(file_path):
            return ""

        hash_func = hashlib.new(algorithm)
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                hash_func.update(chunk)
        return hash_func.hexdigest()

    def validate_manifest(self, manifest_path: str, base_dir: str = "") -> ManifestResult:
        """Validate all files in a manifest."""
        import time
        start_time = time.time()

        entries = self.load_manifest(manifest_path)
        results = []
        valid_count = 0
        invalid_count = 0
        missing_count = 0

        for entry in entries:
            file_path = os.path.join(base_dir, entry.file_path) if base_dir else entry.file_path
            
            if not os.path.exists(file_path):
                results.append(FileChecksum(
                    file_path=file_path,
                    algorithm=entry.algorithm,
                    expected_checksum=entry.checksum,
                    status=ValidationStatus.MISSING
                ))
                missing_count += 1
                continue

            actual_checksum = self.calculate_checksum(file_path, entry.algorithm)
            file_size = os.path.getsize(file_path)

            if actual_checksum == entry.checksum:
                status = ValidationStatus.VALID
                valid_count += 1
            else:
                status = ValidationStatus.INVALID
                invalid_count += 1

            results.append(FileChecksum(
                file_path=file_path,
                algorithm=entry.algorithm,
                expected_checksum=entry.checksum,
                actual_checksum=actual_checksum,
                file_size=file_size,
                status=status
            ))

        total = len(entries)
        if invalid_count > 0:
            overall_status = ValidationStatus.INVALID
        elif missing_count > 0:
            overall_status = ValidationStatus.MISSING
        else:
            overall_status = ValidationStatus.VALID

        validation_time = (time.time() - start_time) * 1000

        result = ManifestResult(
            total_files=total,
            valid_files=valid_count,
            invalid_files=invalid_count,
            missing_files=missing_count,
            status=overall_status,
            entries=results,
            validation_time_ms=validation_time
        )

        self._history.append(result)
        return result

    def validate_single_file(self, file_path: str, expected_checksum: str, 
                            algorithm: str = "sha256") -> FileChecksum:
        """Validate a single file against its expected checksum."""
        if not os.path.exists(file_path):
            return FileChecksum(
                file_path=file_path,
                algorithm=algorithm,
                expected_checksum=expected_checksum,
                status=ValidationStatus.MISSING
            )

        actual_checksum = self.calculate_checksum(file_path, algorithm)
        file_size = os.path.getsize(file_path)
        status = ValidationStatus.VALID if actual_checksum == expected_checksum else ValidationStatus.INVALID

        return FileChecksum(
            file_path=file_path,
            algorithm=algorithm,
            expected_checksum=expected_checksum,
            actual_checksum=actual_checksum,
            file_size=file_size,
            status=status
        )

    def get_history(self, limit: int = 10) -> List[ManifestResult]:
        """Get validation history."""
        return self._history[-limit:]


def create_checksum_validator(algorithm: str = "sha256") -> ChecksumManifestValidator:
    """Factory function to create a checksum validator."""
    return ChecksumManifestValidator(algorithm)
