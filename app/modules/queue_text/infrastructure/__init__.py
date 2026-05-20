"""
Infrastructure Module - Queue Text
==================================
Contiene módulos de infraestructura de texto (1-20).
La mayoría ya existen en cc_schema.
"""

from app.modules.cc_schema.cc_availability_validator import CCAvailabilityValidator
from app.modules.cc_schema.parallel_subtitle_fetcher import ParallelSubtitleFetcher
from app.modules.cc_schema.rate_limiter import DomainRateLimiter
from app.modules.cc_schema.cc_metadata_cache import CCMetadataCacheManager
from app.modules.cc_schema.ocr_fallback import OCRFallbackExtractor
from app.modules.cc_schema.log_compressor import LogCompressor
from app.modules.cc_schema.structure_validator import ParagraphStructureValidator
from app.modules.cc_schema.language_detector import LanguageDetector
from app.modules.cc_schema.noise_cleaner import NoiseCleaner
from app.modules.cc_schema.retry_handler import RetryHandler
from app.modules.cc_schema.fts5_validator import FTS5Validator
from app.modules.cc_schema.manifest_generator import ManifestGenerator
from app.modules.cc_schema.atomic_persistence import AtomicPersistenceManager
from app.modules.cc_schema.space_validator import SpaceValidator
from app.modules.cc_schema.content_deduplicator import ContentDeduplicator
from app.modules.cc_schema.quality_filter import SubtitleQualityFilter
from app.modules.cc_schema.audit_ledger import ImmutableAuditLedger