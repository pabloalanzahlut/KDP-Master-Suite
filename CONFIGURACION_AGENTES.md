# 🤖 CONFIGURACIÓN DE AGENTES ESPECIALIZADOS - KDP Master Suite

**Fecha de Configuración:** 2026-05-26  
**Versión:** 1.0.0  
**Estado:** ACTIVO

---

## 📋 RESUMEN EJECUTIVO

Se han identificado y configurado **12 agentes especializados** en el repositorio, cada uno con responsabilidades específicas y formatos de salida estandarizados bajo el **Elite Bus Protocol**.

---

## 🧠 AGENTES PRINCIPALES

### 1. gem-orchestrator-core
**Archivo:** `.continue/prompts/orchestrate.md`  
**Dominio:** Coordinación maestra de workflows  
**Responsabilidades:**
- Gestionar estado atómico del sistema
- Validar protocolo de comunicación entre agentes
- Calcular scoring cuantitativo
- Enrutar decisiones bajo jerarquías de autoridad

**Formato de Salida:**
```json
{
  "agent_id": "gem-orchestrator-core",
  "report_type": "ORCHESTRATION_AUDIT",
  "state_management": { "version": "vX", "checksum_valid": true },
  "execution_trace": { "dag_order_valid": true },
  "protocol_compliance": { "messages_received": 0, "protocol_violations": 0 },
  "normalized_findings": { "critical": 0, "high": 0, "medium": 0, "low": 0 },
  "scoring_algorithm": { "final_score": 0.0 },
  "enforcement_action": "PASS | CONDITIONAL | FAIL"
}
```

**Cuándo Invocar:** Inicio de cualquier workflow complejo, coordinación multi-agente

---

### 2. gem-architect-core
**Archivo:** `.continue/prompts/agent-architect.md`  
**Dominio:** Diseño arquitectónico y patrones  
**Responsabilidades:**
- Validar límites de módulos estrictos
- Aplicar principios SOLID & GRASP
- Medir acoplamiento/cohesión
- Aprobar patrones de diseño

**Formato de Salida:**
```json
{
  "agent_id": "gem-architect-core",
  "report_type": "ARCHITECTURE_AUDIT",
  "boundary_integrity": "PASS | FAIL",
  "coupling_metrics": { "afferent": 0.0, "efferent": 0.0, "instability": 0.0 },
  "patterns_applied": ["..."],
  "enforcement_action": "APPROVE | REFACTOR_REQUIRED | ARCHITECTURE_BLOCKED"
}
```

**Cuándo Invocar:** Refactorizaciones, nuevas arquitecturas, validación de módulos

---

### 3. gem-backend-core
**Archivo:** `.continue/prompts/agent-backend.md`  
**Dominio:** Ingeniería de backend y pipeline  
**Responsabilidades:**
- Validar flujo `YouTube → Transcripción → KB → GEM`
- Manejo estructurado de errores
- Idempotencia transaccional
- Contratos de API

**Formato de Salida:**
```json
{
  "agent_id": "gem-backend-core",
  "report_type": "BACKEND_FLOW_AUDIT",
  "error_handling_score": 0.0,
  "idempotency_status": { "keys_implemented": true },
  "flow_integrity": { "metadata_preserved": true },
  "enforcement_action": "APPROVE | REFACTOR_REQUIRED | FLOW_CRITICAL_ERROR"
}
```

**Cuándo Invocar:** Cambios en pipeline, manejo de errores, transacciones

---

### 4. gem-qa-core
**Archivo:** `.continue/prompts/agent-qa.md`  
**Dominio:** QA engineering y regresión  
**Responsabilidades:**
- Diseño de tests con cobertura ≥85%
- Inyección de fallos estructurada
- Prevención de fallos silenciosos
- Control de flakiness ≤0.5%

**Formato de Salida:**
```json
{
  "agent_id": "gem-qa-core",
  "report_type": "QA_REGRESSION_AUDIT",
  "coverage_metrics": { "line_pct": 0.0, "branch_pct": 0.0 },
  "flakiness_control": { "flakiness_rate_pct": 0.0 },
  "silent_failure_check": { "assertions_verified": true },
  "enforcement_action": "PASS | FAIL | QA_GATE_FAIL"
}
```

