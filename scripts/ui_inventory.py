#!/usr/bin/env python3
"""
KDP Master Suite - UI Inventory Scanner (FASE 8.1)
===================================================
Escanea automáticamente el proyecto para generar un inventario
detallado del estado actual de la UI: imports, colores hardcodeados,
patrones de componentes y compliance con Design System.

USO:
    python scripts/ui_inventory.py                        # Output a consola + JSON
    python scripts/ui_inventory.py --json-only             # Solo JSON
    python scripts/ui_inventory.py --output-dir reports/   # Directorio custom

SALIDA:
    - reports/ui_inventory_report.json   (JSON estructurado)
    - Consola: Reporte legible por humano

FLAGS:
    --json-only: Solo genera JSON, sin output a consola
    --check-only: Exit code 0 si todo OK, 1 si hay violaciones
    --output-dir DIR: Directorio para reportes (default: reports/)
"""

import os
import re
import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ===== CONFIGURACIÓN =====
PROJECT_ROOT = Path(__file__).parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
COMPONENTS_DIR = PROJECT_ROOT / "app" / "ui" / "components"
TABS_DIR = PROJECT_ROOT / "app" / "ui" / "tabs"
SERVICES_DIR = PROJECT_ROOT / "app" / "services"
CORE_DIR = PROJECT_ROOT / "app" / "core"
GUI_APP = PROJECT_ROOT / "gui_app.py"

# Patrones de import prohibidos (import directo a sub-módulo en vez de __init__)
# NOTA: Archivos dentro de IMPORT_EXEMPT_DIRS estan exentos por ser implementacion interna.
FORBIDDEN_IMPORT_PATTERNS = [
    r"from app\.ui\.components\.(status_badge|filter_panel|empty_state|notifications|"
    r"tooltips|progress_panel|metadata_panel|virtual_treeview|focus_trap|"
    r"logging|global_progress_bar|checkbox_extensions|ai_stats_panel) import",
    r"from app\.core\.(stat_card|design_system) import (?!.*__all__)",
]

# Archivos exentos de validacion de imports (son implementacion interna de la libreria)
IMPORT_EXEMPT_DIRS = [
    "app/ui/components/",
    "app/core/",
]

# Patrones de hex color hardcodeados en UI
HEX_COLOR_PATTERN = re.compile(r"['\"]?(#[0-9a-fA-F]{6})['\"]?")

# Patrones de LabelFrame sin estandarizar
LABELFRAME_PATTERN = re.compile(r"ttk\.LabelFrame\(")
LABELFRAME_BOOTSTYLE_PATTERN = re.compile(r"bootstyle\s*=\s*['\"]light['\"]")
LABELFRAME_PADDING_PATTERN = re.compile(r"padding\s*=\s*\(.*?spacing.*?\)")

# Patrones de StatusBadge manual (sin componente)
MANUAL_BADGE_PATTERNS = [
    r"foreground\s*=\s*['\"]#(10b981|fbbf24|f87171|22d3ee|94a3b8|c084fc)['\"]",
]

# Archivos UI escaneables
UI_FILE_PATTERNS = ["app/ui/**/*.py", "app/core/**/*.py", "gui_app.py"]

# ===== SCANNER =====

class UIColor:
    """Representa un color hardcodeado encontrado en un archivo."""

    def __init__(self, hex_value: str, file_path: str, line_number: int, context: str = ""):
        self.hex_value = hex_value
        self.file_path = file_path
        self.line_number = line_number
        self.context = context

    def to_dict(self) -> Dict:
        return {
            "hex": self.hex_value,
            "file": self.file_path,
            "line": self.line_number,
            "context": self.context[:80] if self.context else "",
        }


class ImportViolation:
    """Representa una violación de import directo."""

    def __init__(self, file_path: str, line_number: int, import_stmt: str):
        self.file_path = file_path
        self.line_number = line_number
        self.import_stmt = import_stmt

    def to_dict(self) -> Dict:
        return {
            "file": self.file_path,
            "line": self.line_number,
            "import": self.import_stmt.strip(),
        }


