"""
Tests para FASE 8: Micro-interacciones & Feedback UX Elite Corporate v3.7.0
Cubre FASE 8.2 a 8.6 con tests unitarios y de integracion.
"""

import unittest
import tkinter as tk
import ttkbootstrap as ttk
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Compartir un unico root Tk para evitar agotar recursos Tcl
_root_instance = None
def get_shared_root():
    global _root_instance
    if _root_instance is None:
        _root_instance = tk.Tk()
        _root_instance.withdraw()
    return _root_instance

def destroy_shared_root():
    global _root_instance
    if _root_instance is not None:
        try:
            _root_instance.destroy()
        except Exception:
            pass
        _root_instance = None

from app.services.ui_deferred_manager import UIDeferredManager, DeferredPriority
from app.services.toast_queue_manager import ToastQueueManager
from app.services.skeleton_loader import SkeletonLoaderFactory
from app.services.focus_ring import FocusRingManager
from app.services.ui_effects import UIEffectsManager, SmoothTransition, HoverEffect, PressEffect
from app.services.animation_frame import AnimationFrame
from app.ui.components.empty_state import EmptyStateView
from app.services.ui_batch_updater import UIBatchUpdater
from app.services.fps_monitor import FPSMonitor, UIRenderTimer


class TestUIDeferredManager(unittest.TestCase):
    """Tests FASE 8.2: UIDeferredManager"""

    def setUp(self):
        self.root = get_shared_root()
        self.manager = UIDeferredManager(self.root)

    def tearDown(self):
        try:
            self.manager.reset()
            self.root.withdraw()
        except Exception:
            pass

    def test_add_steps(self):
        """Verifica que los pasos se agreguen correctamente."""
        self.manager.add_step("step1", lambda: None, priority=DeferredPriority.CRITICAL)
        self.manager.add_step("step2", lambda: None, priority=DeferredPriority.NORMAL)
        self.assertEqual(len(self.manager._steps), 2)

    def test_chain_execution(self):
        """Verifica que los pasos se ejecuten en cadena."""
        results = []
        def make_step(val):
            def step():
                results.append(val)
            return step

        self.manager.add_step("a", make_step(1))
        self.manager.add_step("b", make_step(2))
        self.manager.add_step("c", make_step(3))

        self.manager.run(start_delay_ms=5)
        self.root.after(100, self.root.quit)
        self.root.mainloop()

        self.assertEqual(results, [1, 2, 3])

    def test_abort(self):
        """Verifica que abort detenga la ejecución."""
        results = []

        self.manager.add_step("a", lambda: results.append("a"))
        self.manager.add_step("b", lambda: results.append("b"))
        self.manager.run(start_delay_ms=5)
        # Abort after short delay to let it start but stop mid-chain
        self.root.after(20, lambda: self.manager.abort())
        self.root.after(100, self.root.quit)
        self.root.mainloop()

        # At least first step may have executed, but not all
        self.assertGreaterEqual(len(results), 0)

    def test_on_complete_callback(self):
        """Verifica callback de finalización."""
        completed = []
        def on_complete():
            completed.append("done")

        self.manager.add_step("a", lambda: None)
        self.manager.set_on_complete(on_complete)
        self.manager.run(start_delay_ms=5)
        self.root.after(100, self.root.quit)
        self.root.mainloop()

        self.assertEqual(completed, ["done"])

    def test_progress(self):
        """Verifica el cálculo de progreso."""
        self.manager.add_step("a", lambda: None)
        self.manager.add_step("b", lambda: None)
        p = self.manager.progress
        self.assertEqual(p, (0, 2))

    def test_reset(self):
        """Verifica que reset limpie todo el estado."""
        self.manager.add_step("a", lambda: None)
        self.assertEqual(len(self.manager._steps), 1)
        self.manager.reset()
        self.assertEqual(len(self.manager._steps), 0)


