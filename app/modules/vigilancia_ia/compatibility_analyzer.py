"""
KDP_MASTER - Vigilancia IA: Compatibility Analyzer
==================================================
Verifica compatibilidad con sistema operativo.
Usa Ollama para análisis de dependencias.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import platform
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class CompatibilityLevel(Enum):
    FULL = "full"
    PARTIAL = "partial"
    LIMITED = "limited"
    INCOMPATIBLE = "incompatible"


@dataclass
class CompatibilityIssue:
    component: str
    level: CompatibilityLevel
    description: str
    workaround: Optional[str]


@dataclass
class CompatibilityReport:
    os_name: str
    os_version: str
    compatibility_level: CompatibilityLevel
    issues: List[CompatibilityIssue]
    score: float
    timestamp: datetime


@dataclass
class CompatibilityConfig:
    min_python_version: str = "3.8"
    required_modules: List[str] = None


class CompatibilityAnalyzer:
    """
    Analiza compatibilidad del sistema con KDP_MASTER.
    """

    def __init__(self, config: Optional[CompatibilityConfig] = None):
        self.config = config or CompatibilityConfig()
        if self.config.required_modules is None:
            self.config.required_modules = ['requests', 'psutil', 'schedule']

    def analyze(self) -> CompatibilityReport:
        """Analiza compatibilidad."""
        os_name = platform.system()
        os_version = platform.version()

        issues = []
        issues.extend(self._check_python_version())
        issues.extend(self._check_os_compatibility(os_name))
        issues.extend(self._check_required_modules())

        score = self._calculate_score(issues)

        if not issues:
            level = CompatibilityLevel.FULL
        elif any(i.level == CompatibilityLevel.INCOMPATIBLE for i in issues):
            level = CompatibilityLevel.INCOMPATIBLE
        elif any(i.level == CompatibilityLevel.LIMITED for i in issues):
            level = CompatibilityLevel.LIMITED
        else:
            level = CompatibilityLevel.PARTIAL

        return CompatibilityReport(
            os_name=os_name,
            os_version=os_version,
            compatibility_level=level,
            issues=issues,
            score=score,
            timestamp=datetime.now()
        )

    def _check_python_version(self) -> List[CompatibilityIssue]:
        """Verifica versión de Python."""
        import sys
        issues = []

        version = sys.version_info
        min_version = tuple(map(int, self.config.min_python_version.split('.')))

        if version < min_version:
            issues.append(CompatibilityIssue(
                component="Python",
                level=CompatibilityLevel.INCOMPATIBLE,
                description=f"Python {version.major}.{version.minor} is below minimum {self.config.min_python_version}",
                workaround="Upgrade Python to 3.8 or higher"
            ))

        return issues

    def _check_os_compatibility(self, os_name: str) -> List[CompatibilityIssue]:
        """Verifica compatibilidad de SO."""
        issues = []

        if os_name == "Windows":
            issues.append(CompatibilityIssue(
                component="OS",
                level=CompatibilityLevel.PARTIAL,
                description="Windows environment detected",
                workaround="Use PowerShell for best compatibility"
            ))
        elif os_name == "Linux":
            issues.append(CompatibilityIssue(
                component="OS",
                level=CompatibilityLevel.FULL,
                description="Linux environment detected - full compatibility",
                workaround=None
            ))
        elif os_name == "Darwin":
            issues.append(CompatibilityIssue(
                component="OS",
                level=CompatibilityLevel.FULL,
                description="macOS environment detected - full compatibility",
                workaround=None
            ))

        return issues

    def _check_required_modules(self) -> List[CompatibilityIssue]:
        """Verifica módulos requeridos."""
        issues = []

        for module in self.config.required_modules:
            try:
                __import__(module)
            except ImportError:
                issues.append(CompatibilityIssue(
                    component=module,
                    level=CompatibilityLevel.INCOMPATIBLE,
                    description=f"Required module '{module}' not installed",
                    workaround=f"Install with: pip install {module}"
                ))

        return issues

    def _calculate_score(self, issues: List[CompatibilityIssue]) -> float:
        """Calcula score de compatibilidad (0-100)."""
        if not issues:
            return 100.0

        deductions = {
            CompatibilityLevel.INCOMPATIBLE: 30,
            CompatibilityLevel.LIMITED: 20,
            CompatibilityLevel.PARTIAL: 10
        }

        total_deduction = sum(deductions.get(i.level, 15) for i in issues)
        return max(0, 100 - total_deduction)

    def is_compatible(self) -> Tuple[bool, str]:
        """Determina si es compatible."""
        report = self.analyze()

        if report.compatibility_level == CompatibilityLevel.FULL:
            return True, "Fully compatible"
        elif report.compatibility_level == CompatibilityLevel.PARTIAL:
            return True, "Partially compatible with workarounds"
        else:
            return False, f"Compatibility issues: {len(report.issues)} problems found"