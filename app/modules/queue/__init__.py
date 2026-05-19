"""
KDP MASTER - Queue Modules (SIN IA)
===================================
Módulos de gestión de cola de descargas - Infraestructura básica.

Módulos incluidos (FASE 1):
- queue_filter: Filtrado multi-criterio
- queue_calculator: Cálculo de carga en tiempo real
- queue_auditor: Auditoría de acciones masivas
- queue_exporter: Exportación multi-formato
- queue_inverter: Inversión de selección atómica
- queue_templates: Templates de cola predefinidos
- queue_conditional: Selección condicional avanzada
- queue_pagination: Gestión multi-página (>500 items)
- queue_sorter: Reordenamiento con botones Up/Down
- queue_transaction: Sincronización transaccional

Versión: 1.0.0
Fecha: 2026-05-17
"""

from app.modules.queue.queue_filter import QueueFilter, create_queue_filter
from app.modules.queue.queue_calculator import QueueCalculator, create_queue_calculator
from app.modules.queue.queue_auditor import QueueAuditor, create_queue_auditor
from app.modules.queue.queue_exporter import QueueExporter, create_queue_exporter
from app.modules.queue.queue_inverter import QueueInverter, create_queue_inverter
from app.modules.queue.queue_templates import QueueTemplates, create_queue_templates
from app.modules.queue.queue_conditional import QueueConditional, create_queue_conditional
from app.modules.queue.queue_pagination import QueuePagination, create_queue_pagination
from app.modules.queue.queue_sorter import QueueSorter, create_queue_sorter
from app.modules.queue.queue_transaction import QueueTransaction, create_queue_transaction

__version__ = "1.0.0"

__all__ = [
    "QueueFilter",
    "create_queue_filter",
    "QueueCalculator",
    "create_queue_calculator",
    "QueueAuditor",
    "create_queue_auditor",
    "QueueExporter",
    "create_queue_exporter",
    "QueueInverter",
    "create_queue_inverter",
    "QueueTemplates",
    "create_queue_templates",
    "QueueConditional",
    "create_queue_conditional",
    "QueuePagination",
    "create_queue_pagination",
    "QueueSorter",
    "create_queue_sorter",
    "QueueTransaction",
    "create_queue_transaction",
]