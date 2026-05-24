import re
import logging
from .yt_dlp_errors import (
    YTDLPBaseError, VideoUnavailableError, RateLimitError, AuthRequiredError,
    NetworkError, SubtitleMissingError, ExtractorNotSupportedError,
    LiveStreamError, UnknownYTDLPError, NATIVE_TO_CUSTOM, is_native_ytdlp_exception
)

logger = logging.getLogger("kdp.yt_dlp")

YT_DLP_PATTERNS = {
    r"(?i)(http error 403|sign in required|login|cookies)": AuthRequiredError,
    r"(?i)(http error 410|unavailable|private|deleted|removed|video not found|channel.*not found|playlist.*not found)": VideoUnavailableError,
    r"(?i)(http error 429|too many requests|rate limit)": RateLimitError,
    r"(?i)(http error 50[0-9]|connection refused|timed out|network|dns)": NetworkError,
    r"(?i)(no subtitles|subtitles not available|no subtitle tracks found)": SubtitleMissingError,
    r"(?i)(unsupported url|extractor not found|no suitable extractor)": ExtractorNotSupportedError,
    r"(?i)(is a live|livestream|stream is live)": LiveStreamError,
}

def map_yt_dlp_error(raw_exc: Exception, context: dict) -> YTDLPBaseError:
    """
    Convierte excepción cruda en error tipado con contexto.
    Estrategia de matching por orden de precisión:
    1. Tipo nativo yt-dlp (ej: GeoRestrictedError)
    2. Cadena anidada del raw_error (yt-dlp suele encadenar excepciones)
    3. Regex sobre el mensaje de error
    """
    error_msg = str(raw_exc)
    exc_class = UnknownYTDLPError
    
    # 1. Matching por tipo nativo yt-dlp
    if is_native_ytdlp_exception(raw_exc):
        for native_type, custom_cls in NATIVE_TO_CUSTOM.items():
            if isinstance(raw_exc, native_type):
                exc_class = custom_cls
                break
    
    # 2. Buscar en cadena de excepciones anidadas (__cause__ / __context__)
    if exc_class is UnknownYTDLPError:
        for linked in (getattr(raw_exc, '__cause__', None), getattr(raw_exc, '__context__', None)):
            if linked is not None and is_native_ytdlp_exception(linked):
                for native_type, custom_cls in NATIVE_TO_CUSTOM.items():
                    if isinstance(linked, native_type):
                        exc_class = custom_cls
                        break
                if exc_class is not UnknownYTDLPError:
                    break
    
    # 3. Fallback: regex sobre el mensaje de error
    if exc_class is UnknownYTDLPError:
        for pattern, cls in YT_DLP_PATTERNS.items():
            if re.search(pattern, error_msg):
                exc_class = cls
                break
    
    return exc_class(
        message=f"{exc_class.__name__}: {error_msg}",
        url=context.get("url"),
        raw_error=raw_exc
    )