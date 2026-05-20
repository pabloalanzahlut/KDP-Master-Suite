"""
Text Completion Predictor - IA Módulo 1
========================================
Predice tiempo de finalización para pipeline de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class TextCompletionPredictor:
    """
    Analiza histórico de extracciones y hardware para dar ETA preciso.
    Pipeline: parsing + chunking + análisis.
    """

    def __init__(self):
        self._history: List[Dict] = []
        self._avg_parse_time = 2.5
        self._avg_chunk_time = 0.8
        self._avg_analysis_time = 3.2

    def add_completion(self, item_data: Dict) -> None:
        """Añade datos deCompletion al historial."""
        self._history.append({
            'timestamp': datetime.now(),
            'word_count': item_data.get('word_count', 0),
            'parse_time': item_data.get('parse_time', 0),
            'chunk_time': item_data.get('chunk_time', 0),
            'analysis_time': item_data.get('analysis_time', 0),
        })

        if len(self._history) > 100:
            self._recalculate_averages()

    def _recalculate_averages(self) -> None:
        """Recalcula promedios desde el historial."""
        if not self._history:
            return

        self._avg_parse_time = sum(h['parse_time'] for h in self._history) / len(self._history)
        self._avg_chunk_time = sum(h['chunk_time'] for h in self._history) / len(self._history)
        self._avg_analysis_time = sum(h['analysis_time'] for h in self._history) / len(self._history)

    def predict_eta(self, item: Dict, queue_position: int) -> Dict:
        """
        Predice ETA para el ítem.
        
        Args:
            item: Datos del ítem
            queue_position: Posición en la cola
            
        Returns:
            Dict con ETA y detalles
        """
        word_count = item.get('word_count', 0)

        parse_time = self._avg_parse_time * (word_count / 1000)
        chunk_time = self._avg_chunk_time * (word_count / 500)
        analysis_time = self._avg_analysis_time * (word_count / 1000)

        total_time = parse_time + chunk_time + analysis_time

        estimated_finish = datetime.now() + timedelta(seconds=total_time * (queue_position + 1))

        return {
            'eta': estimated_finish.isoformat(),
            'eta_formatted': estimated_finish.strftime('%H:%M'),
            'total_seconds': total_time,
            'breakdown': {
                'parsing': parse_time,
                'chunking': chunk_time,
                'analysis': analysis_time
            },
            'confidence': self._calculate_confidence(word_count)
        }

    def _calculate_confidence(self, word_count: int) -> float:
        """Calcula nivel de confianza basado en datos disponibles."""
        history_count = len(self._history)
        if history_count < 10:
            return 0.3
        elif history_count < 30:
            return 0.6
        else:
            return 0.85