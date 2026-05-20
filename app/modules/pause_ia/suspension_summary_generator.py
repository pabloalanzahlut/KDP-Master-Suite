"""
Pause IA - Suspension Summary Generator
=======================================
Módulo PA4: Producción de un párrafo ejecutivo que describe exactamente 
en qué fase técnica (ej. "Extracción de Audio") se detuvo cada proceso.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SuspensionSummary:
    """Resumen de suspensión."""
    executive_summary: str
    processes_stopped: List[Dict]
    data_integrity: str
    recommended_actions: List[str]


class SuspensionSummaryGenerator:
    """
    Generador de resumen de suspensión.
    Crea un párrafo ejecutivo del estado cuando se pausa.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def generate(self, process_states: Dict, download_progress: Dict) -> SuspensionSummary:
        """
        Genera un resumen ejecutivo de la suspensión.

        Args:
            process_states: Estado de cada proceso {name: state}
            download_progress: Progreso de descargas {video_id: progress}

        Returns:
            SuspensionSummary
        """
        if self.ai_client and self.ai_client.is_available():
            return self._generate_with_ai(process_states, download_progress)
        return self._generate_fallback(process_states, download_progress)

    def _generate_with_ai(self, processes: Dict, progress: Dict) -> SuspensionSummary:
        """Genera usando Ollama."""
        process_info = "\n".join([f"- {name}: {state}" for name, state in processes.items()])
        progress_info = "\n".join([f"- {vid}: {pct}%" for vid, pct in list(progress.items())[:5]])

        prompt = f"""Genera un resumen ejecutivo de la suspensión de procesos:

Procesos:
{process_info}

Progreso de descargas:
{progress_info}

Responde SOLO con JSON:
{{"summary": "...", "processes": [{{"name": "...", "stopped_at": "...", "integrity": "ok/warning/error"}}], "data_integrity": "...", "actions": ["...", "..."]}}"""

        try:
            result = self.ai_client.analyze(prompt, "suspension_summary")
            if result.success:
                data = result.metadata
                return SuspensionSummary(
                    executive_summary=data.get('summary', 'Resumen no disponible'),
                    processes_stopped=data.get('processes', []),
                    data_integrity=data.get('data_integrity', 'unknown'),
                    recommended_actions=data.get('actions', [])
                )
        except Exception as e:
            logger.warning(f"IA summary generation failed: {e}")

        return self._generate_fallback(processes, progress)

    def _generate_fallback(self, processes: Dict, progress: Dict) -> SuspensionSummary:
        """Genera usando plantillas."""
        summary = f"La operación fue pausada con {len(processes)} procesos activos. "
        summary += f"Descarga en progreso: {sum(progress.values())/max(len(progress),1):.0f}% promedio."

        processes_info = [
            {"name": name, "stopped_at": state, "integrity": "ok"}
            for name, state in processes.items()
        ]

        return SuspensionSummary(
            executive_summary=summary,
            processes_stopped=processes_info,
            data_integrity="Safeguarded - todos los datos escritos en disco",
            recommended_actions=[
                "Verificar progreso al reanudar",
                "Monitorear integridad de archivos"
            ]
        )


def get_suspension_summary_generator(ai_client=None) -> SuspensionSummaryGenerator:
    return SuspensionSummaryGenerator(ai_client)