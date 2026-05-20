"""
KDP_MASTER - Vigilancia IA: Manual Generator
===========================================
Crea documentación de configuración.
Usa Ollama para generación de contenido.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ManualSection:
    title: str
    content: str
    subsections: List['ManualSection']


@dataclass
class Manual:
    title: str
    sections: List[ManualSection]
    version: str
    generated_at: datetime


@dataclass
class ManualGeneratorConfig:
    include_examples: bool = True
    include_troubleshooting: bool = True
    max_depth: int = 3
    output_format: str = "markdown"


class ManualGenerator:
    """
    Genera manuales de configuración automáticamente.
    """

    def __init__(self, config: Optional[ManualGeneratorConfig] = None):
        self.config = config or ManualGeneratorConfig()

    def generate(self, config_data: Dict[str, Any], context: Optional[str] = None) -> Manual:
        """Genera manual desde config data."""
        sections = []

        sections.append(self._create_overview_section(context or "System Configuration"))

        config_section = self._create_config_section(config_data)
        sections.append(config_section)

        if self.config.include_troubleshooting:
            sections.append(self._create_troubleshooting_section(config_data))

        sections.append(self._create_reference_section(config_data))

        return Manual(
            title="Configuration Manual",
            sections=sections,
            version="1.0",
            generated_at=datetime.now()
        )

    def _create_overview_section(self, context: str) -> ManualSection:
        """Crea sección de overview."""
        content = f"""# Overview

This manual documents the {context} for KDP_MASTER.

## Purpose
This configuration controls the behavior of the surveillance system.

## Scope
All modules and services are affected by these settings.
"""
        return ManualSection(title="Overview", content=content, subsections=[])

    def _create_config_section(self, config: Dict) -> ManualSection:
        """Crea sección de configuración."""
        lines = ["# Configuration Reference\n"]

        for key, value in config.items():
            lines.append(f"## {key}\n")
            lines.append(f"**Type**: {type(value).__name__}\n")
            lines.append(f"**Value**: `{value}`\n\n")

        content = "".join(lines)
        return ManualSection(title="Configuration", content=content, subsections=[])

    def _create_troubleshooting_section(self, config: Dict) -> ManualSection:
        """Crea sección de troubleshooting."""
        content = """# Troubleshooting

## Common Issues

### High Memory Usage
- Check `memory_limit` setting
- Reduce `worker_threads` count
- Enable `auto_cleanup` option

### Network Failures
- Verify `proxy_list` is not empty
- Check `dns_servers` are accessible
- Increase `timeout_seconds` if needed

### Slow Downloads
- Increase `max_connections`
- Check `rate_limit` is not too restrictive
- Verify `retry_attempts` is sufficient
"""
        return ManualSection(title="Troubleshooting", content=content, subsections=[])

    def _create_reference_section(self, config: Dict) -> ManualSection:
        """Crea sección de referencia."""
        content = """# Quick Reference

## Environment Variables
| Variable | Description |
|----------|-------------|
| KDP_MASTER_HOME | Installation directory |
| KDP_MASTER_CONFIG | Config file path |

## File Paths
| Path | Purpose |
|------|---------|
| logs/ | Application logs |
| cache/ | Temporary files |
| config/ | Configuration files |
"""
        return ManualSection(title="Quick Reference", content=content, subsections=[])

    def to_markdown(self, manual: Manual) -> str:
        """Convierte manual a markdown."""
        lines = [f"# {manual.title}\n"]
        lines.append(f"**Version**: {manual.version}\n")
        lines.append(f"**Generated**: {manual.generated_at.isoformat()}\n\n")
        lines.append("---\n\n")

        for section in manual.sections:
            lines.append(section.content)
            lines.append("\n---\n\n")

        return "".join(lines)

    def to_html(self, manual: Manual) -> str:
        """Convierte manual a HTML."""
        markdown = self.to_markdown(manual)
        html = markdown.replace('\n', '<br>\n')
        html = html.replace('# ', '<h1>').replace('## ', '<h2>').replace('### ', '<h3>')
        html = html.replace('**', '<strong>').replace('`', '<code>')
        return f"<html><body>{html}</body></html>"