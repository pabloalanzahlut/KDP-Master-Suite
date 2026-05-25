#!/usr/bin/env python3
"""
KDP Master Suite - Context Documentation Updater (FASE 8.7)
Actualiza automáticamente CONTEXT.md y documentación del proyecto
basado en los cambios detectados en archivos fuente.

Uso:
    python scripts/update_context_doc.py [--check-only] [--dry-run]

Flags:
    --check-only: Solo verificar si hay cambios pendientes (exit code 0/1)
    --dry-run: Mostrar cambios propuestos sin modificar archivos
"""

import os
import sys
import re
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Configuración
PROJECT_ROOT = Path(__file__).parent.parent
CONTEXT_FILE = PROJECT_ROOT / "CONTEXT.md"
CACHE_FILE = PROJECT_ROOT / ".context_cache.json"

# Archivos fuente que monitorear para cambios en CONTEXT.md
WATCHED_PATTERNS = [
    "gui_app.py",
    "app/services/*.py",
    "app/ui/components/*.py",
    "app/core/*.py",
    "app/ui/tabs/*.py",
]

# Secciones de CONTEXT.md que se actualizan automáticamente
AUTO_SECTIONS = {
    "services": {
        "header": "## Servicios Core",
        "marker_start": "<!-- AUTO-SERVICES-START -->",
        "marker_end": "<!-- AUTO-SERVICES-END -->",
    },
    "ui_components": {
        "header": "### Componentes UI",
        "marker_start": "<!-- AUTO-UI-COMPONENTS-START -->",
        "marker_end": "<!-- AUTO-UI-COMPONENTS-END -->",
    },
    "fase8": {
        "header": "### FASE 8: Micro-interacciones & Feedback UX Elite Corporate",
        "marker_start": "<!-- AUTO-FASE8-START -->",
        "marker_end": "<!-- AUTO-FASE8-END -->",
    },
}


def compute_file_hash(filepath: Path) -> str:
    """Calcula hash SHA256 de un archivo."""
    try:
        with open(filepath, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except (IOError, OSError):
        return ""


def get_watched_files() -> List[Path]:
    """Obtiene lista de archivos monitoreados."""
    files = []
    for pattern in WATCHED_PATTERNS:
        for path in PROJECT_ROOT.glob(pattern):
            if path.is_file() and not path.name.startswith("__"):
                files.append(path)
    return sorted(files)


def detect_changes() -> Dict[str, bool]:
    """
    Detecta cambios en archivos monitoreados desde la última ejecución.

    Returns:
        Dict con 'has_changes' y 'files_changed'
    """
    cache = {}
    if CACHE_FILE.exists():
        try:
            cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, IOError):
            pass

    current_hashes = {}
    for filepath in get_watched_files():
        rel_path = str(filepath.relative_to(PROJECT_ROOT))
        current_hashes[rel_path] = compute_file_hash(filepath)

    files_changed = []
    for rel_path, current_hash in current_hashes.items():
        cached_hash = cache.get(rel_path)
        if cached_hash != current_hash:
            files_changed.append(rel_path)

    return {
        "has_changes": len(files_changed) > 0,
        "files_changed": files_changed,
        "new_hashes": current_hashes,
    }


def generate_services_table() -> str:
    """Genera tabla de servicios core para CONTEXT.md."""
    services_dir = PROJECT_ROOT / "app" / "services"
    if not services_dir.exists():
        return ""

    lines = []
    lines.append("| Servicio | Módulos | Estado |")
    lines.append("|----------|---------|--------|")

    service_files = sorted(services_dir.glob("*.py"))
    for sf in service_files:
        if sf.name.startswith("__"):
            continue
        mod_count = 0
        content = sf.read_text(encoding="utf-8", errors="ignore")
        # Contar funciones/clases públicas como módulos
        classes = re.findall(r"^class\s+(\w+)", content, re.MULTILINE)
        functions = re.findall(r"^def\s+(\w+)", content, re.MULTILINE)
        mod_count = len([c for c in classes if not c.startswith("_")]) + \
                    len([f for f in functions if not f.startswith("_")])

        name = sf.stem.replace("_", " ").title()
        lines.append(f"| `{sf.name}` | {mod_count} módulos | ✅ |")

    return "\n".join(lines)


def generate_ui_components_table() -> str:
    """Genera tabla de componentes UI."""
    comp_dir = PROJECT_ROOT / "app" / "ui" / "components"
    if not comp_dir.exists():
        return ""

    lines = []
    lines.append("| Componente | Archivo | Estado |")
    lines.append("|------------|---------|--------|")

    for cf in sorted(comp_dir.glob("*.py")):
        if cf.name.startswith("__"):
            continue
        lines.append(f"| {cf.stem.replace('_', ' ').title()} | `{cf.name}` | ✅ |")

    return "\n".join(lines)


