"""
Pause IA - Semantic Residue Cleaner
===================================
Módulo PA9: La IA analiza los archivos temporales durante la pausa y decide 
cuáles son inservibles debido a errores de red previos, ahorrando espacio en disco.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import os
from typing import List, Dict
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ResidueAnalysis:
    """Análisis de residuos."""
    files_to_delete: List[str]
    space_saved_mb: float
    files_to_keep: List[str]
    reason: str


class SemanticResidueCleaner:
    """
    Limpiador semántico de residuos.
    Analiza archivos temporales para identificar cuáles son inservibles.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._analyzed_files: Dict[str, str] = {}

    def analyze_temp_files(self, temp_dir: str, error_logs: List[str]) -> ResidueAnalysis:
        """
        Analiza archivos temporales para determinar cuáles eliminar.

        Args:
            temp_dir: Directorio de archivos temporales
            error_logs: Logs de errores recientes

        Returns:
            ResidueAnalysis
        """
        # Obtener lista de archivos temporales
        temp_files = []
        if os.path.exists(temp_dir):
            for f in os.listdir(temp_dir):
                if f.endswith('.part') or f.endswith('.tmp'):
                    path = os.path.join(temp_dir, f)
                    size = os.path.getsize(path) if os.path.exists(path) else 0
                    temp_files.append({'path': path, 'name': f, 'size': size})

        if self.ai_client and self.ai_client.is_available() and temp_files:
            return self._analyze_with_ai(temp_files, error_logs)
        return self._analyze_fallback(temp_files, error_logs)

    def _analyze_with_ai(self, files: List[Dict], errors: List[str]) -> ResidueAnalysis:
        """Analiza usando Ollama."""
        file_list = "\n".join([f"- {f['name']} ({f['size']} bytes)" for f in files[:20]])
        error_text = "\n".join(errors[-10:])

        prompt = f"""Analiza estos archivos temporales para determinar cuáles eliminar:

Archivos:
{file_list}

Errores recientes:
{error_text}

Responde SOLO con JSON:
{{"delete": ["file1.part", "file2.tmp"], "keep": ["file3.part"], "saved_mb": X.X, "reason": "..."}}"""

        try:
            result = self.ai_client.analyze(prompt, "residue_cleaner")
            if result.success:
                data = result.metadata
                return ResidueAnalysis(
                    files_to_delete=data.get('delete', []),
                    space_saved_mb=data.get('saved_mb', 0),
                    files_to_keep=data.get('keep', []),
                    reason=data.get('reason', 'Análisis IA')
                )
        except Exception as e:
            logger.warning(f"IA residue analysis failed: {e}")

        return self._analyze_fallback(files, errors)

    def _analyze_fallback(self, files: List[Dict], errors: List[str]) -> ResidueAnalysis:
        """Analiza usando heurísticas."""
        to_delete = []
        to_keep = []
        total_size = 0

        error_keywords = ['timeout', 'connection', 'network', 'failed', 'error']

        for f in files:
            # Si el archivo tiene errores relacionados, eliminarlo
            has_error = any(kw in f['name'].lower() for kw in error_keywords)

            # Si el archivo está muy vacío (< 1KB), eliminarlo
            is_empty = f['size'] < 1024

            if has_error or is_empty:
                to_delete.append(f['path'])
                total_size += f['size']
            else:
                to_keep.append(f['path'])

        return ResidueAnalysis(
            files_to_delete=to_delete,
            space_saved_mb=total_size / (1024 * 1024),
            files_to_keep=to_keep,
            reason="Archivos con errores o vacíos eliminados"
        )


def get_semantic_residue_cleaner(ai_client=None) -> SemanticResidueCleaner:
    return SemanticResidueCleaner(ai_client)