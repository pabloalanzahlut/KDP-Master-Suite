import time
import queue
import threading
import logging
import sys
from typing import Callable, Optional, Dict, List
from collections import defaultdict

logger = logging.getLogger("kdp.notifications")

class NotificationRouter:
    _instance = None
    
    def __init__(self, app_instance, settings: dict = None):
        self.app = app_instance
        self.settings = settings or getattr(app_instance, 'settings', {}) or {}
        self.notif_settings = self.settings.get("notifications", {})
        self.cooldown_seconds = self.notif_settings.get("cooldown_minutes", 5) * 60
        self.cooldowns = {}
        self._lock = threading.Lock()
        self._queue = queue.Queue(maxsize=50)
        self._running = True
        self.native_notifier = self._init_native()
        self.internal_notifier = self._init_internal()
        
        self._root = getattr(app_instance, 'root', app_instance)
        
        # ==================== SUMMARY MODE CONFIG ====================
        self.summary_mode = self.notif_settings.get("summary_mode", False)
        self.summary_interval_seconds = self.notif_settings.get("summary_interval_minutes", 15) * 60
        self.summary_threshold = self.notif_settings.get("summary_threshold", 5)
        self._summary_buffer: Dict[str, List[dict]] = defaultdict(list)
        self._summary_lock = threading.Lock()
        self._summary_timer: Optional[threading.Timer] = None
        self._summary_start_time = time.time()
        # ==================== FIN SUMMARY MODE CONFIG ====================
        
        self._start_worker()
        self._start_summary_timer()
        
        NotificationRouter._instance = self
    
    def _start_worker(self):
        def worker():
            while self._running:
                try:
                    msg = self._queue.get(timeout=1)
                    if msg is None:
                        break
                    self._dispatch(msg)
                    self._queue.task_done()
                except queue.Empty:
                    continue
                except Exception as e:
                    logger.warning(f"Worker error: {e}")
        
        thread = threading.Thread(target=worker, daemon=True, name="NotifWorker")
        thread.start()

    def _init_native(self):
        # ==================== MÓDULO 2: winotify init con manejo robusto ====================
        if sys.platform != "win32":
            logger.info(f"ℹ️ Plataforma '{sys.platform}' detectada. Notificaciones nativas Windows (winotify) desactivadas.")
            return None
        
        try:
            import winotify
            notifier = winotify.Winotify(app_id="KDP Master")
            return notifier
        except ImportError:
            logger.warning("⚠️ Librería 'winotify' no encontrada. Solo toasts internos disponibles.")
            return None
        except AttributeError as e:
            logger.warning(f"⚠️ winotify API incompatibile: {e}. Usando fallback interno.")
            return None
        except Exception as e:
            logger.warning(f"⚠️ Error inicializando winotify: {e}. Usando fallback interno.")
            return None
        # ==================== FIN MÓDULO 2 ====================

    def _init_internal(self):
        try:
            from app.ui.components.notifications import ToastNotification
            return ToastNotification
        except Exception:
            return None

    def _schedule_after(self, delay_ms, callback):
        """Programa un callback de forma segura usando after()."""
        try:
            if hasattr(self, '_root') and self._root:
                self._root.after(delay_ms, callback)
            elif hasattr(self.app, 'after'):
                self.app.after(delay_ms, callback)
        except Exception:
            pass

    def notify(self, title: str, message: str, type: str = "info", 
              event_type: str = None, action: Callable = None, channel_id: str = None):
        if not self.notif_settings.get("enabled", True):
            return
        
        if event_type is None:
            event_type = type
        
        # ==================== FILTROS POR CANAL/FUENTE ====================
        # Aplicar filtros si están habilitados
        if self.notif_settings.get("channel_filter_enabled", False):
            filter_mode = self.notif_settings.get("filter_mode", "whitelist")
            filtered_channels = self.notif_settings.get("filtered_channels", [])
            
            if filter_mode == "whitelist" and filtered_channels:
                # Solo notificar si el channel_id está en la lista blanca
                if channel_id not in filtered_channels:
                    logger.debug(f"Notificación filtrada por whitelist: {channel_id}")
                    return
            elif filter_mode == "blacklist" and filtered_channels:
                # No notificar si el channel_id está en la lista negra
                if channel_id in filtered_channels:
                    logger.debug(f"Notificación filtrada por blacklist: {channel_id}")
                    return
        # ==================== FIN FILTROS ====================
        
        # ==================== SUMMARY MODE ====================
        if self.summary_mode and event_type in ("new_video", "video_detected", "monitor"):
            self._accumulate_summary(title, message, type, event_type, channel_id)
            return
        # ==================== FIN SUMMARY MODE ====================
        
        if self._should_cooldown(event_type, channel_id):
            return
        
        msg = {
            "title": title,
            "message": message,
            "type": type,
            "action": action,
            "event_type": event_type,
            "channel_id": channel_id
        }
        
        try:
            self._queue.put_nowait(msg)
        except queue.Full:
            logger.debug("Cola de notificaciones llena")

    def _should_cooldown(self, event_type: str, channel_id: str = None) -> bool:
        key = f"{event_type}:{channel_id}" if channel_id else event_type
        with self._lock:
            last_time = self.cooldowns.get(key, 0)
            if (time.time() - last_time) < self.cooldown_seconds:
                return True
            self.cooldowns[key] = time.time()
            self._cleanup_expired()
        return False

    def _update_cooldown(self, event_type: str, msg_type: str = None, channel_id: str = None):
        key = f"{event_type}:{channel_id}" if channel_id else event_type
        with self._lock:
            self.cooldowns[key] = time.time()

    def _cleanup_expired(self, max_age_multiplier: float = 2.5):
        now = time.time()
        threshold = self.cooldown_seconds * max_age_multiplier
        expired = [k for k, v in self.cooldowns.items() if now - v > threshold]
        for k in expired:
            del self.cooldowns[k]

    def _dispatch(self, msg):
        title = msg.get("title", "")
        message = msg.get("message", "")
        msg_type = msg.get("type", "info")
        action = msg.get("action")
        event_type = msg.get("event_type", msg_type)
        channel_id = msg.get("channel_id")
        
        try:
            if self.internal_notifier and self.notif_settings.get("enable_internal", True):
                self._schedule_after(100, lambda: self._show_internal_notification(title, message, msg_type, action))

            if self.native_notifier and self.notif_settings.get("enable_native", False):
                self._schedule_after(100, lambda: self._show_native_notification(title, message, msg_type, action))
            
            self._update_cooldown(event_type, msg_type, channel_id)
        except Exception as e:
            logger.warning(f"Dispatch error: {e}")

    def _show_internal_notification(self, title: str, message: str, type: str, action: Callable):
        try:
            if self.internal_notifier:
                self.internal_notifier.show(
                    self.app,
                    f"[{type.upper()}] {title}\n{message}",
                    type=type,
                    duration=5000
                )
            if action and self.app:
                if hasattr(self.app, 'after'):
                    self.app.after(2000, action)
        except Exception as e:
            self._log(f"Error notificación interna: {str(e)}", "error")

    def _show_native_notification(self, title: str, message: str, type: str, action: Callable):
        # ==================== MÓDULO 2: winotify con manejo de errores mejorado ====================
        try:
            if not self.native_notifier:
                logger.debug("Native notifier no disponible, saltando notificación")
                return
            
            import winotify
            toast = winotify.Toast(title, message)
            toast.add_actions([winotify.Action("Abrir App", lambda: self._handle_native_click(action))])
            toast.show()
        except ImportError:
            logger.warning("⚠️ winotify no disponible en tiempo de ejecución")
        except AttributeError:
            logger.warning("⚠️ winotify API incompatibile, usando fallback")
        except Exception as e:
            logger.warning(f"⚠️ Error notificación nativa: {str(e)}, usando fallback interno")
        # ==================== FIN MÓDULO 2 ====================

    def _handle_native_click(self, action: Callable):
        try:
            if action and self.app:
                if hasattr(self.app, 'after'):
                    self.app.after(0, action)
        except Exception as e:
            self._log(f"Error acción notificación: {str(e)}", "error")

    def _log(self, message: str, level: str):
        if self.app:
            if hasattr(self.app, 'log_monitor_activity'):
                try:
                    self.app.root.after(0, lambda: self.app.log_monitor_activity(message))
                except:
                    pass
            elif hasattr(self.app, 'log'):
                try:
                    self.app.root.after(0, lambda: self.app.log(message))
                except:
                    pass

    # ==================== SUMMARY MODE METHODS ====================
    
    def _accumulate_summary(self, title: str, message: str, type: str, event_type: str, channel_id: str = None):
        """Acumula notificaciones en el buffer para resumen."""
        with self._summary_lock:
            key = channel_id or "general"
            self._summary_buffer[key].append({
                "title": title,
                "message": message,
                "type": type,
                "channel_id": channel_id,
                "timestamp": time.time()
            })
            
            logger.debug(f"Summary buffer[{key}]: {len(self._summary_buffer[key])} notificaciones")
            
            # Verificar si alcanzó el umbral para envío inmediato
            total = sum(len(v) for v in self._summary_buffer.values())
            if total >= self.summary_threshold:
                self._flush_summary()
    
    def _start_summary_timer(self):
        """Inicia el timer para envío periódico de resúmenes."""
        if not self.summary_mode:
            return
        
        def timer_callback():
            if self._running:
                self._flush_summary()
                self._start_summary_timer()
        
        self._summary_timer = threading.Timer(self.summary_interval_seconds, timer_callback)
        self._summary_timer.daemon = True
        self._summary_timer.start()
        logger.info(f"Summary timer iniciado: intervalo={self.summary_interval_seconds}s, umbral={self.summary_threshold}")
    
    def _flush_summary(self):
        """Envía el resumen acumulado y limpia el buffer."""
        with self._summary_lock:
            if not self._summary_buffer:
                return
            
            total_count = 0
            channels_summary = []
            channels_with_count = []
            
            for channel_id, notifications in self._summary_buffer.items():
                if not notifications:
                    continue
                
                count = len(notifications)
                total_count += count
                
                channel_name = channel_id if channel_id != "general" else "General"
                channels_with_count.append(f"• {channel_name}: {count} video(s)")
                
                # Tomar el último título como referencia
                last_title = notifications[-1].get("title", "")
                channels_summary.append(f"{channel_name}: {last_title}")
            
            if total_count == 0:
                self._summary_buffer.clear()
                return
            
            # Construir mensaje de resumen
            if total_count == 1:
                # Si es solo una, enviar normal
                first_channel = list(self._summary_buffer.keys())[0]
                first_notif = self._summary_buffer[first_channel][0]
                summary_title = first_notif["title"]
                summary_message = first_notif["message"]
                summary_type = first_notif["type"]
            else:
                summary_title = f"📊 Resumen: {total_count} video(s) nuevo(s)"
                
                if len(channels_with_count) <= 3:
                    # Pocas canales, listar todas
                    summary_message = "\n".join(channels_with_count)
                else:
                    # Muchas canales, mostrar resumen
                    summary_message = f"De {len(channels_with_count)} canal(es):\n"
                    summary_message += "\n".join(channels_with_count[:3])
                    summary_message += f"\n...y {len(channels_with_count) - 3} más"
                
                summary_type = "info"
            
            # Limpiar buffer
            self._summary_buffer.clear()
            
            # Crear mensaje y enviar
            msg = {
                "title": summary_title,
                "message": summary_message,
                "type": summary_type,
                "action": None,
                "event_type": "summary",
                "channel_id": None,
                "is_summary": True
            }
            
            try:
                self._queue.put_nowait(msg)
                logger.info(f"Resumen enviado: {total_count} notificaciones de {len(channels_with_count)} canal(es)")
            except queue.Full:
                logger.warning("Cola llena al enviar resumen")
            
            # ==================== REGISTRAR RESUMEN EN HISTORIAL ====================
            try:
                from app.core.notification_history import log_notification
                log_notification(
                    title=summary_title,
                    message=summary_message,
                    type=summary_type,
                    event_type="summary",
                    channel_id=None,
                    is_summary=True,
                    summary_count=total_count
                )
            except ImportError:
                logger.debug("Notification history not available for summary logging")
            except Exception as e:
                logger.warning(f"Error logging summary to history: {e}")
            # ==================== FIN HISTORIAL ====================
    
    def update_summary_settings(self, enabled: bool = None, interval_minutes: int = None, threshold: int = None):
        """Actualiza configuración de summary_mode en runtime."""
        if enabled is not None:
            self.summary_mode = enabled
            self.notif_settings["summary_mode"] = enabled
            
            if enabled:
                self._start_summary_timer()
            else:
                # Flush pending y detener timer
                self._flush_summary()
                if self._summary_timer:
                    self._summary_timer.cancel()
                    self._summary_timer = None
        
        if interval_minutes is not None:
            self.summary_interval_seconds = interval_minutes * 60
            self.notif_settings["summary_interval_minutes"] = interval_minutes
            
            if self.summary_mode:
                if self._summary_timer:
                    self._summary_timer.cancel()
                self._start_summary_timer()
        
        if threshold is not None:
            self.summary_threshold = threshold
            self.notif_settings["summary_threshold"] = threshold
        
        logger.info(f"Summary settings actualizadas: enabled={self.summary_mode}, interval={self.summary_interval_seconds}s, threshold={self.summary_threshold}")
    
    def get_summary_status(self) -> dict:
        """Retorna estado actual del summary_mode."""
        with self._summary_lock:
            total_buffered = sum(len(v) for v in self._summary_buffer.values())
            channels_buffered = len([k for k, v in self._summary_buffer.items() if v])
        
        return {
            "enabled": self.summary_mode,
            "interval_minutes": self.summary_interval_seconds / 60,
            "threshold": self.summary_threshold,
            "buffered_count": total_buffered,
            "buffered_channels": channels_buffered,
            "timer_active": self._summary_timer is not None and self._summary_timer.is_alive() if self._summary_timer else False
        }
    
    def force_flush_summary(self):
        """Fuerza el envío inmediato del resumen acumulado."""
        self._flush_summary()
    
    def shutdown(self):
        """Detiene el router y limpia recursos."""
        # Flush summary pendiente
        if self.summary_mode:
            self._flush_summary()
            if self._summary_timer:
                self._summary_timer.cancel()
        
        self._running = False
        try:
            self._queue.put_nowait(None)
        except queue.Full:
            pass
    # ==================== FIN SUMMARY MODE METHODS ====================
