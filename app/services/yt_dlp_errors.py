"""
Tipos de error tipados para yt-dlp con soporte de excepciones nativas.
Preserva el error original y contexto para trazabilidad completa.
"""

try:
    from yt_dlp.utils import (
        DownloadError,
        ExtractorError,
        GeoRestrictedError,
        NoLiveFromError,
        MaxDownloadsReached,
        UnsupportedError,
        RegexNotFoundError,
    )
    _NATIVE_YTDLP_EXCEPTIONS = True
except ImportError:
    DownloadError = type("DownloadError", (Exception,), {})
    ExtractorError = type("ExtractorError", (Exception,), {})
    GeoRestrictedError = type("GeoRestrictedError", (Exception,), {})
    NoLiveFromError = type("NoLiveFromError", (Exception,), {})
    MaxDownloadsReached = type("MaxDownloadsReached", (Exception,), {})
    UnsupportedError = type("UnsupportedError", (Exception,), {})
    RegexNotFoundError = type("RegexNotFoundError", (Exception,), {})
    _NATIVE_YTDLP_EXCEPTIONS = False


class YTDLPBaseError(Exception):
    """Base para errores de yt-dlp. Preserva el error original y contexto."""
    def __init__(self, message: str, url: str = None, raw_error: Exception = None):
        super().__init__(message)
        self.url = url
        self.raw_error = raw_error

class VideoUnavailableError(YTDLPBaseError):
    """Video privado, eliminado, geo-restringido o no encontrado."""
    pass

class RateLimitError(YTDLPBaseError):
    """HTTP 429 / too many requests."""
    pass

class AuthRequiredError(YTDLPBaseError):
    """Sign-in required, HTTP 403, cookies necesarias."""
    pass

class NetworkError(YTDLPBaseError):
    """HTTP 5xx, connection refused, timeout, DNS."""
    pass

class SubtitleMissingError(YTDLPBaseError):
    """No hay subtitulos disponibles."""
    pass

class ExtractorNotSupportedError(YTDLPBaseError):
    """Extractor no soportado o URL invalida para el extractor."""
    pass

class LiveStreamError(YTDLPBaseError):
    """El video es un livestream en curso."""
    pass

class UnknownYTDLPError(YTDLPBaseError):
    """Catch-all para errores no clasificados."""
    pass


# Mapa de tipo nativo de yt-dlp -> nuestra clase tipada
NATIVE_TO_CUSTOM = {
    GeoRestrictedError: VideoUnavailableError,
    UnsupportedError: ExtractorNotSupportedError,
    NoLiveFromError: LiveStreamError,
    MaxDownloadsReached: RateLimitError,
}


def is_native_ytdlp_exception(exc: Exception) -> bool:
    """Verifica si una excepción es de tipo nativo yt-dlp."""
    if not _NATIVE_YTDLP_EXCEPTIONS:
        return False
    native_types = (DownloadError, ExtractorError, GeoRestrictedError,
                    NoLiveFromError, MaxDownloadsReached, UnsupportedError,
                    RegexNotFoundError)
    return isinstance(exc, native_types)