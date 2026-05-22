# Nuevas Opciones de Descarga Configurables

## Resumen
Esta funcionalidad agrega opciones de configuración avanzada para el sistema de descarga de transcripciones de YouTube, permitiendo a los usuarios personalizar su experiencia según sus necesidades específicas.

## Características Implementadas

### 1. Formato de Subtítulos
- **Opciones disponibles**: vtt (por defecto), srt, ass
- **Uso**: Permite seleccionar el formato de archivo de subtítulos descargados
- **Beneficio**: Compatibilidad con diferentes reproductores y herramientas de edición

### 2. Idiomas de Subtítulos
- **Opciones disponibles**: Español (es), Inglés (en), Auto-generados
- **Uso**: Selección múltiple de idiomas para descarga
- **Beneficio**: Descargar subtítulos en varios idiomas simultáneamente o priorizar ciertos idiomas

### 3. Número Máximo de Reintentos
- **Rango**: 0 a 5 intentos
- **Valor por defecto**: 3
- **Uso**: Configurar cuántas veces reintentar una descarga fallida antes de abandonar
- **Beneficio**: Mayor robustez frente a errores temporales de red o limitaciones de YouTube

### 4. Límite de Videos
- **Rango**: 0 a 200 videos (0 = ilimitado)
- **Valor por defecto**: 50 videos
- **Uso**: Limitar la cantidad de videos a procesar en descargas masivas
- **Beneficio**: Control de recursos y tiempo de procesamiento

### 5. Toggles de IA
- **Scoring IA**: Habilita/deshabilita el filtrado de videos por relevancia KDP
- **Análisis IA**: Habilita/deshabilita el análisis profundo de contenido post-descarga
- **Beneficio**: Control total sobre el uso de recursos de IA según necesidades

## Casos de Uso Reales

### Caso 1: Investigador Académico
- **Configuración**: Formato srt, idiomas [es, en], 2 reintentos, límite 20 videos, Scoring IA activado
- **Motivo**: Necesita subtítulos editables en ambos idiomas para análisis comparativo, quiere procesar pocos videos para revisión detallada, prefiere formato srt compatible con herramientas de transcripción

### Caso 2: Creador de Contenido KDP
- **Configuración**: Formato vtt, idioma [en], 5 reintentos, límite 0 (ilimitado), Scoring IA activado, Análisis IA activado
- **Motivo**: Descarga masiva de contenido en inglés para crear libros, necesita máxima tolerancia a fallos de red, quiere procesar todos los videos disponibles y usar IA para filtrar y analizar contenido relevante

### Caso 3: Estudiante de Idiomas
- **Configuración**: Formato ass, idiomas [es, en, auto], 3 reintentos, límite 10 videos
- **Motivo**: Quiere subtítulos con formato avanzado (ass) para estudiar sincronización de audio y texto, necesita múltiples idiomas para inmersión lingüística

### Caso 4: Usuario con Conexión Limitada
- **Configuración**: Formato vtt, idioma [es], 0 reintentos, límite 5 videos
- **Motivo**: Prefiere fallar rápido y reintentar manualmente cuando tenga mejor conexión, procesa pocos videos a la vez

## Integración Técnica

### Backend (DownloadService)
- Nuevos atributos privados: `_subtitles_format`, `_subtitles_langs`, `_max_retries`
- Nuevos métodos públicos: `set_subtitles_format()`, `set_subtitles_languages()`, `set_max_retries()`
- Actualización de `get_batch_config()` para incluir las nuevas opciones
- Modificación de `_download_with_retry()` para usar la configuración dinámica
- Integración con propiedades existentes como `set_video_limit()`, `set_duration_filter()`, etc.

### Frontend (SettingsTab)
- Nueva sección visual: "Opciones de Descarga"
- Controles implementados:
  - ComboBox para formato de subtítulos
  - Checkboxes para selección múltiple de idiomas
  - Slider para número de reintentos con label dinámico
  - Slider para límite de videos con label dinámico
  - Toggles para habilitar/deshabilitar Scoring IA y Análisis IA
- Sincronización bidireccional con settings.json
- Actualización en tiempo real del DownloadService cuando cambian las opciones

### Persistencia
- Todas las opciones se guardan en `settings.json` bajo la clave `download_options`
- Estructura de ejemplo:
```json
{
  "download_options": {
    "subtitle_format": "vtt",
    "subtitle_languages": ["es", "en"],
    "max_retries": 3,
    "video_limit": 50,
    "scoring_enabled": false,
    "ia_analysis_enabled": false
  }
}
```

## Pruebas Realizadas
1. Importación exitosa de todos los módulos modificados
2. Verificación de que la aplicación principal se inicia sin errores
3. Confirmación de que los cambios en SettingsTab se guardan y cargan correctamente
4. Validación de que las opciones se aplican al DownloadService en tiempo real
5. Prueba de regresión para asegurar que funcionalidades existentes no se vieron afectadas

## Próximos Pasos Sugeridos
1. Agregar validación de compatibilidad entre formato y idioma (algunos formatos pueden no soportar ciertos idiomas)
2. Implementar previsualización de cómo se verían los subtítulos según el formato seleccionado
3. Agregar más opciones de formato (como txt, lrc, etc.) según sea necesario
4. Crear perfiles de configuración guardables para diferentes escenarios de uso

## v3.4.10 — 8 Servicios Core de Orquestación (app/services/)
Se añadieron 9 archivos de servicio con 120+ módulos de inteligencia y 10 funcionalidades Elite Corporate para filtrado avanzado.