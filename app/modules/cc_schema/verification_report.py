"""
Verification Report Generator - Módulo 37 de URL Intelligence
=============================================================
Genera reportes de verificación consolidados para múltiples checks.
"https://ejemplo.com" → {"overall_status": "passed", "checks": 5, "passed": 4}

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class VerificationStatus(Enum):
    """Estados de verificación individuales."""
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class VerificationResult:
    """Resultado individual de una verificación."""
    check_name: str
    status: VerificationStatus
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    execution_time_ms: float = 0.0


@dataclass
class VerificationReport:
    """Reporte consolidado de múltiples verificaciones."""
    target: str = ""  # URL o recurso verificado
    overall_status: VerificationStatus = VerificationStatus.SKIPPED
    checks_total: int = 0
    checks_passed: int = 0
    checks_failed: int = 0
    checks_warning: int = 0
    checks_skipped: int = 0
    checks_error: int = 0
    results: List[VerificationResult] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    total_execution_time_ms: float = 0.0
    
    def add_check(self, check_name: str, status: VerificationStatus, 
                  message: str = "", details: Optional[Dict[str, Any]] = None,
                  execution_time_ms: float = 0.0) -> bool:
        """
        Añade un resultado de verificación al reporte.

        Args:
            check_name: Nombre de la verificación
            status: Estado de la verificación
            message: Mensaje descriptivo
            details: Detalles adicionales
            execution_time_ms: Tiempo de ejecución en ms

        Returns:
            True si se añadió correctamente
        """
        try:
            result = VerificationResult(
                check_name=check_name,
                status=status,
                message=message,
                details=details or {},
                execution_time_ms=execution_time_ms
            )
            
            self.results.append(result)
            self.checks_total += 1
            
            # Contadores por estado
            if status == VerificationStatus.PASSED:
                self.checks_passed += 1
            elif status == VerificationStatus.FAILED:
                self.checks_failed += 1
            elif status == VerificationStatus.WARNING:
                self.checks_warning += 1
            elif status == VerificationStatus.SKIPPED:
                self.checks_skipped += 1
            elif status == VerificationStatus.ERROR:
                self.checks_error += 1
            
            # Actualizar estado general
            self._update_overall_status()
            
            logger.debug(f"Added check '{check_name}' with status {status.value}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding check {check_name}: {e}")
            return False
    
    def _update_overall_status(self) -> None:
        """Actualiza el estado general basado en los resultados individuales."""
        if self.checks_error > 0:
            self.overall_status = VerificationStatus.ERROR
        elif self.checks_failed > 0:
            self.overall_status = VerificationStatus.FAILED
        elif self.checks_warning > 0:
            self.overall_status = VerificationStatus.WARNING
        elif self.checks_passed > 0:
            self.overall_status = VerificationStatus.PASSED
        else:
            self.overall_status = VerificationStatus.SKIPPED
    
    def finalize(self) -> None:
        """Finaliza el reporte calculando tiempos totales."""
        self.end_time = datetime.now()
        if self.start_time and self.end_time:
            self.total_execution_time_ms = (self.end_time - self.start_time).total_seconds() * 1000
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Obtiene un resumen del reporte.

        Returns:
            Diccionario con resumen del reporte
        """
        return {
            "target": self.target,
            "overall_status": self.overall_status.value,
            "checks_total": self.checks_total,
            "checks_passed": self.checks_passed,
            "checks_failed": self.checks_failed,
            "checks_warning": self.checks_warning,
            "checks_skipped": self.checks_skipped,
            "checks_error": self.checks_error,
            "success_rate_percent": round((self.checks_passed / self.checks_total * 100) if self.checks_total > 0 else 0, 2),
            "total_execution_time_ms": round(self.total_execution_time_ms, 2),
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None
        }
    
    def get_failed_checks(self) -> List[VerificationResult]:
        """Obtiene lista de verificaciones fallidas."""
        return [r for r in self.results if r.status == VerificationStatus.FAILED]
    
    def get_warning_checks(self) -> List[VerificationResult]:
        """Obtiene lista de verificaciones con warning."""
        return [r for r in self.results if r.status == VerificationStatus.WARNING]
    
    def passed_all_critical(self, critical_checks: List[str]) -> bool:
        """
        Verifica si todas las verificaciones críticas pasaron.

        Args:
            critical_checks: Lista de nombres de verificaciones críticas

        Returns:
            True si todas las verificaciones críticas pasaron
        """
        critical_results = [r for r in self.results if r.check_name in critical_checks]
        return all(r.status == VerificationStatus.PASSED for r in critical_results)


def create_verification_report(target: str = "") -> VerificationReport:
    """Factory function."""
    return VerificationReport(target=target)