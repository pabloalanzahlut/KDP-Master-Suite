# KDP Master Suite - UI Style Guide v1.0 (FASE 8.3)

**Ultima actualizacion:** 2026-05-26
**Design System Version:** 1.0.0
**Framework UI:** ttkbootstrap (temas darkly/litera)

---

## 1. Principios de Diseno

1.  **Consistencia sobre creatividad** — Usa componentes existentes de la libreria. No reinventes.
2.  **Claridad sobre densidad** — Espaciado generoso (SPACE.MD/SPACE.LG). Jerarquia visual clara.
3.  **Performance sobre efectos** — Cero bloqueos de UI. Patron deferred + lazy loading obligatorio.
4.  **Accesibilidad es obligatorio** — WCAG 2.2 AA minimo. Contraste 4.5:1, navegacion por teclado.
5.  **Determinismo sobre magia** — Estados explicitos (idle -> loading -> success -> error -> empty).

---

## 2. Paleta de Colores

### 2.1 Tokens de Color (COLORS.*)

NUNCA uses un color hex directamente. Usa siempre los tokens:

```python
from app.ui.components import COLORS

label = ttk.Label(parent, text="Exito", foreground=COLORS.SUCCESS)
```

### 2.2 Tokens Disponibles

| Token | Hex | Uso Principal |
|-------|-----|---------------|
| `COLORS.BG_PRIMARY` | #0a0e1a | Fondo general de la app |
| `COLORS.BG_SECONDARY` | #1e293b | Cards, sidebar, inputs |
| `COLORS.BG_TERTIARY` | #334155 | Separadores, hover states |
| `COLORS.BG_ELEVATED` | #0f172a | Modales, dropdowns |
| `COLORS.ACCENT_PRIMARY` | #3b82f6 | CTAs principales, links |
| `COLORS.ACCENT_HOVER` | #2563eb | Hover de botones primary |
| `COLORS.ACCENT_LIGHT` | #60a5fa | Headers, iconos |
| `COLORS.SUCCESS` | #10b981 | Estado exitoso, completado |
| `COLORS.WARNING` | #f59e0b | Pendiente, precaucion |
| `COLORS.DANGER` | #ef4444 | Error, eliminar |
| `COLORS.INFO` | #06b6d4 | Informacion neutral |
| `COLORS.PREMIUM` | #a855f7 | IA, features Elite |
| `COLORS.TEXT_PRIMARY` | #f1f5f9 | Texto principal (15.4:1) |
| `COLORS.TEXT_SECONDARY` | #cbd5e1 | Texto secundario (9.2:1) |
| `COLORS.TEXT_MUTED` | #94a3b8 | Texto muted (5.1:1 AA) |
| `COLORS.TEXT_INVERSE` | #ffffff | Texto sobre fondos de color |

### 2.3 Cuando Usar Cada Color Semantico

| Color | Contexto | Ejemplo |
|-------|----------|---------|
| `ACCENT_PRIMARY` | Accion principal, navegacion, links | Boton "Procesar", pestana activa |
| `SUCCESS` | Operacion completada, estado OK | Badge "Procesado", toast "Exito" |
| `WARNING` | Pendiente, requiere atencion | Badge "En cola", alerta de espacio |
| `DANGER` | Error critico, eliminacion | Badge "Error", boton "Eliminar" |
| `INFO` | Informacion, ayuda, tutorial | Toast informativo, tooltip |
| `PREMIUM` | Features IA/Elite, destacado premium | Panel "Cognicion Ollama", badge "IA" |

---

## 3. Sistema de Espaciado (4px Grid)

### 3.1 Tokens de Espaciado (SPACE.*)

```python
from app.ui.components import SPACE

frame.pack(padx=SPACE.MD, pady=SPACE.SM)
```

