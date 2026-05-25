#!/usr/bin/env python3
"""
KDP Master Suite - Changelog Generator (FASE 8.7)
Genera CHANGELOG.md automáticamente desde mensajes de commit convencionales.
Sigue el formato Keep a Changelog v1.1.0.

Uso:
    python scripts/generate_changelog.py [--output FILE] [--from-tag TAG] [--to-tag TAG] [--append]

Flags:
    --output FILE: Archivo de salida (default: CHANGELOG.md)
    --from-tag TAG: Tag inicial para filtrar commits (default: último tag)
    --to-tag TAG: Tag final para filtrar commits (default: HEAD)
    --append: Agregar al changelog existente en lugar de sobrescribir
"""

import os
import sys
import re
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_OUTPUT = PROJECT_ROOT / "CHANGELOG.md"

# Tipos de commit convencionales y sus secciones en el changelog
COMMIT_TYPES = {
    "feat": ("🚀 Added", "Nuevas funcionalidades"),
    "fix": ("🐛 Fixed", "Correcciones de errores"),
    "docs": ("📝 Documentation", "Documentación"),
    "refactor": ("♻️ Changed", "Refactorización"),
    "perf": ("⚡ Performance", "Mejoras de rendimiento"),
    "test": ("✅ Tests", "Pruebas"),
    "build": ("🏗️ Build", "Sistema de compilación"),
    "ci": ("👷 CI/CD", "Integración continua"),
    "style": ("🎨 Style", "Estilo de código"),
    "security": ("🔒 Security", "Seguridad"),
    "ui": ("💄 UI/UX", "Interfaz de usuario"),
    "phase": ("📦 Phase", "Fase de implementación"),
}

# Orden de secciones en el changelog
SECTION_ORDER = [
    "🚀 Added",
    "💄 UI/UX",
    "♻️ Changed",
    "⚡ Performance",
    "🐛 Fixed",
    "🔒 Security",
    "📝 Documentation",
    "🎨 Style",
    "🏗️ Build",
    "👷 CI/CD",
    "✅ Tests",
    "📦 Phase",
]


def run_git_log(from_ref: Optional[str] = None, to_ref: str = "HEAD") -> List[Dict[str, str]]:
    """
    Obtiene mensajes de commit con formato estructurado.

    Returns:
        Lista de dicts con 'hash', 'message', 'type', 'scope', 'description'
    """
    range_spec = f"{from_ref}..{to_ref}" if from_ref else f"--since='1 month ago'"
    cmd = [
        "git", "log", range_spec,
        "--pretty=format:COMMIT%n%H%n%s%n%b%nENDCOMMIT",
        "--no-merges"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True,
                                cwd=PROJECT_ROOT)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []

    commits = []
    blocks = result.stdout.strip().split("COMMIT\n")
    for block in blocks:
        if not block.strip():
            continue
        lines = block.strip().split("\n")
        if len(lines) < 2:
            continue

        commit_hash = lines[0].strip()
        message = lines[1].strip()

        # Parsear mensaje convencional
        parsed = parse_conventional_commit(message)

        body = "\n".join(lines[2:]).replace("ENDCOMMIT", "").strip()

        commits.append({
            "hash": commit_hash[:8],
            "message": message,
            "type": parsed["type"],
            "scope": parsed["scope"],
            "description": parsed["description"],
            "body": body,
        })

    return commits


def parse_conventional_commit(message: str) -> Dict[str, str]:
    """
    Parsea un mensaje de commit convencional.
    Formato: tipo(alcance): descripción

    Returns:
        Dict con type, scope, description
    """
    pattern = r"^(\w+)(?:\(([^)]+)\))?:\s*(.+)$"
    match = re.match(pattern, message)

    if match:
        return {
            "type": match.group(1),
            "scope": match.group(2) or "",
            "description": match.group(3).strip(),
        }
    else:
        return {
            "type": "other",
            "scope": "",
            "description": message,
        }


def group_commits(commits: List[Dict[str, str]]) -> Dict[str, List[str]]:
    """Agrupa commits por sección del changelog."""
    sections: Dict[str, List[str]] = {}

    for commit in commits:
        commit_type = commit["type"]
        display_type = COMMIT_TYPES.get(commit_type, ("📦 Other", "Otros"))[0]

        if display_type not in sections:
            sections[display_type] = []

        # Formatear entrada
        scope_text = f"**{commit['scope']}:** " if commit["scope"] else ""
        entry = f"- {scope_text}{commit['description']} ([{commit['hash']}](https://github.com/KDP_MASTER/commit/{commit['hash']}))"
        sections[display_type].append(entry)

    return sections


