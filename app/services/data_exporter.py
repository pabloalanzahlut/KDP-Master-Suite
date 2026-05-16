"""
Módulo P5-41: Exportador de Datos de Canal
Exporta datos de canales/videos a CSV/JSON.
"""
import json
import csv
import logging
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class DataExporter:
    """Exportador de datos de canales y videos."""

    def export_channels(
        self,
        channels: List[Dict],
        output_path: str,
        format: str = 'csv'
    ) -> bool:
        """
        Exporta datos de canales a archivo.
        Args:
            channels: Lista de canales
            output_path: Ruta de salida
            format: Formato ('csv' o 'json')
        Returns:
            True si éxito
        """
        try:
            if format == 'json':
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(channels, f, indent=2, ensure_ascii=False)
            elif format == 'csv':
                if not channels:
                    return False
                with open(output_path, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=channels[0].keys())
                    writer.writeheader()
                    writer.writerows(channels)
            else:
                return False

            logger.info(f"Canales exportados a {output_path}")
            return True
        except Exception as e:
            logger.error(f"Error exportando: {e}")
            return False

    def export_videos(
        self,
        videos: List[Dict],
        output_path: str,
        format: str = 'csv'
    ) -> bool:
        """Exporta datos de videos a archivo."""
        try:
            if format == 'json':
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(videos, f, indent=2, ensure_ascii=False)
            elif format == 'csv':
                if not videos:
                    return False
                with open(output_path, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=videos[0].keys())
                    writer.writeheader()
                    writer.writerows(videos)
            else:
                return False

            logger.info(f"Videos exportados a {output_path}")
            return True
        except Exception as e:
            logger.error(f"Error exportando: {e}")
            return False

    def export_report(
        self,
        data: Dict,
        output_path: str
    ) -> bool:
        """Exporta reporte a archivo Markdown."""
        try:
            md = f"# Reporte - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"

            for key, value in data.items():
                md += f"## {key}\n\n"
                if isinstance(value, list):
                    for item in value[:10]:
                        md += f"- {item}\n"
                elif isinstance(value, dict):
                    for k, v in value.items():
                        md += f"- {k}: {v}\n"
                else:
                    md += f"{value}\n"
                md += "\n"

            Path(output_path).write_text(md, encoding='utf-8')
            return True
        except Exception as e:
            logger.error(f"Error exportando reporte: {e}")
            return False


def create_data_exporter() -> DataExporter:
    return DataExporter()


_global_exporter: Optional[DataExporter] = None


def get_data_exporter() -> DataExporter:
    global _global_exporter
    if _global_exporter is None:
        _global_exporter = create_data_exporter()
    return _global_exporter