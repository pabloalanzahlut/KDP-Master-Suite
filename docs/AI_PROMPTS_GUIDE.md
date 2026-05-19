# 📖 Guía de Prompts IA - KDP Master Suite v3.4.8

**Versión:** 3.4.8-dev
**Fecha:** 2026-05-19
**Estado:** Activo

---

## 1. INTRODUCCIÓN

### 1.1 Cómo Funcionan los Prompts en KDP_MASTER

KDP_MASTER utiliza un pipeline de IA híbrido que combina **Ollama local** con **fallbacks locales** (heurísticas/regex):

```
Usuario → Módulo IA → Ollama (local) → Fallback (si no disponible)
```

**Arquitectura de Prompts del Sistema:**
- Cada módulo IA tiene un `system_prompt` predefinido en `ai_client.py`
- Los prompts están optimizados para respuestas JSON estructuradas
- Temperature: 0.3 (balance precisión/creatividad)
- Max tokens: 512 (suficiente para respuestas JSON)

### 1.2 IA Local vs Fallback

| Escenario | Comportamiento |
|-----------|-----------------|
| Ollama disponible | Ejecuta análisis con modelo `deepseek-r1:1.5b` |
| Ollama no disponible | Usa heurísticas locales basadas en reglas |
| Timeout (>180s) | Fallback automático a lógica determinista |

**Configuración de Modelo:**
```python
# Variables de entorno
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=deepseek-r1:1.5b
```

### 1.3 Parámetros de Configuración

| Parámetro | Valor Default | Descripción |
|-----------|---------------|-------------|
| `model` | `deepseek-r1:1.5b` | Modelo Ollama a usar |
| `temperature` | `0.3` | Creatividad de respuesta |
| `max_tokens` | `512` | Longitud máxima de respuesta |
| `timeout` | `180` | Timeout en segundos |
| `base_url` | `http://localhost:11434` | URL de Ollama |

**Testing de Prompts:**
```python
from app.modules.ai_analysis.ai_client import OllamaAIClient

client = OllamaAIClient()
result = client.analyze("texto de prueba", "density")
print(result.metadata)  # {'score': 8, 'reason': '...'}
```

---

## 2. CATÁLOGO DE PROMPTS

### 2.1 Módulos de Análisis de Contenido (1-20)

| # | Módulo | Prompt Key | Funcionalidad |
|---|--------|------------|---------------|
| 1 | InfoDensityClassifier | `density` | Score 1-10 de densidad informativa |
| 2 | NoiseSignalDetector | `noise` | Señal vs Ruido en contenido |
| 3 | SemanticChunker | `chunk` | Segmentación semántica de texto |
| 4 | JargonTranslator | `jargon` | Traducción de jerga técnica |
| 5 | NERExtractor | `ner` | Entidades nombradas (herramientas, métricas) |
| 6 | ContentTypeClassifier | `type` | Clasificación tutorial/case study/teoría |
| 7 | ManualPredictor | `manual` | Predice valor para manual KDP |
| 8 | BiasDetector | `bias` | Detección de sesgo promocional |
| 9 | TagGenerator | `tags` | Generación de tags semánticos |
| 10 | CoherenceValidator | `coherence` | Validación de coherencia temática |
| 11 | KBFusion | `fusion` | Fusión con base de conocimiento |
| 12 | PlagiarismDetector | `plagiarism` | Detección de duplicados internos |
| 13 | ExecSummaryGenerator | `summary` | Resumen ejecutivo de 3 líneas |
| 14 | ErrorTranslator | `error` | Traduce errores a soluciones |
| 15 | UrgencyClassifier | `urgency` | Clasifica urgencia de procesamiento |
| 16 | TimePredictor | `time` | Predice tiempo de chunking |
| 17 | StaleDetector | `stale` | Detecta información obsoleta |
| 18 | ValidationQuiz | `quiz` | Genera preguntas de validación |
| 19 | ActionRecommender | `action` | Recomienda acción post-extracción |
| 20 | DepthAnalyzer | `depth` | Analiza profundidad del contenido |

### 2.2 Módulos de Gestión de Cola (21-40)