class UIInventoryScanner:
    """
    Escáner de inventario UI para KDP Master Suite.
    Analiza imports, colores, patrones de componentes y compliance.
    """

    def __init__(self, project_root: Path = PROJECT_ROOT):
        self.project_root = project_root
        self.results: Dict = {
            "scan_date": datetime.now().isoformat(),
            "project_version": "3.8.0-dev",
            "summary": {},
            "hex_colors": [],
            "import_violations": [],
            "labelframe_audit": [],
            "components_inventory": [],
            "services_inventory": [],
            "tab_inventory": [],
            "manual_badges": [],
            "recommendations": [],
        }

    def _get_py_files(self, patterns: List[str]) -> List[Path]:
        """Obtiene archivos .py según patrones glob."""
        files = []
        for pattern in patterns:
            matched = list(self.project_root.glob(pattern))
            files.extend(matched)
        return sorted(set(files))

    def _get_all_ui_files(self) -> List[Path]:
        """Obtiene todos los archivos Python relevantes para UI."""
        files = []
        if COMPONENTS_DIR.exists():
            files.extend(COMPONENTS_DIR.glob("*.py"))
        if TABS_DIR.exists():
            files.extend(TABS_DIR.glob("*.py"))
        if CORE_DIR.exists():
            files.extend(CORE_DIR.glob("*.py"))
        if GUI_APP.exists():
            files.append(GUI_APP)
        return sorted(files)

    def scan_hex_colors(self) -> List[UIColor]:
        """Escanea archivos UI buscando colores hex hardcodeados."""
        colors = []
        files = self._get_all_ui_files()
        for filepath in files:
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            rel_path = str(filepath.relative_to(self.project_root))
            for line_no, line in enumerate(content.split("\n"), 1):
                # Ignorar líneas de comentarios
                stripped = line.strip()
                if stripped.startswith("#") or stripped.startswith('"""') or stripped.startswith("'''"):
                    continue
                # Ignorar líneas de diseño_system.py (es la fuente oficial)
                if "design_system.py" in rel_path and "COLORS =" not in line:
                    continue
                # Buscar colores hex
                for match in HEX_COLOR_PATTERN.finditer(line):
                    hex_val = match.group(1)
                    # Filtrar falsos positivos (ej: cadenas de error, placeholders)
                    if hex_val.upper() in ("000000", "FFFFFF", "00000000"):
                        continue
                    # Saltar si está en un diccionario COLORS (es el source of truth)
                    if "COLORS[" in line or "get_color(" in line or "theme_colors" in line.lower():
                        continue
                    colors.append(UIColor(
                        hex_value=hex_val,
                        file_path=rel_path,
                        line_number=line_no,
                        context=line.strip(),
                    ))
        return colors

    def scan_import_violations(self) -> List[ImportViolation]:
        """Escanea archivos buscando imports directos prohibidos."""
        violations = []
        ui_files = self._get_all_ui_files()
        # También escanear services/core que usen imports directos
        for directory in [SERVICES_DIR, CORE_DIR]:
            if directory.exists():
                ui_files.extend(directory.glob("*.py"))
        ui_files = sorted(set(ui_files))
        for filepath in ui_files:
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            rel_path = str(filepath.relative_to(self.project_root))
            for line_no, line in enumerate(content.split("\n"), 1):
                stripped = line.strip()
                for pattern in FORBIDDEN_IMPORT_PATTERNS:
                    if re.search(pattern, stripped):
                        # Saltar si el archivo es __init__.py o esta en directorio exento
                        if "__init__.py" in rel_path:
                            continue
                        if any(rel_path.startswith(d) for d in IMPORT_EXEMPT_DIRS):
                            continue
                        violations.append(ImportViolation(
                            file_path=rel_path,
                            line_number=line_no,
                            import_stmt=stripped,
                        ))
        return violations

    def scan_labelframe_audit(self) -> List[Dict]:
        """Audita el uso de ttk.LabelFrame en tabs y componentes."""
        issues = []
        files = self._get_all_ui_files()
        for filepath in files:
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            rel_path = str(filepath.relative_to(self.project_root))
            lines = content.split("\n")
            for line_no, line in enumerate(lines, 1):
                if LABELFRAME_PATTERN.search(line):
                    has_bootstyle = LABELFRAME_BOOTSTYLE_PATTERN.search(line)
                    has_padding = LABELFRAME_PADDING_PATTERN.search(line)
                    if not has_bootstyle or not has_padding:
                        issues.append({
                            "file": rel_path,
                            "line": line_no,
                            "content": line.strip()[:100],
                            "missing_bootstyle": not has_bootstyle,
                            "missing_padding": not has_padding,
                        })
        return issues

    def scan_manual_badges(self) -> List[Dict]:
        """Busca patrones de StatusBadge artesanales (labels con colores)."""
        badges = []
        files = self._get_all_ui_files()
        for filepath in files:
            try:
                content = filepath.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            rel_path = str(filepath.relative_to(self.project_root))
            for line_no, line in enumerate(content.split("\n"), 1):
                for pattern in MANUAL_BADGE_PATTERNS:
                    if re.search(pattern, line):
                        badges.append({
                            "file": rel_path,
                            "line": line_no,
                            "content": line.strip()[:100],
                        })
        return badges

    def inventory_components(self) -> List[Dict]:
        """Inventario de componentes UI existentes."""
        components = []
        if not COMPONENTS_DIR.exists():
            return components
        for cf in sorted(COMPONENTS_DIR.glob("*.py")):
            if cf.name.startswith("__"):
                continue
            try:
                content = cf.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            class_count = len(re.findall(r"^class\s+(\w+)", content, re.MULTILINE))
            func_count = len(re.findall(r"^def\s+(\w+)", content, re.MULTILINE))
            lines = content.count("\n") + 1
            components.append({
                "name": cf.stem,
                "path": str(cf.relative_to(self.project_root)),
                "classes": class_count,
                "functions": func_count,
                "lines": lines,
            })
        return components

    def inventory_tabs(self) -> List[Dict]:
        """Inventario de tabs UI existentes."""
        if not TABS_DIR.exists():
            return []
        tabs = []
        for tf in sorted(TABS_DIR.glob("*.py")):
            if tf.name.startswith("__"):
                continue
            try:
                content = tf.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            func_count = len(re.findall(r"^def\s+(setup_\w+|create_\w+)", content, re.MULTILINE))
            import_count = content.count("import ")
            has_migration_content = "FASE 8" in content or "Phase 4" in content or "design_system" in content
            tabs.append({
                "name": tf.stem,
                "path": str(tf.relative_to(self.project_root)),
                "functions": func_count,
                "imports": import_count,
                "migrated_to_design_system": has_migration_content,
            })
        return tabs

    def inventory_services(self) -> List[Dict]:
        """Inventario de servicios core."""
        if not SERVICES_DIR.exists():
            return []
        services = []
        for sf in sorted(SERVICES_DIR.glob("*.py")):
            if sf.name.startswith("__"):
                continue
            try:
                content = sf.read_text(encoding="utf-8", errors="ignore")
            except (IOError, OSError):
                continue
            class_count = len(re.findall(r"^class\s+(\w+)", content, re.MULTILINE))
            func_count = len(re.findall(r"^def\s+(\w+)", content, re.MULTILINE))
            lines = content.count("\n") + 1
            has_ui_import = "from app.ui.components" in content or "from app.ui" in content
            services.append({
                "name": sf.stem,
                "path": str(sf.relative_to(self.project_root)),
                "classes": class_count,
                "functions": func_count,
                "lines": lines,
                "has_ui_import": has_ui_import,
            })
        return services

    def generate_recommendations(self) -> List[str]:
        """Genera recomendaciones basadas en hallazgos."""
        recs = []
        hex_count = len(self.results["hex_colors"])
        import_violations = len(self.results["import_violations"])
        lf_issues = len(self.results["labelframe_audit"])
        manual_badges = len(self.results["manual_badges"])
        total_issues = hex_count + import_violations + lf_issues + manual_badges

        if total_issues == 0:
            recs.append("No se detectaron issues. Design System governance OK.")
            return recs

        if hex_count > 0:
            recs.append(f"Migrar {hex_count} colores hex hardcodeados a COLORS.* tokens.")
        if import_violations > 0:
            recs.append(f"Corregir {import_violations} imports directos para usar app.ui.components.")
        if lf_issues > 0:
            recs.append(f"Estandarizar {lf_issues} ttk.LabelFrame con bootstyle='light' y padding=SPACE.*.")
        if manual_badges > 0:
            recs.append(f"Reemplazar {manual_badges} badges manuales por StatusBadge component.")

        recs.append("Ejecutar `python scripts/ui_inventory.py --check-only` después de cada PR.")
        return recs

    def scan(self) -> Dict:
        """Ejecuta todos los escaneos y genera el reporte completo."""
        # Escaneos
        hex_colors = self.scan_hex_colors()
        import_violations = self.scan_import_violations()
        lf_audit = self.scan_labelframe_audit()
        manual_badges = self.scan_manual_badges()
        components = self.inventory_components()
        tabs = self.inventory_tabs()
        services = self.inventory_services()

        # Poblar resultados
        self.results["hex_colors"] = [c.to_dict() for c in hex_colors]
        self.results["import_violations"] = [v.to_dict() for v in import_violations]
        self.results["labelframe_audit"] = lf_audit
        self.results["manual_badges"] = manual_badges
        self.results["components_inventory"] = components
        self.results["tab_inventory"] = tabs
        self.results["services_inventory"] = services

        # Summary
        total_custom_colors = len(set(c["hex"] for c in self.results["hex_colors"]))
        self.results["summary"] = {
            "total_files_scanned": len(self._get_all_ui_files()),
            "components_count": len(components),
            "tabs_count": len(tabs),
            "services_count": len(services),
            "hex_colors_found": len(hex_colors),
            "unique_hex_colors": total_custom_colors,
            "import_violations_found": len(import_violations),
            "labelframe_issues": len(lf_audit),
            "manual_badges_found": len(manual_badges),
            "total_issues": len(hex_colors) + len(import_violations) + len(lf_audit) + len(manual_badges),
            "compliance_pct": 0,
        }
        # Calcular compliance %
        total_checks = max(1, self.results["summary"]["total_issues"])
        total_files = max(1, self.results["summary"]["total_files_scanned"])
        # Compliance: quantos archivos NO tienen issues
        files_with_issues = set()
        for c in self.results["hex_colors"]:
            files_with_issues.add(c["file"])
        for v in self.results["import_violations"]:
            files_with_issues.add(v["file"])
        for lf in self.results["labelframe_audit"]:
            files_with_issues.add(lf["file"])
        for b in self.results["manual_badges"]:
            files_with_issues.add(b["file"])
        clean_files = max(0, total_files - len(files_with_issues))
        self.results["summary"]["compliance_pct"] = round((clean_files / total_files) * 100, 1) if total_files > 0 else 100.0

        # Recomendaciones
        self.results["recommendations"] = self.generate_recommendations()

        return self.results

    def print_report(self):
        """Imprime reporte legible a consola."""
        s = self.results["summary"]
        print("=" * 60)
        print("  KDP MASTER SUITE - UI INVENTORY REPORT  (FASE 8.1)")
        print(f"  Scan Date: {self.results['scan_date'][:19]}")
        print(f"  Version:   {self.results['project_version']}")
        print("=" * 60)
        print(f"\n[SUMMARY]")
        print(f"  Archivos escaneados:    {s['total_files_scanned']}")
        print(f"  Componentes UI:         {s['components_count']}")
        print(f"  Tabs:                   {s['tabs_count']}")
        print(f"  Servicios Core:         {s['services_count']}")
        print(f"\n[ISSUES]")
        print(f"  [HEX] Colores hardcodeados:     {s['hex_colors_found']} ({s['unique_hex_colors']} unicos)")
        print(f"  [IMP] Import violations:           {s['import_violations_found']}")
        print(f"  [LBL] LabelFrame sin estandarizar:  {s['labelframe_issues']}")
        print(f"  [BDG] Manual badges encontrados:   {s['manual_badges_found']}")
        print(f"\n  TOTAL ISSUES:                  {s['total_issues']}")
        print(f"  COMPLIANCE:                    {s['compliance_pct']}%")
        print(f"\n[COMPONENTES] ({s['components_count']})")
        for comp in self.results["components_inventory"]:
            print(f"  - {comp['name']:30s} ({comp['classes']} cls, {comp['lines']} lines)")
        print(f"\n[TABS] ({s['tabs_count']})")
        for tab in self.results["tab_inventory"]:
            flag = "[OK]" if tab["migrated_to_design_system"] else "    "
            print(f"  {flag} {tab['name']:30s} ({tab['functions']} funcs)")
        print(f"\n[RECOMENDACIONES]")
        for i, rec in enumerate(self.results["recommendations"], 1):
            print(f"  {i}. {rec}")
        print("=" * 60)

    def save_report(self, output_dir: Optional[Path] = None) -> Path:
        """Guarda el reporte en JSON."""
        out_dir = output_dir or REPORTS_DIR
        out_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = out_dir / f"ui_inventory_report_{timestamp}.json"
        report_file.write_text(json.dumps(self.results, indent=2, ensure_ascii=False), encoding="utf-8")
        # También guardar latest (sin timestamp)
        latest_file = out_dir / "ui_inventory_report_latest.json"
        latest_file.write_text(json.dumps(self.results, indent=2, ensure_ascii=False), encoding="utf-8")
        return report_file


def main():
    json_only = "--json-only" in sys.argv
    check_only = "--check-only" in sys.argv
    output_dir = None
    for i, arg in enumerate(sys.argv):
        if arg == "--output-dir" and i + 1 < len(sys.argv):
            output_dir = Path(sys.argv[i + 1])

    scanner = UIInventoryScanner()
    results = scanner.scan()

    # Guardar reporte
    report_file = scanner.save_report(output_dir)
    print(f"[SAVED] Reporte guardado: {report_file}")

    # Output a consola
    if not json_only:
        scanner.print_report()

    # Check-only mode
    if check_only:
        if results["summary"]["total_issues"] > 0:
            print(f"\n[FAIL] FASE 8 CHECK: {results['summary']['total_issues']} issues encontrados. Compliance: {results['summary']['compliance_pct']}%")
            sys.exit(1)
        else:
            print(f"\n[PASS] FASE 8 CHECK: 0 issues. Compliance: 100%")
            sys.exit(0)

    return 0


if __name__ == "__main__":
    sys.exit(main())
