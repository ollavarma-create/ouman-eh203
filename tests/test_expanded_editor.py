import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ouman_eh203.backup import acquire, load
from ouman_eh203.bench_parameter import (
    EDITOR_KEYS, DRAFT_KEYS, FIELD_MAP, editor_limits,
    expanded_draft_preview, draft_preview, _apply_draft)
from ouman_eh203.simulator import SimulatedSerial


class ExpandedEditorTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory=Path(tmp.name)
        fixture=load(Path(__file__).parent/'fixtures/eh203_215/factory_reset_pass1.json')
        self.sim=SimulatedSerial.from_snapshot(fixture)
        self.snapshot=acquire(self.sim,self.directory/'initial.json',0,quick=True)

    def test_inventory_and_manual_only_fields(self):
        self.assertEqual(len(FIELD_MAP),87)
        self.assertEqual(len(EDITOR_KEYS),34)
        self.assertEqual(len(set(EDITOR_KEYS)),len(EDITOR_KEYS))
        self.assertTrue(set(DRAFT_KEYS)<=set(EDITOR_KEYS))
        self.assertIsNone(editor_limits('r2_pump_type'))
        self.assertIsNone(editor_limits('l1_curve_y1'))
        self.assertEqual(editor_limits('l1_d_time'),(0,10))
        with self.assertRaises(ValueError):
            expanded_draft_preview(self.snapshot,{'r2_pump_type':1})

    def test_tuning_and_delay_candidates_preserve_unknown_bytes(self):
        approved=expanded_draft_preview(self.snapshot,{
            'l1_p_band':141,'l1_d_time':'0.5',
            'l1_outdoor_delay':3,'dhw_alarm_delay':610})
        self.assertTrue(approved.expanded)
        self.assertEqual([pid for pid,_,_ in approved.steps],[12,13,16])
        before,after=dict(approved.before),dict(approved.after)
        self.assertEqual({i for i in before if before[i]!=after[i]},{12,13,16})
        self.assertEqual({i for i,(a,b) in enumerate(zip(before[13],after[13])) if a!=b},{4,8})
        self.assertEqual(after[13][3:5],bytes([0,141]))
        self.assertEqual(after[13][7:9],bytes([0,5]))
        self.assertEqual(after[12][19],3)
        self.assertEqual(after[16][21:23],bytes([0,61]))
        with self.assertRaises(ValueError):
            expanded_draft_preview(self.snapshot,{'l1_d_time':'0.55'})
        with self.assertRaises(ValueError):
            draft_preview(self.snapshot,{'l1_p_band':141})

    def test_exact_pump_and_alarm_transitions_use_shared_dependency_checks(self):
        approved=expanded_draft_preview(self.snapshot,{
            'r1_config':5,'pump_summer_threshold':25,
            'l1_summer_valve_close':0,'dhw_high_alarm':70})
        self.assertEqual([pid for pid,_,_ in approved.steps],[44,44,12,16])
        after=dict(approved.after)
        self.assertEqual(after[44][8:11],bytes([25,0,5]))
        self.assertEqual(after[12][22],0)
        self.assertEqual(after[16][6],70)
        for values in ({'pump_summer_threshold':25},{'r1_config':6},
                       {'dhw_high_alarm':71}):
            with self.subTest(values=values),self.assertRaises(ValueError):
                expanded_draft_preview(self.snapshot,values)

    def test_single_acknowledged_noop_reports_actual_values(self):
        approved=expanded_draft_preview(self.snapshot,{'dhw_high_alarm':70})
        with patch.object(self.sim,'apply',return_value=True),patch('ouman_eh203.backup.time.sleep'):
            result=_apply_draft(self.sim,approved,self.directory/'safe.json',
                self.directory/'journal.json',settle=lambda:None)
        self.assertEqual(result['records']['16']['data'],self.snapshot['records']['16']['data'])
        journal=load(self.directory/'journal.json')
        self.assertEqual(journal['status'],'not_applied')
        self.assertEqual(journal['entries'][0]['status'],'not_applied')
        self.assertEqual([tx[4] for tx in self.sim.writes if tx[1]==0x82],[16])

    def test_exact_alarm_write_success_and_fresh_capture(self):
        approved=expanded_draft_preview(self.snapshot,{'dhw_high_alarm':70})
        with patch('ouman_eh203.backup.time.sleep'):
            result=_apply_draft(self.sim,approved,self.directory/'safe.json',
                self.directory/'journal.json',settle=lambda:None)
        self.assertEqual(bytes.fromhex(result['records']['16']['data'])[6],70)
        self.assertEqual(load(self.directory/'journal.json')['status'],'complete')


    def test_gui_inventory_filter_and_read_only_firmware(self):
        import os
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        try:
            from PySide6.QtWidgets import QApplication
        except ImportError:
            self.skipTest('Install optional gui extra')
        from ouman_eh203.bench_parameter_gui import BenchParameterDialog
        app=QApplication.instance() or QApplication([])
        with patch('ouman_eh203.bench_parameter_gui.QStandardPaths.writableLocation',
                   return_value=str(self.directory)):
            dialog=BenchParameterDialog('/dev/test','fi')
        try:
            dialog.set_snapshot(self.snapshot)
            self.assertEqual(dialog.table.rowCount(),87)
            self.assertEqual(sum(not dialog.table.isRowHidden(i) for i in range(87)),34)
            self.assertTrue(dialog.pencils['dhw_high_alarm'].isEnabled())
            dialog.only_editable.setChecked(False)
            self.assertEqual(sum(not dialog.table.isRowHidden(i) for i in range(87)),87)
            dialog.search.setText('r2_pump_type')
            self.assertEqual(sum(not dialog.table.isRowHidden(i) for i in range(87)),1)
            row=dialog.keys.index('r2_pump_type')
            self.assertIn('Vain luku',dialog.table.item(row,4).text())
            self.assertIn('Varapumppu',dialog.table.item(row,2).text())
            self.assertIn('Pumppu',dialog.table.item(row,4).toolTip())
            dialog.search.clear()
            identity=bytearray(self.sim.blocks[1])
            identity[8]=216
            self.sim.blocks[1]=bytes(identity)
            other=acquire(self.sim,self.directory/'fw216.json',0,quick=True)
            dialog.set_snapshot(other)
            self.assertFalse(dialog.pencils['dhw_high_alarm'].isEnabled())
            self.assertFalse(dialog.apply_button.isEnabled())
            self.assertIn('vain luku',dialog.validation.text())
        finally:
            dialog.close()
            dialog.deleteLater()


if __name__=='__main__':
    unittest.main()
