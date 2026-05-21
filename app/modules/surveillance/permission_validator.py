"""
Permission Validator Module for KDP_MASTER Surveillance
Validates file and directory permissions for surveillance operations.
"""

import os
import stat
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List
import logging


logger = logging.getLogger(__name__)


class PermissionStatus(Enum):
    """Status of permission validation."""
    VALID = "valid"
    MISSING = "missing"
    NO_READ = "no_read"
    NO_WRITE = "no_write"
    NO_EXECUTE = "no_execute"
    INSUFFICIENT = "insufficient"
    ERROR = "error"


@dataclass
class PermissionCheck:
    """A permission check configuration."""
    path: str
    required_permissions: List[str]  # 'read', 'write', 'execute'
    is_directory: bool = False


@dataclass
class PermissionResult:
    """Result of a permission check."""
    path: str
    status: PermissionStatus
    actual_permissions: List[str] = None
    error_message: str = ""

    def __post_init__(self):
        if self.actual_permissions is None:
            self.actual_permissions = []


@dataclass
class PermissionValidatorConfig:
    """Configuration for permission validator."""
    required_paths: List[PermissionCheck] = None
    auto_fix: bool = False  # Attempt to fix permissions
    default_file_mode: int = 0o644
    default_dir_mode: int = 0o755

    def __post_init__(self):
        if self.required_paths is None:
            self.required_paths = []


class PermissionValidator:
    """Validates file and directory permissions."""

    def __init__(self, config: Optional[PermissionValidatorConfig] = None):
        self.config = config or PermissionValidatorConfig()

    def can_read(self, path: str) -> bool:
        """Check if we can read a file."""
        return os.access(path, os.R_OK)

    def can_write(self, path: str) -> bool:
        """Check if we can write to a file."""
        return os.access(path, os.W_OK)

    def get_stats(self) -> dict:
        """Get permission validation statistics."""
        return {
            "total_checks": 0,
            "valid": 0,
            "invalid": 0
        }

    def validate_path(self, path: str, required_permissions: List[str], 
                     is_directory: bool = False) -> PermissionResult:
        """Validate permissions for a path."""
        # Check if path exists
        if not os.path.exists(path):
            return PermissionResult(
                path=path,
                status=PermissionStatus.MISSING,
                error_message=f"Path does not exist: {path}"
            )
        
        # Check if it's a directory when expected
        if is_directory and not os.path.isdir(path):
            return PermissionResult(
                path=path,
                status=PermissionStatus.ERROR,
                error_message=f"Expected directory but found file: {path}"
            )
        
        # Get actual permissions
        try:
            file_stat = os.stat(path)
            mode = file_stat.st_mode
            
            actual_permissions = []
            if mode & stat.S_IRUSR:
                actual_permissions.append('read')
            if mode & stat.S_IWUSR:
                actual_permissions.append('write')
            if mode & stat.S_IXUSR:
                actual_permissions.append('execute')
            
            # Check required permissions
            missing_permissions = []
            for perm in required_permissions:
                if perm not in actual_permissions:
                    missing_permissions.append(perm)
            
            if missing_permissions:
                # Try to fix if configured
                if self.config.auto_fix:
                    try:
                        if is_directory:
                            os.chmod(path, self.config.default_dir_mode)
                        else:
                            os.chmod(path, self.config.default_file_mode)
                        
                        # Re-check after fix
                        return self.validate_path(path, required_permissions, is_directory)
                    except Exception as e:
                        return PermissionResult(
                            path=path,
                            status=PermissionStatus.INSUFFICIENT,
                            actual_permissions=actual_permissions,
                            error_message=f"Missing permissions: {', '.join(missing_permissions)}. Auto-fix failed: {e}"
                        )
                
                return PermissionResult(
                    path=path,
                    status=PermissionStatus.INSUFFICIENT,
                    actual_permissions=actual_permissions,
                    error_message=f"Missing permissions: {', '.join(missing_permissions)}"
                )
            
            return PermissionResult(
                path=path,
                status=PermissionStatus.VALID,
                actual_permissions=actual_permissions
            )
            
        except Exception as e:
            return PermissionResult(
                path=path,
                status=PermissionStatus.ERROR,
                error_message=f"Error checking permissions: {e}"
            )

    def validate_all(self) -> List[PermissionResult]:
        """Validate all configured paths."""
        results = []
        for check in self.config.required_paths:
            result = self.validate_path(
                check.path, 
                check.required_permissions,
                check.is_directory
            )
            results.append(result)
        return results

    def ensure_directory_exists(self, path: str) -> bool:
        """Ensure a directory exists with proper permissions."""
        try:
            if not os.path.exists(path):
                os.makedirs(path, mode=self.config.default_dir_mode, exist_ok=True)
                logger.debug(f"Created directory: {path}")
                return True
            
            # Ensure it's a directory
            if not os.path.isdir(path):
                logger.error(f"Path exists but is not a directory: {path}")
                return False
            
            # Ensure proper permissions
            os.chmod(path, self.config.default_dir_mode)
            return True
            
        except Exception as e:
            logger.error(f"Failed to ensure directory exists: {path}, error: {e}")
            return False


def create_permission_validator(config: Optional[PermissionValidatorConfig] = None) -> PermissionValidator:
    """Factory function to create a permission validator."""
    return PermissionValidator(config)