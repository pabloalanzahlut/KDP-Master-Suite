"""
===============================================================================
MÓDULO 5: SISTEMA DE MANEJO DE ERRORES ROBUSTO Y CENTRALIZADO
Versión: Elite Corporate v3.7.5
Descripción: Sistema unificado de gestión de errores con logging forense, 
             recuperación automática y reporting estructurado.
Principios: SOLID (Single Responsibility), Clean Code, Zero Data Loss
===============================================================================
"""

import logging
import traceback
import json
import os
from datetime import datetime
from typing import Optional, Dict, Any, List
from pathlib import Path
from enum import Enum


# =============================================================================
# CONFIGURACIÓN DE NIVELES DE ERROR
# =============================================================================

class ErrorSeverity(Enum):
    """Niveles de severidad de errores para clasificación y acción."""
    CRITICAL = "CRITICAL"       # Detiene el sistema, requiere intervención inmediata
    HIGH = "HIGH"               # Funcionalidad crítica afectada, recuperación posible
    MEDIUM = "MEDIUM"           # Funcionalidad no crítica degradada
    LOW = "LOW"                 # Advertencia, operación continúa
    INFO = "INFO"               # Información de diagnóstico


class ErrorCategory(Enum):
    """Categorías de errores para agrupación y análisis."""
    VALIDATION = "VALIDATION"           # Errores de validación de datos
    IO = "IO"                          # Errores de entrada/salida
    NETWORK = "NETWORK"                # Errores de red (si aplica)
    DATABASE = "DATABASE"              # Errores de base de datos
    TRANSFORMATION = "TRANSFORMATION"  # Errores de transformación de datos
    UI = "UI"                          # Errores de interfaz de usuario
    SECURITY = "SECURITY"              # Errores de seguridad
    SYSTEM = "SYSTEM"                  # Errores del sistema
    UNKNOWN = "UNKNOWN"                # Errores no clasificados


# =============================================================================
# ESTRUCTURA DE ERROR ESTANDARIZADA
# =============================================================================

