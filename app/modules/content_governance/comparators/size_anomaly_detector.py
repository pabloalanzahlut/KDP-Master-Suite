"""
Size Anomaly Detector - Módulo 7
================================
Detector de tamaño de archivo anómalo.
Alerta si nuevo archivo es significativamente más pequeño/grande.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import logging
from typing import Optional, Dict, Any
from . import ValidationResult, ComparisonResult

logger = logging.getLogger(__name__)


class SizeAnomalyDetector:
    """
    Detector de anomalías de tamaño de archivo.
    Identifica descargas incompletas o corruptas.
    """

    def __init__(self):
        self.reference_sizes: Dict[str, Dict[str, Any]] = {}

    def analyze(
        self,
        new_file_path: str,
        reference_file_path: Optional[str] = None,
        expected_size: Optional[int] = None
    ) -> ValidationResult:
        """
        Analiza tamaño del archivo para detectar anomalías.

        Args:
            new_file_path: Ruta del nuevo archivo
            reference_file_path: Archivo de referencia para comparar
            expected_size: Tamaño esperado en bytes

        Returns:
            ValidationResult con análisis de tamaño
        """
        if not os.path.exists(new_file_path):
            return ValidationResult(
                status=ComparisonResult.ERROR,
                confidence=0.0,
                message="Archivo no encontrado",
                details={'file_path': new_file_path}
            )

        new_size = os.path.getsize(new_file_path)
        filename = os.path.basename(new_file_path)

        if expected_size:
            ratio = new_size / expected_size if expected_size > 0 else 0
            if ratio < 0.5:
                logger.warning(f"SizeAnomaly: Archivo mucho más pequeño de lo esperado: {filename}")
                return ValidationResult(
                    status=ComparisonResult.DIFFERENT,
                    confidence=0.95,
                    message="Archivo significativamente más pequeño de lo esperado",
                    details={
                        'filename': filename,
                        'actual_size': new_size,
                        'expected_size': expected_size,
                        'ratio': round(ratio, 2),
                        'action': 'review_before_proceed'
                    }
                )
            elif ratio > 2.0:
                logger.warning(f"SizeAnomaly: Archivo mucho más grande de lo esperado: {filename}")
                return ValidationResult(
                    status=ComparisonResult.DIFFERENT,
                    confidence=0.95,
                    message="Archivo significativamente más grande de lo esperado",
                    details={
                        'filename': filename,
                        'actual_size': new_size,
                        'expected_size': expected_size,
                        'ratio': round(ratio, 2),
                        'action': 'review_before_proceed'
                    }
                )

        if reference_file_path and os.path.exists(reference_file_path):
            ref_size = os.path.getsize(reference_file_path)
            ratio = new_size / ref_size if ref_size > 0 else 0

            if ratio < 0.3:
                logger.warning(f"SizeAnomaly: Archivo 70%+ más pequeño que referencia: {filename}")
                return ValidationResult(
                    status=ComparisonResult.DIFFERENT,
                    confidence=0.90,
                    message="Archivo muy pequeño comparado con referencia",
                    details={
                        'filename': filename,
                        'new_size': new_size,
                        'reference_size': ref_size,
                        'ratio': round(ratio, 2),
                        'action': 'possible_incomplete_download'
                    }
                )
            elif ratio > 3.0:
                logger.warning(f"SizeAnomaly: Archivo 3x+ más grande que referencia: {filename}")
                return ValidationResult(
                    status=ComparisonResult.DIFFERENT,
                    confidence=0.90,
                    message="Archivo muy grande comparado con referencia",
                    details={
                        'filename': filename,
                        'new_size': new_size,
                        'reference_size': ref_size,
                        'ratio': round(ratio, 2),
                        'action': 'possible_corruption'
                    }
                )

        logger.info(f"SizeAnomaly: Tamaño normal: {filename}")
        return ValidationResult(
            status=ComparisonResult.IDENTICAL,
            confidence=0.95,
            message="Tamaño de archivo dentro de rangos normales",
            details={
                'filename': filename,
                'size': new_size,
                'size_kb': round(new_size / 1024, 2),
                'action': 'proceed'
            }
        )

    def set_reference(self, filename: str, size: int):
        """Establece tamaño de referencia para un archivo."""
        self.reference_sizes[filename] = {
            'size': size,
            'updated_at': None
        }


def create_size_anomaly_detector() -> SizeAnomalyDetector:
    """Factory function."""
    return SizeAnomalyDetector()


__all__ = ['SizeAnomalyDetector', 'create_size_anomaly_detector']
__module_id__ = 7