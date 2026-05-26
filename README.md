# KDP Master Suite

**Version:** 3.7.2  
**Ultima actualizacion:** 2026-05-26  
**Estado:** ELITE CORPORATE READY - Plan de Optimización por Fases Activo

> **Pipeline**: YouTube → Transcripcion (TEXTO) → Base de Conocimiento → GEM

---

## Inicio Rapido

### Opcion 1: Ejecutable (Recomendado)
```bash
dist\KDP_Transcriptions.exe
```

### Opcion 2: Desde codigo fuente
```bash
python gui_app.py
```

### Opcion 3: Modo desarrollo
```bash
pip install watchdog
python watcher.py
```

---

## Caracteristicas

### Descargas
- Descarga automatica de subtitulos VTT/SRT desde YouTube
- Cola de descargas con reintentos automaticos
- Drag & drop de archivos
- Normalizacion de URLs de YouTube

### Procesamiento
- Limpieza y normalizacion de transcripciones
- Eliminacion de timestamps y metadatos
- Deteccion de duplicados por hash MD5
- Procesamiento paralelo de archivos

### Inteligencia (KB)
- Clasificacion automatica de contenido con IA (Gemini/OpenAI)
- Integracion a base de conocimiento categorizada
- Busqueda instantanea en transcripciones y KB mediante indexacion
- Exportacion de indice web HTML

### Monitor de Canales
- Monitoreo automatico de canales YouTube
- Deteccion de nuevos videos en tiempo real
- Descarga y procesamiento automatico de transcripciones
- Integracion automatica a la base de conocimiento

### Dashboard
- Servidor web para monitoreo remoto
- Visualizacion de estadisticas en tiempo real

---

## Arquitectura

```
KDP_MASTER/
├── gui_app.py                    # Aplicacion principal (GUI)
├── build_exe.py                  # Script de compilacion PyInstaller
├── main.py                       # Entry point
├── app/
│   ├── core/
│   │   ├── ollama_pool.py        # Pool Ollama
│   │   ├── ollama_startup_engine.py  # Motor auto-inicio Ollama FASE 7
│   │   └── ...
│   ├── services/
│   │   ├── data_engine.py        # 20 modulos SIN IA
│   │   ├── semantic_engine.py    # 20 modulos CON IA
│   │   ├── data_persistence.py   # 20 modulos SIN IA
│   │   ├── workflow_orchestrator.py # 20 modulos SIN IA
│   │   ├── ai_workflow.py        # 20 modulos CON IA
│   │   ├── enterprise_governance.py # 12 modulos SIN IA
│   │   ├── ai_governance.py      # 20 modulos CON IA
│   │   ├── elite_corporate_features.py # 10 funcionalidades Elite
│   │   └── business_logic.py     # Orquestador transversal
│   ├── modules/
│   │   ├── surveillance/         # 55 modulos vigilancia
│   │   ├── vigilancia_ia/        # 40+ modulos IA
│   │   ├── cc_schema/            # 64+ modulos
│   │   ├── ai_analysis/          # 100+ modulos IA
│   │   └── ...
│   └── ui/
│       └── components/
├── .agent/                       # Reglas y workflows
│   ├── rules/
│   └── workflows/
└── knowledge/                    # Base de conocimiento
```

---

## Dependencias Opcionales

### GTK3 Runtime (para exportar PDF)
Para generar archivos PDF desde la Base de Conocimiento, se requiere GTK3 Runtime:

1. Descargar el instalador desde: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases
2. Ejecutar el instalador (gtk3-runtime-xxx-x64-setup.exe)
3. Reiniciar la aplicación KDP Master

Una vez instalado, la exportación a PDF funcionará automáticamente.

---

## Tech Stack

- **GUI:** tkinter (Python standard library)
- **Download:** yt-dlp
- **Database:** SQLite
- **AI:** Ollama (local), Google Gemini / OpenAI
- **Build:** PyInstaller
- **Orquestación:** 8 servicios core, 120+ módulos
- **Estado Actual:** v3.7.2 - Plan Elite Corporate por Fases (4 fases, 12 módulos)

---

## Licencia

Copyright 2026 KDP Master Solutions
Todos los derechos reservados.

## v3.7.2 — Plan Elite Corporate por Fases
- 4 fases de optimización (CRÍTICO, HIGH, MEDIUM, LOW)
- 12 módulos priorizados por criticidad de negocio
- Pipeline inalterable: YouTube→TEXTO→KB→GEM
- Reutilización máxima de código existente
- Documentación automática sincronizada

## v3.5.0 — Ollama Auto-Start Elite Corporate
- Soporte multi-plataforma Tcl/Tk (Linux, macOS, Conda)
- Alertas de obsolescencia (Python EOL, Tcl mínimo)

## v3.4.12 — FASE P1: Tcl/Tk Build Modular Elite Corporate
- Validación schema build_config.json
- Runtime Tcl/Tk version en UI (About + status bar)
- Diagnóstico completo con `--debug-tcl`

## v3.4.11 — FASE P0: Tcl/Tk Build Modular Elite Corporate
- Cache persistente `.tcl_cache.json`
- Fallback inteligente con logging de estrategia

## v3.5.0 — Ollama Auto-Start Elite Corporate
- 10 funcionalidades F1-CRÍTICO (toggle, polling, retry, graceful shutdown, auto-pull, etc.)

## v3.4.10 — 8 Servicios Core de Orquestación + 10 Elite Corporate Features
- 8 servicios orquestadores en app/services/ (120+ módulos: 60 SIN IA + 60 CON IA)
- 10 funcionalidades Elite Corporate (filtros compuestos, métricas, cooldown, auto-tuning, etc.)
- UI Dashboard con métricas Elite Corporate en vivo
- UI Settings con configuración centralizada de filtros Elite