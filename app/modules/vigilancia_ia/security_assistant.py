"""
KDP_MASTER - Vigilancia IA: Security Assistant
==============================================
Verifica estándares de seguridad.
Usa Ollama para análisis de vulnerabilidades.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class SecurityLevel(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    SECURE = 5


@dataclass
class SecurityFinding:
    level: SecurityLevel
    category: str
    description: str
    recommendation: str
    affected_component: Optional[str] = None


@dataclass
class SecurityReport:
    overall_level: SecurityLevel
    findings: List[SecurityFinding]
    recommendations: List[str]
    score: float
    timestamp: datetime


@dataclass
class SecurityCheckConfig:
    check_ssl: bool = True
    check_credentials: bool = True
    check_permissions: bool = True
    check_headers: bool = True


class SecurityAssistant:
    """
    Verifica estándares de seguridad del sistema.
    """

    def __init__(self, config: Optional[SecurityCheckConfig] = None):
        self.config = config or SecurityCheckConfig()
        self._history: List[SecurityReport] = []

    def check_credentials(self, credentials: Dict[str, str]) -> List[SecurityFinding]:
        """Verifica seguridad de credenciales."""
        findings = []

        for key, value in credentials.items():
            if not value or value == '':
                findings.append(SecurityFinding(
                    level=SecurityLevel.CRITICAL,
                    category="Empty Credential",
                    description=f"Empty credential for: {key}",
                    recommendation="Set a strong value for this credential",
                    affected_component=key
                ))

            if len(value) < 8:
                findings.append(SecurityFinding(
                    level=SecurityLevel.HIGH,
                    category="Weak Credential",
                    description=f"Weak credential length for: {key}",
                    recommendation="Use a longer, stronger credential",
                    affected_component=key
                ))

            if value.lower() in ['password', 'admin', '123456', 'test']:
                findings.append(SecurityFinding(
                    level=SecurityLevel.CRITICAL,
                    category="Default Credential",
                    description=f"Default/common credential detected: {key}",
                    recommendation="Change this credential immediately",
                    affected_component=key
                ))

        return findings

    def check_ssl(self, certificate_info: Dict) -> List[SecurityFinding]:
        """Verifica certificado SSL."""
        findings = []

        if not certificate_info.get('valid', False):
            findings.append(SecurityFinding(
                level=SecurityLevel.CRITICAL,
                category="Invalid SSL Certificate",
                description="SSL certificate is not valid",
                recommendation="Renew or install a valid certificate"
            ))

        version = certificate_info.get('version', 0)
        if version < 3:
            findings.append(SecurityFinding(
                level=SecurityLevel.HIGH,
                category="Outdated TLS Version",
                description=f"TLS version {version} is outdated",
                recommendation="Upgrade to TLS 1.2 or higher"
            ))

        return findings

    def check_headers(self, headers: Dict[str, str]) -> List[SecurityFinding]:
        """Verifica headers de seguridad."""
        findings = []
        required = ['X-Content-Type-Options', 'X-Frame-Options', 'Strict-Transport-Security']

        for header in required:
            if header not in headers:
                findings.append(SecurityFinding(
                    level=SecurityLevel.MEDIUM,
                    category="Missing Security Header",
                    description=f"Missing header: {header}",
                    recommendation=f"Add {header} header to response"
                ))

        return findings

    def analyze_permissions(self, permissions: Dict[str, bool]) -> List[SecurityFinding]:
        """Analiza permisos del sistema."""
        findings = []

        if permissions.get('world_readable', False):
            findings.append(SecurityFinding(
                level=SecurityLevel.HIGH,
                category="Insecure Permissions",
                description="Files are world-readable",
                recommendation="Restrict permissions to only necessary users"
            ))

        return findings

    def generate_report(
        self,
        credentials: Optional[Dict] = None,
        ssl_info: Optional[Dict] = None,
        headers: Optional[Dict] = None,
        permissions: Optional[Dict] = None
    ) -> SecurityReport:
        """Genera reporte de seguridad completo."""
        all_findings = []

        if credentials and self.config.check_credentials:
            all_findings.extend(self.check_credentials(credentials))

        if ssl_info and self.config.check_ssl:
            all_findings.extend(self.check_ssl(ssl_info))

        if headers and self.config.check_headers:
            all_findings.extend(self.check_headers(headers))

        if permissions and self.config.check_permissions:
            all_findings.extend(self.analyze_permissions(permissions))

        overall_level = self._calculate_overall_level(all_findings)
        score = self._calculate_score(all_findings)
        recommendations = self._generate_recommendations(all_findings)

        report = SecurityReport(
            overall_level=overall_level,
            findings=all_findings,
            recommendations=recommendations,
            score=score,
            timestamp=datetime.now()
        )

        self._history.append(report)
        return report

    def _calculate_overall_level(self, findings: List[SecurityFinding]) -> SecurityLevel:
        """Calcula nivel general de seguridad."""
        if not findings:
            return SecurityLevel.SECURE

        max_level = max(f.level.value for f in findings)

        if max_level <= 1:
            return SecurityLevel.CRITICAL
        elif max_level == 2:
            return SecurityLevel.HIGH
        elif max_level == 3:
            return SecurityLevel.MEDIUM
        return SecurityLevel.LOW

    def _calculate_score(self, findings: List[SecurityFinding]) -> float:
        """Calcula score de seguridad (0-100)."""
        if not findings:
            return 100.0

        deductions = {
            SecurityLevel.CRITICAL: 30,
            SecurityLevel.HIGH: 20,
            SecurityLevel.MEDIUM: 10,
            SecurityLevel.LOW: 5
        }

        total_deduction = sum(deductions.get(f.level, 10) for f in findings)
        return max(0, 100 - total_deduction)

    def _generate_recommendations(self, findings: List[SecurityFinding]) -> List[str]:
        """Genera lista de recomendaciones."""
        recommendations = []

        critical = [f for f in findings if f.level == SecurityLevel.CRITICAL]
        if critical:
            recommendations.append("URGENT: Fix critical security issues immediately")

        high = [f for f in findings if f.level == SecurityLevel.HIGH]
        if high:
            recommendations.append(f"Fix {len(high)} high-priority security issues")

        return recommendations + [f.recommendation for f in findings[:5]]