def generate_fase8_status() -> str:
    """Genera estado actualizado de FASE 8."""
    services_dir = PROJECT_ROOT / "app" / "services"
    comp_dir = PROJECT_ROOT / "app" / "ui" / "components"
    scripts_dir = PROJECT_ROOT / "scripts"

    fase8_files = {
        "ui_deferred_manager.py": "✅ FASE 8.2 - Gestor de arranque diferido",
        "toast_queue_manager.py": "✅ FASE 8.2 - Cola de notificaciones no bloqueantes",
        "skeleton_loader.py": "✅ FASE 8.2 - Skeleton loaders para carga de datos",
        "focus_ring.py": "✅ FASE 8.2/8.5 - Anillos de foco y accesibilidad",
        "ui_effects.py": "✅ FASE 8.3 - Efectos hover, press y transiciones",
        "animation_frame.py": "✅ FASE 8.3/8.6 - Loop de animación 60fps",
        "empty_state.py": "✅ FASE 8.4 - Estados vacíos modernos",
        "ui_batch_updater.py": "✅ FASE 8.6 - Actualizaciones batch UI",
        "fps_monitor.py": "✅ FASE 8.6 - Monitor de FPS en tiempo real",
    }

    lines = []
    lines.append("| Módulo | Archivo | Estado |")
    lines.append("|--------|---------|--------|")

    for filename, desc in fase8_files.items():
        svc_path = services_dir / filename
        comp_path = comp_dir / filename
        if svc_path.exists() or comp_path.exists():
            location = f"`app/services/{filename}`" if svc_path.exists() else f"`app/ui/components/{filename}`"
            lines.append(f"| {desc} | {location} ✅ |")

    # Scripts
    for script in ["update_context_doc.py", "generate_changelog.py"]:
        script_path = scripts_dir / script
        if script_path.exists():
            lines.append(f"| ✅ Documentación automática | `scripts/{script}` ✅ |")

    return "\n".join(lines)


def update_context_file(dry_run: bool = False) -> Tuple[bool, str]:
    """
    Actualiza CONTEXT.md con las secciones automáticas.

    Returns:
        (success, message)
    """
    if not CONTEXT_FILE.exists():
        return False, f"CONTEXT.md no encontrado en {CONTEXT_FILE}"

    content = CONTEXT_FILE.read_text(encoding="utf-8")
    original = content
    changes_made = []

    # Actualizar sección de servicios
    services_table = generate_services_table()
    if services_table:
        marker_start = AUTO_SECTIONS["services"]["marker_start"]
        marker_end = AUTO_SECTIONS["services"]["marker_end"]
        pattern = rf"{re.escape(marker_start)}.*?{re.escape(marker_end)}"
        replacement = f"{marker_start}\n{services_table}\n{marker_end}"
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, replacement, content, flags=re.DOTALL)
            changes_made.append("Servicios Core")
        else:
            # Insertar antes de la sección de progreso
            insert_point = content.find("## Progress")
            if insert_point > 0:
                section = f"\n{marker_start}\n{services_table}\n{marker_end}\n"
                content = content[:insert_point] + section + content[insert_point:]
                changes_made.append("Servicios Core (insertado)")

    # Actualizar sección de componentes UI
    ui_table = generate_ui_components_table()
    if ui_table:
        marker_start = AUTO_SECTIONS["ui_components"]["marker_start"]
        marker_end = AUTO_SECTIONS["ui_components"]["marker_end"]
        pattern = rf"{re.escape(marker_start)}.*?{re.escape(marker_end)}"
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, f"{marker_start}\n{ui_table}\n{marker_end}", content, flags=re.DOTALL)
            changes_made.append("Componentes UI")

    # Actualizar sección FASE 8
    fase8_table = generate_fase8_status()
    if fase8_table:
        marker_start = AUTO_SECTIONS["fase8"]["marker_start"]
        marker_end = AUTO_SECTIONS["fase8"]["marker_end"]
        pattern = rf"{re.escape(marker_start)}.*?{re.escape(marker_end)}"
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, f"{marker_start}\n{fase8_table}\n{marker_end}", content, flags=re.DOTALL)
            changes_made.append("FASE 8")
        else:
            # Insertar al final del documento
            section = f"\n{marker_start}\n{fase8_table}\n{marker_end}\n"
            content += section
            changes_made.append("FASE 8 (insertado)")

    if not changes_made:
        return True, "Sin cambios detectados"

    if dry_run:
        return True, f"Cambios propuestos: {', '.join(changes_made)}"

    # Escribir cambios
    try:
        CONTEXT_FILE.write_text(content, encoding="utf-8")
        return True, f"CONTEXT.md actualizado: {', '.join(changes_made)}"
    except IOError as e:
        return False, f"Error al escribir CONTEXT.md: {e}"


def save_cache(hashes: Dict[str, str]) -> None:
    """Guarda el caché de hashes para la próxima ejecución."""
    try:
        CACHE_FILE.write_text(json.dumps(hashes, indent=2), encoding="utf-8")
    except IOError:
        pass


def main():
    dry_run = "--dry-run" in sys.argv
    check_only = "--check-only" in sys.argv

    print(f"📝 KDP Context Doc Updater - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 Proyecto: {PROJECT_ROOT}")

    # Detectar cambios
    changes = detect_changes()
    if changes["files_changed"]:
        print(f"📄 Archivos modificados: {len(changes['files_changed'])}")
        for f in changes["files_changed"][:5]:
            print(f"   - {f}")
        if len(changes["files_changed"]) > 5:
            print(f"   ... y {len(changes['files_changed']) - 5} más")
    else:
        print("📄 Sin cambios detectados en archivos fuente")

    if check_only:
        sys.exit(0 if not changes["has_changes"] else 1)

    # Actualizar CONTEXT.md
    success, message = update_context_file(dry_run)
    print(f"\n{'✅' if success else '❌'} {message}")

    # Guardar caché (solo si no es dry-run)
    if not dry_run:
        save_cache(changes["new_hashes"])
        print("💾 Caché de hashes guardado")

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