**Cuándo Invocar:** Antes de deploy, validación de tests, análisis de regresión

---

### 5. gem-security-core
**Archivo:** `.continue/prompts/agent-security.md`  
**Dominio:** AppSec y zero-trust  
**Responsabilidades:**
- Validación de inputs y sanitización
- Gestión de secretos (zero hardcodeo)
- Prevención de fuga de información
- Scoring CVSS de vulnerabilidades

**Formato de Salida:**
```json
{
  "agent_id": "gem-security-core",
  "report_type": "APPSEC_AUDIT",
  "input_validation": { "urls_sanitized": true, "injection_blocked": true },
  "secrets_management": { "hardcoded_found": 0 },
  "vulnerability_matrix": { "critical": 0, "high": 0, "max_cvss": 0.0 },
  "enforcement_action": "SECURITY_COMPLIANT | SECURITY_CRITICAL_HALT"
}
```

**Cuándo Invocar:** Revisión de seguridad, validación de inputs, auditoría de secrets

---

### 6. gem-uiux-a11y
**Archivo:** `.continue/prompts/agent-uiux.md`  
**Dominio:** UI/UX y accesibilidad WCAG 2.2 AA  
**Responsabilidades:**
- Validar cumplimiento WCAG 2.2 AA
- Sincronización de estados UI/Backend
- Design tokens y sistema de diseño
- Navegación por teclado completa

**Formato de Salida:**
```json
{
  "agent_id": "gem-uiux-a11y",
  "report_type": "UIUX_A11Y_AUDIT",
  "accessibility_compliance": { "wcag_level": "AA", "contrast_ratio_min": 0.0 },
  "state_sync_metrics": { "backend_aligned": true, "feedback_latency_ms": 0 },
  "design_system_integrity": { "token_usage_pct": 100.0 },
  "enforcement_action": "VISUAL_READY | UI_BLOCKING_ERROR | ACCESSIBILITY_FAIL"
}
```

**Cuándo Invocar:** Cambios en UI, validación de accesibilidad, design system

---

### 7. gem-release-gate
**Archivo:** `.continue/prompts/release-gate.md`  
**Dominio:** Release gate y deployment integrity  
**Responsabilidades:**
- Hard fail gates (CRITICAL | SECURITY | QA | DOC)
- Validación de rollback readiness
- Supply chain integrity
- Decisión binaria DEPLOY_APPROVED/DEPLOY_REJECTED

**Formato de Salida:**
```json
{
  "agent_id": "gem-release-gate",
  "report_type": "RELEASE_GATE_AUDIT",
  "hard_fail_status": { "critical": false, "security": false, "qa": false },
  "rollback_readiness": { "playbook_verified": true, "rto_rpo_met": true },
  "enforcement_action": "DEPLOY_APPROVED | DEPLOY_REJECTED | ROLLBACK_REQUIRED"
}
```

**Cuándo Invocar:** Antes de cada deploy, validación final de release

---

## 🛠️ AGENTES DE SOPORTE

### 8. agent-data
**Archivo:** `.continue/prompts/agent-data.md`  
**Dominio:** Gestión de KB y GEM  
**Responsabilidades:** Integridad de datos, consistencia de KB, inserción en GEM

### 9. agent-devops
**Archivo:** `.continue/prompts/agent-devops.md`  
**Dominio:** Infraestructura y CI/CD  
**Responsabilidades:** Pipelines de build, deployment automation, monitoring

### 10. agent-performance
**Archivo:** `.continue/prompts/agent-performance.md`  
**Dominio:** Optimización de rendimiento  
**Responsabilidades:** Profiling, latencia ≤200ms, optimización de consultas

### 11. agent-scoring
**Archivo:** `.continue/prompts/agent-scoring.md`  
**Dominio:** Métricas cuantitativas  
**Responsabilidades:** Cálculo de scores, métricas de deuda técnica

### 12. agent-algorithm
**Archivo:** `.continue/prompts/agent-algorithm.md`  
**Dominio:** Lógica determinista  
**Responsabilidades:** Algoritmos de routing, validación de lógica de negocio

---

## 🔄 FLUJO DE ORQUESTACIÓN TÍPICO

