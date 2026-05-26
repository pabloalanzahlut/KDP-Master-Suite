# Manual de Usuario - Interfaz Gráfica Elite Corporate

## Versión: 3.7.4
## Última Actualización: 2024

---

## 🎯 Descripción General

La interfaz gráfica Elite Corporate proporciona una experiencia moderna, accesible y robusta para el procesamiento de transcripciones en KDP Master Suite.

### Características Principales

- **Diseño Moderno**: Tema "superhero" con colores corporativos
- **Accesibilidad WCAG 2.2 AA**: Compatible con lectores de pantalla y navegación por teclado
- **Componentes Reutilizables**: Sidebar, metric cards, inputs y botones consistentes
- **Robustez**: Manejo de errores integrado con recuperación automática

---

## 🚀 Inicio Rápido

### Ejecutar la Aplicación

```bash
python app/ui/gui_elite.py
```

### Requisitos Previos

```bash
pip install ttkbootstrap
```

---

## 🎨 Sistema de Diseño

### Colores Corporativos

| Color | Código | Uso |
|-------|--------|-----|
| Primary | `#378ADD` | Acciones principales, botones primarios |
| Secondary | `#F1F5F9` | Fondos secundarios, elementos neutros |
| Success | `#10B981` | Estados exitosos, confirmaciones |
| Warning | `#F59E0B` | Advertencias, alertas moderadas |
| Danger | `#EF4444` | Errores, acciones destructivas |
| Info | `#3B82F6` | Información contextual, ayuda |

### Espaciado (Sistema de 8px)

- **XS (4px)**: Espaciado mínimo entre elementos relacionados
- **SM (8px)**: Espaciado estándar entre componentes
- **MD (16px)**: Espaciado entre secciones
- **LG (24px)**: Espaciado entre paneles principales
- **XL (32px)**: Márgenes externos, contenedores

### Tipografía

- **Familia**: Segoe UI (fallback: -apple-system, system-ui, sans-serif)
- **Tamaños**:
  - SM (12px): Labels, texto secundario
  - MD (14px): Texto corporal, inputs
  - LG (16px): Títulos de sección
  - XL (20px): Títulos principales
  - XXL (24px): Métricas destacadas, headers

---

## 📱 Componentes de la Interfaz

### 1. Barra Superior (Top Bar)

**Ubicación**: Parte superior de la ventana

**Funcionalidades**:
- Título de la aplicación
- Botones de acción rápida (Guardar, Ayuda)

**Acceso**: Siempre visible

### 2. Sidebar de Navegación

**Ubicación**: Lado izquierdo

**Secciones**:
- **PRINCIPAL**:
  - ▶ Procesamiento (activo por defecto)
  - ● Monitor
  - 📚 Conocimiento
  - ⚙️ Configuración

**Estados**:
- **Activo**: Fondo primary, texto blanco
- **Hover**: Borde destacado
- **Normal**: Fondo secondary-outline

### 3. Panel de Procesamiento

**Ubicación**: Área principal (por defecto)

**Componentes**:
- **Área de Entrada**: Campo de texto multi-línea para transcripciones
- **Barra de Progreso**: Visualización del estado de procesamiento
- **Botones de Acción**:
  - ▶️ Procesar: Inicia el procesamiento del texto
  - 🗑️ Limpiar: Borra el contenido del área de texto
  - 💾 Exportar: Guarda el resultado procesado

### 4. Dashboard de Métricas

**Ubicación**: Panel alternativo (accesible desde sidebar)

**Métricas Visualizadas**:
- 📄 Transcripciones: Total de documentos procesados
- 📚 KB Entries: Entradas en la base de conocimiento
- 🤖 GEM Queries: Consultas al agente GEM
- ⚠️ Error Rate: Porcentaje de errores en operaciones

**Formato**:
- Título descriptivo
- Valor actual (grande, destacado)
- Cambio porcentual (verde si positivo, rojo si negativo)

---

## ⌨️ Atajos de Teclado

| Tecla | Función | Contexto |
|-------|---------|----------|
| `Tab` | Navegar entre elementos | Global |
| `Shift+Tab` | Navegar hacia atrás | Global |
| `F1` | Mostrar ayuda contextual | Global |
| `Ctrl+S` | Guardar trabajo actual | Global |
| `Enter` | Activar botón enfocado | Cuando hay foco en botón |
| `Esc` | Cerrar modal/diálogo | En modales |

---

## ♿ Accesibilidad (WCAG 2.2 AA)

### Características Implementadas

1. **Navegación por Teclado**: Todos los elementos son accesibles vía teclado
2. **Focus Trap**: En modales, el foco permanece dentro del diálogo
3. **Contraste de Colores**: Relación ≥ 4.5:1 verificada
4. **Labels Descriptivos**: Todos los inputs tienen etiquetas claras
5. **Screen Readers**: Estructura semántica compatible con NVDA/JAWS

### Cómo Usar con Lector de Pantalla

1. Presione `Tab` para navegar entre elementos
2. Escuche las descripciones de cada componente
3. Use `Enter` para activar botones
4. Use `Espacio` para checkboxes y radio buttons

---

## 🔧 Solución de Problemas

### La interfaz no inicia

**Causa probable**: ttkbootstrap no instalado

**Solución**:
```bash
pip install ttkbootstrap
```

### Los colores se ven incorrectos

**Causa probable**: Tema no cargado correctamente

**Solución**: Reiniciar la aplicación

### La navegación por teclado no funciona

**Causa probable**: Foco en elemento no estándar

**Solución**: Presionar `Tab` múltiples veces hasta encontrar el elemento deseado

### El texto se ve muy pequeño

**Causa probable**: Configuración de DPI del sistema

**Solución**: Ajustar configuración de escala en Windows/Mac/Linux

---

## 📊 Mejores Prácticas

1. **Procesamiento de Textos Grandes**: Dividir en lotes de ≤10,000 caracteres
2. **Exportación Regular**: Guardar trabajo cada 15 minutos
3. **Monitoreo de Errores**: Revisar dashboard diariamente
4. **Actualizaciones**: Mantener dependencies actualizadas

---

## 🆘 Soporte

Para asistencia técnica:
1. Revisar logs en `logs/error_forensics/`
2. Consultar documentación técnica en `app/docs/`
3. Reportar issues en GitHub

---

## 📝 Historial de Versiones

### v3.7.4 (Actual)
- ✅ Sistema de diseño ImprovedTheme implementado
- ✅ Accesibilidad WCAG 2.2 AA completa
- ✅ Componentes reutilizables documentados
- ✅ Atajos de teclado configurados

### v3.7.3
- Diseño inicial de interfaz
- Integración con ttkbootstrap

---

**Documento mantenido automáticamente según reglas del proyecto**
**Última sincronización**: 2024
