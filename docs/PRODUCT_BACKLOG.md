# PRODUCT BACKLOG — KDP Master Suite

**Versión:** 3.5.2  
**Última actualización:** 2026-05-24  
**Cambios:** 8 Servicios Core + 10 Elite Corporate + FASE P0/P1/P2 Tcl/Tk + Ollama Auto-Start F1 + FASE SYNC F1/F2/F3 (Sync, Error, Audit, Metrics, IA Prediction)

---

## ✅ Sprints Completados (v3.4.x)

| ID | Historia de Usuario | Prioridad | Versión | Estado |
|---|---|---|---|---|
| US-001 | Como usuario, quiero que la cola de descargas reencole los fallidos automáticamente | Must | v2.5.1 | ✅ |
| US-002 | Como usuario, quiero ver el progreso de búsqueda sin que la UI se congele | Must | v2.5.1 | ✅ |
| US-010 | Ollama Auto-Start con toggle, polling, retry y graceful shutdown | Must | v3.5.0 | ✅ |
| US-011 | 8 Servicios Core de Orquestación (120+ módulos) | Must | v3.4.10 | ✅ |
| US-012 | 10 Funcionalidades Elite Corporate (filtros, métricas, cooldown) | Should | v3.4.10 | ✅ |
| US-013 | Cache persistente Tcl/Tk para builds 3x más rápidos | Should | v3.4.11 | ✅ |
| US-014 | Validación de schema build_config.json y diagnóstico Tcl/Tk | Should | v3.4.12 | ✅ |
| US-015 | Soporte multi-plataforma Tcl/Tk (Linux, macOS, Conda) | Should | v3.4.13 | ✅ |
| US-016 | Alertas de obsolescencia (Python EOL, Tcl mínimo) | Could | v3.4.13 | ✅ |
| US-024 | SyncEngine: 15 módulos SIN IA (reconciliación atómica, conflictos, backoff) | Must | v3.5.0 | ✅ |
| US-025 | ErrorHandlerEngine: 15 módulos SIN IA (clasificación, recuperación, forense) | Must | v3.5.0 | ✅ |
| US-026 | AuditEngine: 15 módulos SIN IA (auditoría ISO 27001, compliance, health) | Must | v3.5.1 | ✅ |
| US-027 | MetricsEngine: 15 módulos SIN IA (métricas, benchmarking, diagnóstico) | Must | v3.5.1 | ✅ |
| US-028 | SemanticEngine IA: 10 módulos CON IA (predicción fallos, clasificación semántica) | Must | v3.5.2 | ✅ |
| US-029 | AIWorkflow IA: 10 módulos CON IA (alertas proactivas, recuperación inteligente) | Must | v3.5.2 | ✅ |
| US-030 | AIGovernance IA: 10 módulos CON IA (forense, corrupción, duplicados semánticos) | Must | v3.5.2 | ✅ |

## Próximo Sprint (v3.5.x)

| ID | Historia de Usuario | Prioridad | Esfuerzo |
|---|---|---|---|
| US-020 | Completar Ollama Auto-Start F2-F4 (módulos 11-33) | Must | 20h |
| US-021 | UIUX Elite Corporate Fase 1 (Paleta comandos, Tour, Centro actividad) | Should | 16h |
| US-022 | Exportación KB a PDF profesional | Could | 8h |
| US-023 | Panel de configuración UI sin editar JSON | Should | 4h | |

## Backlog General

### Épica: Pipeline de Contenido
- Bulk processing de archivos con barra de progreso individual
- Detección de contenido duplicado entre canales
- Extracción de metadata enriquecida (título, descripción, tags, duración)
- Validación de integridad post-descarga (checksum MD5)
- Filtros por palabras clave en monitor

### Épica: Agentes GEM
- Ejecutar prompts de agentes directamente desde la UI
- Historial de ejecuciones de agentes
- Plantillas de agentes personalizables por el usuario

### Épica: Monitor Mejorado
- Programación horaria (configurar ventanas de monitoreo)
- Alertas configurables por canal
- Estadísticas de frecuencia de publicación

### Épica: Dashboard y Exportación
- Dashboard web responsive (móvil/tablet)
- Exportación de KB a PDF profesional
- Gráficos de tendencias de canales

## Deuda Técnica

| ID | Descripción | Impacto | Esfuerzo |
|---|---|---|---|
| DT-001 | Migrar gui_app.py (~4000 líneas) a main_window.py como entry point definitivo | Alto | 20h |
| DT-002 | Eliminar código duplicado residual en gui_app.py | Medio | 4h |
| DT-003 | Agregar tests automatizados para servicios core | Alto | 15h |
| DT-004 | Indexar archivos en DB para búsqueda instantánea | Medio | 6h |
| DT-005 | Migrar contenido de archivos MD a knowledge_entries DB | Bajo | 2h |
| DT-006 | Reemplazar after(86400000) recursivo con scheduler adecuado | Medio | 2h |
