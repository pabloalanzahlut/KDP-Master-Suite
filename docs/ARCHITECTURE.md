# KDP_MASTER Architecture Guide

## Overview
KDP_MASTER is a modular desktop application for YouTube content processing,
transcription analysis, and AI-powered knowledge management.
Built with Python 3.11+ and tkinter/ttkbootstrap.

## Architecture Layers

### 1. Core (`app/core/`)
Configuration, security, design system, application state.

| File | Purpose |
|------|---------|
| `config.py` | Central configuration |
| `env_manager.py` | Environment variable management |
| `design_system.py` | Design tokens (colors, fonts, spacing) |
| `app_singleton.py` | Application singleton |
| `security.py` | Security utilities |
| `ollama_pool.py` | Ollama connection pool |
| `scheduler.py` | Task scheduling |

### 2. Services (`app/services/`)
Business logic orchestration layer. 80+ service modules organized by domain.

| Service | Type | Module Count |
|---------|------|-------------|
| `DataEngine` | SIN IA | 20 |
| `SemanticEngine` | CON IA | 20 |
| `DataPersistence` | SIN IA | 20 |
| `WorkflowOrchestrator` | SIN IA | 20 |
| `AIWorkflow` | CON IA | 20 |
| `EnterpriseGovernance` | SIN IA | 12 |
| `AIGovernance` | CON IA | 20 |
| `BusinessLogic` | Cross-cutting | Cross-service |
| `SyncEngine` | SIN IA | 15 |
| `ErrorHandlerEngine` | SIN IA | 15 |
| `AuditEngine` | SIN IA | 15 |
| `MetricsEngine` | SIN IA | 15 |

### 3. Modules (`app/modules/`)
Specialized sub-packages for surveillance, AI analysis, CC extraction.

| Package | Modules | Purpose |
|---------|---------|---------|
| `surveillance/` | 55 | 24h monitoring without IA |
| `vigilancia_ia/` | 40 | IA-powered monitoring |
| `cc_schema/` | 88 | Closed caption extraction |
| `ai_analysis/` | 114 | AI text analysis |
| `pause_control/` | 10 | Pause/resume control |
| `pause_ia/` | 19 | IA pause strategies |
| `queue_text/` | 48 | Text queue management |

### 4. UI (`app/ui/`)
Tkinter-based interface with ttkbootstrap theming.

| Layer | Files | Description |
|-------|-------|-------------|
| `tabs/` | 12 | Main notebook tabs |
| `components/` | 15 | Reusable widgets |
| `dialogs/` | 1 | Modal dialogs |
| `mixins/` | 6 | Shared mixin logic |

### 5. Tests (`tests/`)
53 test files covering all layers.

| Suite | Tests | Status |
|-------|-------|--------|
| Core Services | 60 | Passing |
| UI Enhancements | 64 | Passing |
| Smoke Tests | 25 | 22 passing, 3 skipped |
| Surveillance F3 | 27 | Pre-existing env issues |
| Integration | 5 | Passing |

## Key Design Patterns

### Service Factory (FASE 6)
Centralized service creation via `ServiceFactory`:
```python
from app.services.base_service import ServiceFactory
engine = ServiceFactory.create("DataEngine")
```

### Abstract Base Services (FASE 6)
All core services inherit from `AbstractEngine` or `AbstractService`:
- `DataEngine(AbstractEngine)`
- `SemanticEngine(AbstractEngine)`
- `BusinessLogic(AbstractService)`

### Virtual Treeview (FASE 3)
Lazy rendering for >500 rows:
```python
vt = VirtualTreeview(tree)
vt.set_data(data)
vt.render()
```

### Focus Trap (FASE 3)
Keyboard navigation trapping for modals:
```python
trap = FocusTrap(dialog)
trap.activate()
```

### Design Tokens (FASE 4)
```python
from app.core.design_system import design_tokens
color = design_tokens.get_theme_color("bg", "dark")
font = design_tokens.get_font("m", "bold")
```

## Dependencies

### Runtime
- Python 3.11+
- ttkbootstrap 1.10+
- tkinter (built-in)
- ollama (optional, for IA features)
- requests
- psutil (optional, system monitoring)

### Development
- pytest
- pytest-xdist (optional)
- ruff (linting)

## Version
Current: v3.7.2 (FASE-3-4-VIRTUALIZACION-COLORS)
