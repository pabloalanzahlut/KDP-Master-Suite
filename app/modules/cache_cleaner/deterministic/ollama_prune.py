"""
MÃ³dulo 15: OllamaPrune
======================
Limpiador de modelos Ollama no usados.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import subprocess
import logging
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


class OllamaPrune:
    """Ejecuta ollama prune para eliminar modelos no usados."""

    def __init__(self, ollama_path: Optional[str] = None):
        self.ollama_path = ollama_path or self._find_ollama()

    def _find_ollama(self) -> str:
        paths = [os.path.expandvars('%LOCALAPPDATA%\\Programs\\Ollama\\ollama.exe'),
                 os.path.expandvars('%PROGRAMFILES%\\Ollama\\ollama.exe')]
        for p in paths:
            if os.path.exists(p):
                return p
        return 'ollama'

    def clean(self) -> CleanResult:
        try:
            result = subprocess.run([self.ollama_path, 'prune'], capture_output=True, timeout=60)
            return CleanResult(True, 'OllamaPrune', CleanCategory.ARCHIVOS, bytes_freed=0, files_affected=1,
                             metadata={'output': result.stdout.decode()})
        except Exception as e:
            return CleanResult(False, 'OllamaPrune', CleanCategory.ARCHIVOS, error=str(e))


def create_cleaner(ollama_path: Optional[str] = None) -> OllamaPrune:
    return OllamaPrune(ollama_path=ollama_path)
