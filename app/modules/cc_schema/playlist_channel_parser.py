"""
Playlist & Channel URL Parser Module
=====================================
Parsea y valida URLs de playlists y canales de YouTube.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class URLType(Enum):
    """Tipo de URL detectada."""
    SINGLE_VIDEO = "single_video"
    PLAYLIST = "playlist"
    CHANNEL = "channel"
    USER = "user"
    UNKNOWN = "unknown"


class ContentType(Enum):
    """Tipo de contenido de la URL."""
    VIDEO = "video"
    SHORT = "short"
    LIVE = "live"
    PREMIERE = "premiere"
    PLAYLIST = "playlist"
    CHANNEL = "channel"


@dataclass
class ParsedVideoID:
    """Video ID extraído de cualquier formato de URL."""
    video_id: Optional[str] = None
    platform: str = "youtube"
    is_valid: bool = False
    content_type: ContentType = ContentType.VIDEO


@dataclass
class ParsedPlaylist:
    """Playlist extraída de URL."""
    playlist_id: Optional[str] = None
    video_ids: List[str] = field(default_factory=list)
    index: Optional[int] = None
    is_valid: bool = False


@dataclass
class ParsedChannel:
    """Canal extraído de URL."""
    channel_id: Optional[str] = None
    handle: Optional[str] = None
    custom_url: Optional[str] = None
    is_valid: bool = False


@dataclass
class URLParseResult:
    """Resultado de parsing de URL."""
    original_url: str
    url_type: URLType
    is_valid: bool
    normalized_url: Optional[str] = None
    video: Optional[ParsedVideoID] = None
    playlist: Optional[ParsedPlaylist] = None
    channel: Optional[ParsedChannel] = None
    platform: str = "youtube"
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class PlaylistChannelParser:
    """
    Parser de URLs de playlists y canales de YouTube.
    
    Parsea:
    - URLs de videos individuales (v=, youtu.be, embed)
    - URLs de playlists (list=)
    - URLs de canales (@handle, /channel/, /user/)
    - URLs cortas y móviles
    - URLs con parámetros adicionales
    """
    
    VIDEO_PATTERNS = {
        'standard': r'(?:youtube\.com/watch\?.*?&?v=)([a-zA-Z0-9_-]{11})',
        'short': r'(?:youtu\.be/)([a-zA-Z0-9_-]{11})',
        'embed': r'(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
        ' shorts': r'(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})',
        'live': r'(?:youtube\.com/live/)([a-zA-Z0-9_-]{11})',
        'vimeo': r'(?:vimeo\.com/)([0-9]+)',
    }
    
    PLAYLIST_PATTERNS = {
        'list_param': r'(?:[?&]list=)([a-zA-Z0-9_-]+)',
        'playlist_path': r'youtube\.com/playlist\?.*?list=([a-zA-Z0-9_-]+)',
    }
    
    CHANNEL_PATTERNS = {
        'handle': r'(?:youtube\.com/@)([a-zA-Z0-9_-]+)',
        'channel_id': r'youtube\.com/channel/([a-zA-Z0-9_-]+)',
        'user_id': r'youtube\.com/user/([a-zA-Z0-9_-]+)',
        'c_custom': r'youtube\.com/c/([a-zA-Z0-9_-]+)',
        'browse': r'youtube\.com/browse/([a-zA-Z0-9_-]+)',
    }
    
    def __init__(
        self,
        strict_validation: bool = True,
        extract_all_videos: bool = False,
        allowed_platforms: Optional[List[str]] = None
    ):
        self.strict_validation = strict_validation
        self.extract_all_videos = extract_all_videos
        self.allowed_platforms = allowed_platforms or ['youtube', 'vimeo']
    
    def parse(self, url: str) -> URLParseResult:
        """
        Parsea una URL de YouTube/Vimeo.
        
        Args:
            url: URL a parsear
            
        Returns:
            URLParseResult con información extraída
        """
        result = URLParseResult(
            original_url=url,
            url_type=URLType.UNKNOWN,
            is_valid=True
        )
        
        if not url:
            result.is_valid = False
            result.errors.append("URL is empty")
            return result
        
        url = url.strip()
        
        platform = self._detect_platform(url)
        result.platform = platform
        
        if platform not in self.allowed_platforms:
            result.is_valid = False
            result.errors.append(f"Platform '{platform}' not allowed")
            return result
        
        if platform == 'youtube':
            self._parse_youtube(url, result)
        elif platform == 'vimeo':
            self._parse_vimeo(url, result)
        
        result.normalized_url = self._normalize_url(url)
        
        return result
    
    def _detect_platform(self, url: str) -> str:
        """Detecta la plataforma de la URL."""
        url_lower = url.lower()
        
        if 'youtube.com' in url_lower or 'youtu.be' in url_lower:
            return 'youtube'
        elif 'vimeo.com' in url_lower:
            return 'vimeo'
        elif 'dailymotion.com' in url_lower:
            return 'dailymotion'
        
        return 'unknown'
    
    def _parse_youtube(self, url: str, result: URLParseResult):
        """Parsea URL de YouTube."""
        video_id = self._extract_youtube_video_id(url)
        playlist_id = self._extract_youtube_playlist_id(url)
        channel = self._extract_youtube_channel(url)
        
        if video_id:
            result.video = ParsedVideoID(
                video_id=video_id,
                platform='youtube',
                is_valid=True,
                content_type=self._detect_youtube_content_type(url)
            )
            
            if playlist_id:
                result.playlist = ParsedPlaylist(
                    playlist_id=playlist_id,
                    is_valid=True
                )
                result.url_type = URLType.PLAYLIST
            else:
                result.url_type = URLType.SINGLE_VIDEO
        
        elif channel:
            result.channel = channel
            result.url_type = URLType.CHANNEL
        
        elif self._is_playlist_url(url):
            result.playlist = ParsedPlaylist(
                playlist_id=playlist_id,
                is_valid=True
            )
            result.url_type = URLType.PLAYLIST
        
        if result.url_type == URLType.UNKNOWN:
            result.warnings.append("Could not determine URL type")
    
    def _extract_youtube_video_id(self, url: str) -> Optional[str]:
        """Extrae video ID de URL de YouTube."""
        for pattern_name, pattern in self.VIDEO_PATTERNS.items():
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(1)
        
        video_id_match = re.search(r'[?&]v=([a-zA-Z0-9_-]{11})', url)
        if video_id_match:
            return video_id_match.group(1)
        
        return None
    
    def _extract_youtube_playlist_id(self, url: str) -> Optional[str]:
        """Extrae playlist ID de URL de YouTube."""
        for pattern_name, pattern in self.PLAYLIST_PATTERNS.items():
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(1)
        
        list_match = re.search(r'[?&]list=([a-zA-Z0-9_-]+)', url)
        if list_match:
            return list_match.group(1)
        
        return None
    
    def _extract_youtube_channel(self, url: str) -> Optional[ParsedChannel]:
        """Extrae información de canal de URL de YouTube."""
        for pattern_name, pattern in self.CHANNEL_PATTERNS.items():
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                identifier = match.group(1)
                
                if pattern_name == 'handle':
                    return ParsedChannel(handle=identifier, is_valid=True)
                elif pattern_name == 'channel_id':
                    return ParsedChannel(channel_id=identifier, is_valid=True)
                elif pattern_name == 'user_id':
                    return ParsedChannel(custom_url=identifier, is_valid=True)
                elif pattern_name == 'c_custom':
                    return ParsedChannel(custom_url=identifier, is_valid=True)
        
        return None
    
    def _detect_youtube_content_type(self, url: str) -> ContentType:
        """Detecta el tipo de contenido de YouTube."""
        if '/shorts/' in url:
            return ContentType.SHORT
        elif '/live/' in url:
            return ContentType.LIVE
        elif 'premieres' in url or 'shorts' in url:
            return ContentType.PREMIERE
        return ContentType.VIDEO
    
    def _is_playlist_url(self, url: str) -> bool:
        """Determina si la URL es de playlist."""
        return 'list=' in url or '/playlist' in url
    
    def _parse_vimeo(self, url: str, result: URLParseResult):
        """Parsea URL de Vimeo."""
        match = re.search(r'vimeo\.com/([0-9]+)', url)
        
        if match:
            result.video = ParsedVideoID(
                video_id=match.group(1),
                platform='vimeo',
                is_valid=True,
                content_type=ContentType.VIDEO
            )
            result.url_type = URLType.SINGLE_VIDEO
        else:
            result.is_valid = False
            result.errors.append("Invalid Vimeo URL format")
    
    def _normalize_url(self, url: str) -> str:
        """Normaliza URL a formato canónico."""
        url = url.strip()
        
        short_match = re.search(r'youtu\.be/([a-zA-Z0-9_-]{11})', url)
        if short_match:
            return f"https://www.youtube.com/watch?v={short_match.group(1)}"
        
        mobile_match = re.search(r'm\.youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})', url)
        if mobile_match:
            return f"https://www.youtube.com/watch?v={mobile_match.group(1)}"
        
        return url
    
    def parse_batch(self, urls: List[str]) -> List[URLParseResult]:
        """Parsea múltiples URLs."""
        return [self.parse(url) for url in urls]
    
    def extract_video_ids_from_playlist(self, url: str, max_count: int = 100) -> List[str]:
        """Extrae IDs de videos de una URL de playlist."""
        result = self.parse(url)
        
        if result.url_type != URLType.PLAYLIST or not result.playlist:
            return []
        
        video_ids = []
        
        return video_ids
    
    def validate_url(self, url: str) -> Tuple[bool, Optional[str]]:
        """Valida una URL y retorna (es_válida, mensaje_error)."""
        result = self.parse(url)
        
        if not result.is_valid:
            return False, "; ".join(result.errors)
        
        if result.url_type == URLType.UNKNOWN:
            return False, "Could not determine URL type"
        
        return True, None


def create_playlist_parser(
    strict: bool = True,
    extract_all: bool = False
) -> PlaylistChannelParser:
    """Factory function para crear instancias del parser."""
    return PlaylistChannelParser(
        strict_validation=strict,
        extract_all_videos=extract_all
    )