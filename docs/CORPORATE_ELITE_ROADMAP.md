# 🚀 ROADMAP ELITE CORPORATE: PIPELINE DE TEXTO Y PERSISTENCIA (v3.0)

**Objetivo:** Alcanzar robustez industrial en el procesamiento, sincronización y análisis de transcripciones textuales.
**Arquitectura:** Text-First, Local-AI, Atomic-Persistence.

---

## 🔴 FASE 1: CRITICIDAD MÁXIMA - Resiliencia y Atocimidad (Hardening)
*Enfoque: Estabilidad de la base de datos y prevención de pérdida de datos.*

| ID | Módulo | Descripción Algorítmica | Prioridad |
|---|---|---|---|
| 1.1 | **Reconciliación Atómica (2PC)** | [IMPLEMENTADO] Sistema de transacciones distribuidas para integridad DB/Filesystem. | CRÍTICA |
| 1.2 | **Normalizador de Texto Universal** | [IMPLEMENTADO] Pipeline Regex de limpieza profunda para .vtt/.srt a MD. | CRÍTICA |
| 1.3 | **Validador de Integridad SHA-256** | [IMPLEMENTADO] Engine de hashing para deduplicación semántica. | ALTA |
| 1.4 | **Manejo de Errores con Backoff** | [IMPLEMENTADO] Lógica de reintentos exponenciales (2^n) para APIs. | ALTA |

---

## 🟠 FASE 2: ALTA PRIORIDAD - Gobernanza y Búsqueda Avanzada
*Enfoque: Control de metadatos y recuperación eficiente de información.*

| ID | Módulo | Descripción Algorítmica | Prioridad |
|---|---|---|---|
| 2.1 | **Indexación FTS5 Optimizada** | [EN PROCESO] Preparación de esquemas SQLite Virtual Tables. | ALTA |
| 2.2 | **Encriptación de Estado (AES-256)** | [IMPLEMENTADO] Wrapper de cifrado para persistencia segura. | MEDIA |
| 2.3 | **Auditoría Forense de Sync** | [IMPLEMENTADO] Logger JSON para trazabilidad total de cambios. | MEDIA |
| 2.4 | **Schema Migration Automática** | [IMPLEMENTADO] Migrador de esquemas basado en hash de versión. | ALTA |

---

## 🟡 FASE 3: MEDIA (COGNICIÓN) - Inteligencia Artificial Local (Ollama)
*Enfoque: Análisis semántico y valor añadido al texto extraído.*

| ID | Módulo | Descripción Algorítmica | Prioridad |
|---|---|---|---|
| 3.1 | **Chunking Semántico** | División de transcripciones largas en fragmentos con solapamiento (Sliding Window) para optimizar el contexto de la IA. | MEDIA |
| 3.2 | **Clasificador KDP Automático** | Inferencia local para asignar categorías KDP y nichos basándose en el análisis semántico de la transcripción. | MEDIA |
| 3.3 | **Extractor de Insights Críticos** | Generación automática de resúmenes, keywords y "Action Items" desde el texto limpio mediante Ollama. | MEDIA |
| 3.4 | **Detección de Sesgo y Calidad** | Evaluación algorítmica de la confiabilidad del contenido textual (Educativo vs. Promocional). | BAJA |

---

## 🟢 FASE 4: OPTIMIZACIÓN - CI/CD y Packaging Enterprise
*Enfoque: Automatización de entrega y robustez del ejecutable.*

| ID | Módulo | Descripción Algorítmica | Prioridad |
|---|---|---|---|
| 4.1 | **Smoke Tests Post-Build** | Validación automática de que el motor de persistencia y el extractor de texto funcionan tras el packaging. | ALTA |
| 4.2 | **Check de Integridad al Inicio** | Verificación SHA-256 de todos los módulos locales al arrancar la app para detectar corrupción. | MEDIA |
| 4.3 | **Scheduler de Sync Silencioso** | Orquestador de tareas en segundo plano para sincronizar la Base de Conocimiento sin afectar la UI (Threaded). | MEDIA |

---

## ✅ CRITERIOS DE ÉXITO (ELITE CORPORATE)
1. **Cero pérdida de texto:** Ante cortes de energía o red, el sistema recupera el estado exacto (Atomicidad).
2. **Búsqueda Instantánea:** <100ms para encontrar términos en 10,000+ transcripciones (FTS5).
3. **Privacidad Total:** El procesamiento de IA es 100% local, cumpliendo protocolos SOC2/ISO27001 (Ollama).
4. **Código Mantenible:** Aplicación estricta de SOLID para permitir la adición de nuevos "Text-Parsers" sin modificar el Core.