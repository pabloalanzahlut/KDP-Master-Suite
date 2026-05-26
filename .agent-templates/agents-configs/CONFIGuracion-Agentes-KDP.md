# Configuración de Agentes para KDP Master Suite

## Visión General
Este repositorio utiliza un sistema multi-agente especializado coordinado por un orquestador maestro. Cada agente tiene responsabilidades específicas y se comunica mediante el **Elite Bus Protocol** (JSON estructurado).

## Agentes Configured

### 1. Agente: Validación UTF-8 (`utf8-validator`)
- **Archivo**: `.continue/agents/AGENTE-VALIDACION-UTF8.md`
- **Función**: Validar encoding, auto-repair de corrupción, detección de duplicados
- **Gate**: BLOCKING si corrupción > 5%
- **Output**: `VALID|REPAIRED|REJECTED|DUPLICATE`

### 2. Agente: Detector de Duplicados (`duplicate-detector`)
- **Archivo**: `.continue/agents/AGENTE-DETECTOR-DUPLICADOS.md`
- **Función**: Hash semántico, detección exacta y near-duplicates
- **Gate**: SKIP automático en duplicados exactos
- **Output**: `UNIQUE|DUPLICATE_EXACT|NEAR_DUPLICATE`

### 3. Agente: Orquestador Maestro (`orchestrator`)
- **Archivo**: `.continue/agents/AGENTE-ORQUESTADOR.md`
- **Función**: Coordinar pipeline, DAG, scoring, decisiones GO/NO-GO
- **Gate**: Score ≥ 70 para DEPLOY_APPROVED
- **Output**: `GO|NO_GO` con métricas ponderadas

### 4. Agente: Seguridad Zero-Trust (`security-guardian`)
- **Archivo**: `.continue/agents/AGENTE-SEGURIDAD.md`
- **Función**: Validar inputs, detectar inyecciones, prevenir secretos
- **Gate**: CRITICAL_HALT en violaciones de seguridad
- **Output**: `COMPLIANT|VIOLATION_DETECTED|CRITICAL_HALT`

### 5. Agente: QA y Regresión (`qa-validator`)
- **Archivo**: `.continue/agents/AGENTE-QA.md`
- **Función**: Tests automatizados, cobertura, fuzzing, contratos
- **Gate**: Cobertura ≥ 85%, 0 tests fallando
- **Output**: `APPROVED|REJECTED|REGRESSION_DETECTED`

### 6. Agente: Documentación (`doc-guardian`)
- **Archivo**: `.continue/agents/AGENTE-DOCUMENTACION.md`
- **Función**: Sincronizar código ↔ docs ↔ manual usuario
- **Gate**: BLOCK_MERGE si docs desactualizadas
- **Output**: `SYNCED|OUT_OF_SYNC|CRITICAL_GAP`

## Workflows Disponibles

### Pipeline Principal: Transcripción → KB → GEM
- **Archivo**: `.continue/workflows/PIPELINE-TRANSCRIPCION.md`
- **Descripción**: Flujo end-to-end con 8 agentes coordinados
- **Estados**: IDLE → VALIDATING → HASHING → SECURITY_CHECK → KB_INGEST → GEM_FEED → QA_VALIDATION → DOC_SYNC → SCORING → COMPLETE/FAILED

## Reglas de Comunicación (Elite Bus Protocol)

Todos los agentes DEBEN responder con JSON estructurado:
```json
{
  "agent": "<nombre-agente>",
  "version": "<semver>",
  "timestamp": "<ISO-8601>",
  "<campo_especifico>": "<valor>",
  "status": "<estado>",
  "action_taken": "<acción>",
  "recommendation": "<texto>"
}
```

## Hard Gates (No negociables)

| Gate | Condición | Acción |
|------|-----------|--------|
| CORRUPTION | > 5% corrupción UTF-8 | NO-GO, re-descarga |
| DUPLICATE | Hash idéntico en KB | SKIP, log referencia |
| SECURITY | Cualquier violación | CRITICAL_HALT, alert |
| SCORE | < 70 puntos | DEPLOY_REJECTED, rollback |
| QA | Tests fallando | BLOCK_DEPLOY |
| DOC | Docs desactualizadas | BLOCK_MERGE |

## Estrategia de Ramas

### ¿Vale la pena tener múltiples ramas?
**SÍ, para este proyecto es crítico:**

1. **main**: Producción estable (siempre deployable)
2. **v3.8.0-dev**: Desarrollo de features mayores (integración continua)
3. **v3.4.7-elite**: Features elite estabilizadas (staging)
4. **v3.4.8-dev**: Hotfixes y patches rápidos

### Flujo de Merge Recomendado
```
feature-branch → v3.4.8-dev (testing) → v3.4.7-elite (staging) → main (prod)
```

### Automatización de Ramas
- Todos los commits deben pasar gates de agentes
- Merge automático si score ≥ 85 y todos los gates PASS
- Rollback automático si se detecta regresión en main

## Próximos Pasos

1. **FASE 1**: Implementar agentes utf8-validator y duplicate-detector ✅ COMPLETADO
2. **FASE 2**: Integrar orchestrator con DAG completo
3. **FASE 3**: Activar security-guardian en todas las operaciones
4. **FASE 4**: Desplegar qa-validator como gate pre-merge
5. **FASE 5**: Activar doc-guardian para sincronización automática

## Métricas de Éxito del Sistema Multi-Agente

- **Pipeline Throughput**: > 20 transcripciones/minuto
- **Error Detection**: 100% de errores críticos detectados pre-deploy
- **Auto-Repair**: > 95% de corrupción menor reparada automáticamente
- **Duplicate Prevention**: 0 duplicados exactos en KB
- **Security**: 0 brechas de seguridad en producción
- **Documentation**: 100% sincronización código-docs
