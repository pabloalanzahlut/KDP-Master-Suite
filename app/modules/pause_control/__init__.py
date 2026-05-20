"""
Pause Control Package
=====================
Módulos P1-P10: Gestión de pausa inteligente sin IA.
Infraestructura para pause/resume de descargas con cierre atómico de conexiones.

Módulos:
- P1: Atomic Connection Closer
- P2: Download Pointer Persistence
- P3: RAM Flushing
- P4: FFmpeg Signal Manager
- P5: Queue State Snapshot
- P6: Dynamic UI Locking
- P7: Temp File Integrity Monitor
- P8: Thread Parking
- P9: Pause Timestamping
- P10: Cookie Revalidator

Autor: KDP_MASTER AI Team
Fecha: 2026-05-19
"""

from app.modules.pause_control.atomic_connection_closer import (
    AtomicConnectionCloser,
    ConnectionState,
    ConnectionMetrics,
    get_atomic_connection_closer,
    reset_atomic_connection_closer
)

from app.modules.pause_control.download_pointer_persistence import (
    DownloadPointerPersistence,
    DownloadPointer,
    get_download_pointer_persistence,
    reset_download_pointer_persistence
)

from app.modules.pause_control.ram_flushing import (
    RAMFlushing,
    MemorySnapshot,
    BufferWrapper,
    get_ram_flushing,
    reset_ram_flushing
)

from app.modules.pause_control.ffmpeg_signal_manager import (
    FFmpegSignalManager,
    FFmpegProcess,
    ProcessState,
    get_ffmpeg_signal_manager,
    reset_ffmpeg_signal_manager
)

from app.modules.pause_control.queue_state_snapshot import (
    QueueStateSnapshotManager,
    QueueStateSnapshot,
    QueueItem,
    SnapshotStatus,
    get_queue_state_snapshot_manager,
    reset_queue_state_snapshot_manager
)

from app.modules.pause_control.dynamic_ui_locking import (
    DynamicUILocking,
    UIControl,
    LockRule,
    LockState,
    get_dynamic_ui_locking,
    reset_dynamic_ui_locking
)

from app.modules.pause_control.temp_file_integrity_monitor import (
    TempFileIntegrityMonitor,
    FileIntegrityRecord,
    FileStatus,
    get_temp_file_integrity_monitor,
    reset_temp_file_integrity_monitor
)

from app.modules.pause_control.thread_parking import (
    ThreadParkingManager,
    ParkedThread,
    ThreadState,
    get_thread_parking_manager,
    reset_thread_parking_manager
)

from app.modules.pause_control.pause_timestamping import (
    PauseTimestamper,
    PauseEvent,
    PauseReason,
    get_pause_timestamper,
    reset_pause_timestamper
)

from app.modules.pause_control.cookie_revalidator import (
    CookieRevalidator,
    CookieInfo,
    CookieStatus,
    get_cookie_revalidator,
    reset_cookie_revalidator
)


__all__ = [
    # P1: Atomic Connection Closer
    'AtomicConnectionCloser',
    'ConnectionState',
    'ConnectionMetrics',
    'get_atomic_connection_closer',
    'reset_atomic_connection_closer',
    
    # P2: Download Pointer Persistence
    'DownloadPointerPersistence',
    'DownloadPointer',
    'get_download_pointer_persistence',
    'reset_download_pointer_persistence',
    
    # P3: RAM Flushing
    'RAMFlushing',
    'MemorySnapshot',
    'BufferWrapper',
    'get_ram_flushing',
    'reset_ram_flushing',
    
    # P4: FFmpeg Signal Manager
    'FFmpegSignalManager',
    'FFmpegProcess',
    'ProcessState',
    'get_ffmpeg_signal_manager',
    'reset_ffmpeg_signal_manager',
    
    # P5: Queue State Snapshot
    'QueueStateSnapshotManager',
    'QueueStateSnapshot',
    'QueueItem',
    'SnapshotStatus',
    'get_queue_state_snapshot_manager',
    'reset_queue_state_snapshot_manager',
    
    # P6: Dynamic UI Locking
    'DynamicUILocking',
    'UIControl',
    'LockRule',
    'LockState',
    'get_dynamic_ui_locking',
    'reset_dynamic_ui_locking',
    
    # P7: Temp File Integrity Monitor
    'TempFileIntegrityMonitor',
    'FileIntegrityRecord',
    'FileStatus',
    'get_temp_file_integrity_monitor',
    'reset_temp_file_integrity_monitor',
    
    # P8: Thread Parking
    'ThreadParkingManager',
    'ParkedThread',
    'ThreadState',
    'get_thread_parking_manager',
    'reset_thread_parking_manager',
    
    # P9: Pause Timestamping
    'PauseTimestamper',
    'PauseEvent',
    'PauseReason',
    'get_pause_timestamper',
    'reset_pause_timestamper',
    
    # P10: Cookie Revalidator
    'CookieRevalidator',
    'CookieInfo',
    'CookieStatus',
    'get_cookie_revalidator',
    'reset_cookie_revalidator',
]


__version__ = '1.0.0'
__modules_count__ = 10
__status__ = 'ready'


def create_pause_control_manager():
    """
    Factory function que crea una instancia de cada módulo de control de pausa.
    
    Returns:
        Diccionario con todas las instancias de módulos
    """
    return {
        'connection_closer': get_atomic_connection_closer(),
        'pointer_persistence': get_download_pointer_persistence(),
        'ram_flushing': get_ram_flushing(),
        'ffmpeg_manager': get_ffmpeg_signal_manager(),
        'queue_snapshot': get_queue_state_snapshot_manager(),
        'ui_locking': get_dynamic_ui_locking(),
        'file_integrity': get_temp_file_integrity_monitor(),
        'thread_parking': get_thread_parking_manager(),
        'timestamping': get_pause_timestamper(),
        'cookie_revalidator': get_cookie_revalidator()
    }


def reset_all_pause_control_modules():
    """Reinicia todas las instancias globales de módulos de control de pausa."""
    reset_atomic_connection_closer()
    reset_download_pointer_persistence()
    reset_ram_flushing()
    reset_ffmpeg_signal_manager()
    reset_queue_state_snapshot_manager()
    reset_dynamic_ui_locking()
    reset_temp_file_integrity_monitor()
    reset_thread_parking_manager()
    reset_pause_timestamper()
    reset_cookie_revalidator()