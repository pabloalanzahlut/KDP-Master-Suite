# 📋 Product Backlog - KDP Master Suite

**Versión:** 3.6.0  
**Última actualización:** 2026-05-24  
**Cambios desde v2.6.0:** 8 Servicios Core + 10 Elite Corporate + FASE P0/P1/P2 Tcl/Tk + Ollama Auto-Start F1-F4 (COMPLETO) + FASE SYNC F1/F2/F3 + FileIndexWalker DB + Tests Servicios Core (60) + EnvManager centralizado + Dependencias 2026

---

Este documento rastrea las historias de usuario, mejoras técnicas y bugs conocidos, priorizados por valor de negocio para el ecosistema KDP.

## 🟢 Sprint Actual (Completado - v3.6.0)

| ID | Tipo | Título | Prioridad | Estado |
|----|------|--------|-----------|--------|
| US-021 | Feature | Ollama Auto-Start F2-F4 COMPLETO (23 módulos nuevos, F1-F4 total 33) | Crítica | ✅ v3.6.0 |
| US-031 | Tech | FileIndexWalker DB (reemplazo os.walk() con DB indexada) | Alta | ✅ v3.6.0 |
| US-032 | Tech | Tests Servicios Core (60 tests para 12 servicios) | Alta | ✅ v3.6.0 |
| US-033 | Tech | EnvManager centralizado con get/get_int/get_bool + singleton | Alta | ✅ v3.6.0 |
| US-034 | Tech | Actualizar dependencias Python a versiones 2026 | Media | ✅ v3.6.0 |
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

- [x] **Indexación de Archivos en DB**: FileIndexWalker con walk(), list_files(), find_files(), count_files().
- [x] **Transacciones Batch**: batch_db_engine.py con executemany() para inserciones masivas.
- [x] **Exportación de KB a PDF/HTML**: Generar documentos profesionales de la base de conocimiento.

## 🔴 Deuda Técnica y Bugs

- [x] **Tech**: Dependencias de Python actualizadas a versiones 2026 (requirements.txt).
- [x] **Tech**: Pruebas unitarias para 12 servicios core (60 tests en test_services_core.py).
- [x] **Bug**: Sistema de errores yt-dlp reforzado con excepciones nativas + 33 tests.
- [x] **Tech**: Migrar configuración de `.env` a EnvManager centralizado con get()/set()/get_int()/get_bool().
- [x] **Tech**: Eliminar código de AgentLoader no usado (app/core/agent_loader.py) - eliminado.
- [x] **Decisión**: Directorio `.agent/` eliminado — contenido legacy duplicado en `.continue/`, sin consumidores.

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

## v3.6.0 ✅ Ollama Auto-Start F2-F4 COMPLETO + FileIndexWalker DB + Tests Core + EnvManager + Dependencias
- ✅ **Ollama F2-ESENCIAL (9 módulos)**: list_available_models, health dashboard, auto_repair, monitor_resources, schedule_health_check, benchmark_model, fallback_strategy, concurrent_request_limit, usage_statistics
- ✅ **Ollama F3-IMPORTANTE (7 módulos)**: detect_gpu, auto_scale_instances, check_container_health, configure_proxy, manage_multi_instance, set_custom_port, configure_tls
- ✅ **Ollama F4-COMPLEMENTARIO (7 módulos)**: send_webhook_notification, configure_ollama_host, get_custom_model_registry, auto_update_ollama, set_resource_limits, export_diagnostics, generate_recovery_script
- ✅ **FileIndexWalker**: Nueva clase en file_indexer.py con walk(), list_files(), find_files(), count_files(), get_directory_tree(), ensure_indexed()
- ✅ **Tests Servicios Core**: 12 suites, 60 tests en test_services_core.py
- ✅ **EnvManager**: get(), get_int(), get_bool(), get_float(), set(), reload(), singleton get_instance(). config.py migrado a EnvManager
- ✅ **requirements.txt**: Actualizado a versiones 2026 (pydantic 2.11, yt-dlp 2026, openai 1.78, etc.)
- **Cobertura total**: 209 módulos SIN IA + 160 módulos CON IA = 369 módulos totales
- **Tests totales**: 149 tests (89 existentes + 60 nuevos)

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
