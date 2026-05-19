"""
Content Governance - Version Managers Module
============================================
Módulos 21-30: Gestión de versiones y protección de contenido.
Manejo de terminología, perspectivas y profundidad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ConsistencyStatus(Enum):
    CONSISTENT = "consistent"
    INCONSISTENT = "inconsistent"
    NEEDS_REVIEW = "needs_review"


class PerspectiveType(Enum):
    SELLER = "seller"
    BUYER = "buyer"
    EXPERT = "expert"
    BEGINNER = "beginner"
    MIXED = "mixed"


class DepthLevel(Enum):
    INTRODUCTORY = "introductory"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


@dataclass
class VersionManagementResult:
    status: ConsistencyStatus
    confidence: float
    message: str
    details: Dict[str, Any]
    recommendations: Optional[List[str]] = None


__version__ = '1.0.0'

__all__ = [
    'ConsistencyStatus',
    'PerspectiveType',
    'DepthLevel',
    'VersionManagementResult'
]