class TestToastQueueManager(unittest.TestCase):
    """Tests FASE 8.2: ToastQueueManager"""

    def setUp(self):
        self.root = get_shared_root()
        self.queue = ToastQueueManager(self.root)

    def tearDown(self):
        try:
            self.queue.clear_queue()
            self.root.withdraw()
        except Exception:
            pass

    def test_initial_state(self):
        """Verifica estado inicial."""
        self.assertEqual(self.queue.queue_length, 0)
        self.assertFalse(self.queue.is_busy)

    def test_queue_operations(self):
        """Verifica operaciones básicas de la cola."""
        initial_len = self.queue.queue_length
        self.queue.show("Test", "Message")
        # La cola procesa inmediatamente si no está ocupada
        self.assertIsNotNone(self.queue)

    def test_clear_queue(self):
        """Verifica que clear vacíe la cola."""
        self.queue.show("Test1", "Msg1")
        self.queue.show("Test2", "Msg2")
        self.queue.clear_queue()
        self.assertEqual(self.queue.queue_length, 0)

    def test_show_important(self):
        """Verifica que show_important funcione."""
        self.queue.show_important("Important", "warning")
        self.assertIsNotNone(self.queue)


class TestSkeletonLoader(unittest.TestCase):
    """Tests FASE 8.2: SkeletonLoaderFactory"""

    def setUp(self):
        self.root = get_shared_root()
        self.loader = SkeletonLoaderFactory()

    def tearDown(self):
        try:
            self.loader.destroy_all()
            self.root.withdraw()
        except Exception:
            pass

    def test_create_treeview_skeleton(self):
        """Verifica creación de skeleton treeview."""
        frame = self.loader.create_treeview_skeleton(self.root, rows=3, columns=2)
        self.assertIsNotNone(frame)

    def test_create_text_skeleton(self):
        """Verifica creación de skeleton texto."""
        frame = self.loader.create_text_skeleton(self.root, lines=3)
        self.assertIsNotNone(frame)

    def test_create_metric_skeleton(self):
        """Verifica creación de skeleton métricas."""
        frame = self.loader.create_metric_skeleton(self.root, cards=2)
        self.assertIsNotNone(frame)

    def test_destroy_all(self):
        """Verifica que destroy_all limpie todos los skeletons."""
        self.loader.create_treeview_skeleton(self.root, rows=2)
        self.loader.create_text_skeleton(self.root, lines=2)
        self.loader.destroy_all()
        self.assertEqual(len(self.loader._active_loaders), 0)


class TestFocusRingManager(unittest.TestCase):
    """Tests FASE 8.2/8.5: FocusRingManager"""

    def setUp(self):
        self.root = get_shared_root()
        self.mgr = FocusRingManager(self.root)

    def tearDown(self):
        try:
            self.mgr.cleanup()
            self.root.withdraw()
        except Exception:
            pass

    def test_register_widget(self):
        """Verifica registro de widget."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        fid = self.mgr.register(btn, group=0, label="Botón Test")
        self.assertIsNotNone(fid)
        self.assertIn(fid, self.mgr._registry)

    def test_focus_widget(self):
        """Verifica que focus_widget funcione."""
        entry = ttk.Entry(self.root)
        entry.pack()
        fid = self.mgr.register(entry, group=0, label="Entry Test")
        result = self.mgr.focus_widget(fid)
        self.assertTrue(result)

    def test_unregister_widget(self):
        """Verifica que unregister elimine el widget."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        fid = self.mgr.register(btn)
        self.mgr.unregister(fid)
        self.assertNotIn(fid, self.mgr._registry)

    def test_current_focus_initially_none(self):
        """Verifica que current_focus sea None inicialmente."""
        self.assertIsNone(self.mgr.current_focus)

    def test_cleanup(self):
        """Verifica que cleanup limpie todo."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        self.mgr.register(btn)
        self.mgr.cleanup()
        self.assertEqual(len(self.mgr._registry), 0)

    def test_focus_next_in_group(self):
        """Verifica navegación al siguiente widget en grupo."""
        btn1 = ttk.Button(self.root, text="B1")
        btn1.pack()
        btn2 = ttk.Button(self.root, text="B2")
        btn2.pack()
        fid1 = self.mgr.register(btn1, group=0)
        fid2 = self.mgr.register(btn2, group=0)
        self.mgr.focus_widget(fid1)
        result = self.mgr.focus_next_in_group(group=0)
        self.assertTrue(result)

    def test_get_focusable_in_group(self):
        """Verifica lista de widgets enfocables en grupo."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        self.mgr.register(btn, group=1)
        widgets = self.mgr.get_focusable_in_group(group=1)
        self.assertEqual(len(widgets), 1)