| Token | px | Uso |
|-------|----|-----|
| `SPACE.XXS` | 2 | Micro-ajustes, separacion de iconos |
| `SPACE.XS` | 4 | Padding interno de badges, chips |
| `SPACE.SM` | 8 | Gap entre elementos relacionados |
| `SPACE.MD` | 16 | Padding estandar de cards, contenedores |
| `SPACE.LG` | 24 | Separacion entre secciones principales |
| `SPACE.XL` | 32 | Margenes de pagina, padding de modales |
| `SPACE.XXL` | 48 | Separadores mayores, hero sections |

### 3.2 Reglas de Espaciado

- Padding interno de cards: `SPACE.MD` (16px)
- Gap entre elementos inline: `SPACE.SM` (8px)
- Separacion entre secciones: `SPACE.LG` (24px)
- Padding de ventanas modales: `SPACE.XL` (32px)
- Padding de botones: `(SPACE.MD, SPACE.SM)` = (16px, 8px)

---

## 4. Tipografia

### 4.1 Tokens de Tipografia (FONT.*)

```python
from app.ui.components import FONT

label = ttk.Label(parent, text="Titulo", font=(FONT.FAMILY, FONT.SIZE_XL, "bold"))
```

| Token | px | Peso | Uso |
|-------|----|------|-----|
| `FONT.SIZE_XS` | 9 | Regular | Captions, badges, timestamps |
| `FONT.SIZE_SM` | 10 | Regular | Texto secundario, metadata |
| `FONT.SIZE_MD` | 12 | Regular | Body principal, labels de tabla |
| `FONT.SIZE_LG` | 14 | Regular | Subtitulos, textos destacados |
| `FONT.SIZE_XL` | 18 | Bold | Titulos de seccion |
| `FONT.SIZE_2XL` | 22 | Bold | Titulos de pagina |
| `FONT.SIZE_3XL` | 28 | Bold | Metricas principales |
| `FONT.SIZE_4XL` | 36 | Bold | Hero numbers, KPIs grandes |

### 4.2 Jerarquia Tipografica Oficial

| Nivel | Token | Ejemplo de Uso |
|-------|-------|----------------|
| H1 | `(FONT.FAMILY, FONT.SIZE_2XL, "bold")` | Titulo de ventana/pestana |
| H2 | `(FONT.FAMILY, FONT.SIZE_XL, "bold")` | Titulo de seccion en card |
| Body | `(FONT.FAMILY, FONT.SIZE_MD)` | Texto de parrafos, labels |
| Small | `(FONT.FAMILY, FONT.SIZE_SM)` | Texto secundario, metadatos |
| Caption | `(FONT.FAMILY, FONT.SIZE_XS)` | Badges, timestamps, ayudas |
| Mono | `(FONT.FAMILY_MONO, 10)` | Logs, codigo, IDs tecnicos |

---

## 5. Componentes de la Libreria

### 5.1 Como Importar

```python
# CORRECTO: unico punto de entrada
from app.ui.components import MetricCard, StatusBadge, FilterPanel, EmptyStateView

# INCORRECTO: import directo a sub-modulo
from app.ui.components.metric_card import MetricCard  # NO
from app.core.design_system import COLORS             # NO (salvo en __init__.py)
```

### 5.2 MetricCard

```python
MetricCard(parent, "Videos Procesados", "1,234", "+12%", "success")

# Parametros:
#   title: str - Titulo de la metrica
#   value: str - Valor principal
#   trend: str - Tendencia (+12%, -3%, etc.)
#   color: str - primary|success|warning|danger|info|premium
#   icon: str - Emoji opcional (📊)
```

### 5.3 StatusBadge

```python
StatusBadge(parent, "Activo", "success", icon="")
StatusBadge(parent, "Premium", "premium", icon="🤖")

# Variantes: success, warning, danger, info, muted, premium
```

### 5.4 FilterPanel

```python
panel = FilterPanel(parent, "Filtros Avanzados", collapsed=False)
panel.add_entry("Buscar:", search_var, placeholder="Escribe aqui...")
panel.add_combobox("Estado:", status_var, ["Todos", "Activo", "Inactivo"])
panel.toggle()  # colapsar/expandir
```

### 5.5 EmptyStateView