| # | Módulo | Tipo | Prompt Key | Funcionalidad |
|---|--------|------|------------|---------------|
| 21 | UndoRedoManager | SIN IA | N/A | Stack de deshacer/rehacer |
| 22 | ProcessProtection | SIN IA | N/A | Bloquea eliminación si proceso activo |
| 23 | RemovalAuditLogger | SIN IA | N/A | Registra eliminaciones en auditoría |
| 24 | ResidualCleanup | SIN IA | N/A | Limpia archivos .part temporales |
| 25 | PatternBulkRemover | SIN IA | N/A | Eliminación masiva por criterios |
| 26 | KBDependencyValidator | SIN IA | N/A | Advierte si elemento tiene KB activa |
| 27 | MultiClientSync | SIN IA | N/A | Sincronización multi-cliente |
| 28 | RecycleBinManager | SIN IA | N/A | Papelera con expiración 24h |
| 29 | DynamicPriorityController | SIN IA | N/A | Recalcula prioridades tras eliminar |
| 30 | SystemResourceReleaser | SIN IA | N/A | Libera memoria y procesos |
| 31 | SmartRemoveSuggester | IA | `remove_suggest` | Sugiere qué quitar por IA |
| 32 | PreRemovalValidator | IA | `pre_validate` | Valida impacto pre-eliminación |
| 33 | IntelligentRecover | IA | `recover` | Recomienda restaurar eliminados |
| 34 | ObsolescenceDetector | IA | `obsolete` | Detecta contenido desactualizado |
| 35 | CategoryImpactAnalyzer | IA | `category_impact` | Impacto en categorías KDP |
| 36 | KnowledgeLossPreventer | IA | `knowledge_loss` | Advierte pérdida de conocimiento |
| 37 | ReplacementRecommender | IA | `replacement` | Sugiere alternativas |
| 38 | RemovalReasonClassifier | IA | `remove_reason` | Clasifica motivo de eliminación |
| 39 | PostRemovalOptimizer | IA | `post_optimize` | Reorganiza cola post-eliminación |
| 40 | RegretPredictor | IA | `regret` | Predice arrepentimiento del usuario |

---

## 3. SYSTEM PROMPTS DETALLADOS

### 3.1 Prompts de Análisis de Contenido

#### InfoDensityClassifier (Módulo 1)
```python
"Eres un clasificador de densidad informativa. Analiza el texto y asigna un score 1-10 basado en utilidad para nicho KDP. Responde SOLO con JSON: {\"score\": X, \"reason\": \"...\"}"
```

**Ejemplo de Input:**
```python
text = "En este video de 15 minutos aprenderás los fundamentos de la Ley de Hooke, "
       "incluyendo la fórmula F = -kx, ejemplos prácticos de resortes, y cómo "
       "aplicarla en problemas de física universitaria."
```

**Ejemplo de Output:**
```json
{"score": 8, "reason": "Contenido denso con fórmula, ejemplos y aplicación práctica"}
```

#### NoiseSignalDetector (Módulo 2)
```python
"Eres un detector de ruido vs señal. Identifica si el texto es contenido educativo real o spam/promocional. Responde SOLO con JSON: {\"signal\": true/false, \"reason\": \"...\"}"
```

#### SemanticChunker (Módulo 3)
```python
"Eres un chunker inteligente. Divide el texto en segmentos óptimos por ideas. Responde SOLO con JSON: {\"chunks\": [\"...\"], \"count\": N}"
```

### 3.2 Prompts de Gestión de Cola (Módulos 31-40)

#### SmartRemoveSuggester (Módulo 31)
```python
"Eres un asistente de limpieza de cola. Analiza la cola de descargas y sugiere qué elementos quitar por baja relevancia o calidad. Responde SOLO con JSON: {\"suggestions\": [{\"video_id\": \"...\", \"reason\": \"...\", \"priority\": \"high/medium/low\"}], \"total_savings\": \"X MB\"}"
```

#### PreRemovalValidator (Módulo 32)
```python
"Valida el impacto de eliminar un video. Analiza sus metadatos, categoría, y relaciones en KB. Responde SOLO con JSON: {\"safe_to_remove\": true/false, \"impact_score\": X, \"warnings\": [\"...\"], \"affected_modules\": [\"...\"]}"
```

#### KnowledgeLossPreventer (Módulo 36)
```python
"Advierte si eliminar un elemento causará pérdida de conocimiento crítico. Analiza la cola actual y detecta únicos fuentes de información. Responde SOLO con JSON: {\"will_lose_knowledge\": true/false, \"lost_topics\": [\"...\"], \"severity\": \"critical/high/medium/low\", \"alternatives\": [\"...\"]}"
```

#### CategoryImpactAnalyzer (Módulo 35)
```python
"Calcula el impacto de eliminar un video en la distribución de las 18 categorías KDP. Responde SOLO con JSON: {\"category_affected\": \"...\", \"new_distribution\": {...}, \"balance_change\": \"positive/negative/neutral\"}"
```

---

## 4. CASOS DE USO POR PERFIL

### 4.1 PRINCIPIANTE (0-50 videos)

**Caso 1: "No sé por dónde empezar"**
```python
from app.modules.ai_analysis.info_density_classifier import InfoDensityClassifier

classifier = InfoDensityClassifier()
result = classifier.analyze(video_metadata)
# Output: score 1-10, reason
```