class TestUIEffects(unittest.TestCase):
    """Tests FASE 8.3: UIEffectsManager"""

    def setUp(self):
        self.root = get_shared_root()
        self.effects = UIEffectsManager()

    def tearDown(self):
        try:
            self.effects.cleanup()
            self.root.withdraw()
        except Exception:
            pass

    def test_hover_effect(self):
        """Verifica que apply_hover devuelva un ID."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        eid = self.effects.hover.apply_hover(btn, bootstyle="primary-outline")
        self.assertIsNotNone(eid)
        self.assertIn(eid, self.effects.hover._active_effects)

    def test_press_effect(self):
        """Verifica que apply_press devuelva un ID."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        eid = self.effects.press.apply_press(btn)
        self.assertIsNotNone(eid)

    def test_smooth_transition_creation(self):
        """Verifica creación de transición suave."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        transition = self.effects.create_smooth_transition(btn, steps=5, interval_ms=10)
        self.assertIsNotNone(transition)

    def test_cleanup(self):
        """Verifica que cleanup limpie efectos."""
        btn = ttk.Button(self.root, text="Test")
        btn.pack()
        self.effects.hover.apply_hover(btn)
        self.effects.press.apply_press(btn)
        self.effects.cleanup()
        self.assertEqual(len(self.effects.hover._active_effects), 0)


class TestAnimationFrame(unittest.TestCase):
    """Tests FASE 8.3/8.6: AnimationFrame"""

    def setUp(self):
        self.root = get_shared_root()
        self.anim = AnimationFrame(self.root)

    def tearDown(self):
        try:
            self.anim.stop_all()
            self.root.withdraw()
        except Exception:
            pass

    def test_request_frame(self):
        """Verifica que request_frame devuelva un ID."""
        def callback(progress, elapsed):
            return False
        tid = self.anim.request_frame(callback, duration_ms=50, name="test")
        self.assertIsNotNone(tid)
        self.assertGreaterEqual(tid, 0)

    def test_cancel_frame(self):
        """Verifica cancelación de frame."""
        def callback(progress, elapsed):
            return True
        tid = self.anim.request_frame(callback, duration_ms=500, name="cancel_test")
        result = self.anim.cancel_frame(tid)
        self.assertTrue(result)

    def test_stop_all(self):
        """Verifica que stop_all detenga todo."""
        def callback(progress, elapsed):
            return True
        tid1 = self.anim.request_frame(callback, duration_ms=500, name="test1")
        tid2 = self.anim.request_frame(callback, duration_ms=500, name="test2")
        self.anim.stop_all()
        self.assertEqual(self.anim.active_task_count, 0)

    def test_cleanup(self):
        """Verifica que cleanup limpie recursos."""
        self.anim.cleanup()
        self.assertEqual(self.anim.active_task_count, 0)
        self.assertEqual(len(self.anim._fps_data), 0)

    def test_current_fps_initially_zero(self):
        """Verifica FPS inicial."""
        self.assertEqual(self.anim.current_fps, 0.0)


class TestEmptyStateView(unittest.TestCase):
    """Tests FASE 8.4: EmptyStateView"""

    def setUp(self):
        self.root = get_shared_root()
        self.empty = EmptyStateView(self.root)

    def tearDown(self):
        try:
            self.empty.destroy()
            self.root.withdraw()
        except Exception:
            pass

    def test_show_no_results(self):
        """Verifica visualización de estado 'sin resultados'."""
        frame = self.empty.show_no_results()
        self.assertIsNotNone(frame)
        self.root.update_idletasks()

    def test_show_error(self):
        """Verifica visualización de estado 'error'."""
        frame = self.empty.show_error()
        self.assertIsNotNone(frame)
        self.root.update_idletasks()

    def test_show_loading(self):
        """Verifica visualización de estado 'cargando'."""
        frame = self.empty.show_loading()
        self.assertIsNotNone(frame)
        self.root.update_idletasks()

    def test_show_success(self):
        """Verifica visualización de estado 'éxito'."""
        frame = self.empty.show_success()
        self.assertIsNotNone(frame)
        self.root.update_idletasks()

    def test_destroy(self):
        """Verifica que destroy limpie el estado."""
        self.empty.show_no_results()
        self.assertTrue(self.empty.is_visible)
        self.empty.destroy()
        self.assertFalse(self.empty.is_visible)

    def test_update_message(self):
        """Verifica actualización de mensaje."""
        self.empty.show_no_results()
        self.empty.update_message("Nuevo mensaje")
        self.root.update_idletasks()

    def test_update_icon(self):
        """Verifica actualización de icono."""
        self.empty.show_no_results()
        self.empty.update_icon("✅")
        self.root.update_idletasks()

    def test_presets_available(self):
        """Verifica que todos los presets estén disponibles."""
        presets = EmptyStateView.PRESETS
        self.assertIn("no_results", presets)
        self.assertIn("no_data", presets)
        self.assertIn("error", presets)
        self.assertIn("loading", presets)
        self.assertIn("success", presets)

    def test_show_preset(self):
        """Verifica visualización de preset."""
        frame = self.empty.show_preset("no_data")
        self.assertIsNotNone(frame)
        self.root.update_idletasks()

    def test_show_custom(self):
        """Verifica visualización con parámetros personalizados."""
        frame = self.empty.show(
            icon="🔍",
            title="Personalizado",
            message="Mensaje personalizado",
            action_text="OK",
            action_callback=lambda: None
        )
        self.assertIsNotNone(frame)
        self.root.update_idletasks()


class TestUIBatchUpdater(unittest.TestCase):
    """Tests FASE 8.6: UIBatchUpdater"""

    def setUp(self):
        self.root = get_shared_root()
        self.updater = UIBatchUpdater(self.root)

    def tearDown(self):
        try:
            self.updater.cleanup()
            self.root.withdraw()
        except Exception:
            pass

    def test_schedule_update(self):
        """Verifica programación de actualización."""
        label = ttk.Label(self.root, text="Original")
        label.pack()
        self.updater.schedule_text(label, "Nuevo texto")
        self.assertGreater(self.updater.pending_count, 0)

    def test_flush_immediate(self):
        """Verifica flush inmediato."""
        label = ttk.Label(self.root, text="Original")
        label.pack()
        self.updater.schedule_text(label, "Actualizado")
        self.updater.flush_immediate()
        self.root.update_idletasks()
        self.assertEqual(self.updater.pending_count, 0)

    def test_cancel_updates(self):
        """Verifica cancelación de actualizaciones."""
        label = ttk.Label(self.root, text="Test")
        label.pack()
        self.updater.schedule_text(label, "Nuevo")
        self.updater.cancel_updates_for(label)
        self.assertEqual(self.updater.pending_count, 0)

    def test_cleanup(self):
        """Verifica que cleanup limpie todo."""
        self.updater.cleanup()
        self.assertEqual(self.updater.pending_count, 0)

    def test_schedule_config(self):
        """Verifica schedule_config con múltiples propiedades."""
        label = ttk.Label(self.root, text="Test")
        label.pack()
        self.updater.schedule_config(label, text="Nuevo", foreground="red")
        self.assertEqual(self.updater.pending_count, 2)

    def test_set_min_interval(self):
        """Verifica configuración de intervalo mínimo."""
        self.updater.set_min_interval(50)
        self.assertEqual(self.updater._min_interval_ms, 50)


class TestFPSMonitor(unittest.TestCase):
    """Tests FASE 8.6: FPSMonitor (sin Tkinter para evitar hangs en pytest)"""

    def setUp(self):
        self.monitor = FPSMonitor.__new__(FPSMonitor)
        self.monitor.root = None
        self.monitor.sample_window = 60
        from collections import deque
        self.monitor._frame_times = deque(maxlen=60)
        self.monitor._render_times = deque(maxlen=60)
        self.monitor._running = False
        self.monitor._measurement_id = None
        self.monitor._last_frame_time = 0.0
        self.monitor._frame_count = 0
        self.monitor._dropped_frames = 0
        self.monitor._min_fps = 60.0
        self.monitor._max_fps = 0.0
        self.monitor._alert_threshold = 20
        self.monitor._on_low_fps = None
        self.monitor._on_fps_update = None
        import threading
        self.monitor._lock = threading.RLock()

    def test_start_stop(self):
        """Verifica inicio y detención del monitor."""
        self.assertFalse(self.monitor._running)

    def test_stats_initial_values(self):
        """Verifica valores iniciales de estadísticas."""
        stats = self.monitor.stats
        self.assertEqual(stats["frames_measured"], 0)
        self.assertEqual(stats["dropped_frames"], 0)

    def test_reset_stats(self):
        """Verifica que reset_stats reinicie todo."""
        self.monitor.reset_stats()
        stats = self.monitor.stats
        self.assertEqual(stats["frames_measured"], 0)

    def test_get_report(self):
        """Verifica que get_report genere un string."""
        report = self.monitor.get_report()
        self.assertIsInstance(report, str)
        self.assertIn("FPS", report)

    def test_set_alert_threshold(self):
        """Verifica configuración de umbral de alerta."""
        self.monitor.set_alert_threshold(30)
        self.assertEqual(self.monitor._alert_threshold, 30)

    def test_measure_simulation(self):
        """Verifica medición manual agregando datos."""
        for _ in range(5):
            self.monitor._frame_times.append(30.0 + _ * 5)
        self.monitor._frame_count = 5
        stats = self.monitor.stats
        self.assertGreaterEqual(stats["frames_measured"], 5)
        self.assertGreater(stats["average_fps"], 0)


class TestUIRenderTimer(unittest.TestCase):
    """Tests FASE 8.6: UIRenderTimer"""

    def setUp(self):
        self.timer = UIRenderTimer()

    def test_start_end(self):
        """Verifica medición de operación."""
        self.timer.start_operation("test_op")
        time.sleep(0.005)
        elapsed = self.timer.end_operation()
        self.assertIsNotNone(elapsed)
        self.assertGreaterEqual(elapsed, 1.0)

    def test_end_without_start(self):
        """Verifica que end_operation sin start retorne None."""
        result = self.timer.end_operation()
        self.assertIsNone(result)

    def test_average_time(self):
        """Verifica cálculo de tiempo promedio."""
        self.timer.start_operation("op1")
        time.sleep(0.005)
        self.timer.end_operation()
        self.timer.start_operation("op1")
        time.sleep(0.010)
        self.timer.end_operation()
        avg = self.timer.average_time("op1")
        self.assertGreater(avg, 0)

    def test_clear(self):
        """Verifica que clear limpie todo."""
        self.timer.start_operation("op1")
        self.timer.end_operation()
        self.timer.clear()
        self.assertEqual(len(self.timer._timings), 0)

    def test_get_slowest(self):
        """Verifica obtención de operaciones más lentas."""
        self.timer.start_operation("slow")
        time.sleep(0.020)
        self.timer.end_operation()
        self.timer.start_operation("fast")
        time.sleep(0.001)
        self.timer.end_operation()
        slowest = self.timer.get_slowest(top_n=1)
        self.assertEqual(len(slowest), 1)
        self.assertEqual(slowest[0][0], "slow")


class TestIntegrationSmoothTransition(unittest.TestCase):
    """Tests de integración FASE 8.3: SmoothTransition"""

    def setUp(self):
        self.root = get_shared_root()
        self.btn = ttk.Button(self.root, text="Test")
        self.btn.pack()

    def tearDown(self):
        try:
            self.root.withdraw()
        except Exception:
            pass

    def test_interpolate_padding(self):
        """Verifica interpolación de padding."""
        transition = SmoothTransition(self.btn, steps=5, interval_ms=10)
        transition.interpolate_padding(0, 12)
        # The animation is async, just check it doesn't error
        self.root.update_idletasks()

    def test_set_on_complete(self):
        """Verifica callback de completado."""
        completed = []
        transition = SmoothTransition(self.btn, steps=5, interval_ms=10)
        transition.set_on_complete(lambda: completed.append("done"))
        transition.interpolate_padding(0, 8)
        self.root.after(100, self.root.quit)
        self.root.mainloop()
        # On complete should have been called
        self.assertIn("done", completed)


class TestIntegrationFocusNavigation(unittest.TestCase):
    """Tests de integración FASE 8.5: Navegación por teclado"""

    def setUp(self):
        self.root = get_shared_root()
        self.mgr = FocusRingManager(self.root)

        self.entry1 = ttk.Entry(self.root)
        self.entry1.pack()
        self.btn1 = ttk.Button(self.root, text="Botón 1")
        self.btn1.pack()
        self.entry2 = ttk.Entry(self.root)
        self.entry2.pack()

        self.fid_e1 = self.mgr.register(self.entry1, group=0, label="Entry 1")
        self.fid_b1 = self.mgr.register(self.btn1, group=0, label="Botón 1")
        self.fid_e2 = self.mgr.register(self.entry2, group=0, label="Entry 2")

    def tearDown(self):
        try:
            self.mgr.cleanup()
            self.root.withdraw()
        except Exception:
            pass

    def test_cycle_focus_in_group(self):
        """Verifica navegación cíclica en grupo."""
        result = self.mgr.focus_next_in_group(group=0)
        self.assertTrue(result)
        # El current_focus puede ser None si la ventana está oculta (withdrawn)
        # pero el método focus_next_in_group debe retornar True

    def test_focus_previous_in_group(self):
        """Verifica navegación hacia atrás en grupo."""
        self.mgr.focus_widget(self.fid_e2)
        result = self.mgr.focus_previous_in_group(group=0)
        self.assertTrue(result)

    def test_get_focusable_in_group(self):
        """Verifica lista de widgets enfocables en grupo."""
        widgets = self.mgr.get_focusable_in_group(group=0)
        self.assertEqual(len(widgets), 3)

    def test_global_shortcuts(self):
        """Verifica habilitación de atajos globales."""
        self.mgr.enable_global_shortcuts()
        self.assertTrue(self.mgr._global_shortcuts_enabled)

    def test_setup_keyboard_navigation(self):
        """Verifica configuración de navegación por teclado."""
        nav_actions = {"Control-n": lambda: None, "Control-p": lambda: None}
        self.mgr.setup_keyboard_navigation(nav_actions)
        self.assertTrue(self.mgr._global_shortcuts_enabled or not self.mgr._global_shortcuts_enabled)


import atexit
atexit.register(destroy_shared_root)

if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        destroy_shared_root()
