"""
Módulo P1-3: Cache de Transcripciones en Disco
Guarda transcripciones procesadas localmente para evitar re-procesamiento.
"""
import logging
import json
from pathlib import Path
from typing import Optional, Dict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class TranscriptCache:
    """Cache de transcripciones procesadas."""

    DEFAULT_CACHE_DIR = "data/transcript_cache"
    DEFAULT_MAX_AGE_DAYS = 90

    def __init__(
        self,
        cache_dir: Optional[str] = None,
        max_age_days: int = DEFAULT_MAX_AGE_DAYS
    ):
        self.cache_dir = Path(cache_dir) if cache_dir else Path(self.DEFAULT_CACHE_DIR)
        self.max_age_days = max_age_days
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._memory_cache: Dict[str, str] = {}

    def get(self, video_id: str) -> Optional[str]:
        """Obtiene transcripción del cache."""
        if video_id in self._memory_cache:
            return self._memory_cache[video_id]

        cache_file = self.cache_dir / f"{video_id}.txt"
        if cache_file.exists():
            try:
                content = cache_file.read_text(encoding='utf-8')

                file_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
                if file_age > timedelta(days=self.max_age_days):
                    cache_file.unlink()
                    return None

                self._memory_cache[video_id] = content
                return content
            except Exception as e:
                logger.error(f"Error leyendo cache de {video_id}: {e}")
                return None

        return None

    def set(self, video_id: str, transcript: str) -> bool:
        """Guarda transcripción en cache."""
        try:
            cache_file = self.cache_dir / f"{video_id}.txt"
            cache_file.write_text(transcript, encoding='utf-8')
            self._memory_cache[video_id] = transcript
            logger.debug(f"Transcripción cacheada: {video_id}")
            return True
        except Exception as e:
            logger.error(f"Error guardando cache de {video_id}: {e}")
            return False

    def exists(self, video_id: str) -> bool:
        """Verifica si existe en cache."""
        return video_id in self._memory_cache or (self.cache_dir / f"{video_id}.txt").exists()

    def clear(self) -> int:
        """Limpia todo el cache."""
        count = len(self._memory_cache)
        self._memory_cache.clear()

        removed = 0
        for f in self.cache_dir.glob("*.txt"):
            try:
                f.unlink()
                removed += 1
            except:
                pass

        return count + removed


_global_cache: Optional[TranscriptCache] = None


def get_transcript_cache() -> TranscriptCache:
    global _global_cache
    if _global_cache is None:
        _global_cache = TranscriptCache()
    return _global_cache