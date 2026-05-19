"""
Content Governance Module
=========================
Módulos 1-30: Sistema de protección de transcripciones contra sobrescritura.
Gobernanza de activos textuales para KDP Master Suite.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
Version: 1.0.0
"""

from app.modules.content_governance.comparators import (
    ComparisonResult, FileLockStatus, ValidationResult, LockResult,
    calculate_sha256, extract_video_id, sanitize_filename
)

from app.modules.content_governance.value_analyzers import (
    ValueDecision, SimilarityLevel, ValueAnalysisResult, cosine_similarity
)

from app.modules.content_governance.version_managers import (
    ConsistencyStatus, PerspectiveType, DepthLevel, VersionManagementResult
)

__version__ = '1.0.0'
__modules__ = 30
__status__ = 'ready'

__all__ = [
    'ComparisonResult',
    'FileLockStatus',
    'ValidationResult',
    'LockResult',
    'ValueDecision',
    'SimilarityLevel',
    'ValueAnalysisResult',
    'ConsistencyStatus',
    'PerspectiveType',
    'DepthLevel',
    'VersionManagementResult',
    'calculate_sha256',
    'extract_video_id',
    'sanitize_filename',
    'cosine_similarity'
]