def get_latest_tag() -> Optional[str]:
    """Obtiene el tag más reciente del repositorio."""
    try:
        result = subprocess.run(
            ["git", "describe", "--tags", "--abbrev=0"],
            capture_output=True, text=True, check=True, cwd=PROJECT_ROOT
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def get_current_version() -> str:
    """Obtiene la versión actual del proyecto."""
    version_file = PROJECT_ROOT / "app" / "core" / "version.py"
    if version_file.exists():
        try:
            content = version_file.read_text(encoding="utf-8")
            match = re.search(r"__version__\s*=\s*['\"]([^'\"]+)['\"]", content)
            if match:
                return match.group(1)
        except IOError:
            pass
    return datetime.now().strftime("%Y.%m.%d")


def generate_changelog(commits_by_section: Dict[str, List[str]],
                       version: str, date: str) -> str:
    """
    Genera el contenido de CHANGELOG.md.

    Args:
        commits_by_section: Commits agrupados por sección
        version: Versión del release
        date: Fecha del release

    Returns:
        Contenido markdown del changelog
    """
    lines = []
    lines.append("# Changelog\n")
    lines.append(f"## [{version}] - {date}\n")

    has_entries = False
    for section in SECTION_ORDER:
        entries = commits_by_section.get(section, [])
        if not entries:
            continue

        display_name = section
        has_entries = True
        lines.append(f"### {display_name}\n")
        for entry in entries:
            lines.append(entry)
        lines.append("")

    if not has_entries:
        lines.append("*Sin cambios registrados en este release.*\n")

    return "\n".join(lines)


def read_existing_changelog() -> Optional[str]:
    """Lee el changelog existente."""
    if DEFAULT_OUTPUT.exists():
        try:
            return DEFAULT_OUTPUT.read_text(encoding="utf-8")
        except IOError:
            pass
    return None


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Genera CHANGELOG.md desde commits")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Archivo de salida")
    parser.add_argument("--from-tag", help="Tag inicial")
    parser.add_argument("--to-tag", default="HEAD", help="Tag final")
    parser.add_argument("--append", action="store_true", help="Agregar al changelog existente")

    args = parser.parse_args()

    output_path = Path(args.output)
    from_tag = args.from_tag or get_latest_tag()
    to_tag = args.to_tag
    append = args.append

    print(f"📋 Generando changelog...")
    print(f"   Versión: {get_current_version()}")
    print(f"   Desde: {from_tag or '1 mes atrás'} → Hasta: {to_tag}")

    # Obtener commits
    commits = run_git_log(from_tag, to_tag)
    if not commits:
        print("⚠️  No se encontraron commits en el rango especificado")
        return 1

    print(f"   Commits encontrados: {len(commits)}")

    # Agrupar por sección
    grouped = group_commits(commits)

    # Generar contenido
    version = get_current_version()
    date = datetime.now().strftime("%Y-%m-%d")
    new_content = generate_changelog(grouped, version, date)

    # Combinar con existente si es append
    if append:
        existing = read_existing_changelog()
        if existing:
            # Insertar después del header
            lines = existing.split("\n")
            # Encontrar el primer ## después de los headers
            insert_idx = 0
            for i, line in enumerate(lines):
                if line.startswith("## ") and i > 0:
                    insert_idx = i
                    break

            # Solo agregar nuevo contenido si la versión no existe
            if f"## [{version}]" not in existing:
                new_lines = new_content.split("\n")
                # Quitar el primer header de # Changelog si existe
                if new_lines[0].startswith("# Changelog"):
                    new_lines = new_lines[2:]  # Saltar header y blank
                lines = lines[:insert_idx] + new_lines + lines[insert_idx:]
                new_content = "\n".join(lines)

    # Escribir archivo
    try:
        output_path.write_text(new_content, encoding="utf-8")
        print(f"✅ Changelog generado: {output_path}")
        return 0
    except IOError as e:
        print(f"❌ Error al escribir changelog: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
