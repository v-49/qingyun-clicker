"""Isolated acceptance tests. No global registration, physical input, display or power requests."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import json
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import Mock, patch

from PySide6.QtCore import QSettings, QPoint, QPointF, Qt
from PySide6.QtGui import QWheelEvent, QFontDatabase
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox, QTextBrowser
import main
import shutdown_timer
from app_session import SingleWindow, app_settings
from models import ActionConfig, InputBinding, InputAtom
from scheduler import minimum_cycle_ms
from desktop_controls import HelpDialog

APP = QApplication.instance() or QApplication([])
QFontDatabase.addApplicationFont("C:/Windows/Fonts/msyh.ttc")
A = InputBinding("keyboard", 65)
B = InputBinding("keyboard", 66)


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.windows = []
        APP.setStyleSheet(main.APP_QSS)
        self.w = self.window()
        self.guard = patch("main.unregister_hotkey")
        self.guard.start()
        self.power = patch("shutdown_timer.shutdown_windows")
        self.no_power = self.power.start()
        self.screen = patch("shutdown_timer.start_blank_saver")
        self.no_screen = self.screen.start()

    def window(self):
        settings = QSettings(str(self.path / "review.ini"), QSettings.Format.IniFormat)
        window = main.ClickerShell(settings)
        window._hotkey_registration_scheduled = True
        self.windows.append(window)
        return window

    def tearDown(self):
        for w in self.windows:
            w._dirty = False
            w.close()
            w.deleteLater()
        APP.processEvents()
        self.guard.stop()
        self.screen.stop()
        self.power.stop()
        self.temp.cleanup()

    def wheel(self, amount=120):
        e = QWheelEvent(QPointF(60, 10), QPointF(80, 80), QPoint(), QPoint(0, amount),
                        Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
        APP.sendEvent(self.w.shutdown_button, e)

    def choose_time(self):
        with patch.object(main.ShutdownDialog, "exec", return_value=QDialog.DialogCode.Accepted):
            self.w.shutdown_button.click()

    def test_blank_only_on_expiry_never_shutdown(self):
        self.wheel()
        self.assertEqual(self.w.shutdown_button.text(), "定时黑屏")
        self.assertFalse(self.w.shutdown_countdown.active)
        self.choose_time()
        self.assertIn("黑屏", self.w.shutdown_button.text())
        self.wheel(-120)
        self.assertTrue(self.w.shutdown_button.blank)
        self.w.shutdown_countdown.deadline = 0
        with patch.object(self.w, "stop_execution", wraps=self.w.stop_execution) as stop:
            self.w.update_shutdown()
            self.w.update_shutdown()
            stop.assert_called_once()
        self.no_screen.assert_called_once()
        self.no_power.assert_not_called()
        self.assertEqual(self.w.shutdown_button.text(), "定时黑屏")

    def test_swipe_arrows_and_keyboard_only_change_selection(self):
        self.w.show()
        b = self.w.shutdown_button
        APP.processEvents()
        with patch.object(main.ShutdownDialog, "exec") as dialog:
            QTest.mousePress(b, Qt.MouseButton.LeftButton, pos=QPoint(45, 28))
            QTest.mouseMove(b, QPoint(45, 5))
            QTest.mouseRelease(b, Qt.MouseButton.LeftButton, pos=QPoint(45, 5))
            self.assertTrue(b.blank)
            QTest.mouseMove(b, QPoint(18, 16))
            QTest.mouseClick(b, Qt.MouseButton.LeftButton, pos=QPoint(18, 16))
            self.assertFalse(b.blank)
            QTest.keyClick(b, Qt.Key.Key_Down)
            self.assertTrue(b.blank)
            dialog.assert_not_called()

    def test_timer_hint_only_on_hover_or_keyboard_focus(self):
        self.w.show()
        b = self.w.shutdown_button
        APP.processEvents()
        geometry = (b.geometry(), self.w.recording_button.geometry(), self.w.start_button.geometry())
        self.assertEqual(b.size(), self.w.recording_button.size())
        # Seed Qt offscreen's mouse receiver when the last test closed under the cursor.
        QTest.mouseMove(b, QPoint(42, 17))
        QTest.mouseMove(self.w.recording_button)
        self.assertFalse(b.hint_visible())
        QTest.mouseMove(b, QPoint(20, 15))
        self.assertTrue(b.hint_visible())
        QTest.mouseClick(b, Qt.MouseButton.LeftButton, pos=QPoint(20, 15))
        self.assertTrue(b.blank)
        QTest.mouseMove(self.w.recording_button)
        self.assertFalse(b.hint_visible())
        self.w.recording_button.setFocus()
        QTest.keyClick(self.w.recording_button, Qt.Key.Key_Tab)
        self.assertTrue(b.hint_visible())
        with patch.object(main.ShutdownDialog, "exec", return_value=QDialog.DialogCode.Accepted) as dialog:
            QTest.mouseClick(b, Qt.MouseButton.LeftButton, pos=QPoint(b.width()-6, 16))
            dialog.assert_called_once()
        self.assertTrue(b.locked)
        self.assertFalse(b.hint_visible())
        for seconds in (168*3600, 3599, 1):
            b.present(seconds)
            APP.processEvents()
            self.assertLessEqual(b.fontMetrics().horizontalAdvance(b.text()), b.width()-6)
            self.assertEqual(geometry, (b.geometry(), self.w.recording_button.geometry(), self.w.start_button.geometry()))

    def test_one_switch_per_gesture_even_with_momentum(self):
        b = self.w.shutdown_button
        with patch("desktop_controls.time.monotonic") as now:
            now.return_value = 1
            self.wheel(10)
            self.assertFalse(b.blank)
            for tick in range(15):
                now.return_value += .05
                self.wheel(45)
            self.assertTrue(b.blank)
            now.return_value += .3
            self.wheel()
            self.assertFalse(b.blank)
            self.wheel(-120)
            self.assertTrue(b.blank)
        self.assertFalse(self.w.shutdown_countdown.active)

    def test_drag_on_active_timer_neither_cancels_nor_switches(self):
        self.w.show()
        self.choose_time()
        b = self.w.shutdown_button
        QTest.mousePress(b, Qt.MouseButton.LeftButton, pos=QPoint(50, 28))
        QTest.mouseMove(b, QPoint(50, 4))
        QTest.mouseRelease(b, Qt.MouseButton.LeftButton, pos=QPoint(50, 28))
        self.assertTrue(self.w.shutdown_countdown.active)
        self.assertFalse(b.blank)
        QTest.mouseClick(b, Qt.MouseButton.LeftButton, pos=QPoint(15, 15))
        self.assertFalse(self.w.shutdown_countdown.active)

    def test_upgrade_copies_legacy_once_and_keeps_old_data(self):
        def settings(_, name):
            return QSettings(str(self.path / (name + ".ini")), QSettings.Format.IniFormat)
        old = settings(None, "Clicker")
        key = "configuration/json"
        old.setValue(key, "old")
        settings(None, "QingyunPreview22").setValue(key, "preview")
        with patch("app_session.QSettings", settings):
            updated = app_settings()
            self.assertEqual(updated.value(key), "old")
            updated.setValue(key, "new")
            self.assertEqual(old.value(key), "old")
            old.setValue(key, "other")
            self.assertEqual(app_settings().value(key), "new")

    def test_cancel_clears_os_task(self):
        self.wheel()
        self.choose_time()
        self.w.shutdown_button.click()
        self.assertFalse(self.w.shutdown_countdown.active)
        self.w.update_shutdown()
        self.no_power.assert_not_called()
        self.no_screen.assert_not_called()

    def test_shutdown_still_available_and_separate(self):
        self.choose_time()
        self.w.shutdown_countdown.deadline = 0
        self.w.update_shutdown()
        self.w.update_shutdown()
        self.no_power.assert_called_once()
        self.no_screen.assert_not_called()

    def test_blank_failure_cannot_fall_back_to_shutdown(self):
        self.wheel()
        self.choose_time()
        self.no_screen.side_effect = OSError("missing")
        self.w.shutdown_countdown.deadline = 0
        with patch.object(main.QMessageBox, "warning") as warn:
            self.w.update_shutdown()
            self.w.update_shutdown()
            warn.assert_called_once()
        self.no_power.assert_not_called()

    def test_real_command_is_system_saver_only(self):
        with patch.object(shutdown_timer.subprocess, "Popen") as launch, patch.object(Path, "is_file", return_value=True):
            self.screen.stop()
            try:
                shutdown_timer.start_blank_saver()
            finally:
                self.no_screen = self.screen.start()
            args = launch.call_args.args[0]
            self.assertEqual(Path(args[0]).name, "scrnsave.scr")
            self.assertEqual(Path(args[0]).parent.name, "System32")
            self.assertEqual(args[1:], ["/s"])
            self.assertFalse(launch.call_args.kwargs.get("shell"))

    def test_presets_and_help(self):
        d = main.ShutdownDialog(self.w)
        d.set_duration(120)
        self.assertEqual(d.total_minutes(), 120)
        help_dialog = HelpDialog(self.w)
        contents = help_dialog.findChild(QTextBrowser).toPlainText()
        for label in ("单键连点", "替换按键", "短连发", "按住连发", "组合动作", "录制回放","持续按住"):
            self.assertIn(label, contents)
        self.assertFalse(hasattr(self.w, "engine_buttons"))

    def test_conflict_retry_and_gating(self):
        self.w.add_action()
        self.w.active_group.actions[0].apply_action_config(ActionConfig(A, "repeat", 150))
        with patch("main.is_window", return_value=True), patch("main.register_hotkey") as register, \
             patch.object(self.w.native_scheduler, "start") as run, patch.object(QMessageBox, "information"):
            register.side_effect = OSError(1409,"unavailable")
            self.w._register_global_hotkey()
            self.assertIn("已占用",self.w.hotkey_button.text())
            self.w.start_execution()
            run.assert_not_called()
            register.side_effect = None
            self.w.retry_button.click()
            self.assertFalse(self.w.hotkey_failed)
            self.assertEqual(self.w.hotkey_button.text(), "F8")
            self.w.start_execution()
            run.assert_called_once()

    def test_repeat_launch_activates_first_without_a_second_writer(self):
        key = "QingyunTest-" + uuid.uuid4().hex
        a, b = SingleWindow(key), SingleWindow(key)
        wake = Mock()
        try:
            self.assertTrue(a.claim(wake))
            self.assertFalse(b.claim(Mock()))
            QTest.qWait(100)
            wake.assert_called_once()
        finally:
            b.close()
            a.close()

    def test_stale_writer_cannot_replace_updated_data(self):
        self.w.add_action()
        self.assertTrue(self.w.save_configuration())
        older = self.window()
        self.w.create_group("新动作")
        self.assertTrue(self.w.save_configuration())
        older.add_action()
        self.assertFalse(older.save_configuration())
        self.assertIn("新动作", self.w._settings.value("configuration/json"))
        self.assertIn("导出",older.summary.text())

    def test_clean_close_does_not_rewrite_stored_data(self):
        self.w.add_action()
        self.w.save_configuration()
        older = self.window()
        self.w.create_group("新增")
        self.w.save_configuration()
        older.close()
        self.assertIn("新增",self.w._settings.value("configuration/json"))

    def test_selected_row_is_revealed_on_reopen_and_insert(self):
        for i in range(6):
            self.w.create_group(f"列表{i}")
            self.w.add_action()
        self.w.save_configuration()
        other=self.window()
        other.resize(740, 285)
        other.show()
        QTest.qWait(50)
        self.assertIn("列表5",other.current_button.text())
        self.assertGreater(other.scroll.verticalScrollBar().value(),0)
        other.scroll.verticalScrollBar().setValue(0)
        other.add_action()
        QTest.qWait(50)
        row=other.active_group.actions[-1]
        self.assertTrue(other.scroll.viewport().rect().contains(row.mapTo(other.scroll.viewport(),row.rect().center())))

    def test_undo_restores_original_position_and_full_record(self):
        g=self.w.active_group
        for key in [A,B]:
            self.w.add_action()
            g.actions[-1].apply_action_config(ActionConfig(key,"repeat",15,4))
        before=g.to_dict()
        g.remove_action(g.actions[0])
        self.w.undo_button.click()
        self.assertEqual(before,g.to_dict())

    def test_effective_period_and_no_save_on_lock(self):
        self.w.add_action()
        row=self.w.active_group.actions[0]
        row.apply_action_config(ActionConfig(A,"repeat",1,3))
        self.assertIn("最短 4 ms",self.w.summary.text())
        self.assertTrue(row.interval_field.property("limited"))
        row.press_spin.setValue(0)
        self.assertFalse(row.interval_field.property("limited"))
        self.assertEqual(minimum_cycle_ms(ActionConfig(InputBinding("keyboard",65,additional=(InputAtom("mouse","left"),)),"repeat",4,3,combo_gap_ms=10)),14)
        self.w.save_configuration()
        self.w.set_running_ui(True)
        self.w.set_running_ui(False)
        self.assertFalse(self.w._save_timer.isActive())

    def test_import_all_or_nothing_with_reversible_backup(self):
        self.w.add_action()
        before=self.w.configuration_dict()
        file=self.path/"test.json"
        with patch.object(main.QFileDialog,"getOpenFileName",return_value=(str(file),"")), \
             patch.object(self.w,"_register_global_hotkey"), patch.object(QMessageBox,"critical") as warning, \
             patch.object(QMessageBox,"question",return_value=QMessageBox.StandardButton.Yes) as confirm:
            for groups in ([],[{"actions":None}],[{"actions":[{"sequence":{"events":[]}}]}]):
                file.write_text(json.dumps(dict(version=2,groups=groups)))
                self.w.import_configuration()
                self.assertEqual(self.w.configuration_dict(),before)
                self.assertFalse(self.w._loading)
            self.assertEqual(warning.call_count,3)
            confirm.assert_not_called()
            file.write_text(json.dumps(dict(version=1,groups=[{"name":"Example","actions":[]}])) )
            self.w.import_configuration()
            self.assertEqual(self.w.active_group.name,"Example")
            self.w.import_configuration(restore=True)
            self.assertEqual(self.w.configuration_dict(),before)
            self.assertEqual(confirm.call_count,2)
