# Guía de Manejo de Errores Elite Corporate

## Versión: 3.7.5
## Última Actualización: 2024

---

## 🎯 Descripción General

El sistema de manejo de errores Elite Corporate proporciona gestión centralizada, logging forense y recuperación automática para toda la aplicación KDP Master Suite.

### Características Principales

- **Gestión Centralizada**: Singleton ErrorManager para toda la aplicación
- **Logging Forense**: Registro estructurado en formato JSONL
- **Recuperación Automática**: Estrategias de recovery por categoría de error
- **Clases Tipificadas**: EliteError con contexto completo
- **Decoradores**: @handle_exceptions para manejo automático
- **Métricas**: Contadores de errores y tasa de recuperación

---

## 🏗️ Arquitectura del Sistema

### Componentes Principales

```
┌─────────────────────────────────────────────────────────┐
│                    ErrorManager                          │
│  (Singleton - Gestión Centralizada)                     │
├─────────────────────────────────────────────────────────┤
│  - handle_error()                                        │
│  - _attempt_recovery()                                   │
│  - get_error_report()                                    │
│  - _sanitize_data()                                      │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼───────┐  ┌───────▼────────┐
│  EliteError    │  │ ErrorSeverity│  │ ErrorCategory  │
├────────────────┤  ├──────────────┤  ├────────────────┤
│ message        │  │ CRITICAL     │  │ VALIDATION     │
│ severity       │  │ HIGH         │  │ IO             │
│ category       │  │ MEDIUM       │  │ NETWORK        │
│ module         │  │ LOW          │  │ DATABASE       │
│ function       │  │ INFO         │  │ TRANSFORMATION │
│ context        │  └──────────────┘  │ UI             │
│ recoverable    │                    │ SECURITY       │
│ suggested_action│                   │ SYSTEM         │
│ timestamp      │                    │ UNKNOWN        │
│ error_id       │                    └────────────────┘
│ traceback      │
└────────────────┘
```

---

## 📚 Uso Básico

### Inicialización del Sistema

```python
from app.core.error_manager import initialize_error_system

# Inicializar al inicio de la aplicación
error_manager = initialize_error_system()
```

### Captura Manual de Errores

```python
from app.core.error_manager import ErrorManager, EliteError, ErrorSeverity, ErrorCategory

error_manager = ErrorManager()

try:
    # Código que puede fallar
    result = risky_operation()
except Exception as e:
    # Crear error tipificado
    error = EliteError(
        message="Operación falló",
        severity=ErrorSeverity.HIGH,
        category=ErrorCategory.DATABASE,
        module="database",
        function="insert_record",
        context={"record_id": 123, "table": "users"},
        recoverable=True,
        suggested_action="Reintentar conexión"
    )
    
    # Manejar error
    report = error_manager.handle_error(error)
    
    # Verificar resultado
    if report["status"] == "recovered":
        print("✅ Error recuperado automáticamente")
    else:
        print("❌ Error requiere intervención manual")
```

### Uso con Decorador

```python
from app.core.error_manager import handle_exceptions, ErrorSeverity, ErrorCategory

@handle_exceptions(
    severity=ErrorSeverity.MEDIUM,
    category=ErrorCategory.VALIDATION,
    module="transcription",
    recoverable=True,
    fallback_return=None
)
def process_transcription(text: str):
    """Procesa una transcripción con manejo automático de errores."""
    if not text:
        raise ValueError("Texto vacío")
    return text.strip().upper()

# El error se maneja automáticamente
result = process_transcription("")  # Retorna None sin crash
```

### Logging de Eventos Forenses

```python
from app.core.error_manager import log_forensic_event, ErrorSeverity

# Registrar evento importante
log_forensic_event(
    event_type="USER_ACTION",
    details={
        "user_id": "admin",
        "action": "bulk_import",
        "records_count": 1500
    },
    severity=ErrorSeverity.INFO
)
```

---

## 🔍 Niveles de Severidad

### ErrorSeverity Enum

| Nivel | Valor | Descripción | Acción Requerida |
|-------|-------|-------------|------------------|
| CRITICAL | `"CRITICAL"` | Detiene el sistema | Intervención inmediata |
| HIGH | `"HIGH"` | Funcionalidad crítica afectada | Atención prioritaria |
| MEDIUM | `"MEDIUM"` | Funcionalidad no crítica degradada | Revisión programada |
| LOW | `"LOW"` | Advertencia menor | Monitoreo |
| INFO | `"INFO"` | Información de diagnóstico | Ninguna |

### Ejemplos por Nivel

**CRITICAL**:
- Base de datos corrupta
- Pérdida de datos confirmada
- Vulnerabilidad de seguridad activa

**HIGH**:
- Error de conexión a BD
- Transcripción fallida masiva
- Cache colapsado

**MEDIUM**:
- Timeout en operación secundaria
- Validación de input fallida
- Archivo temporal no encontrado

**LOW**:
- Deprecación de función
- Configuración subóptima detectada
- Rendimiento ligeramente degradado

**INFO**:
- Inicio de servicio
- Backup completado exitosamente
- Usuario autenticado

---

## 📂 Categorías de Errores

### ErrorCategory Enum

| Categoría | Descripción | Estrategia de Recovery |
|-----------|-------------|------------------------|
| VALIDATION | Errores de validación de datos | Sanitizar y reintentar |
| IO | Errores de entrada/salida | Reintentar con backoff |
| NETWORK | Errores de red | Reconectar con exponential backoff |
| DATABASE | Errores de base de datos | Reset conexión, reintentar transacción |
| TRANSFORMATION | Errores de transformación | Usar valores por defecto |
| UI | Errores de interfaz | Mostrar mensaje amigable |
| SECURITY | Errores de seguridad | Bloquear operación, alertar |
| SYSTEM | Errores del sistema | Reiniciar componente |
| UNKNOWN | Errores no clasificados | Loguear para análisis |