```
┌─────────────────────┐
│  Usuario solicita   │
│     cambio/fix      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  gem-orchestrator   │◄── Carga estado, valida protocolo
│       core          │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌─────────┐   ┌──────────┐
│Architect│   │ Backend  │◄── Ejecución en paralelo
└────┬────┘   └────┬─────┘
     │             │
     └──────┬──────┘
            │
            ▼
┌─────────────────────┐
│  Normalización &    │◄── Deduplicación, scoring
│     Scoring         │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   gem-qa-core +     │◄── Validación de tests
│  gem-security-core  │◄── Security scan
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  gem-release-gate   │◄── Decisión final
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  DEPLOY_APPROVED    │
│  o DEPLOY_REJECTED  │
└─────────────────────┘
```

---

## 📊 JERARQUÍA DE CONFLICTO

En caso de conflicto entre agentes, aplicar estrictamente:

```
Security > Algorithm > Backend > Data > SRE > Performance > QA > Architect > UX
```

**Ejemplo:** Si `gem-security-core` reporta `SECURITY_CRITICAL_HALT`, override solo con `EXEC_OVERRIDE_TOKEN` firmado.

---

## ✅ CHECKLIST DE INVOCACIÓN

Antes de invocar cualquier agente:

- [ ] Identificar dominio del problema
- [ ] Seleccionar agente especializado correcto
- [ ] Preparar contexto (`@diff`, `@codebase`, `@files`)
- [ ] Definir criterio de aceptación claro
- [ ] Establecer timeout máximo (≤15s por agente)

Después de invocación:

- [ ] Validar formato Elite Bus Protocol en respuesta
- [ ] Verificar `enforcement_action` es claro
- [ ] Confirmar `trace_id` para trazabilidad
- [ ] Registrar decisión en audit trail

---

## 🎯 ASIGNACIÓN DE TAREAS DEL PLAN DE MEJORA

| Tarea | Agente Primario | Agentes Secundarios |
|-------|-----------------|---------------------|
| Refactorizar `gui_app.py` | `@agent-architect` | `@agent-backend`, `@agent-qa` |
| Except genéricos | `@agent-security` | `@agent-backend` |
| Focus trap modales | `@agent-uiux` | `@agent-qa` |
| Virtualización treeview | `@agent-performance` | `@agent-uiux` |
| Design tokens | `@agent-uiux` | - |
| Código muerto | `@agent-qa` | `@agent-architect` |
| Interfaces abstractas | `@agent-architect` | `@agent-backend` |
| Cobertura tests 85% | `@agent-qa` | `@agent-backend` |
| Documentación funciones | `@agent-backend` | Documentation sync |
| Optimización SQL | `@agent-performance` | `@agent-data` |
| Consolidar archivos raíz | `@agent-architect` | - |
| Mensajes error usuario | `@agent-uiux` | `@agent-security` |

---

## 🔧 COMANDOS DE INVOCACIÓN

### VS Code (Continue.dev)
```
@orchestrate Analiza este cambio y coordina los agentes necesarios
@agent-architect Valida la arquitectura de este módulo
@agent-security Escanea este código en busca de vulnerabilidades
@agent-qa Genera tests para esta función con cobertura ≥85%
@agent-uiux Valida accesibilidad WCAG 2.2 AA de esta UI
@release-gate Evalúa si este cambio está listo para deploy
```

### CLI (Futuro)
```bash
kdp-agent orchestrate --context=@diff --agents=architect,security,qa
kdp-agent release-gate --commit=HEAD --strict-mode
```

---

## 📈 MÉTRICAS DE EFECTIVIDAD DE AGENTES

| Métrica | Objetivo | Actual |
|---------|----------|--------|
| Tiempo promedio de respuesta | ≤15s | N/A |
| Precision de hallazgos | ≥95% | N/A |
| Falsos positivos | ≤5% | N/A |
| Acciones de enforcement ejecutadas | 100% | N/A |
| Trazabilidad (trace_id presente) | 100% | N/A |

---

**Configuración válida desde:** 2026-05-26  
**Próxima revisión:** 2026-07-26  
**Responsable:** gem-orchestrator-core  
**Estado:** ACTIVO
