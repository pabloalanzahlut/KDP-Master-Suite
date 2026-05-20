"""
Pause IA - Resource Orchestrator
=================================
Módulo PA5: Al detectar la pausa, la IA asigna automáticamente la potencia 
liberada de la GPU/CPU a tareas de indexación semántica o entrenamiento RAG local.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ResourceAssignment:
    """Asignación de recursos."""
    task_type: str
    priority: int
    estimated_duration: float
    resource_needed: Dict[str, float]  # CPU%, RAM_MB, etc.


class ResourceOrchestrator:
    """
    Orquestador de recursos liberados.
    Asigna recursos de CPU/GPU a tareas secundarias durante la pausa.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._available_cpu_percent = 0
        self._available_ram_mb = 0

    def analyze_and_assign(self, current_load: Dict) -> List[ResourceAssignment]:
        """
        Analiza recursos disponibles y asigna tareas.

        Args:
            current_load: Carga actual {cpu_percent, ram_mb, gpu_percent}

        Returns:
            Lista de asignaciones de recursos
        """
        self._available_cpu_percent = 100 - current_load.get('cpu_percent', 0)
        self._available_ram_mb = current_load.get('available_ram_mb', 0)

        if self.ai_client and self.ai_client.is_available():
            return self._assign_with_ai(current_load)
        return self._assign_fallback(current_load)

    def _assign_with_ai(self, load: Dict) -> List[ResourceAssignment]:
        """Asigna usando Ollama."""
        prompt = f"""Analiza los recursos disponibles y sugiere tareas a ejecutar:

CPU disponible: {self._available_cpu_percent}%
RAM disponible: {self._available_ram_mb}MB
Carga actual: {load}

Responde SOLO con JSON:
{{"tasks": [{{"type": "indexing/training/cleanup/monitoring", "priority": 1-5, "duration_min": X, "resources": {{"cpu": X, "ram": X}}}}]}}"""

        try:
            result = self.ai_client.analyze(prompt, "resource_orchestrator")
            if result.success:
                tasks = result.metadata.get('tasks', [])
                return [
                    ResourceAssignment(
                        task_type=t.get('type', 'unknown'),
                        priority=t.get('priority', 3),
                        estimated_duration=t.get('duration_min', 5) * 60,
                        resource_needed=t.get('resources', {})
                    )
                    for t in tasks
                ]
        except Exception as e:
            logger.warning(f"IA resource assignment failed: {e}")

        return self._assign_fallback(load)

    def _assign_fallback(self, load: Dict) -> List[ResourceAssignment]:
        """Asigna usando reglas predefinidas."""
        assignments = []

        # Si hay CPU > 30% disponible, asignar a indexación
        if self._available_cpu_percent > 30:
            assignments.append(ResourceAssignment(
                task_type="semantic_indexing",
                priority=2,
                estimated_duration=300,
                resource_needed={"cpu": 25, "ram": 500}
            ))

        # Si hay > 1GB RAM disponible, asignar a cache cleanup
        if self._available_ram_mb > 1024:
            assignments.append(ResourceAssignment(
                task_type="cache_cleanup",
                priority=1,
                estimated_duration=60,
                resource_needed={"cpu": 5, "ram": 200}
            ))

        # Siempre monitoreo en background
        assignments.append(ResourceAssignment(
            task_type="health_monitoring",
            priority=0,
            estimated_duration=999999,  # Continuo
            resource_needed={"cpu": 1, "ram": 50}
        ))

        return assignments


def get_resource_orchestrator(ai_client=None) -> ResourceOrchestrator:
    return ResourceOrchestrator(ai_client)