```python
empty = EmptyStateView(parent)
empty.show_no_results(action_callback=search_again)
empty.show_error(message="Error de conexion", action_callback=retry)
empty.show_loading()
```

### 5.6 StatusBadge (Dropdown)

```python
# TODO: Importar cuando este disponible en la libreria
# panel = FilterPanel(parent, "Filtros Avanzados")
```

---

## 6. Layout de Pestana Estandar

Toda pestana nueva DEBE seguir esta estructura:

```
┌──────────────────────────────────────────┐
│ HEADER                                   │
│ Titulo de Pestana    Descripcion         │
├──────────────────────────────────────────┤
│ KPI CARDS (MetricCard x 2-4)            │
│ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐    │
│ │ KPI1 │ │ KPI2 │ │ KPI3 │ │ KPI4 │    │
│ └──────┘ └──────┘ └──────┘ └──────┘    │
├──────────────────────────────────────────┤
│ FILTROS (FilterPanel, colapsable)       │
│ Buscar: [______________] Estado: [v]    │
├──────────────────────────────────────────┤
│ CONTENIDO PRINCIPAL                      │
│ ┌────────────────────────────────────┐   │
│ │ Treeview / Lista / Grafico         │   │
│ │                                     │   │
│ └────────────────────────────────────┘   │
├──────────────────────────────────────────┤
│ FOOTER                                   │
│ Total: 123 elementos                     │
└──────────────────────────────────────────┘
```

Codigo boilerplate en `app/ui/templates/new_tab_template.py`.

---

## 7. Anti-Patrones (NUNCA HACER)

### ❌ Color hardcodeado
```python
label = ttk.Label(parent, text="Error", foreground="#ef4444")
```
### ✅ Token de color
```python
label = ttk.Label(parent, text="Error", foreground=COLORS.DANGER)
```

### ❌ Padding magico
```python
frame.pack(padx=13, pady=7)
```
### ✅ Padding del sistema
```python
frame.pack(padx=SPACE.SM, pady=SPACE.XS)
```

### ❌ Fuente hardcodeada
```python
label = ttk.Label(parent, text="Titulo", font=("Segoe UI", 22, "bold"))
```
### ✅ Fuente del sistema
```python
label = ttk.Label(parent, text="Titulo", font=(FONT.FAMILY, FONT.SIZE_2XL, "bold"))
```

### ❌ Bloqueo de UI con root.update()
```python
for item in items:
    tree.insert(...)
    root.update()  # NUNCA en produccion
```
### ✅ Batch diferido
```python
def _insert_batch(items, i=0):
    if i >= len(items): return
    tree.insert("", tk.END, values=items[i])
    root.after(1, lambda: _insert_batch(items, i+1))
_insert_batch(items)
```

### ❌ Import directo a sub-modulo
```python
from app.core.design_system import COLORS
```
### ✅ Import desde la libreria unificada
```python
from app.ui.components import COLORS
```

---

## 8. Convenciones de Codigo

- **Comentarios de bloque:** Usar `# ===== FASE 8.3: [NOMBRE] - INICIO/FIN =====`
- **Docstrings:** Toda funcion `setup_*` debe tener docstring con Args
- **Nombres de variables:** snake_case para variables, PascalCase para clases
- **Try/except:** Siempre especificar el tipo de excepcion (`except ImportError:`, `except ValueError:`)
- **Lazy loading:** Siempre destruir widgets previos antes de recrear

---

## 9. Referencias

| Recurso | Ubicacion |
|---------|-----------|
| Template de pestana | `app/ui/templates/new_tab_template.py` |
| Checklist de PR | `docs/UI_REVIEW_CHECKLIST.md` |
| Design System (tokens) | `app/core/design_system.py` |
| Component Library | `app/ui/components/__init__.py` |
| Componentes nuevos | `app/ui/components/status_badge.py`, `filter_panel.py` |
| FASE 8 Implementation | `docs/UI_UX_PHASE4_IMPLEMENTATION.md` |
| Scanner de inventario | `scripts/ui_inventory.py --check-only` |
