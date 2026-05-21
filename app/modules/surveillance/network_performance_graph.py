"""
KDP_MASTER - Surveillance Module: Network Performance Graph
============================================================
Muestra velocidad de red en tiempo real.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import threading
import logging
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class NetworkSample:
    timestamp: datetime
    download_speed_mbps: float
    upload_speed_mbps: float
    latency_ms: float
    packet_loss: float = 0.0


@dataclass
class NetworkStats:
    avg_download: float
    avg_upload: float
    avg_latency: float
    peak_download: float
    peak_upload: float
    total_samples: int


class NetworkPerformanceGraph:
    """
    Monitor de rendimiento de red con histórico.
    """

    def __init__(self, max_samples: int = 100, sample_interval: float = 1.0):
        self.max_samples = max_samples
        self.sample_interval = sample_interval
        self._samples: deque = deque(maxlen=max_samples)
        self._is_monitoring = False
        self._last_download = 0
        self._last_upload = 0
        self._last_time = None

    def add_sample(
        self,
        bytes_downloaded: int,
        bytes_uploaded: int,
        latency_ms: float = 0,
        packet_loss: float = 0
    ) -> NetworkSample:
        """Agrega una muestra de red."""
        now = datetime.now()
        
        if self._last_time:
            elapsed = (now - self._last_time).total_seconds()
            if elapsed > 0:
                download_mbps = ((bytes_downloaded - self._last_download) * 8) / (elapsed * 1_000_000)
                upload_mbps = ((bytes_uploaded - self._last_upload) * 8) / (elapsed * 1_000_000)
            else:
                download_mbps = 0
                upload_mbps = 0
        else:
            download_mbps = 0
            upload_mbps = 0

        sample = NetworkSample(
            timestamp=now,
            download_speed_mbps=max(0, download_mbps),
            upload_speed_mbps=max(0, upload_mbps),
            latency_ms=latency_ms,
            packet_loss=packet_loss
        )
        
        self._samples.append(sample)
        self._last_download = bytes_downloaded
        self._last_upload = bytes_uploaded
        self._last_time = now
        
        return sample

    def get_stats(self, last_seconds: int = 60) -> NetworkStats:
        """Calcula estadísticas de los últimos N segundos."""
        cutoff = datetime.now() - timedelta(seconds=last_seconds)
        recent = [s for s in self._samples if s.timestamp >= cutoff]
        
        if not recent:
            return NetworkStats(0, 0, 0, 0, 0, 0)
        
        downloads = [s.download_speed_mbps for s in recent]
        uploads = [s.upload_speed_mbps for s in recent]
        latencies = [s.latency_ms for s in recent if s.latency_ms > 0]
        
        return NetworkStats(
            avg_download=sum(downloads) / len(downloads),
            avg_upload=sum(uploads) / len(uploads),
            avg_latency=sum(latencies) / len(latencies) if latencies else 0,
            peak_download=max(downloads) if downloads else 0,
            peak_upload=max(uploads) if uploads else 0,
            total_samples=len(recent)
        )

    def get_graph_data(self, last_seconds: int = 60) -> Dict:
        """Retorna datos para graficar."""
        cutoff = datetime.now() - timedelta(seconds=last_seconds)
        samples = [s for s in self._samples if s.timestamp >= cutoff]
        
        return {
            'timestamps': [s.timestamp.isoformat() for s in samples],
            'download': [s.download_speed_mbps for s in samples],
            'upload': [s.upload_speed_mbps for s in samples],
            'latency': [s.latency_ms for s in samples],
            'packet_loss': [s.packet_loss for s in samples]
        }

    def reset(self) -> None:
        """Resetea el histórico."""
        self._samples.clear()
        self._last_download = 0
        self._last_upload = 0
        self._last_time = None

    def get_current_speed(self) -> Tuple[float, float]:
        """Retorna velocidad actual (download, upload) en Mbps."""
        if len(self._samples) < 2:
            return 0, 0
        
        recent = list(self._samples)[-5:]
        avg_down = sum(s.download_speed_mbps for s in recent) / len(recent)
        avg_up = sum(s.upload_speed_mbps for s in recent) / len(recent)
        
        return round(avg_down, 2), round(avg_up, 2)


class SimpleNetworkMonitor:
    """Monitor simple que usa psutil."""
    
    def __init__(self):
        self._prev_io = None
        self._prev_time = None
    
    def measure(self) -> Optional[Tuple[float, float]]:
        try:
            import psutil
            io = psutil.net_io_counters()
            now = time.time()
            
            if self._prev_io and self._prev_time:
                elapsed = now - self._prev_time
                down = (io.bytes_recv - self._prev_io.bytes_recv) * 8 / elapsed / 1_000_000
                up = (io.bytes_sent - self._prev_io.bytes_sent) * 8 / elapsed / 1_000_000
                self._prev_io = io
                self._prev_time = now
                return round(down, 2), round(up, 2)
            
            self._prev_io = io
            self._prev_time = now
            return None
        except ImportError:
            return None


def create_network_graph(max_samples: int = 100) -> NetworkPerformanceGraph:
    return NetworkPerformanceGraph(max_samples=max_samples)