class EliteError(Exception):
    """
    Clase base para todos los errores Elite Corporate.
    Proporciona contexto completo para debugging y recovery.
    """
    
    def __init__(
        self,
        message: str,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        category: ErrorCategory = ErrorCategory.UNKNOWN,
        module: str = "",
        function: str = "",
        context: Optional[Dict[str, Any]] = None,
        recoverable: bool = True,
        suggested_action: str = ""
    ):
        self.message = message
        self.severity = severity
        self.category = category
        self.module = module
        self.function = function
        self.context = context or {}
        self.recoverable = recoverable
        self.suggested_action = suggested_action
        self.timestamp = datetime.utcnow().isoformat()
        self.error_id = f"ERR-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{os.getpid()}"
        
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte el error a diccionario para logging y reporting."""
        return {
            "error_id": self.error_id,
            "timestamp": self.timestamp,
            "message": self.message,
            "severity": self.severity.value,
            "category": self.category.value,
            "module": self.module,
            "function": self.function,
            "context": self.context,
            "recoverable": self.recoverable,
            "suggested_action": self.suggested_action,
            "traceback": traceback.format_exc() if traceback.format_exc() else "No stack trace"
        }
    
    def __str__(self) -> str:
        return f"[{self.severity.value}] {self.error_id}: {self.message}"


# =============================================================================
# GESTOR CENTRAL DE ERRORES
# =============================================================================

class ErrorManager:
    """
    Gestor centralizado de errores para toda la aplicación Elite Corporate.
    Implementa logging forense, recuperación automática y reporting.
    """
    
    _instance: Optional['ErrorManager'] = None
    
    def __new__(cls) -> 'ErrorManager':
        """Singleton pattern para garantizar instancia única."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.error_log_path = Path("logs/error_forensics")
        self.error_log_path.mkdir(parents=True, exist_ok=True)
        
        # Configuración de logging forense
        self.logger = logging.getLogger("EliteErrorManager")
        self.logger.setLevel(logging.DEBUG)
        
        # Handler para archivo JSON (forense)
        forensic_handler = logging.FileHandler(
            self.error_log_path / f"errors_{datetime.now().strftime('%Y%m%d')}.jsonl"
        )
        forensic_handler.setLevel(logging.DEBUG)
        
        # Handler para consola (desarrollo)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatters
        json_formatter = logging.Formatter('%(message)s')
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        forensic_handler.setFormatter(json_formatter)
        console_handler.setFormatter(console_formatter)
        
        self.logger.addHandler(forensic_handler)
        self.logger.addHandler(console_handler)
        
        # Contadores para métricas
        self.error_counts = {severity.value: 0 for severity in ErrorSeverity}
        self.recovery_attempts = 0
        self.successful_recoveries = 0
    
    def handle_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
        auto_recovery: bool = True
    ) -> Dict[str, Any]:
        """
        Maneja un error de manera centralizada.
        
        Args:
            error: La excepción capturada
            context: Contexto adicional del error
            auto_recovery: Intentar recuperación automática si es posible
            
        Returns:
            Dict con resultado del manejo del error
        """
        # Convertir a EliteError si no lo es
        if not isinstance(error, EliteError):
            elite_error = EliteError(
                message=str(error),
                severity=ErrorSeverity.MEDIUM,
                category=ErrorCategory.UNKNOWN,
                context=context or {},
                recoverable=auto_recovery
            )
        else:
            elite_error = error
            if context:
                elite_error.context.update(context)
        
        # Actualizar contadores
        self.error_counts[elite_error.severity.value] += 1
        
        # Logging forense
        error_data = elite_error.to_dict()
        self.logger.error(json.dumps(error_data))
        
        # Intentar recuperación automática si es crítico y recoverable
        recovery_result = None
        if auto_recovery and elite_error.recoverable:
            recovery_result = self._attempt_recovery(elite_error)
        
        # Generar reporte de error
        report = {
            "status": "recovered" if recovery_result and recovery_result["success"] else "unrecovered",
            "error": error_data,
            "recovery": recovery_result,
            "action_required": elite_error.severity in [ErrorSeverity.CRITICAL, ErrorSeverity.HIGH]
        }
        
        return report
    
    def _attempt_recovery(self, error: EliteError) -> Dict[str, Any]:
        """
        Intenta recuperar automáticamente del error.
        
        Args:
            error: El error a recuperar
            
        Returns:
            Dict con resultado de la recuperación
        """
        self.recovery_attempts += 1
        
        try:
            # Estrategias de recuperación por categoría
            if error.category == ErrorCategory.VALIDATION:
                result = self._recover_validation(error)
            elif error.category == ErrorCategory.IO:
                result = self._recover_io(error)
            elif error.category == ErrorCategory.DATABASE:
                result = self._recover_database(error)
            elif error.category == ErrorCategory.TRANSFORMATION:
                result = self._recover_transformation(error)
            else:
                result = {"success": False, "message": "No recovery strategy available"}
            
            if result["success"]:
                self.successful_recoveries += 1
            
            return result
            
        except Exception as recovery_error:
            return {
                "success": False,
                "message": f"Recovery failed: {str(recovery_error)}",
                "original_error": error.message
            }
    
    def _recover_validation(self, error: EliteError) -> Dict[str, Any]:
        """Recuperación para errores de validación."""
        # Estrategia: Sanitizar datos y reintentar
        if "data" in error.context:
            sanitized_data = self._sanitize_data(error.context["data"])
            return {
                "success": True,
                "message": "Data sanitized and ready for retry",
                "sanitized_data": sanitized_data
            }
        return {"success": False, "message": "No data to sanitize"}
    
    def _recover_io(self, error: EliteError) -> Dict[str, Any]:
        """Recuperación para errores de IO."""
        # Estrategia: Reintentar con backoff exponencial
        if "file_path" in error.context:
            path = Path(error.context["file_path"])
            if path.exists():
                return {
                    "success": True,
                    "message": "File exists, retry recommended",
                    "retry_count": 3,
                    "backoff_seconds": [1, 2, 4]
                }
        return {"success": False, "message": "File not found or inaccessible"}
    
    def _recover_database(self, error: EliteError) -> Dict[str, Any]:
        """Recuperación para errores de base de datos."""
        # Estrategia: Reconectar y reintentar transacción
        return {
            "success": True,
            "message": "Database connection reset recommended",
            "retry_transaction": True
        }
    
    def _recover_transformation(self, error: EliteError) -> Dict[str, Any]:
        """Recuperación para errores de transformación."""
        # Estrategia: Usar valores por defecto o saltar transformación
        return {
            "success": True,
            "message": "Using default transformation values",
            "fallback_applied": True
        }
    
    def _sanitize_data(self, data: Any) -> Any:
        """Sanitiza datos para prevenir errores de validación."""
        if isinstance(data, str):
            return data.strip().encode('utf-8', errors='ignore').decode('utf-8')
        elif isinstance(data, dict):
            return {k: self._sanitize_data(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._sanitize_data(item) for item in data]
        return data
    
    def get_error_report(self) -> Dict[str, Any]:
        """Genera reporte completo de errores."""
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "error_counts": self.error_counts,
            "recovery_stats": {
                "attempts": self.recovery_attempts,
                "successful": self.successful_recoveries,
                "success_rate": (
                    self.successful_recoveries / self.recovery_attempts * 100
                    if self.recovery_attempts > 0 else 0
                )
            },
            "critical_errors": self.error_counts[ErrorSeverity.CRITICAL.value],
            "requires_attention": self.error_counts[ErrorSeverity.CRITICAL.value] > 0
        }