---

## 🔄 Estrategias de Recuperación Automática

### 1. Validación (VALIDATION)

**Estrategia**: Sanitizar datos y reintentar

```python
# Datos corruptos → Sanitización UTF-8
texto_corrupto = "Höla múndo™"  # Caracteres problemáticos
texto_limpio = "Hola mundo"     # Después de sanitizar
```

**Implementación**:
- Remover caracteres no UTF-8
- Normalizar espacios y saltos de línea
- Strip de whitespace excesivo

### 2. Entrada/Salida (IO)

**Estrategia**: Reintentar con backoff exponencial

```python
# Backoff sequence: 1s, 2s, 4s
retries = 3
backoff_seconds = [1, 2, 4]
```

**Implementación**:
- Verificar existencia de archivo
- Reintentar lectura/escritura
- Usar paths alternativos si disponible

### 3. Base de Datos (DATABASE)

**Estrategia**: Reconectar y reintentar transacción

```python
# Reset de conexión
connection.reset()
transaction.retry()
```

**Implementación**:
- Cerrar conexión existente
- Establecer nueva conexión
- Reintentar transacción desde checkpoint

### 4. Transformación (TRANSFORMATION)

**Estrategia**: Usar valores por defecto o saltar transformación

```python
# Fallback a valores seguros
valor_transformado = valor_por_defecto  # En caso de error
```

**Implementación**:
- Detectar transformación fallida
- Aplicar valores por defecto documentados
- Continuar procesamiento

---

## 📊 Métricas y Reportes

### Obtener Reporte de Errores

```python
from app.core.error_manager import ErrorManager

error_manager = ErrorManager()
reporte = error_manager.get_error_report()

print(f"Errores CRÍTICOS: {reporte['critical_errors']}")
print(f"Tasa de recuperación: {reporte['recovery_stats']['success_rate']:.2f}%")
print(f"Requiere atención: {reporte['requires_attention']}")
```

### Estructura del Reporte

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "error_counts": {
    "CRITICAL": 0,
    "HIGH": 2,
    "MEDIUM": 5,
    "LOW": 12,
    "INFO": 45
  },
  "recovery_stats": {
    "attempts": 15,
    "successful": 14,
    "success_rate": 93.33
  },
  "critical_errors": 0,
  "requires_attention": false
}
```

---

## 📁 Logs Forenses

### Ubicación

```
logs/error_forensics/errors_YYYYMMDD.jsonl
```

### Formato de Registro

Cada línea es un objeto JSON:

```json
{
  "error_id": "ERR-20240115103000-12345",
  "timestamp": "2024-01-15T10:30:00",
  "message": "Conexión a base de datos fallida",
  "severity": "HIGH",
  "category": "DATABASE",
  "module": "database",
  "function": "connect",
  "context": {
    "host": "localhost",
    "port": 5432,
    "timeout": 30
  },
  "recoverable": true,
  "suggested_action": "Reintentar conexión",
  "traceback": "Traceback (most recent call last):\n  ..."
}
```

### Analizar Logs

```bash
# Contar errores por severidad
cat logs/error_forensics/errors_20240115.jsonl | jq '.severity' | sort | uniq -c

# Filtrar errores críticos
cat logs/error_forensics/errors_20240115.jsonl | jq 'select(.severity == "CRITICAL")'

# Extraer IDs de error para tracking
cat logs/error_forensics/errors_20240115.jsonl | jq '.error_id'
```

---

## 🔧 Mejores Prácticas

### 1. Siempre Usar Contexto

```python
# ❌ MAL: Sin contexto
EliteError(message="Falló la operación")

# ✅ BIEN: Con contexto completo
EliteError(
    message="Falló inserción en KB",
    context={
        "transcription_id": "abc123",
        "entry_count": 150,
        "operation": "bulk_insert"
    }
)
```

### 2. Especificar Recoverability

```python
# ¿Se puede recuperar automáticamente?
EliteError(recoverable=True)   # Sí, intentar recovery
EliteError(recoverable=False)  # No, requiere intervención
```

### 3. Usar Decoradores para Código Repetitivo

```python
# Evitar try-except boilerplate
@handle_exceptions(severity=ErrorSeverity.MEDIUM)
def funcion_comun():
    pass
```

### 4. Monitorear Métricas Regularmente

```python
# Revisar reporte cada hora
if error_manager.get_error_report()['critical_errors'] > 0:
    alert_team()
```

### 5. Rotar Logs Diariamente

```bash
# Script de rotación (cron diario)
find logs/error_forensics -name "*.jsonl" -mtime +7 -delete
```

---

## ⚠️ Consideraciones de Seguridad

### No Loggear Datos Sensibles

```python
# ❌ MAL: Loggear passwords
EliteError(context={"password": user_password})

# ✅ BIEN: Sanitizar antes de loggear
EliteError(context={"user_id": user_id, "password": "[REDACTED]"})
```

### Limitar Tamaño de Contexto

```python
# Truncar strings largos
context["large_data"] = large_data[:1000]  # Máximo 1000 chars
```

---

## 📝 Historial de Versiones

### v3.7.5 (Actual)
- ✅ Clase EliteError con contexto completo implementada
- ✅ ErrorManager singleton funcional
- ✅ Estrategias de recovery para 4 categorías principales
- ✅ Decorador @handle_exceptions operativo
- ✅ Logging forense en formato JSONL
- ✅ Métricas de errores y recuperación

### v3.7.4
- Diseño inicial del sistema de errores
- Integración con componentes UI

---

**Documento mantenido automáticamente según reglas del proyecto**
**Última sincronización**: 2024
