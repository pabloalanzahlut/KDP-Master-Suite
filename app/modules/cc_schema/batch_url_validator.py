"""
Batch URL Validator - Módulo 38 de URL Intelligence
==================================================
Valida lotes de URLs aplicando múltiples validadores en secuencia.
Optimizado para validación masiva de URLs con reintentos y reporting.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import time
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationIssue:
    url: str
    validator_name: str
    severity: ValidationSeverity
    message: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BatchValidationResult:
    total_urls: int
    valid_urls: int
    invalid_urls: int
    validation_time_ms: float
    issues: List[ValidationIssue] = field(default_factory=list)
    results_per_url: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    @property
    def success_rate(self) -> float:
        if self.total_urls == 0:
            return 0.0
        return (self.valid_urls / self.total_urls) * 100


class BatchURLValidator:
    """
    Validador de lotes de URLs.
    Aplica múltiples validadores en secuencia y reporta resultados agregados.
    """

    def __init__(
        self,
        validators: Optional[List[Callable]] = None,
        fail_fast: bool = False,
        continue_on_error: bool = True
    ):
        """
        Inicializa el validador de lotes.

        Args:
            validators: Lista de funciones validadoras (cada una toma una URL y retorna dict)
            fail_fast: Si detenerse en el primer error crítico
            continue_on_error: Si continuar procesando pese a errores individuales
        """
        self.validators = validators or []
        self.fail_fast = fail_fast
        self.continue_on_error = continue_on_error
        self.validation_history: List[BatchValidationResult] = []

    def add_validator(self, validator: Callable[[str], Dict[str, Any]]) -> None:
        """Agrega un validador a la secuencia."""
        self.validators.append(validator)

    def validate_batch(self, urls: List[str]) -> BatchValidationResult:
        """
        Valida un lote de URLs aplicando todos los validadores.

        Args:
            urls: Lista de URLs a validar

        Returns:
            BatchValidationResult con resultados agregados
        """
        start_time = time.time()
        
        if not urls:
            return BatchValidationResult(
                total_urls=0,
                valid_urls=0,
                invalid_urls=0,
                validation_time_ms=0.0
            )
        
        # Inicializar resultados
        issues: List[ValidationIssue] = []
        results_per_url: Dict[str, Dict[str, Any]] = {}
        valid_count = 0
        
        # Procesar cada URL
        for url in urls:
            url_result = {
                'url': url,
                'valid': True,
                'validator_results': {},
                'issues': []
            }
            
            url_is_valid = True
            
            # Aplicar cada validador
            for validator in self.validators:
                validator_name = getattr(validator, '__name__', str(validator))
                
                try:
                    validator_result = validator(url)
                    url_result['validator_results'][validator_name] = validator_result
                    
                    # Procesar resultado del validador
                    if not validator_result.get('valid', True):
                        url_is_valid = False
                        
                        # Crear issue basado en severidad
                        severity_str = validator_result.get('severity', 'error')
                        try:
                            severity = ValidationSeverity(severity_str.lower())
                        except ValueError:
                            severity = ValidationSeverity.ERROR
                        
                        issue = ValidationIssue(
                            url=url,
                            validator_name=validator_name,
                            severity=severity,
                            message=validator_result.get('message', 'Validation failed'),
                            details=validator_result.get('details', {})
                        )
                        issues.append(issue)
                        url_result['issues'].append(issue)
                        
                        # Si fail_fast y es crítico, detener
                        if self.fail_fast and severity == ValidationSeverity.CRITICAL:
                            break
                            
                except Exception as e:
                    logger.error(f"Error in validator {validator_name} for URL {url}: {e}")
                    
                    if self.continue_on_error:
                        # Tratar como error pero continuar
                        issue = ValidationIssue(
                            url=url,
                            validator_name=validator_name,
                            severity=ValidationSeverity.ERROR,
                            message=f"Validator execution failed: {str(e)}",
                            details={'exception_type': type(e).__name__}
                        )
                        issues.append(issue)
                        url_result['issues'].append(issue)
                        url_is_valid = False
                    elif self.fail_fast:
                        # Detener todo el proceso
                        raise
            
            # Almacenar resultado por URL
            url_result['valid'] = url_is_valid
            results_per_url[url] = url_result
            
            if url_is_valid:
                valid_count += 1
            
            # Si fail_fast y encontramos un error crítico, parar
            if self.fail_fast and not url_is_valid:
                # Agregar URLs restantes como inválidas sin procesar
                for remaining_url in urls[urls.index(url)+1:]:
                    results_per_url[remaining_url] = {
                        'url': remaining_url,
                        'valid': False,
                        'validator_results': {},
                        'issues': [ValidationIssue(
                            url=remaining_url,
                            validator_name='BatchURLValidator',
                            severity=ValidationSeverity.ERROR,
                            message='Skipped due to fail_fast mode',
                            details={'skipped': True}
                        )]
                    }
                break
        
        validation_time = (time.time() - start_time) * 1000
        
        result = BatchValidationResult(
            total_urls=len(urls),
            valid_urls=valid_count,
            invalid_urls=len(urls) - valid_count,
            validation_time_ms=round(validation_time, 2),
            issues=issues,
            results_per_url=results_per_url
        )
        
        # Guardar en historial
        self.validation_history.append(result)
        # Mantener solo los últimos 100 resultados
        if len(self.validation_history) > 100:
            self.validation_history = self.validation_history[-100:]
        
        return result

    def get_validation_summary(self, last_n: int = 10) -> Dict[str, Any]:
        """
        Obtiene resumen de las últimas N validaciones.

        Args:
            last_n: Número de validaciones recientes a incluir

        Returns:
            Diccionario con estadísticas resumidas
        """
        if not self.validation_history:
            return {
                'total_validations': 0,
                'average_success_rate': 0.0,
                'total_urls_processed': 0
            }
        
        recent_validations = self.validation_history[-last_n:]
        total_validations = len(self.validation_history)
        total_urls = sum(r.total_urls for r in self.validation_history)
        avg_success_rate = sum(r.success_rate for r in self.validation_history) / total_validations
        
        return {
            'total_validations': total_validations,
            'recent_validations': len(recent_validations),
            'average_success_rate': round(avg_success_rate, 2),
            'total_urls_processed': total_urls,
            'recent_success_rate': round(sum(r.success_rate for r in recent_validations) / len(recent_validations), 2) if recent_validations else 0.0
        }

    def clear_history(self) -> None:
        """Limpia el historial de validaciones."""
        self.validation_history.clear()


def create_batch_url_validator(
    validators: Optional[List[Callable]] = None,
    fail_fast: bool = False,
    continue_on_error: bool = True
) -> BatchURLValidator:
    """Factory function."""
    return BatchURLValidator(
        validators=validators,
        fail_fast=fail_fast,
        continue_on_error=continue_on_error
    )


# Validador de ejemplo para uso inmediato
def example_syntax_validator(url: str) -> Dict[str, Any]:
    """Validador de sintaxis básico como ejemplo."""
    import re
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    is_valid = bool(url_pattern.match(url)) if url else False
    
    return {
        'valid': is_valid,
        'severity': 'error' if not is_valid else 'info',
        'message': 'URL syntax validation' + (' passed' if is_valid else ' failed'),
        'details': {
            'pattern_matched': is_valid,
            'url_length': len(url) if url else 0
        }
    }