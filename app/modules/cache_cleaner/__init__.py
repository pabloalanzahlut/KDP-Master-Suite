"""
Cache Cleaner Package - KDP_MASTER
===================================
Sistema de limpieza de cachÃ© con 60 mÃ³dulos especializados.
30 mÃ³dulos deterministas (sin IA) + 30 mÃ³dulos cognitivos (con IA).

MÃ³dulos FASE 1 (Deterministas 1-30):
- Limpieza RÃ¡pida (5): yt-dlp, .part, .tmp, sesiones, logs
- Archivos (15): thumbnails, exports, temporales, etc.
- Base de Datos (10): VACUUM, REINDEX, FTS5
- Red (10): cookies, DNS, SSL, rate limits

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
Version: 1.0.0
"""

from .cache_orchestrator import CacheOrchestrator, CleanResult, CleanSummary

__version__ = '1.0.0'

__all__ = [
    'CacheOrchestrator',
    'CleanResult',
    'CleanSummary',
]

__all_modules__ = [
    'deterministic',
    'cognitive',
]
