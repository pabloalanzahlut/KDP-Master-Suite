# 📚 KDP MASTER - Documentación de Prompts y Casos de Uso
## Módulos de Inteligencia de Cola v3.5.0

---

## 🎯 ÍNDICE

1. [Las 18 Categorías KDP Unificadas](#las-18-categorías-kdp-unificadas)
2. [Casos de Uso por Nivel de Usuario](#casos-de-uso-por-nivel-de-usuario)
   - [Principiante](#-nivel-principiante)
   - [Intermedio](#-nivel-intermedio)
   - [Avanzado](#-nivel-avanzado)
   - [Corporate](#-nivel-corporate)
3. [Prompts para Módulos IA](#prompts-para-módulos-ia)
4. [Glosario de Comandos](#glosario-de-comandos)

---

## 🔟 Las 18 Categorías KDP Unificadas

Sistema unificado de categorías que integra los sistemas existentes del proyecto.

### Grupo 1: FINANZAS PERSONALES (4 categorías)

| ID | Categoría | Descripción | Palabras Clave |
|----|-----------|-------------|----------------|
| 1 | `finanzas_personales` | Gestión básica del dinero | presupuesto, ahorro, control gastos, flujo de caja |
| 2 | `inversiones` | Cartera de inversión | acciones, fondos, cartera, rentabilidad, activos |
| 3 | `jubilación` | Pensiones y planificación退休 | plan pensiones, ahorro jubil', semanas cotizadas |
| 4 | `psicología_financiera` | Mindset y comportamiento | mindset, sesgos, decisiones, emociones |

### Grupo 2: NEGOCIO KDP (6 categorías)

| ID | Categoría | Descripción | Palabras Clave |
|----|-----------|-------------|----------------|
| 5 | `investigacion_nichos` | Investigación de nichos para KDP | nicho, demanda, BSR, competencia, validación, bestseller |
| 6 | `amazon_ads` | publicidad pagada en Amazon | PPC, Sponsored Ads, campañas, palabras clave paid |
| 7 | `publicacion_kdp` | Publicación y metadatos | ISBN, KDP Console, paperback, ebook, kindle unlimited |
| 8 | `pricing_monetizacion` | Estrategias de precios | precio, royalty, monetización, estrategia pricing |
| 9 | `diseno_portada` | Creación de portadas | portada, diseño, plantilla, tipografía |
| 10 | `formulas_metricas` | Fórmulas y métricas financieras | ROI, ROAS, beneficio, fórmula, calcular |

### Grupo 3: LEGAL Y FISCAL (3 categorías)

| ID | Categoría | Descripción | Palabras Clave |
|----|-----------|-------------|----------------|
| 11 | `fiscalidad` | Impuestos y tributación | impuestos, IRPF, IVA, declaración, modelo |
| 12 | `legalidad_compliance` | Legalidad y compliance | TOS, W-8BEN, copyright, términos, DRM |
| 13 | `emprendimiento` | Negocios y startups | autónomo, startup, freelance, SAE, innovación |

### Grupo 4: COMPLEMENTARIAS (5 categorías)

| ID | Categoría | Descripción | Palabras Clave |
|----|-----------|-------------|----------------|
| 14 | `criptomonedas` | Cripto y blockchain | bitcoin, ethereum, defi, crypto, token |
| 15 | `tecnología` | Tech y software | IA, python, desarrollo, automation, ML |
| 16 | `marketing` | Marketing digital | SEO, social media, email marketing, content |
| 17 | `productividad` | Eficiencia personal | time management, hábitos, organización |
| 18 | `educacion_financiera` | Formación financiera | curso, tutorial, aprender, formación básica |

---

## 👤 NIVEL PRINCIPIANTE

Casos de uso para usuarios nuevos en KDP MASTER. Enfoque: simplicidad y resultados inmediatos.

### Casos de Uso Reales

#### CP-01: Mi Primera Cola de Descargas
```
Situación: María (45 años, profesora) descarga su primer tutorial de YouTube.
Problema: No sabe cómo gestionar múltiples videos.
Solución: Usa el botón "➕ Añadir a Cola" para agregar videos uno por uno.
Prompt: No necesita prompt - interfaz visual intuitiva.
Resultado: María organiza 5 videos en cola sin ayuda.
```

#### CP-02: Selección Simple de Tutoriales
```
Situación: Juan (estudiante) quiere descargar solo videos de "tutorial python".
Problema: Tiene 30 videos en la cola, quiere filtrar solo los de Python.
Solución: Botón "📋 No Procesados" para ver qué falta por descargar.
Prompt: No necesita prompt - interacción visual.
Resultado: Juan descarga solo los tutoriales de Python.
```

#### CP-03: Ver Tiempo Total de Descarga
```
Situación: Ana (ama de casa) quiere saber cuánto tardarán sus 10 videos.
Problema: No sabe cuánto tiempo ocuparán las descargas.
Solución: Módulo de cálculo muestra tiempo estimado automáticamente.
Prompt: No necesita prompt - calculado en tiempo real.
Resultado: Ana ve "Tiempo estimado: 2h 30min" en la cola.
```

#### CP-04: Exportar Mi Lista para Compartir
```
Situación: Carlos quiere compartir su lista de tutoriales con un compañero.
Problema: No sabe cómo exportar la lista.
Solución: Botón de exportar genera archivo legible.
Prompt: "Exportar mi cola a formato texto".
Resultado: Comparte archivo .txt con su compañero.
```

#### CP-05: Vaciar la Cola Rápido
```
Situación: Laura quiere empezar de nuevo con la cola vacía.
Problema:Tiene 50 videos que ya no necesita.
Solución: Botón "🔥 Vaciar" con confirmación.
Prompt: No necesita prompt - un clic.
Resultado: Cola vacía lista para nuevo contenido.
```

### Prompts para Principiante (NLP Simplificado)

```text
"descargar mis favoritos"
"mostrar solo los de python"
"cuánto tiempo falta"
"exportar mi lista"
"vaciar la cola"
```

---

## 👨‍💼 NIVEL INTERMEDIO

Casos de uso para usuarios regulares que ya conocen la herramienta. Enfoque: eficiencia y control.

### Casos de Uso Reales

#### CI-01: Filtrado por Duración
```
Situación: Pedro tiene 100 videos, solo quiere los cortos (<15 min).
Problema: Videos muy largos consumen mucho tiempo de procesamiento.
Solución: Filtro de duración en cola - selecciona "< 15 minutos".
Prompt: "filtrar videos de menos de 15 minutos"
Resultado: 35 videos filtrados, cola reorganizada.
```

#### CI-02: Exportar a Excel para Informe
```
Situación: Director de equipo necesita reporte de videos descargados.
Problema: Necesita formato que pueda abrir en Excel para presentar.
Solución: Exportar cola a CSV con todos los metadatos.
Prompt: "exportar cola a excel"
Resultado: Archivo CSV con título, duración, canal, fecha, tamaño.
```

#### CI-03: Plantilla de Nicho de Inversión
```
Situación: María tiene un nicho recurrente: "inversiones para principiantes".
Problema: Cada vez filtra los mismos criterios manualmente.
Solución: Guardar plantilla "Inversiones Principiante" - reutilizable.
Prompt: "guardar como plantilla 'Inversiones Principiante'"
Resultado: Plantilla guardada,下次只需要 cargarla.
```

#### CI-04: Selección Condicional Básica
```
Situación: Roberto quiere marcar todos los videos de un canal específico.
Problema: Tiene 50 videos de 10 canales diferentes.
Solución: Selección por canal - selecciona todos de "Canal X".
Prompt: "seleccionar todos del canal [nombre]"
Resultado: 12 videos de ese canal marcados.
```

#### CI-05: Cálculo de Almacenamiento
```
Situación: Elena quiere saber si tiene espacio para 20 videos más.
Problema: No sabe cuánto ocupa la cola actual.
Solución: Módulo calcula tamaño total en tiempo real.
Prompt: "cuánto espacio ocupan estos videos"
Resultado: Muestra "2.5 GB utilizados - espacio disponible: 5 GB"
```

### Prompts para Intermedio

```text
"filtrar videos de menos de 15 minutos"
"filtrar videos de más de 30 minutos"
"exportar cola a excel"
"guardar plantilla 'Mi Nicho'"
"cargar plantilla 'Tutoriales Python'"
"seleccionar todos del canal [nombre]"
"mostrar solo los no procesados"
"ordenar por fecha"
```

---

## 🎯 NIVEL AVANZADO

Casos de uso para power users. Enfoque: automatización, selección inteligente y eficiencia máxima.

### Casos de Uso Reales

#### CA-01: Selección Semántica Grupal (IA)
```
Situación: Alex (desarrollador) tiene 200 videos, necesita los de "fiscalidad".
Problema: Filtrar manualmente toma troppo tiempo.
Solución: IA analiza títulos y descripciones, marca los relevantes.
Prompt: "seleccionar todos los de fiscalidad"
Resultado: IA marca 15 videos relevantes - 2 minutos vs 1 hora manual.
```

#### CA-02: Filtrado por Valor de Conocimiento (IA)
```
Situación: Carmen tiene 500 videos, quiere solo los de alto valor para su KB.
Problema: Muchos videos son contenido de relleno/promocional.
Solución: IA clasifica por densidad informativa, filtra >7/10.
Prompt: "seleccionar solo los de alto valor"
Resultado: 45 videos de alto valor seleccionados automáticamente.
```

#### CA-03: Detección de Duplicados Semánticos (IA)
```
Situación: Nacho tiene muchas versiones del mismo tutorial de diferentes canales.
Problema: Descarga contenido redundante sin saberlo.
Solución: IA detecta similarity >90%, marca duplicados.
Prompt: "mostrar duplicados"
Resultado: 8 videos marcados como duplicados potenciales - ahorra 2GB.
```

#### CA-04: Smart-Select por Perfil Histórico
```
Situación: Julia siempre descarga tutoriales completos de ciertos canales.
Problema: Repetir selección manualmente cada vez.
Solución: IA aprende patrón y propone selección automática.
Prompt: "seleccionar como siempre"
Resultado: IA selecciona 30 videos - mismos patrones de siempre.
```

#### CA-05: Comandante de Selección Natural (NLP)
```
Situación: Raúl quiere selección compleja: "videos de menos de 10min con más de 50k vistas".
Problema: Los filtros simples no soportan condiciones complejas.
Solución: NLP interpreta y ejecuta la selección.
Prompt: "seleccionar todos los videos de menos de 10 minutos que tengan más de 50 mil vistas"
Resultado: 12 videos cumplen ambas condiciones.
```

#### CA-06: Priorización Inteligente
```
Situación: Todos los días Teresa reorganiza su cola por urgencia.
Problema: Hacerlo manualmente toma 10 minutos cada mañana.
Solución: IA analiza metadata y reordena automáticamente.
Prompt: "priorizar por relevancia"
Resultado: Cola reorganizada - urgentes primero, irrelevantes al final.
```

#### CA-07: Análisis de Impacto en Almacenamiento (IA)
```
Situación: Fernando quiere seleccionar 100 videos pero no sabe si tiene espacio.
Problema: Seleccionar y luego descubrir que no hay espacio = frustración.
Solución: IA estima espacio necesario y advierte antes.
Prompt: "seleccionar todo y analizar espacio"
Resultado: Alerta: "Excederás espacio en 15%. Desmarca 8 videos de larga duración."
```

#### CA-08: Identificador de Sesgos (IA)
```
Situación: Patricia tiene 50 videos pero todos son del mismo punto de vista.
Problema: No tiene perspectiva equilibrada en su conocimiento.
Solución: IA detecta sesgo y sugiere fuentes alternativas.
Prompt: "analizar sesgos en mi selección"
Resultado: Alerta: "Tu selección está sesgada hacia inversiones agresivas. Te faltan fuentes conservadoras."
```

#### CA-09: Validación de Relevancia Temporal
```
Situación: Luis tiene videos de 2018 sobre "marketing digital".
Problema: La información puede estar obsoleta.
Solución: IA detecta temas sensibles a tiempo y avisa.
Prompt: "mostrar videos obsoletos"
Resultado: 5 videos marcados como potencialmente obsoletos.
```

#### CA-10: Agrupación por 18 Categorías KDP
```
Situación: Rebeca tiene 100 videos mixtos, quiere verlos organizados por categoría.
Problema: No hay forma de ver la distribución.
Solución: IA agrupa en las 18 categorías KDP visualmente.
Prompt: "agrupar por categorías"
Resultado: Vista de categorías: Inversiones (25), Marketing (18), Legal (12), etc.
```

### Prompts para Avanzado

```text
"seleccionar todos los de fiscalidad"
"seleccionar solo los de alto valor"
"mostrar duplicados"
"seleccionar como siempre"
"seleccionar todos de menos de 10 minutos con más de 50 mil vistas"
"priorizar por relevancia"
"analizar espacio"
"analizar sesgos"
"mostrar videos obsoletos"
"agrupar por categorías"
"seleccionar todos los de inversiones y criptomonedas"
"ordenar por densidad informativa"
```

---

## 🏢 NIVEL CORPORATE

Casos de uso para equipos, empresas y uso institucional. Enfoque: auditoría, colaboración y control.

### Casos de Uso Reales

#### CC-01: Auditoría de Acciones Masivas
```
Situación: Manager de equipo necesita reportar qué descargó su equipo.
Problema: No hay registro de quién hizo qué.
Solución: Sistema de auditoría registra cada acción con timestamp y usuario.
Prompt: "generar reporte de auditoría"
Resultado: Log detallado: "User1:seleccionó 50 videos 2026-05-17 14:30"
```

#### CC-02: Template Corporativo de Departamento
```
Situación: Empresa quiere estandarizar las descargas del dept. de formación.
Problema: Cada empleado tiene criterios distintos.
Solución: Admin crea plantilla "Formación Q2 2026" - todos la usan.
Prompt: "cargar plantilla corporativa 'Formación Q2'"
Resultado: 10 empleados con exactamente la misma estructura de cola.
```

#### CC-03: Sincronización Transaccional con Recovery
```
Situación: Equipo grande trabajando simultáneamente en la cola.
Problema: Conflictos cuando dos personas modifican a la vez.
Solución: Transacciones atómicas con recovery automático.
Prompt: "iniciar descarga en paralelo"
Resultado: Sin conflictos - sistema gestiona locking automático.
```

#### CC-04: Gestión Multi-Página (>500 items)
```
Situación: Empresa tiene 2000 videos en cola para capacitación.
Problema: La UI se traba con tantso items.
Solución: Paginación inteligentesólo carga 50 items a la vez.
Prompt: "mostrar página 5 de la cola"
Resultado: UI fluida - navegación entre páginas instantáneo.
```

#### CC-05: Export Multi-Formato para Reportes
```
Situación: Director necesita enviar resumen a gerencia en PDF.
Problema: Formato actual no sirve para presentación.
Solución: Exporta a PDF con branding corporativo.
Prompt: "exportar reporte PDF para presentación"
Resultado: PDF con logo, colores corporativos, gráfico de progreso.
```

#### CC-06: Políticas de Selección Automática
```
Situación: Empresa tiene política: "No descargar más de 100 videos sin aprobación".
Problema: Empleados pueden violar política inadvertidamente.
Solución: Sistema enforce políticas automáticamente.
Prompt: "aplicar política de límite"
Resultado: Alerta cuando intenta seleccionar >100: "Requiere aprobación manager"
```

#### CC-07: Historial de Colas Ejecutadas
```
Situación: Auditoría corporativa requiere historial de descargas del mes.
Problema: No hay registro histórico accesible.
Solución: Sistema guarda todas las colas procesadas con métricas.
Prompt: "mostrar historial de mayo 2026"
Resultado: Reporte: 15 colas procesadas, 450 videos, 85% éxito.
```

#### CC-08: Integración con KB Corporativa
```
Situación: Empresa tiene KB interna, quiere que descargas se integren automáticamente.
Problema: Proceso manual de integración.
Solución: Cola directamente aliment la KB con categorización automática.
Prompt: "procesar y enviar a KB corporativa"
Resultado: Videos categorizados automáticamente en las 18 categorías.
```

### Prompts para Corporate

```text
"generar reporte de auditoría"
"cargar plantilla corporativa 'Formación Q2'"
"iniciar descarga en paralelo"
"mostrar página 5 de la cola"
"exportar reporte PDF para presentación"
"aplicar política de límite"
"mostrar historial de mayo 2026"
"procesar y enviar a KB corporativa"
"mostrar métricas del equipo"
"exportar logs de auditoría"
```

---

## 🤖 Prompts para Módulos IA

### Sistema de Prompts para Ollama

#### Prompt: Selección Semántica Grupal
```
Eres un asistente de selección de videos. Analiza los títulos y descripciones
de los videos en cola y selecciona los que coincidan semánticamente con el
concepto: "{QUERY}"

Consideraciones:
- Buscar sinonimia y conceptos relacionados
- Ignorar spam y contenido promocional
- Devolver lista de IDs seleccionados

Respuesta en JSON:
{
  "query": "fiscalidad",
  "selected_count": 15,
  "selected_ids": [1, 5, 8, 12, ...],
  "confidence": 0.85
}
```

#### Prompt: Filtrado por Valor de Conocimiento
```
Eres un clasificador de densidad informativa. Evalúa cada video en la cola
y clasifica su potencial para enriquecer una Matriz de Conocimiento KDP.

Criterios:
- Originalidad (no contenido genérico)
- Profundidad (no superficia)
- Utilidad práctica (no promocional)
- Fiabilidad de fuente

Devolver JSON con score 1-10 para cada video.
Filtrar los que tengan score >= 7.
```

#### Prompt: Detección de Duplicados Semánticos
```
Eres un detector de duplicados. Compara los videos en cola y detecta
cuáles son semánticamente idénticos (>90% similitud).

Considerar:
- Mismo contenido de diferentes canales
- Versiones largas vs cortas del mismo video
- Videos con diferente título pero mismo contenido

Devolver JSON con grupos de duplicados.
```

#### Prompt: Análisis de Sesgos
```
Eres un detector de sesgos. Analiza la selección de videos y detecta:
1. Sesgos de perspectiva (solo un punto de vista)
2. Sesgos de fuente (todos de mismo canal/tipo)
3. Sesgos temporales (muy antiguos o muy nuevos)

Sugerir alternativas para equilibrar.
```

#### Prompt: Agrupación por Categorías
```
Eres un clasificador de contenido. Agrupa los videos en las 18 categorías KDP:
{Lista de 18 categorías}

Devolver JSON con cada video categorizado y score de confianza.
```

---

## 📖 Glosario de Comandos

| Comando | Descripción | Nivel |
|---------|-------------|-------|
| `descargar [X]` | Añade URL a cola | Principiante |
| `mostrar cola` | Muestra contenido actual | Principiante |
| `filtrar [criterio]` | Aplica filtro | Intermedio |
| `exportar [formato]` | Exporta cola | Intermedio |
| `guardar plantilla [nombre]` | Guarda configuración | Intermedio |
| `cargar plantilla [nombre]` | Restaura configuración | Intermedio |
| `seleccionar todos de [tema]` | Selección semántica | Avanzado |
| `seleccionar de alto valor` | Filtro por densidad | Avanzado |
| `mostrar duplicados` | Detecta redundancias | Avanzado |
| `[comando NLP complejo]` | Commander natural | Avanzado |
| `generar reporte de auditoría` | Reporte corporativo | Corporate |
| `aplicar política [nombre]` | Enforce reglas | Corporate |

---

## 📊 Resumen de Niveles

| Nivel | Casos de Uso | Funcionalidades Clave |
|-------|--------------|------------------------|
| **Principiante** | 5 | Cola básica, visualización, export simple |
| **Intermedio** | 5 | Filtros, plantillas, export avanzado |
| **Avanzado** | 10 | IA selección semántica, smart-select, NLP |
| **Corporate** | 8 | Auditoría, políticas, multi-usuario |

**Total: 28 casos de uso documentados**

---

*Documento generado para KDP MASTER v3.5.0 - Módulos de Inteligencia de Cola*
*Fecha: 2026-05-17*