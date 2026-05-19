"""
KDP MASTER - Queue Templates (Módulo 6)
=======================================
Templates de cola predefinidos.
Guardar/cargar configuraciones de cola como plantillas reutilizables.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
import json
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


class TemplateType(Enum):
    USER = "user"
    CORPORATE = "corporate"
    DEFAULT = "default"


@dataclass
class QueueTemplate:
    name: str
    description: str
    template_type: str
    filters: Dict[str, Any]
    sort_order: str
    priority_items: List[str]
    created_at: str
    updated_at: str
    usage_count: int = 0


class QueueTemplates:
    """
    Módulo 6: Templates de cola predefinidos.
    Permite guardar y cargar configuraciones de cola.
    """

    def __init__(self, templates_dir: Optional[str] = None):
        self._templates_dir = templates_dir or self._get_default_dir()
        self._ensure_dir()
        self._templates: Dict[str, QueueTemplate] = {}
        self._load_templates()

    def _get_default_dir(self) -> str:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        return os.path.join(base_dir, "settings", "queue_templates")

    def _ensure_dir(self):
        Path(self._templates_dir).mkdir(parents=True, exist_ok=True)

    def _load_templates(self):
        if not os.path.exists(self._templates_dir):
            return

        for filename in os.listdir(self._templates_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(self._templates_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        template = QueueTemplate(**data)
                        self._templates[template.name] = template
                except Exception as e:
                    logger.error(f"Failed to load template {filename}: {e}")

        logger.info(f"Loaded {len(self._templates)} templates")

    def save_template(
        self,
        name: str,
        description: str,
        filters: Dict[str, Any],
        sort_order: str = "default",
        priority_items: Optional[List[str]] = None,
        template_type: TemplateType = TemplateType.USER
    ) -> QueueTemplate:
        now = datetime.now().isoformat()
        
        template = QueueTemplate(
            name=name,
            description=description,
            template_type=template_type.value,
            filters=filters,
            sort_order=sort_order,
            priority_items=priority_items or [],
            created_at=now,
            updated_at=now,
            usage_count=0
        )

        self._templates[name] = template
        self._save_to_file(template)

        logger.info(f"Template saved: {name}")
        
        return template

    def _save_to_file(self, template: QueueTemplate):
        filepath = os.path.join(
            self._templates_dir,
            f"{template.name.replace(' ', '_')}.json"
        )

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(asdict(template), f, indent=2, ensure_ascii=False)

    def load_template(self, name: str) -> Optional[QueueTemplate]:
        template = self._templates.get(name)
        
        if template:
            template.usage_count += 1
            template.updated_at = datetime.now().isoformat()
            self._save_to_file(template)
            logger.info(f"Template loaded: {name} (used {template.usage_count} times)")
        
        return template

    def delete_template(self, name: str) -> bool:
        if name not in self._templates:
            return False

        template = self._templates[name]
        
        if template.template_type == TemplateType.DEFAULT.value:
            logger.warning(f"Cannot delete default template: {name}")
            return False

        filepath = os.path.join(
            self._templates_dir,
            f"{name.replace(' ', '_')}.json"
        )

        if os.path.exists(filepath):
            os.remove(filepath)

        del self._templates[name]
        
        logger.info(f"Template deleted: {name}")
        
        return True

    def get_template(self, name: str) -> Optional[QueueTemplate]:
        return self._templates.get(name)

    def get_all_templates(self) -> List[QueueTemplate]:
        return list(self._templates.values())

    def get_templates_by_type(self, template_type: TemplateType) -> List[QueueTemplate]:
        return [
            t for t in self._templates.values()
            if t.template_type == template_type.value
        ]

    def export_template(self, name: str, export_path: str) -> bool:
        template = self._templates.get(name)
        if not template:
            return False

        with open(export_path, "w", encoding="utf-8") as f:
            json.dump(asdict(template), f, indent=2, ensure_ascii=False)

        logger.info(f"Template exported: {name} to {export_path}")
        return True

    def import_template(self, import_path: str) -> Optional[QueueTemplate]:
        try:
            with open(import_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                template = QueueTemplate(**data)

                if template.name in self._templates:
                    template.name = f"{template.name}_imported"

                self._templates[template.name] = template
                self._save_to_file(template)

                logger.info(f"Template imported: {template.name}")
                return template

        except Exception as e:
            logger.error(f"Failed to import template: {e}")
            return None

    def create_default_templates(self):
        defaults = [
            {
                "name": "Tutoriales Python",
                "description": "Filtrar tutoriales de Python",
                "filters": {"title_contains": "python"},
                "template_type": TemplateType.DEFAULT
            },
            {
                "name": "Videos Cortos",
                "description": "Videos menores a 15 minutos",
                "filters": {"max_duration": 900},
                "template_type": TemplateType.DEFAULT
            },
            {
                "name": "Canal Favorito",
                "description": "Videos de un canal específico",
                "filters": {},
                "template_type": TemplateType.DEFAULT
            }
        ]

        for default in defaults:
            if default["name"] not in self._templates:
                self.save_template(
                    name=default["name"],
                    description=default["description"],
                    filters=default["filters"],
                    template_type=default["template_type"]
                )

        logger.info("Default templates created")


def create_queue_templates(templates_dir: Optional[str] = None) -> QueueTemplates:
    """Factory function."""
    return QueueTemplates(templates_dir=templates_dir)