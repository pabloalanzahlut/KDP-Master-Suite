# MANUAL DE USUARIO - Módulo de Transcripción Elite Corporate

## Descripción General

El módulo de transcripción Elite Corporate procesa archivos de texto provenientes de YouTube (u otras fuentes) garantizando:
- ✅ Integridad UTF-8 (auto-reparación de caracteres corruptos)
- ✅ Cero duplicados (exactos y semánticos 95%+ similares)
- ✅ Texto normalizado (sin ruido, timestamps, anuncios)

## Flujo de Trabajo

```
YouTube → Descarga TEXTO → Validación UTF-8 → Detección Duplicados → Normalización → KB → GEM
```

## Uso del Servicio

### Opción 1: Procesamiento Individual

```python
from app.services.transcription_service_elite import create_transcription_service
import logging

# Configurar logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear servicio
service = create_transcription_service(logger)

# Procesar transcripción
resultado = service.process_transcription(
    content="Texto de tu transcripción aquí...",
    source_url="https://youtube.com/watch?v=example",
    skip_normalization=False  # Setear True para saltar normalización
)

# Verificar resultado
if resultado['success']:
    print(f"✅ Procesamiento exitoso")
    print(f"Contenido limpio: {resultado['content'][:200]}...")
    print(f"Longitud final: {resultado['metadata']['final_length']} caracteres")
else:
    print(f"❌ Error: {resultado['errors']}")
```

### Opción 2: Procesamiento por Lotes

```python
transcripciones = [
    {'content': 'Texto 1...', 'url': 'https://youtube.com/watch?v=video1'},
    {'content': 'Texto 2...', 'url': 'https://youtube.com/watch?v=video2'},
    {'content': 'Texto 3...', 'url': 'https://youtube.com/watch?v=video3'},
]

resultados = service.batch_process(
    transcriptions=transcripciones,
    skip_normalization=False
)

print(f"Total: {resultados['total']}")
print(f"Exitosos: {resultados['successful']}")
print(f"Duplicados: {resultados['duplicates']}")
print(f"Tasa éxito: {resultados['summary']['success_rate']}%")
```

### Opción 3: Validar Archivo desde Disco

```python
from app.services.transcription_service_elite import validate_transcription_file

resultado = validate_transcription_file(
    file_path="data/transcriptions/mi_video.txt",
    encoding="utf-8"  # o el encoding que corresponda
)

if resultado['success']:
    print("✅ Archivo válido y procesado")
else:
    print(f"❌ Error: {resultado['errors']}")
```

## Interpretación de Resultados

### Estructura de Respuesta

```python
{
    'success': True/False,
    'content': 'Texto procesado (si success=True)',
    'metadata': {
        'source_url': 'URL de origen',
        'processed_at': '2026-05-26T10:30:00',
        'steps_completed': ['utf8_validation', 'duplicate_check', 'normalization'],
        'utf8_repaired': False,
        'utf8_errors_count': 0,
        'duplicate_info': {...},
        'original_length': 5000,
        'normalized_length': 4500,
        'reduction_percentage': 10.0,
        'final_length': 4500,
        'processing_time_seconds': 0.123
    },
    'errors': [],  # Lista de errores si los hay
    'warnings': []  # Lista de advertencias (ej: UTF-8 repair aplicado)
}
```

### Tipos de Duplicados Detectados

1. **Duplicado Exacto**: Mismo contenido (hash MD5 idéntico)
   ```python
   'duplicate_info': {
       'hash': 'abc123...',
       'message': 'Duplicado exacto encontrado',
       'type': 'exact'
   }
   ```

2. **Duplicado Semántico**: Contenido 95%+ similar (mismo significado)
   ```python
   'duplicate_info': {
       'hash': 'def456...',
       'similarity': 0.97,
       'message': 'Duplicado semántico (97.0% similar)',
       'type': 'semantic'
   }
   ```

## Logs y Trazabilidad

### Archivos de Log Generados

1. **`logs/transcription/transcription_service.log`**
   - Registro de todas las operaciones
   - Errores, warnings, información de procesamiento

2. **`logs/transcription/utf8_errors.jsonl`**
   - Logging forense de caracteres UTF-8 reparados
   - Formato JSONL (una línea por error)
   - Incluye: posición, carácter original, reemplazo, timestamp

3. **`data/cache/transcription/duplicate_cache.json`**
   - Cache de hashes para detección de duplicados
   - Persistente entre sesiones
   - Auto-limpieza no requerida (gestión automática)

### Consultar Logs

```bash
# Ver últimas 50 líneas del log principal
tail -n 50 logs/transcription/transcription_service.log

# Ver errores UTF-8 (formato JSON legible)
cat logs/transcription/utf8_errors.jsonl | python -m json.tool

# Ver estadísticas de cache de duplicados
cat data/cache/transcription/duplicate_cache.json | python -m json.tool
```

## Solución de Problemas

### Problema: "Duplicado exacto encontrado"

**Causa:** El contenido ya fue procesado anteriormente.

**Solución:**
- Verificar si realmente es el mismo video
- Si es contenido diferente, revisar si hay variaciones mínimas
- Considerar usar `skip_normalization=True` para casos edge

### Problema: "UTF-8 repair aplicado: X caracteres"

**Causa:** El archivo tiene caracteres con encoding incorrecto.

**Solución:**
- El sistema reparó automáticamente
- Revisar `logs/transcription/utf8_errors.jsonl` para detalles
- Verificar fuente original de la transcripción

### Problema: "Contenido inválido o muy largo"

**Causa:** Contenido excede 1MB (límite de seguridad).

**Solución:**
- Dividir transcripción en partes más pequeñas
- Verificar si no es un archivo binario por error

## Mejores Prácticas

1. **Siempre verificar `success` antes de usar `content`**
2. **Revisar `warnings` para problemas no críticos**
3. **Mantener logs rotados (máximo 10MB por archivo)**
4. **No modificar manualmente `duplicate_cache.json`**
5. **Usar batch_process() para múltiples transcripciones (más eficiente)**

## Integración con Pipeline Existente

El módulo es compatible con el flujo actual:

```python
# En tu código existente de descarga de transcripciones
from app.services.transcription_service_elite import create_transcription_service

service = create_transcription_service()

# Después de descargar transcripción, antes de ingresar a KB
resultado = service.process_transcription(
    content=transcripcion_descargada,
    source_url=url_video
)

if resultado['success']:
    # Proceder a ingresar a KB
    kb_manager.insert(resultado['content'], metadata=resultado['metadata'])
else:
    # Manejar error (duplicado, corrupción, etc.)
    logger.warning(f"Transcripción rechazada: {resultado['errors']}")
```

## Soporte

Para reportar problemas o solicitar funcionalidades adicionales:
- Revisar logs en `logs/transcription/`
- Incluir metadata completa del error
- Especificar versión del módulo (v3.7.2)

---

**Versión del Manual:** 1.0  
**Última Actualización:** 2026-05-26  
**Compatible con:** KDP Master Suite v3.7.2+
