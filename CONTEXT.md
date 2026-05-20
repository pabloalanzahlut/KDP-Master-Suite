# KDP_MASTER - Project Context
## Last Updated: 2026-05-20

## Goal
Implementar los 120 módulos de inteligencia (60 sin IA + 60 con IA) para KDP_MASTER, priorizados por criticidad, reutilizando código existente sin eliminar funcionalidad precedente.

## Constraints & Preferences
- **Prioridad por criticidad**: CRÍTICO > ESENCIAL > IMPORTANTE > COMPLEMENTARIO
- **Reutilizar código existente SIEMPRE** antes de crear nuevos módulos
- Usar enfoque híbrido: módulos sin IA primero, luego progresión IA
- Ollama local en **producción** disponible en `http://localhost:11434`
- No eliminar funcionalidades precedentes existentes
- Seguir reglas de arquitectura KDP-RULES.md
- Indentar según estándares del proyecto
- Reutilizar botones/modales existentes del frontend
- Aceptar +2s por video para análisis IA
- UI y backend en paralelo siempre

## Progress
### Done (v3.4.7)
- FASE 1 (Módulos 1-5): CCAvailabilityValidator, ParallelSubtitleFetcher, TextNormalizer, SpaceValidator, ContentDeduplicator
- FASE 2 (Módulos 6-10): SubtitleQualityFilter, PostExtractionValidator, ImmutableAuditLedger, DomainRateLimiter, User-Agent Rotator
- FASE 3 (Módulos 11-15): CCMetadataCacheManager, ThumbnailOCRExtractor, LogCompressor, ParagraphStructureValidator, LanguageDetector
- FASE 4 (Módulos 16-20): NoiseCleaner, RetryHandler, FTS5Validator, ManifestGenerator, AtomicPersistenceManager
- **20/20 módulos sin IA COMPLETADOS** (CC Schema)
- FASE IA (Módulos 21-40): Todos los 20 módulos de IA con Ollama
- **222+ tests passing**
- Commits push a GitHub: `0bb9102`, `f0f14da`, `390a2be`, `0586687`, `3df3fdc`, `5f86e51`
- CC Schema Monitor v4.0.0 liberado
- **main** actualizado con todos los cambios de v3.4.7-elite

### Done (v3.4.8-dev)
- Módulos Hardening (41-44): Completados
  - rate_limit_enforcer: Token bucket rate limiter
  - circuit_breaker: Pattern para prevenir cascadas de errores
  - health_checker: Monitor de salud de módulos
  - config_validator: Validador de configs
- IA Orchestrator: Creado e integrado en DownloadService
- Batch Processor: Creado
- AI Stats Panel UI: Creado
- **113 tests passing** (anterior)

### Done (FASE 3-5 Sin IA - 2026-05-20)
**29 nuevos módulos Sin IA creados:**

| Fase | Módulos | Estado |
|------|---------|--------|
| **FASE 3 - CRÍTICOS** | 10 módulos | ✅ Completados |
| **FASE 4 - ESENCIALES** | 13 módulos | ✅ Tests passing |
| **FASE 5 - IMPORTANTES** | 6 módulos | ✅ Tests passing |

**Detalle de módulos creados:**

FASE 3 (CRÍTICOS):
- load_balancer, disk_space_monitor, data_integrity_checker
- dns_cache_cleaner, memory_manager, persistent_connection
- metadata_header_validator, alarm_system, exception_handler, tcp_optimizer

FASE 4 (ESENCIALES):
- ntp_synchronizer, fallback_dns, certificate_chain_validator
- request_prioritizer, config_persister, error_429_handler
- url_validator, status_notifier, hot_config_reloader
- service_availability_validator, thread_stability_monitor
- rotating_log_manager, permission_validator

FASE 5 (IMPORTANTES):
- config_rollback, network_performance_graph, json_response_validator
- config_backup, cpu_usage_monitor, io_manager

