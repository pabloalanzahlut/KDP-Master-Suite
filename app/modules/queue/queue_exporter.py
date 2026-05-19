"""
KDP MASTER - Queue Exporter (Módulo 4)
=======================================
Exportación multi-formato (JSON/CSV/Excel).
Exporta cola a múltiples formatos para compartición y reportes.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
import json
import csv
import io
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False


class ExportFormat(Enum):
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"
    TEXT = "text"


@dataclass
class ExportMetadata:
    export_time: str
    format: str
    item_count: int
    version: str = "3.5.0"


class QueueExporter:
    """
    Módulo 4: Exportación multi-formato.
    Exporta cola a JSON, CSV, Excel o texto plano.
    """

    def __init__(self):
        self._export_history: List[Dict[str, Any]] = []

    def export(
        self,
        items: List[Dict[str, Any]],
        format: ExportFormat,
        output_path: Optional[str] = None,
        include_metadata: bool = True
    ) -> str:
        if format == ExportFormat.JSON:
            return self._export_json(items, output_path, include_metadata)
        elif format == ExportFormat.CSV:
            return self._export_csv(items, output_path, include_metadata)
        elif format == ExportFormat.EXCEL:
            return self._export_excel(items, output_path, include_metadata)
        elif format == ExportFormat.TEXT:
            return self._export_text(items, output_path, include_metadata)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _export_json(
        self,
        items: List[Dict[str, Any]],
        output_path: Optional[str],
        include_metadata: bool
    ) -> str:
        data = {
            "metadata": asdict(ExportMetadata(
                export_time=datetime.now().isoformat(),
                format="json",
                item_count=len(items)
            )) if include_metadata else None,
            "items": items
        }

        data = {k: v for k, v in data.items() if v is not None}

        if output_path is None:
            output_path = self._get_default_path("json")

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        self._record_export("json", len(items), output_path)
        logger.info(f"Exported {len(items)} items to JSON: {output_path}")
        
        return output_path

    def _export_csv(
        self,
        items: List[Dict[str, Any]],
        output_path: Optional[str],
        include_metadata: bool
    ) -> str:
        if not items:
            raise ValueError("No items to export")

        if output_path is None:
            output_path = self._get_default_path("csv")

        fieldnames = self._get_common_fields(items)

        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            
            for item in items:
                row = {field: item.get(field, "") for field in fieldnames}
                writer.writerow(row)

        self._record_export("csv", len(items), output_path)
        logger.info(f"Exported {len(items)} items to CSV: {output_path}")
        
        return output_path

    def _export_excel(
        self,
        items: List[Dict[str, Any]],
        output_path: Optional[str],
        include_metadata: bool
    ) -> str:
        if not EXCEL_AVAILABLE:
            logger.warning("openpyxl not available, falling back to CSV")
            return self._export_csv(items, output_path, include_metadata)

        if output_path is None:
            output_path = self._get_default_path("xlsx")

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Cola de Descargas"

        fieldnames = self._get_common_fields(items)

        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")

        for col, field in enumerate(fieldnames, 1):
            cell = ws.cell(row=1, column=col, value=self._format_header(field))
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        for row_idx, item in enumerate(items, 2):
            for col_idx, field in enumerate(fieldnames, 1):
                value = item.get(field, "")
                ws.cell(row=row_idx, column=col_idx, value=value)

        for col in range(1, len(fieldnames) + 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20

        if include_metadata:
            ws.append([])
            ws.append(["Metadata"])
            ws.append(["Export Time:", datetime.now().isoformat()])
            ws.append(["Total Items:", str(len(items))])
            ws.append(["Version:", "3.5.0"])

        wb.save(output_path)

        self._record_export("excel", len(items), output_path)
        logger.info(f"Exported {len(items)} items to Excel: {output_path}")
        
        return output_path

    def _export_text(
        self,
        items: List[Dict[str, Any]],
        output_path: Optional[str],
        include_metadata: bool
    ) -> str:
        if output_path is None:
            output_path = self._get_default_path("txt")

        lines = []

        if include_metadata:
            lines.append("=" * 60)
            lines.append("KDP MASTER - Cola de Descargas")
            lines.append("=" * 60)
            lines.append(f"Export Time: {datetime.now().isoformat()}")
            lines.append(f"Total Items: {len(items)}")
            lines.append("=" * 60)
            lines.append("")

        lines.append(f"{'#':<4} {'Título':<40} {'Canal':<20} {'Duración':<10}")
        lines.append("-" * 80)

        for idx, item in enumerate(items, 1):
            title = (item.get("title", "N/A") or "N/A")[:40]
            channel = (item.get("channel", "N/A") or "N/A")[:20]
            duration = self._format_duration(item.get("duration", 0))
            
            lines.append(f"{idx:<4} {title:<40} {channel:<20} {duration:<10}")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        self._record_export("text", len(items), output_path)
        logger.info(f"Exported {len(items)} items to Text: {output_path}")
        
        return output_path

    def _get_common_fields(self, items: List[Dict[str, Any]]) -> List[str]:
        common = set()
        
        for item in items:
            common.update(item.keys())
        
        priority_fields = [
            "id", "title", "url", "channel", "duration", "size_mb",
            "state", "category", "date_added", "priority"
        ]
        
        ordered = [f for f in priority_fields if f in common]
        ordered.extend(sorted(f for f in common if f not in priority_fields))
        
        return ordered

    def _format_header(self, field: str) -> str:
        return field.replace("_", " ").title()

    def _format_duration(self, seconds: int) -> str:
        if not seconds:
            return "0:00"
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins}:{secs:02d}"

    def _get_default_path(self, ext: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        export_dir = os.path.join(base_dir, "exports")
        Path(export_dir).mkdir(parents=True, exist_ok=True)
        return os.path.join(export_dir, f"queue_export_{timestamp}.{ext}")

    def _record_export(self, format: str, item_count: int, path: str):
        self._export_history.append({
            "timestamp": datetime.now().isoformat(),
            "format": format,
            "item_count": item_count,
            "path": path
        })

    def get_export_history(self) -> List[Dict[str, Any]]:
        return self._export_history.copy()

    def export_to_string(
        self,
        items: List[Dict[str, Any]],
        format: ExportFormat
    ) -> str:
        if format == ExportFormat.JSON:
            return json.dumps({"items": items}, indent=2, ensure_ascii=False)
        
        elif format == ExportFormat.CSV:
            if not items:
                return ""
            
            fieldnames = self._get_common_fields(items)
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            
            for item in items:
                row = {field: item.get(field, "") for field in fieldnames}
                writer.writerow(row)
            
            return output.getvalue()
        
        elif format == ExportFormat.TEXT:
            lines = []
            for idx, item in enumerate(items, 1):
                title = item.get("title", "N/A")[:40]
                lines.append(f"{idx}. {title}")
            return "\n".join(lines)
        
        else:
            raise ValueError(f"String export not supported for {format}")


def create_queue_exporter() -> QueueExporter:
    """Factory function."""
    return QueueExporter()


import os