**Caso 2: "Todo parece importante"**
```python
from app.modules.ai_analysis.noise_signal_detector import NoiseSignalDetector

detector = NoiseSignalDetector()
result = detector.analyze(subtitle_text)
# Output: signal: true/false, reason
```

**Caso 3: "Tengo miedo de perder algo valioso"**
```python
from app.modules.ai_removal.knowledge_loss_preventer import KnowledgeLossPreventer

preventer = KnowledgeLossPreventer()
result = preventer.analyze(queue, video_to_remove)
# Output: will_lose_knowledge, lost_topics, severity
```

**Caso 4: "¿Cómo sé si este video ya lo procesé?"**
```python
from app.modules.cc_schema.content_deduplicator import ContentDeduplicator

dedup = ContentDeduplicator()
result = dedup.check_duplicate(video_url)
# Output: is_duplicate, existing_video_id
```

### 4.2 INTERMEDIO (50-200 videos)

**Caso 1: "Tengo muchos duplicados sin saberlo"**
```python
from app.modules.ai_analysis.plagiarism_detector import PlagiarismDetector

detector = PlagiarismDetector()
result = detector.scan_queue(queue_items)
# Output: duplicate_groups, similarity_scores
```

**Caso 2: "Quiero filtrar por calidad"**
```python
from app.modules.cc_schema.subtitle_quality_filter import SubtitleQualityFilter

quality_filter = SubtitleQualityFilter()
result = quality_filter.filter(subtitle_data)
# Output: quality_score, passes_threshold
```

**Caso 3: "Necesito traducir jerga técnica"**
```python
from app.modules.ai_analysis.jargon_translator import JargonTranslator

translator = JargonTranslator()
result = translator.translate(subtitle_text, target_domain="legal")
# Output: translated_text, terms_mapped
```

**Caso 4: "Mi cola está desorganizada"**
```python
from app.modules.ai_analysis.content_type_classifier import ContentTypeClassifier

classifier = ContentTypeClassifier()
result = classifier.classify(video_metadata)
# Output: content_type, confidence
```

### 4.3 AVANZADO (500+ videos)

**Caso 1: "Sugiéreme qué limpiar de mi cola"**
```python
from app.modules.ai_removal.smart_remove_suggester import SmartRemoveSuggester

suggester = SmartRemoveSuggester()
result = suggester.analyze(queue_data)
# Output: suggestions[], total_savings
```

**Caso 2: "Automatiza el procesamiento nightly"**
```python
from app.services.batch_processor import BatchProcessor

processor = BatchProcessor(schedule="nightly")
processor.run_ai_analysis(queue)
# Output: processed_count, errors[]
```

**Caso 3: "Predice qué contenido necesito"**
```python
from app.modules.ai_analysis.trend_analyzer import TrendAnalyzer

analyzer = TrendAnalyzer()
result = analyzer.predict_gaps(queue_history)
# Output: recommended_topics[], confidence
```

**Caso 4: "Detecta contenido obsoleto automáticamente"**
```python
from app.modules.ai_removal.obsolescence_detector import ObsolescenceDetector

detector = ObsolescenceDetector()
result = detector.scan(queue)
# Output: stale_items[], reason, last_updated
```

### 4.4 CORPORATE (Equipo 5+ personas)

**Caso 1: "Auditoría de eliminaciones"**
```python
from app.modules.queue_management.removal_audit_logger import RemovalAuditLogger

logger = RemovalAuditLogger()
logger.log_removal(video_id, user_id, reason, metadata)
# Output: audit_id, timestamp
```

**Caso 2: "Sincronización en tiempo real"**
```python
from app.modules.queue_management.multi_client_sync import MultiClientSync

sync = MultiClientSync()
sync.broadcast_removal(client_id, video_id)
# Output: clients_notified[]
```

**Caso 3: "Reports de uso de IA"**
```python
from app.ui.components.ai_stats_panel import AIStatsPanel

stats = AIStatsPanel()
stats.display_usage_report()
# Output: metrics_dashboard
```

---

## 5. CÓMO CREAR TUS PROPIOS PROMPTS

### 5.1 Anatomía de un Prompt KDP_MASTER

```
[SYSTEM PROMPT] + [USER PROMPT] → [JSON OUTPUT]
```

**Componentes:**
1. **System Prompt**: Rol y comportamiento del modelo
2. **User Prompt**: Input del usuario + contexto
3. **Output Format**: JSON estructurado

### 5.2 Guía Paso a Paso

**Paso 1: Definir Objetivo**
- ¿Qué problema resuelves?
- ¿Qué formato de salida necesitas?

