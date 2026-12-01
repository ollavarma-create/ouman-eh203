import unittest
from pathlib import Path
from unittest.mock import patch
from dataclasses import replace

from ouman_eh203.backup import load
from ouman_eh203.bench_parameter import expanded_draft_preview, execute_draft
from ouman_eh203.connection_policy import (PRODUCTION, TEST_DEVICE,
    authorize_desktop_write, draft_allowed)


class ConnectionPolicyTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = load(Path(__file__).parent /
                             'fixtures/eh203_215/factory_reset_pass1.json')
        self.routine = expanded_draft_preview(self.snapshot, {'dhw_setpoint':59})
        self.other = expanded_draft_preview(self.snapshot, {'dhw_high_alarm':70})

    def test_production_only_existing_routine_policy(self):
        self.assertTrue(draft_allowed(PRODUCTION,self.routine))
        self.assertFalse(draft_allowed(PRODUCTION,self.other))
        self.assertFalse(draft_allowed(PRODUCTION,replace(self.routine, experimental_firmware=True)))
        self.assertFalse(draft_allowed(PRODUCTION,replace(self.routine,
            identity=self.routine.identity[:8]+bytes([216]))))

    def test_test_controller_never_accepts_production_confirmation(self):
        for draft in (self.routine,self.other):
            with self.assertRaises(ValueError):
                authorize_desktop_write(TEST_DEVICE,draft,'APPLY')
            authorize_desktop_write(TEST_DEVICE,draft,'BENCH')
        experimental=replace(self.routine,experimental_firmware=True)
        with self.assertRaises(ValueError):
            authorize_desktop_write(TEST_DEVICE,experimental,'BENCH')
        authorize_desktop_write(TEST_DEVICE,experimental,'BENCH EXPERIMENTAL')

    def test_production_rejects_before_opening_port(self):
        with patch('ouman_eh203.bench_parameter.open_serial') as port:
            with self.assertRaises(ValueError):
                execute_draft('test',self.snapshot,self.other,'safe.json','journal.json',
                              confirmation='BENCH',mode=PRODUCTION)
            port.assert_not_called()

    def test_desktop_mode_selection_and_restricted_fields(self):
        import os
        import tempfile
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        try:
            from PySide6.QtWidgets import QApplication
            from PySide6.QtCore import QSettings
        except ImportError:
            self.skipTest('Install optional gui extra')
        from ouman_eh203.gui import Window
        from ouman_eh203.bench_parameter_gui import BenchParameterDialog
        from ouman_eh203.restore_gui import RestoreDialog
        app=QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as directory:
            window=Window(QSettings(directory+'/test.ini',QSettings.Format.IniFormat))
            production=BenchParameterDialog('test','en')
            bench=BenchParameterDialog('test','en',mode=TEST_DEVICE)
            restore=RestoreDialog(None,'en')
            try:
                self.assertEqual(window.mode.currentData(),PRODUCTION)
                window.port.setText('COM3')
                window.mode.setCurrentIndex(window.mode.findData(TEST_DEVICE))
                self.assertTrue(window.port.isEnabled())
                self.assertTrue(window.backup_button.isEnabled())
                self.assertIn('TEST CONTROLLER',window.windowTitle())
                production.set_snapshot(self.snapshot)
                bench.set_snapshot(self.snapshot)
                self.assertTrue(production.pencils['dhw_setpoint'].isEnabled())
                self.assertNotIn('dhw_high_alarm', production.pencils)
                self.assertNotIn('dhw_high_alarm', production.original)
                row = production.keys.index('dhw_high_alarm')
                self.assertIn('Read only', production.table.item(row, 4).text())
                self.assertTrue(bench.pencils['dhw_high_alarm'].isEnabled())
                restore.approved_steps=[(13,{}, {})]
                restore.refresh_actions()
                self.assertFalse(restore.apply_button.isEnabled())
                with patch.object(restore,'start_worker') as start:
                    restore.apply_restore()
                    start.assert_not_called()
            finally:
                for widget in (production,bench,restore,window):
                    widget.close()
                    widget.deleteLater()