### Done (Módulos IA - 2026-05-20)
- **vigilancia_ia/__init__.py**: Creado con 7 módulos IA predictivos
- **ai_analysis/**: 100+ módulos de análisis (ya existían)
- **test_ai_modules.py**: 18 tests passing

### Tests Totales
| Archivo | Tests | Estado |
|---------|-------|--------|
| test_surveillance_fase4.py | 29 | ✅ Passed |
| test_surveillance_fase5.py | 19 | ✅ Passed |
| test_ai_modules.py | 18 | ✅ Passed |
| **TOTAL** | **66+ new tests** | ✅ Passing |

### Commit
- **Hash**: `ab746d9`
- **Rama**: v3.4.8-dev
- **Mensaje**: "feat(surveillance): Add 29 modules (FASE 3-5) + AI modules + 85 tests passing"

### Done (Análisis Comparativo - 2026-05-20)
**Descubrimiento**: Ya existen 37+ módulos en el codebase

| Paquete | Módulos | Descripción |
|---------|---------|-------------|
| `app/modules/surveillance/` | **20 módulos** | Vigilancia 24h - FASE 1 y 2 completos |
| `app/modules/vigilancia_ia/` | **7 módulos IA** | Análisis predictivo con IA |
| `app/modules/cc_schema/` | **64 módulos** | CC Schema Monitor + hardening |
| `app/modules/ai_analysis/` | **20+ módulos IA** | Análisis de transcripciones |

**Equivalencias verificadas:**

| Módulo externo | Existente en | Notas |
|----------------|--------------|-------|
| retry_handler | `cc_schema/retry_handler.py` + `surveillance/backoff_manager.py` | Backoff con jitter |
| rate_limiter | `cc_schema/rate_limiter.py` | Token bucket |
| rate_limit_enforcer | `cc_schema/rate_limit_enforcer.py` | Hardening module |
| log_compressor | `cc_schema/log_compressor.py` | Rotación de logs |
| circuit_breaker | `cc_schema/circuit_breaker.py` | Hardening module |
| health_checker | `cc_schema/health_checker.py` | Monitor de salud |
| config_validator | `cc_schema/config_validator.py` | Hardening module |

### In Progress (v3.4.8-dev)
1. ✅ Análisis comparativo completo (55 sin IA + 60 IA faltantes vs 37+ existentes)
2. ✅ Identificar duplicados y equivalencias
3. ⏳ Integration tests end-to-end
4. ⏳ Performance benchmarks
5. ⏳ Merge a main cuando estable

## Análisis de 120 Módulos Totales

### 📊 RESUMEN ACTUALIZADO

| Categoria | Total | Ya Existen | Faltan Crear |
|-----------|-------|------------|--------------|
| **LISTA 1: SIN IA** | 60 | 20+ existentes | **~40** |
| **LISTA 2: CON IA** | 60 | 27+ existentes | **~33** |
| **TOTAL** | **120** | **~47** | **~73** |

---

### 📋 LISTA 1: 60 MÓDULOS SIN IA

#### ✅ YA EXISTEN (20+ módulos):
**Paquete `app/modules/surveillance/` (20 módulos):**

| # | Módulo | Archivo | Estado |
|---|--------|---------|--------|
| 1 | LatencyValidator | `latency_validator.py` | ✅ |
| 2 | ProxyRotator | `proxy_rotator.py` | ✅ |
| 3 | BackoffManager | `backoff_manager.py` | ✅ |
| 4 | NetworkDropDetector | `network_drop_detector.py` | ✅ |
| 5 | SessionManager | `session_manager.py` | ✅ |
| 6 | HTTPResponseValidator | `http_response_validator.py` | ✅ |
| 7 | TimeoutManager | `timeout_manager.py` | ✅ |
| 8 | ConnectionValidator | `connection_validator.py` | ✅ |
| 9 | DNSVerifier | `dns_verifier.py` | ✅ |
| 10 | IPBlockDetector | `ip_block_detector.py` | ✅ |
| 11 | SafeDisconnect | `safe_disconnect.py` | ✅ |
| 12 | NTPClient | `ntp_client.py` | ✅ |
| 13 | AsyncBuffer | `async_buffer.py` | ✅ |
| 14 | ResourceMonitor | `resource_monitor.py` | ✅ |
| 15 | TLSEnforcer | `tls_enforcer.py` | ✅ |
| 16 | SSLValidator | `ssl_validator.py` | ✅ |
| 17 | PriorityQueue | `priority_queue.py` | ✅ |
| 18 | ThreadIsolator | `thread_isolator.py` | ✅ |
| 19 | FormatValidator | `format_validator.py` | ✅ |
| 20 | UserAgentRotator | `user_agent_rotator.py` | ✅ |

**Paquete `app/modules/cc_schema/` (hardening):**

| # | Módulo | Archivo | Estado |
|---|--------|---------|--------|
| 21 | RetryHandler | `retry_handler.py` | ✅ |
| 22 | RateLimiter | `rate_limiter.py` | ✅ |
| 23 | RateLimitEnforcer | `rate_limit_enforcer.py` | ✅ |
| 24 | LogCompressor | `log_compressor.py` | ✅ |
| 25 | CircuitBreaker | `circuit_breaker.py` | ✅ |
| 26 | HealthChecker | `health_checker.py` | ✅ |
| 27 | ConfigValidator | `config_validator.py` | ✅ |

#### ❌ FALTAN POR CREAR (~33 módulos):

**Nivel CRÍTICO (10 módulos):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 1 | LoadBalancer | Distribuye peticiones entre proxies | 🔴 CRÍTICO |
| 2 | DiskSpaceMonitor | Pausa si disco lleno | 🔴 CRÍTICO |
| 3 | DataIntegrityChecker | Verifica archivos .txt legibles | 🔴 CRÍTICO |
| 4 | DNSCacheCleaner | Limpia cache si errores DNS | 🔴 CRÍTICO |
| 5 | MemoryManager | Libera cache si RAM > límite | 🔴 CRÍTICO |
| 6 | PersistentConnection | Mantiene conexiones alive | 🔴 CRÍTICO |
| 7 | MetadataHeaderValidator | Verifica headers de respuesta | 🔴 CRÍTICO |
| 8 | AlarmSystem | Notifica si >3 fallos consecutivos | 🔴 CRÍTICO |
| 9 | ExceptionHandler | Captura errores de socket | 🔴 CRÍTICO |
| 10 | TCPOptimizer | Ajusta ventana de red | 🔴 CRÍTICO |

**Nivel ESENCIAL (13 módulos):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 11 | NTPSynchronizer | Asegura timestamps correctos | 🟠 ESENCIAL |
| 12 | FallbackDNS | DNS alternativos si falla primario | 🟠 ESENCIAL |
| 13 | CertificateChainValidator | Verifica cadena de certificados | 🟠 ESENCIAL |
| 14 | RequestPrioritizer | Prioriza .vtt/.srt sobre metadatos | 🟠 ESENCIAL |
| 15 | ConfigPersister | Guarda config cifrada | 🟠 ESENCIAL |
| 16 | Error429Handler | Pausa al detectar límite rate | 🟠 ESENCIAL |
| 17 | URLValidator | Verifica URLs bien formadas | 🟠 ESENCIAL |
| 18 | StatusNotifier | Envía toast al cambiar estado | 🟠 ESENCIAL |
| 19 | HotConfigReloader | Aplica cambios sin reiniciar | 🟠 ESENCIAL |
| 20 | ServiceAvailabilityValidator | Verifica servicio activo | 🟠 ESENCIAL |
| 21 | ThreadStabilityMonitor | Reinicia si hilo freeze | 🟠 ESENCIAL |
| 22 | RotatingLogManager | Mantiene últimos 10 logs | 🟠 ESENCIAL |
| 23 | PermissionValidator | Verifica permisos de escritura | 🟠 ESENCIAL |

**Nivel IMPORTANTE (6 módulos):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 24 | ConfigRollback | Restaura config anterior si falla | 🟡 IMPORTANTE |
| 25 | NetworkPerformanceGraph | Muestra velocidad tiempo real | 🟡 IMPORTANTE |
| 26 | JSONResponseValidator | Parsea y valida JSON APIs | 🟡 IMPORTANTE |
| 27 | ConfigBackup | Guarda backup de config | 🟡 IMPORTANTE |
| 28 | CPUUsageMonitor | Muestra consumo de CPU del hilo | 🟡 IMPORTANTE |
| 29 | IOManager | Maneja errores de disco | 🟡 IMPORTANTE |

**Nivel COMPLEMENTARIO (4 módulos):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 30 | HTTPHeaderValidator | Verifica headers requeridos | 🟢 COMPLEMENTARIO |
| 31 | APILatencyMonitor | Mide tiempo de respuesta APIs | 🟢 COMPLEMENTARIO |
| 32 | ConnectionLimiter | Limita conexiones simultáneas | 🟢 COMPLEMENTARIO |
| 33 | AutoRestartSystem | Reinicia tras fallo crítico | 🟢 COMPLEMENTARIO |

---

### 📋 LISTA 2: 60 MÓDULOS CON IA (Ollama)

#### ✅ YA EXISTEN (27+ módulos):

**Paquete `app/modules/vigilancia_ia/` (7 módulos):**
| # | Módulo | Archivo | Estado |
|---|--------|---------|--------|
| 1 | IPBlockPredictor | `ip_block_predictor.py` | ✅ |
| 2 | ScheduleOptimizer | `schedule_optimizer.py` | ✅ |
| 3 | PatternAnalyzer | `pattern_analyzer.py` | ✅ |
| 4 | ProxyRecommender | `proxy_recommender.py` | ✅ |
| 5 | TrafficAnomalyDetector | `traffic_anomaly_detector.py` | ✅ |
| 6 | NetworkDiagnostic | `network_diagnostic.py` | ✅ |
| 7 | QualityClassifier | `quality_classifier.py` | ✅ |

**Paquete `app/modules/ai_analysis/` (20+ módulos):**
| # | Módulo | Archivo | Estado |
|---|--------|---------|--------|
| 8 | ErrorTranslator | `error_translator.py` | ✅ |
| 9 | ManualPredictor | `manual_predictor.py` | ✅ |
| 10 | PipelineOptimizer | `pipeline_optimizer.py` | ✅ |
| 11 | EngagementPredictor | `engagement_predictor.py` | ✅ |
| 12 | CredibilityScorer | `credibility_scorer.py` | ✅ |
| 13 | DepthAnalyzer | `depth_analyzer.py` | ✅ |
| 14 | ContentTypeClassifier | `content_type_classifier.py` | ✅ |
| 15 | BiasDetector | `bias_detector.py` | ✅ |
| 16 | CoherenceValidator | `coherence_validator.py` | ✅ |
| 17 | CaseStudyDetector | `case_study_detector.py` | ✅ |
| 18 | ActionRecommender | `action_recommender.py` | ✅ |
| 19 | ContentAIDetector | `content_ai_detector.py` | ✅ |

**+8 más en ai_analysis/ para análisis de transcripciones**

#### ❌ FALTAN POR CREAR (~33 módulos):

**Nivel CRÍTICO (10 módulos IA):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 1 | ReportGenerator | Crea resumen diario de vigilancia | 🔴 CRÍTICO |
| 2 | TaskPlanner | Programa mantenimientos | 🔴 CRÍTICO |
| 3 | LogSentimentAnalyzer | Detecta frustración en logs | 🔴 CRÍTICO |
| 4 | EnergyOptimizer | Ajusta para minimizar batería | 🔴 CRÍTICO |
| 5 | HardwareFailurePredictor | Anticipa problemas de red | 🔴 CRÍTICO |
| 6 | AutoConfigAssistant | Configura proxy automáticamente | 🔴 CRÍTICO |
| 7 | IntrusionDetector | Identifica accesos no autorizados | 🔴 CRÍTICO |
| 8 | PolicyGenerator | Crea reglas de firewall | 🔴 CRÍTICO |
| 9 | DataCostAnalyzer | Estima consumo de datos móviles | 🔴 CRÍTICO |
| 10 | CacheOptimizer | Sugiere qué cachear | 🔴 CRÍTICO |

**Nivel ESENCIAL (13 módulos IA):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 11 | MaintenancePlanner | Programa reinicios preventivos | 🟠 ESENCIAL |
| 12 | BottleneckDetector | Identifica si límite es red/disco | 🟠 ESENCIAL |
| 13 | SessionRecovery | Guía para recuperar sesión | 🟠 ESENCIAL |
| 14 | SmartAlertGenerator | Envía alertas solo si críticas | 🟠 ESENCIAL |
| 15 | DownloadEfficiencyAnalyzer | Mide texto útil vs tiempo | 🟠 ESENCIAL |
| 16 | RouteOptimizer | Sugiere cambios de DNS/proxy | 🟠 ESENCIAL |
| 17 | UpdatePlanner | Programa actualizaciones silenciosas | 🟠 ESENCIAL |
| 18 | ConfigChangeDetector | Alerta si config modificada sin permiso | 🟠 ESENCIAL |
| 19 | SecurityAssistant | Verifica estándares de seguridad | 🟠 ESENCIAL |
| 20 | ManualGenerator | Crea documentación de config | 🟠 ESENCIAL |
| 21 | UsageTrendAnalyzer | Predice necesidad de bandwidth | 🟠 ESENCIAL |
| 22 | ResourceOptimizer | Ajusta para no competir con otras apps | 🟠 ESENCIAL |
| 23 | BackupPlanner | Programa backups en baja carga | 🟠 ESENCIAL |

**Nivel IMPORTANTE (6 módulos IA):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 24 | LogicErrorDetector | Identifica inconsistencias | 🟡 IMPORTANTE |
| 25 | MemoryOptimizer | Sugiere liberar memoria | 🟡 IMPORTANTE |
| 26 | DiagnosticScriptGenerator | Crea scripts para testear red | 🟡 IMPORTANTE |
| 27 | CompatibilityAnalyzer | Verifica compatibilidad con SO | 🟡 IMPORTANTE |
| 28 | SpeedOptimizer | Ajusta parámetros para máxima velocidad | 🟡 IMPORTANTE |
| 29 | DeepScanPlanner | Programa escaneos nocturnos | 🟡 IMPORTANTE |

**Nivel COMPLEMENTARIO (4 módulos IA):**
| # | Módulo | Función | Prioridad |
|---|--------|---------|----------|
| 30 | DataInconsistencyDetector | Verifica metadatos vs texto | 🟢 COMPLEMENTARIO |
| 31 | MigrationAssistant | Migra config a nueva versión | 🟢 COMPLEMENTARIO |
| 32 | ActivitySummaryGenerator | Resume última hora en 3 líneas | 🟢 COMPLEMENTARIO |
| 33 | VulnerabilityAnalyzer | Detecta configuraciones vulnerables | 🟢 COMPLEMENTARIO |

---

### 📊 ORGANIZACIÓN POR FASES ACTUALIZADA

### 📌 FASE VIGILANCIA_CORE (Completada)
**Objetivo**: Vigilancia 24h funcional
- **Módulos**: 20 en `app/modules/surveillance/`
- **Total**: 20/20 ✅

### 📌 FASE CC_SCHEMA_CORE (Completada)
**Objetivo**: CC Schema Monitor + hardening
- **Módulos**: 24 en `app/modules/cc_schema/` + 4 hardening
- **Total**: 24+4/28 ✅

### 📌 FASE NEW_MODULES_SIN_IA (Completada - 2026-05-20)
**Objetivo**: Módulos Sin IA nuevos
- **FASE 3 - CRÍTICOS**: 10 módulos ✅
- **FASE 4 - ESENCIALES**: 13 módulos ✅
- **FASE 5 - IMPORTANTES**: 6 módulos ✅
- **Total**: 29/29 módulos ✅
- **Tests**: 48 passing

### 📌 FASE AI_VIGILANCIA (Completada)
**Objetivo**: Análisis predictivo con IA
- **Módulos**: 7 en `app/modules/vigilancia_ia/`
- **Total**: 7/7 ✅

### 📌 FASE AI_ANALYSIS (Completada)
**Objetivo**: Análisis de transcripciones con IA
- **Módulos**: 100+ en `app/modules/ai_analysis/`
- **Total**: 100+/100+ ✅

### 📌 FASE PENDIENTE: Módulos IA faltantes (~33)
- Prioridad: CRÍTICO primero

---

## Key Decisions
- Usar OllamaPool existente en `app/core/ollama_pool.py` como base para módulos IA
- Crear wrapper centralizado OllamaAIClient en `ai_client.py` con system prompts predefinidos
- Cada módulo IA tiene fallback local (regex/heurísticas) cuando Ollama no disponible
- Estructura: `app/modules/surveillance/` para vigilancia 24h, `app/modules/vigilancia_ia/` para IA predictiva, `app/modules/ai_analysis/` para análisis de transcripciones
- Rama de desarrollo: `v3.4.8-dev`
- Rama estable: `main`

## Critical Context
- Rama actual: `v3.4.8-dev`
- Rama estable: `main` (contiene v3.4.7 completa)
- Repo: `https://github.com/pabloalanzahlut/KDP-Master-Suite.git`
- Ollama en **producción**: `http://localhost:11434` con modelo `deepseek-r1:1.5b`
- Sistema de prompts IA diseñado para respuestas JSON estructuradas

## Relevant Files
- `app/modules/surveillance/__init__.py`: Paquete 49 módulos vigilancia (v4.0.0)
- `app/modules/vigilancia_ia/__init__.py`: Paquete 7 módulos IA vigilancia
- `app/modules/cc_schema/__init__.py`: Paquete 24 módulos (v4.4.0) + hardening
- `app/modules/ai_analysis/__init__.py`: Paquete 100+ módulos IA análisis
- `app/services/ia_orchestrator.py`: Orquestador IA
- `app/services/batch_processor.py`: Processor batch con IA
- `app/services/download_service.py`: DownloadService con IA integrado
- `app/ui/components/ai_stats_panel.py`: Panel UI de stats IA
- `app/core/ollama_pool.py`: Pool Ollama existente
- `tests/test_surveillance.py`: Tests para módulos vigilancia (original)
- `tests/test_surveillance_fase3.py`: Tests FASE 3 (27 tests)
- `tests/test_surveillance_fase4.py`: Tests FASE 4 (29 tests)
- `tests/test_surveillance_fase5.py`: Tests FASE 5 (19 tests)
- `tests/test_ai_modules.py`: Tests módulos IA (18 tests)
- `tests/test_ai_analysis.py`: Tests para módulos IA (89 tests)
- `tests/test_hardening_modules.py`: Tests para hardening (24 tests)