**Paso 2: Escribir System Prompt**
```python
SYSTEM_PROMPT = """Eres un clasificador especializado para KDP.
Analiza el texto y responde en JSON con la estructura:
{"category": "...", "confidence": 0.0-1.0, "reason": "..."}"""
```

**Paso 3: Definir Output Format**
```python
OUTPUT_SCHEMA = {
    "category": "str",
    "confidence": "float (0.0-1.0)",
    "reason": "str"
}
```

**Paso 4: Testing y Ajuste**
```python
client = OllamaAIClient()
result = client.analyze(
    text=sample_text,
    analysis_type="custom",  # Agregar en SYSTEM_PROMPTS
    custom_prompt=YOUR_SYSTEM_PROMPT
)
```

### 5.3 Plantillas Reutilizables

#### Plantilla Clasificación
```python
CLASSIFICATION_PROMPT = """Eres un clasificador de contenido para KDP.
Analiza el siguiente texto y clasifica según el esquema:
{schema}

Responde SOLO con JSON: {output_format}

Texto: {text}"""
```

#### Plantilla Extracción
```python
EXTRACTION_PROMPT = """Eres un extractor de información.
Del siguiente texto, extrae: {fields}

Responde SOLO con JSON: {output_format}

Texto: {text}"""
```

#### Plantilla Generación
```python
GENERATION_PROMPT = """Eres un generador de contenido KDP.
Basado en el siguiente input: {input}

Genera: {output_type}

Responde SOLO con JSON: {output_format}"""
```

### 5.4 Best Practices

**✅ HACER:**
- Ser específico en el rol del modelo
- Definir formato JSON exacto
- Incluir ejemplos en el prompt
- Usar temperature bajo (0.2-0.4) para tareas de clasificación

**❌ EVITAR:**
- Prompts vagos o ambiguos
- Pedir múltiples cosas a la vez
- Olvidar el formato de salida
- Usar temperature alto para tareas deterministas

### 5.5 Ejercicios Prácticos

**Ejercicio 1: Crear prompt para nicho específico**
```python
# Prompt para clasificación de contenido Legal
LEGAL_CLASSIFIER_PROMPT = """Eres un clasificador especializado en contenido legal para KDP.
Categoriza el texto en: CONTRACT, TORT, CRIMINAL, CONSTITUTIONAL, ADMINISTRATIVE
Responde SOLO con JSON: {"category": "...", "confidence": 0.0-1.0}"""
```

**Ejercicio 2: Crear prompt para tags personalizados**
```python
# Prompt para generar tags de nicho
CUSTOM_TAGS_PROMPT = """Eres un generador de tags para contenido educativo.
Genera 5-10 tags específicos del nicho: {niche}
Responde SOLO con JSON: {"tags": [...], "count": N}"""
```

---

## 6. ANEXOS

### 6.1 Glosario de Términos

| Término | Definición |
|---------|------------|
| **Ollama** | Motor de IA local que ejecuta modelos LLM |
| **Fallback** | Lógica alternativa cuando IA no está disponible |
| **System Prompt** | Instrucciones base que definen el comportamiento del modelo |
| **Chunk** | Segmento de texto para procesamiento individual |
| **KB (Knowledge Base)** | Base de conocimientos donde se indexa contenido |
| **Queue** | Cola de descargas pendientes |
| **Remediation** | Proceso de recuperación tras eliminación |

### 6.2 Referencia Rápida (Cheat Sheet)

```python
# Importar cliente IA
from app.modules.ai_analysis.ai_client import OllamaAIClient

# Inicializar
client = OllamaAIClient()

# Verificar disponibilidad
if client.is_available():
    result = client.analyze(text, "density")
else:
    # Usar fallback
    result = fallback_analysis(text)

# Obtener estadísticas
stats = client.get_stats()
# {'total_calls': 100, 'success_rate': 0.95, 'avg_latency_ms': 1500}
```

### 6.3 Configuración Avanzada

**Personalizar modelo:**
```python
client = OllamaAIClient(
    base_url="http://192.168.1.100:11434",
    model="llama3:8b",
    timeout=300
)
```

**Personalizar parámetros:**
```python
# Modificar SYSTEM_PROMPTS para nuevos tipos
client.SYSTEM_PROMPTS["new_type"] = "Tu prompt personalizado..."
result = client.analyze(text, "new_type")
```

---

## 7. CHANGELOG

| Fecha | Versión | Cambios |
|-------|---------|---------|
| 2026-05-19 | 3.4.8-dev | Creación inicial - 40 módulos documentados |
| 2026-05-12 | 3.4.7 | 20 módulos IA + 20 módulos CC + 4 hardening |
| 2026-05-01 | 3.4.6 | 15 módulos CC Schema |

---

*Documento generado para KDP_MASTER v3.4.8-dev*