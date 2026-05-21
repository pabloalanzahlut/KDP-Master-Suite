"""
Main Speaker Identifier - IA Módulo 26
======================================
Identifica speaker principal de transcripciones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import re
from typing import Dict, List
from collections import Counter

logger = logging.getLogger(__name__)


class MainSpeakerIdentifier:
    """Extrae nombre del ponente principal."""

    def identify_speaker(self, text: str, metadata: Dict = None) -> Dict:
        """Identifica el speaker principal."""
        if metadata and metadata.get('speaker'):
            return {'name': metadata['speaker'], 'confidence': 0.9}

        speaker_patterns = [
            r'presentado por\s+([A-Z][a-z]+\s[A-Z][a-z]+)',
            r'con\s+([A-Z][a-z]+\s[A-Z][a-z]+)',
            r'by\s+([A-Z][a-z]+\s[A-Z][a-z]+)'
        ]

        for pattern in speaker_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return {'name': match.group(1), 'confidence': 0.7}

        if metadata and metadata.get('uploader'):
            return {'name': metadata['uploader'], 'confidence': 0.5}

        return {'name': 'Unknown', 'confidence': 0.0}