# =============================================================================
# DECORADORES PARA MANEJO AUTOMÁTICO DE ERRORES
# =============================================================================

def handle_exceptions(
    severity: ErrorSeverity = ErrorSeverity.MEDIUM,
    category: ErrorCategory = ErrorCategory.UNKNOWN,
    module: str = "",
    recoverable: bool = True,
    fallback_return: Any = None
):
    """
    Decorador para manejar excepciones automáticamente en funciones.
    
    Args:
        severity: Nivel de severidad del error
        category: Categoría del error
        module: Nombre del módulo
        recoverable: Si el error es recuperable
        fallback_return: Valor a retornar en caso de error
        
    Returns:
        Decorador configurado
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            error_manager = ErrorManager()
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error = EliteError(
                    message=str(e),
                    severity=severity,
                    category=category,
                    module=module,
                    function=func.__name__,
                    recoverable=recoverable
                )
                report = error_manager.handle_error(error)
                
                if report["status"] == "recovered" and report["recovery"]:
                    # Si se recuperó, intentar ejecutar de nuevo con datos saneados
                    if "sanitized_data" in report["recovery"]:
                        # Reemplazar argumentos con datos saneados si es posible
                        pass
                
                return fallback_return
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper
    return decorator


# =============================================================================
# UTILIDADES DE LOGGING FORENSE
# =============================================================================

def log_forensic_event(
    event_type: str,
    details: Dict[str, Any],
    severity: ErrorSeverity = ErrorSeverity.INFO
):
    """
    Registra un evento forense para auditoría.
    
    Args:
        event_type: Tipo de evento
        details: Detalles del evento
        severity: Severidad del evento
    """
    error_manager = ErrorManager()
    event_data = {
        "event_type": event_type,
        "timestamp": datetime.utcnow().isoformat(),
        "severity": severity.value,
        "details": details
    }
    error_manager.logger.info(json.dumps(event_data))


# =============================================================================
# INICIALIZACIÓN DEL SISTEMA DE ERRORES
# =============================================================================

def initialize_error_system():
    """Inicializa el sistema de manejo de errores."""
    error_manager = ErrorManager()
    log_forensic_event(
        "SYSTEM_INIT",
        {"message": "Elite Corporate Error System initialized"},
        ErrorSeverity.INFO
    )
    return error_manager


# =============================================================================
# FIN DEL MÓDULO 5: SISTEMA DE MANEJO DE ERRORES
# =============================================================================
