# 📋 Product Backlog - KDP Master Suite

**Versión:** 3.5.2  
**Última actualización:** 2026-05-24  
**Cambios desde v2.6.0:** 8 Servicios Core + 10 Elite Corporate + FASE P0/P1/P2 Tcl/Tk + Ollama Auto-Start F1 + FASE SYNC F1/F2/F3 (Sync, Error, Audit, Metrics, IA Prediction)

---

Este documento rastrea las historias de usuario, mejoras técnicas y bugs conocidos, priorizados por valor de negocio para el ecosistema KDP.

## 🟢 Sprint Actual (Completado - v3.5.2)

| ID | Tipo | Título | Prioridad | Estado |
|----|------|--------|-----------|--------|
| US-028 | Feature | FASE SYNC F3: SemanticEngine IA (10 módulos CON IA Prediction) | Crítica | ✅ |
| US-029 | Feature | FASE SYNC F3: AIWorkflow IA (10 módulos CON IA Recovery) | Crítica | ✅ |
| US-030 | Feature | FASE SYNC F3: AIGovernance IA (10 módulos CON IA Forensic) | Crítica | ✅ |
| US-026 | Feature | FASE SYNC F2: AuditEngine (15 módulos SIN IA) | Crítica | ✅ |
| US-027 | Feature | FASE SYNC F2: MetricsEngine (15 módulos SIN IA) | Crítica | ✅ |
| US-024 | Feature | FASE SYNC F1: SyncEngine (15 módulos SIN IA) | Crítica | ✅ |
| US-025 | Feature | FASE SYNC F1: ErrorHandlerEngine (15 módulos SIN IA) | Crítica | ✅ |
| US-020 | Feature | FASE P2: Soporte multi-plataforma Tcl/Tk (Linux/macOS/Conda) | Alta | ✅ |
| US-019 | Feature | FASE P2: Alertas de obsolescencia (Python EOL, Tcl mínimo) | Alta | ✅ |
| US-018 | Feature | FASE P1: Validación schema build_config.json | Alta | ✅ |
| US-017 | Feature | FASE P1: Runtime Tcl/Tk version en UI | Alta | ✅ |
| US-016 | Feature | FASE P1: Diagnóstico Tcl/Tk completo con `--debug-tcl` | Alta | ✅ |
| US-015 | Feature | FASE P0: Cache persistente `.tcl_cache.json` | Alta | ✅ |
| US-014 | Feature | FASE P0: Fallback inteligente Tcl/Tk | Alta | ✅ |
| US-008 | Feature | Detección de Contenido Duplicado entre Canales | Alta | ✅ |
| US-007 | Feature | Exportación de KB a formato legible (PDF/HTML) | Media | ✅ |

## 🟡 Next Up (Futuro)

| ID | Tipo | Título | Historia de Usuario | Prioridad |
|----|------|--------|---------------------|-----------|
| US-021 | Feature | Ollama Auto-Start F2-F4 (módulos 11-33 restantes) | *Como usuario, quiero auto-inicio completo de Ollama con todas las funcionalidades* | Alta |
| US-021 | Feature | Ollama Auto-Start F2-F4 (módulos 11-33 restantes) | *Como usuario, quiero auto-inicio completo de Ollama con todas las funcionalidades* | Alta |
| US-022 | Feature | UIUX Elite Corporate Fase 1: Paleta de comandos, Tour onboarding, Centro actividad | *Como usuario, quiero una experiencia de usuario corporativa completa* | Media |
| US-004 | Feature | Clasificación automática mejorada con IA multi-categoría | *Como usuario, quiero que mis transcripciones se clasifiquen con mayor precisión para organizar mejor mi KB.* | Alta |
| US-005 | Feature | Mejora del sistema de búsqueda en KB | *Como usuario, quiero buscar rápidamente en mi base de conocimiento para encontrar contenido específico.* | Alta |
| US-006 | Tech | Refactorización de UI framework a componentes reutilizables | *Como desarrollador, quiero componentes modulares para facilitar mantenimiento.* | Media |

## 📦 Cambios en v3.4.x (Completados)

| ID | Cambio | Descripción | Estado |
|----|-------|-------------|--------|
| C-005 | Sistema de Detección de Duplicados | Motor híbrido: Hash MD5 → Duration Window → Title Similarity → Tags → IA (opcional) | ✅ |
| C-006 | UI de Decisión de Duplicados | Diálogo modal para que el usuario decida qué hacer con contenido duplicado | ✅ |
| C-007 | Estadísticas de Duplicados | Panel en Monitor tab mostrando total duplicados y tasa | ✅ |
| C-008 | Extensión de Base de Datos | Nuevas columnas (duration_seconds, tags), tabla video_relations | ✅ |
| C-009 | Exportación KB a PDF/HTML | Motor híbrido DB+MD, HTML con TOC/búsqueda, auditoría | ✅ |

## 🔵 Backlog General (Futuro)

### Épica: Pipeline de Contenido

- [ ] **Procesamiento Batch con Progreso Individual**: Procesar cientos de transcripciones con barras de progreso por archivo sin bloquear la UI.
- [ ] **Extracción de Metadata Enriquecida**: Título, descripción, tags, duración, fecha del video en la KB.
- [ ] **Validación de Integridad Post-Descarga**: Verificar checksum MD5 después de cada descarga.

### Épica: Monitor Inteligente

- [ ] **Filtros por Palabras Clave**: Solo descargar videos que contengan términos específicos.
- [ ] **Programación Horaria**: Configurar ventanas de monitoreo (ej: solo de noche).
- [ ] **Notificaciones Windows Toast**: Alertas visuales cuando se detecte contenido nuevo.

