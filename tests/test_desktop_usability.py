import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault('QT_QPA_PLATFORM','offscreen')


class DesktopUsabilityTests(unittest.TestCase):
    def test_bilingual_mode_banner_and_accessible_controls(self):
        try:
            from PySide6.QtWidgets import QApplication,QScrollArea
            from PySide6.QtCore import QSettings
        except ImportError:
            self.skipTest('Install optional gui extra')
        from ouman_eh203.gui import Window
        from ouman_eh203.connection_policy import PRODUCTION, TEST_DEVICE
        app=QApplication.instance() or QApplication([])
        with TemporaryDirectory() as directory:
            settings=QSettings(str(Path(directory)/'settings.ini'),QSettings.Format.IniFormat)
            window=Window(settings)
            try:
                for lang,production,bench,simulation in (
                    ('fi','TUOTANTOLAITE','TESTILAITE','SIMULAATTORI'),
                    ('en','PRODUCTION CONTROLLER','TEST CONTROLLER','SIMULATOR')):
                    window.language.setCurrentText(lang)
                    for mode,label in ((PRODUCTION,production),(TEST_DEVICE,bench),('demo',simulation)):
                        window.mode.setCurrentIndex(window.mode.findData(mode))
                        self.assertIn(label,window.mode_banner.text())
                        self.assertTrue(window.mode_banner.font().bold())
                    self.assertTrue(window.scan_button.accessibleName())
                    self.assertTrue(window.manual_button.accessibleName())
                    self.assertTrue(window.port.accessibleName())
                self.assertIsNotNone(window.monitor.findChild(QScrollArea))
            finally:
                window.close()
                window.deleteLater()

    def test_curve_palette_and_restore_table(self):
        try:
            from PySide6.QtWidgets import QApplication,QHeaderView
            from PySide6.QtGui import QPalette,QColor
        except ImportError:
            self.skipTest('Install optional gui extra')
        from ouman_eh203.curve_gui import CurvePlot
        from ouman_eh203.restore_gui import RestoreDialog
        app=QApplication.instance() or QApplication([])
        plot=CurvePlot()
        palette=plot.palette()
        palette.setColor(QPalette.ColorRole.Window,QColor('white'))
        plot.setPalette(palette)
        light=plot.trace_colors()
        palette.setColor(QPalette.ColorRole.Window,QColor('black'))
        plot.setPalette(palette)
        dark=plot.trace_colors()
        self.assertNotEqual(light,dark)
        self.assertTrue(all(QColor(c).lightness()<128 for c in light))
        self.assertTrue(all(QColor(c).lightness()>128 for c in dark))
        for lang in ('fi','en'):
            dialog=RestoreDialog(None,lang)
            try:
                dialog.fields=[('l1_supply_min','24','25','°C')]
                dialog.populate_fields()
                self.assertEqual(dialog.table.horizontalHeader().sectionResizeMode(0),
                                 QHeaderView.ResizeMode.Stretch)
                self.assertTrue(dialog.table.item(0,0).toolTip())
            finally:
                dialog.close()
                dialog.deleteLater()
        plot.deleteLater()
