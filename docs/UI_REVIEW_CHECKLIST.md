# UI Review Checklist - KDP Master Suite (FASE 8.3)

**Version:** 1.0.0
**Estado:** OBLIGATORIO para todo PR que modifique UI
**Consecuencia de no pasar:** El PR debe ser rechazado hasta cumplir todos los items.

---

## Como usar este checklist

1. Antes de crear un PR, revisa cada seccion y marca los items aplicables
2. Si todos los items pasan, el PR es `VISUAL_READY`
3. Si algun item falla, el PR debe corregirse antes de mergear

---

## 1. Design Tokens

- [ ] **COLORS.* en vez de hex:** No hay colores hex hardcodeados. Usar `COLORS.ACCENT_PRIMARY`, `COLORS.SUCCESS`, etc.
- [ ] **SPACE.* en vez de numeros:** No hay paddings/margins numericos directos. Usar `SPACE.MD`, `SPACE.SM`, etc.
- [ ] **FONT.* en vez de tuplas:** No hay fuentes hardcodeadas. Usar `(FONT.FAMILY, FONT.SIZE_MD, "bold")`.
- [ ] **apply_design_system() llamado:** Si se anadio configure_styles(), debe delegar en `apply_design_system()`.
- [ ] **get_font/get_color/get_spacing:** Funciones de conveniencia usadas solo en legacy; nuevos modulos usan COLORS/SPACE/FONT.

## 2. Componentes Reutilizables

- [ ] **MetricCard en vez de stat_card manual:** No hay `create_stat_card()` inline. Usar `from app.ui.components import MetricCard`.
- [ ] **StatusBadge en vez de labels con color:** No hay `ttk.Label(foreground="#10b981")`. Usar `StatusBadge(parent, "Activo", "success")`.
- [ ] **FilterPanel en vez de LabelFrame artesanal:** No hay `ttk.LabelFrame` con filtros manuales. Usar `FilterPanel(parent, "Filtros")`.
- [ ] **EmptyStateView en vez de messagebox:** No hay `messagebox.showinfo("Sin datos")`. Usar `EmptyStateView(parent).show_no_data()`.
- [ ] **Import unificado:** Todos los imports UI vienen de `from app.ui.components import ...`. NO de sub-modulos directos.

## 3. Layout y Espaciado

- [ ] **Sistema 4px:** Los multiples respetan la grilla de 4px (4, 8, 12, 16, 24, 32, 48).
- [ ] **LabelFrame estandarizado:** Todos los `ttk.LabelFrame` usan `bootstyle="light"` y `padding=(SPACE.LG, SPACE.LG)`.
- [ ] **Jerarquia tipografica:** H1 (22px bold), H2 (18px bold), Body (12px regular), Muted (10px).
- [ ] **Contenedores:** Todos los contenedores principales usan `style="Card.TFrame"` o `Elevated.TFrame`.

## 4. Accesibilidad (WCAG 2.2 AA)

- [ ] **Contraste >= 4.5:1:** Todo texto sobre fondo cumple el ratio minimo. Verificar con herramienta de contraste.
- [ ] **Navegacion por teclado:** Tab/Shift+Tab navegan todos los elementos interactivos en orden logico.
- [ ] **Focus visible:** Todos los inputs y botones tienen indicador de foco visible.
- [ ] **FocusTrap en modales:** Todo `Toplevel` modal usa `FocusTrap` + `grab_set()`.
- [ ] **Labels asociados:** Todo input tiene un `ttk.Label` asociado descriptivo.

## 5. Performance

- [ ] **Lazy loading:** La pestana usa el patron `for w in tab.winfo_children(): w.destroy()` antes de recrear.
- [ ] **VirtualTreeview para >500 filas:** Si hay Treeview con mas de 500 filas, usar `VirtualTreeview`.
- [ ] **@ui_safe desde threads:** Si se actualiza UI desde un hilo, usar `@ui_safe` o `root.after(0, callback)`.
- [ ] **Sin root.update():** No hay llamadas a `root.update()` en bucles o desde hilos.
- [ ] **Caches acotadas:** Cualquier cache de UI usa LRU o `maxsize` para evitar memory leaks.

## 6. Testing

- [ ] **Smoke test de pestana:** La pestana arranca sin errores y muestra su contenido basico.
- [ ] **Tema darkly y litera:** La pestana se ve correctamente en al menos un tema oscuro y uno claro.
- [ ] **Resolucion minima 1366x768:** La pestana es funcional en pantallas 1366x768 sin scroll horizontal.

## 7. Documentacion

- [ ] **Docstring en setup_*:** La funcion setup tiene docstring con Args y descripcion.
- [ ] **Comentarios FASE 8.3:** Los bloques de codigo estan delimitados con `# ===== FASE 8.3: ... - INICIO/FIN =====`.
- [ ] **MANUAL_USUARIO.md actualizado:** Si la pestana introduce nueva funcionalidad visible para el usuario.

---

## Validacion Final

- [ ] **Ejecutar inventory check:** `python scripts/ui_inventory.py --check-only` pasa sin errores.
- [ ] **Sin regresiones visuales:** La apariencia general de la app no cambio negativamente.
- [ ] **Sin errores de consola:** No hay mensajes de error o warning nuevos en la consola.

---

**Firma del revisor:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
**Fecha:** \_\_\_\_\_/\_\_\_\_\_/\_\_\_\_\_\_
**Resultado:** [ ] `VISUAL_READY` | [ ] `UI_REJECTED` | [ ] `UI_BLOCKING_ERROR`