### Épica: Base de Datos y Búsqueda

- [ ] **Indexación de Archivos en DB**: Reemplazar os.walk() con búsqueda indexada para velocidad instantánea.
- [ ] **Transacciones Batch**: Usar ejecutemany() para inserciones masivas de videos.
- [x] **Exportación de KB a PDF/HTML**: Generar documentos profesionales de la base de conocimiento.

## 🔴 Deuda Técnica y Bugs

- [ ] **Tech**: Actualizar dependencias de Python a versiones más recientes.
- [ ] **Tech**: Implementar pruebas unitarias para servicios core (`processing_service`, `knowledge_integrator`).
- [ ] **Bug**: Mejorar manejo de errores cuando yt-dlp cambia su API interna.
- [ ] **Tech**: Migrar configuración de `.env` a sistema de gestión centralizada con validación.
- [ ] **Tech**: Eliminar código de AgentLoader no usado (app/core/agent_loader.py).

---

## v3.4.13 ✅ FASE P2: Tcl/Tk Build Modular Elite Corporate
- ✅ P2-8: Soporte multi-plataforma Tcl/Tk (Linux, macOS, Conda)
- ✅ P2-9: Alertas de obsolescencia (Python EOL table, Tcl mínimo configurable)

## v3.4.12 ✅ FASE P1: Tcl/Tk Build Modular Elite Corporate
- ✅ P1-4: Validación de schema `build_config.json` contra `BUILD_CONFIG_SCHEMA`
- ✅ P1-5: Runtime Tcl/Tk version en About dialog (Telemetría) + status bar
- ✅ P1-6: Modo diagnóstico completo con `_inspect_tcl_tk_files()` y `--debug-tcl`
- ✅ P1-7: Validación de integridad pre-build (SHA256 de init.tcl)

## v3.4.11 ✅ FASE P0: Tcl/Tk Build Modular Elite Corporate
- ✅ P0-1: Cache persistente `.tcl_cache.json` (builds 3x más rápidos)
- ✅ P0-2: Fallback inteligente con logging de estrategia (`--verbose-tcl`)
- ✅ P0-3: Export JSON diagnóstico (`--debug-tcl` → `tcl_diagnostics.json`)

## v3.4.10 ✅ 8 Servicios Core + 10 Elite Corporate
- ✅ 20 módulos SIN IA: data_engine.py (normalización, validación, PII)
- ✅ 20 módulos CON IA: semantic_engine.py (NLP, análisis semántico)
- ✅ 20 módulos SIN IA: data_persistence.py (integridad, cifrado)
- ✅ 20 módulos SIN IA: workflow_orchestrator.py (versionado, SLA)
- ✅ 20 módulos CON IA: ai_workflow.py (contexto, alucinaciones)
- ✅ 12 módulos SIN IA: enterprise_governance.py (zero-trust)
- ✅ 20 módulos CON IA: ai_governance.py (auto-corrección)
- ✅ Orquestador transversal: business_logic.py
- ✅ 10 funcionalidades Elite Corporate en elite_corporate_features.py
- ✅ UI Dashboard con métricas de filtros en vivo
- ✅ UI Settings con configuración centralizada de filtros Elite

## v3.5.0 ✅ FASE SYNC F1: Sincronización & Error Elite Corporate
- ✅ **SyncEngine**: 15 módulos SIN IA en `app/services/sync_engine.py`
  - PreSyncValidator, DeltaSyncController, ConflictDetector, MetadataConsistencyValidator
  - AtomicReconciliationController (Two-Phase Commit), DeterministicConflictResolver
  - PostSyncIntegrityValidator, BidirectionalSyncController, IncrementalSyncFramework
  - ReplicaConsistencyValidator, MetadataSyncController, ExponentialBackoffRetryFramework
  - BatchCompletionValidator, SyncPrioritizationController, SyncOperationsLogger
- ✅ **ErrorHandlerEngine**: 15 módulos SIN IA en `app/services/error_handler_engine.py`
  - DeterministicErrorClassifier (IO/Network/Validation/Logic/Unknown)
  - AutoRecoveryController, CriticalErrorEscalationFramework, MaxRetryValidator
  - ErrorQuarantineController, BatchErrorReportFramework, ErrorLogConsistencyValidator
  - SimilarErrorAggregator, RepetitiveErrorPatternDetector, ErrorInfoCompletenessValidator
  - PIIRedactionController, ErrorLogExportFramework, ErrorLogRetentionValidator
  - ForensicErrorLogSearchController, ErrorRegressionComparisonFramework

## v3.5.0 ✅ Ollama Auto-Start Elite F1 (10/33)
- ✅ Motor centralizado OllamaStartupEngine con 10 funcionalidades F1-CRÍTICO
- ✅ UI Toggle, polling ready-state, toast notificación, status indicator
- ✅ Auto-retry con backoff, graceful shutdown, model availability check
- ✅ Auto-pull model, zombie process cleanup, port conflict detection

---

**Criterios de Priorización (MoSCoW):**

- **Must Have**: Pipeline estable, monitor funcional, clasificación precisa, seguridad de API keys.
- **Should Have**: Exportación de KB.
- **Could Have**: Notificaciones Windows Toast, programación horaria del monitor.
- **Won't Have**: Nube pública, suscripciones, integración con servicios de terceros no autorizados, API REST local, sincronización entre dispositivos, agentes GEM internos.
