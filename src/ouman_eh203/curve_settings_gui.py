"""Modal curve settings with fresh capture and shared guarded transaction."""
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,
                               QInputDialog,QMessageBox)
from .backup import acquire, firmware_version, verify_read_profile, inspection_profile, firmware_warning, load
from .validation import block
from .curves import decode_curve, decode_legacy_curve
from .metadata import PARAMETERS
from .simulator import SimulatedSerial
from .curve_gui import CurveEditor, CurvePlot
from .bench_parameter import curve_draft_preview, _apply_draft
from .bench_parameter_gui import BenchWorker
from .write_confirmation import confirm_write
from .incident_gui import show_incident
from .connection_policy import PRODUCTION, mode_notice, production_profile, draft_allowed


class CurveWorker(BenchWorker):
    def __init__(self,*args,sim=None,**kwargs):
        super().__init__(*args,**kwargs)
        if sim is not None and type(sim) is not SimulatedSerial:
            raise ValueError('Simulator required')
        self.sim=sim

    def run(self):
        if self.sim is None:
            super().run()
            return
        try:
            if self.approved is None:
                self.phase.emit('initial_capture',0)
                result=acquire(self.sim,self.path,0,settings_profile=True,progress=self.progress.emit)
                verify_read_profile(result)
                self.outcome.emit(result,str(self.path))
            else:
                result=_apply_draft(self.sim,self.approved,self.path,self.journal,
                    settle=lambda:None,capture_delay=0,progress=self.progress.emit,
                    phase=self.phase.emit)
                self.outcome.emit(result,str(self.journal))
        except Exception as exc:
            self.outcome.emit(None,str(exc)+(' | '+str(self.journal) if self.journal else ''))


class CurveSettingsDialog(QDialog):
    def __init__(self,port,lang,parent=None,*,sim=None,mode=PRODUCTION):
        super().__init__(parent)
        self.port,self.fi,self.sim=port,lang=='fi',sim
        self.mode = 'backup' if sim is not None else mode
        self.snapshot=self.worker=self.approved=None
        self.drafts={}
        self.directory=Path(QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppDataLocation))/'curve-edits'
        self.setWindowTitle(self.t('Lämmityskäyrien asetukset','Heating curve settings'))
        self.resize(880,530)
        layout=QVBoxLayout(self)
        if sim is not None:
            notice=QLabel(self.t('Muutokset koskevat vain simulaattoria.',
                                 'Changes affect only the simulator.'))
            notice.setWordWrap(True)
            layout.addWidget(notice)
        else:
            notice=QLabel(mode_notice(self.mode,self.fi))
            notice.setWordWrap(True)
            layout.addWidget(notice)
        self.read_button=QPushButton(self.t('Lue lämmityskäyrät','Read heating curves'))
        self.read_button.clicked.connect(self.capture)
        layout.addWidget(self.read_button)
        row=QHBoxLayout()
        layout.addLayout(row,1)
        self.plots={}
        self.edit_buttons={}
        for pid in (65,66):
            col=QVBoxLayout()
            row.addLayout(col,1)
            col.addWidget(QLabel(self.t('L1' if pid==65 else 'L2','H1' if pid==65 else 'H2')))
            plot=CurvePlot()
            plot.fi=self.fi
            col.addWidget(plot,1)
            self.plots[pid]=plot
            button=QPushButton(self.t('Muokkaa käyrää','Edit curve'))
            button.clicked.connect(lambda checked=False,p=pid:self.edit(p))
            col.addWidget(button)
            self.edit_buttons[pid]=button
        self.validation=QLabel()
        self.validation.setWordWrap(True)
        layout.addWidget(self.validation)
        self.status=QLabel(self.t('Lue ensin kohdelaitteen asetukset.','Read target controller settings first.'))
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        buttons=QHBoxLayout()
        layout.addLayout(buttons)
        self.discard_button=QPushButton(self.t('Hylkää luonnos','Discard draft'))
        self.discard_button.clicked.connect(self.discard)
        buttons.addWidget(self.discard_button)
        self.apply_button=QPushButton(self.t('Esikatsele ja kirjoita','Preview and write'))
        self.apply_button.clicked.connect(self.commit)
        buttons.addWidget(self.apply_button)
        self.close_button=QPushButton(self.t('Sulje','Close'))
        self.close_button.clicked.connect(self.reject)
        buttons.addWidget(self.close_button)
        self.refresh()

    def t(self,fi,en):
        return fi if self.fi else en

    def controls(self):
        idle=self.worker is None
        self.read_button.setEnabled(idle)
        self.close_button.setEnabled(idle)
        for pid,button in self.edit_buttons.items():
            button.setEnabled(idle and self.plots[pid].curve is not None)
        self.discard_button.setEnabled(idle and bool(self.drafts))
        self.apply_button.setEnabled(idle and self.approved is not None and bool(self.approved.steps))

    def refresh(self):
        self.approved=None
        self.validation.clear()
        profile=inspection_profile(self.snapshot) if self.snapshot is not None else None
        for pid,plot in self.plots.items():
            plot.curve=None
            if profile == 'modern':
                plot.curve=decode_curve(block(self.snapshot,pid))
            elif profile == 'legacy':
                try:
                    plot.curve=decode_legacy_curve(block(self.snapshot,12 if pid==65 else 14))
                except ValueError:
                    pass
            plot.draft=self.drafts.get(pid)
            plot.bounds=(0,max(80,10+max((y for c in (plot.curve,plot.draft) if c is not None
                                        for x,y in c.active),default=70)))
            plot.update()
        if self.mode == PRODUCTION and self.snapshot is not None and not production_profile(self.snapshot):
            self.validation.setText(self.t('Tuotantolaite: firmwarelle ei ole hyväksytty käyräkirjoituksia.',
                                           'Production controller: no approved curve writes for this firmware.'))
        elif profile in ('legacy', 'raw'):
            self.validation.setText(self.t('Vain luku: käyrät alustavia, tarkista LCD. Kirjoitus estetty.',
                                           'Read only: curves provisional, check LCD. Writing blocked.') if profile == 'legacy' else
                                    self.t('Tuntematon käyräprofiili; kirjoitus estetty.', 'Unknown curve profile; writing blocked.'))
        elif profile == 'modern':
            experimental=firmware_version(self.snapshot)!='2.15'
            if any(plot.curve.mode!=0 for plot in self.plots.values()):
                self.validation.setText(self.t('Kirjoitus vaatii 5-pistetilan molemmille piireille. Vaihda tyyppi tarvittaessa säätimestä.',
                                               'Writing requires five-point mode for both circuits. Change mode on the controller if needed.'))
            elif self.drafts:
                try:
                    # One circuit per transaction; the other is left untouched.
                    if len(self.drafts)!=1:
                        raise ValueError('One heating circuit per transaction')
                    pid,curve=next(iter(self.drafts.items()))
                    self.approved=curve_draft_preview(self.snapshot,pid,curve.active,experimental_firmware=experimental)
                    if self.sim is None and self.approved.steps and not draft_allowed(self.mode,self.approved):
                        self.approved=None
                        raise ValueError('Write not authorized for selected connection mode')
                    self.validation.setText(self.t('Luonnos validoitu. Vihreä: alkuperäinen, oranssi: luonnos.',
                                                   'Draft validated. Green: original; orange: draft.'))
                except (ValueError,ArithmeticError,OverflowError) as exc:
                    self.validation.setText(str(exc))
            else:
                self.validation.setText(self.t('5-pistekäyrät: 15–70 °C, laskeva tai vaakasuora.',
                                               'Five-point curves: 15–70 °C, non-increasing.'))
            if experimental:
                self.validation.setText(self.validation.text()+'\n'+self.t(
                    'Firmware '+firmware_version(self.snapshot)+': kokeellinen kirjoitus, vain yksi käyräkoordinaatti kerrallaan.',
                    'Firmware '+firmware_version(self.snapshot)+': experimental write, one curve coordinate at a time.'))
        if self.snapshot is not None:
            warning = firmware_warning(firmware_version(self.snapshot), self.fi)
            if warning:
                self.validation.setText(self.validation.text()+'\n'+warning)
        self.controls()

    def discard(self):
        if self.worker is None:
            self.drafts.clear()
            self.refresh()

    def confirm_discard(self):
        return not self.drafts or QMessageBox.question(self,self.windowTitle(),
            self.t('Hylätäänkö kirjoittamaton luonnos?','Discard unwritten draft?'),
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes

    def set_snapshot(self,result):
        self.snapshot=result
        self.drafts.clear()
        self.refresh()

    def capture(self):
        if self.worker is not None or not self.confirm_discard():
            return
        self.set_snapshot(None)
        self.start(CurveWorker(self.port,self.directory/(uuid4().hex+'-preview.json'),
                              self,sim=self.sim),self.capture_done)

    def start(self,worker,callback):
        self.worker=worker
        self.controls()
        worker.phase.connect(self.show_phase)
        worker.progress.connect(self.show_progress)
        worker.outcome.connect(callback)
        worker.finished.connect(self.finished_worker)
        worker.start()

    def show_phase(self,phase,pid):
        labels={
            'initial_capture':('Luetaan asetuksia','Reading settings'),
            'check':('Tarkistetaan nykytila','Checking current state'),
            'backup':('Turvavarmuuskopio','Safety backup'),
            'check_step':('Tarkistetaan lohko','Checking block'),
            'write':('Kirjoitetaan','Writing'),
            'settle':('Odotetaan säätimen päivitystä','Waiting for controller'),
            'readback':('Luetaan takaisin','Reading back'),
            'verified':('Varmennettu','Verified'),
            'not_applied':('Ei muuttunut','Not applied'),
            'final_check':('Tarkistetaan lopputila','Checking final state'),
            'final_capture':('Luetaan lopulliset asetukset','Reading final settings')}
        self.status.setText(self.t(*labels.get(phase,(phase,phase)))+(f' · ID {pid}' if pid else ''))

    def show_progress(self,count,total):
        self.status.setText(self.t('Luetaan asetuksia','Reading settings')+f' · {count}/{total}')

    def capture_done(self,result,detail):
        try:
            self.set_snapshot(result)
        except (ValueError,KeyError,TypeError) as exc:
            self.set_snapshot(None)
            result=None
            detail=str(exc)
        self.status.setText(self.t('Luettu: ','Read: ') + detail if result is not None else
                            self.t('Luku epäonnistui: ','Read failed: ')+detail)

    def edit(self,pid):
        if self.worker is not None or self.snapshot is None:
            return
        original=self.plots[pid].curve
        if original is None:
            return
        writable=(self.mode != PRODUCTION or production_profile(self.snapshot)) and all(
            plot.curve is not None and plot.curve.mode==0 and not plot.curve.provisional for plot in self.plots.values())
        if self.drafts and pid not in self.drafts:
            if not self.confirm_discard():
                return
            self.discard()
        dialog=CurveEditor(original,None,self.fi,self,writable=writable)
        if pid in self.drafts:
            for (a,b),(x,y) in zip(dialog.fields,self.drafts[pid].active):
                a.setValue(x)
                b.setValue(y)
        if dialog.exec()==QDialog.DialogCode.Accepted and writable:
            points=dialog.points()
            self.drafts={pid:type(original)(original.mode,points)}
            self.refresh()
        dialog.deleteLater()

    def commit(self):
        if self.worker is not None or self.approved is None or not self.approved.steps:
            return
        approved=self.approved
        lines=[]
        for key,old,new in approved.changes:
            label=PARAMETERS[key]['label']['fi' if self.fi else 'en'] or key
            circuit='L1' if key.startswith('l1_') else 'L2'
            lines.append(f'{circuit} · {label}: {old} → {new} °C')
        prompt='\n'.join(lines)+'\n'
        if self.sim is None:
            if not draft_allowed(self.mode,approved):
                return
            lines.append(f'EH-203 {firmware_version(self.snapshot)} | {approved.identity.hex()}')
            confirmation=confirm_write(self,approved,lines,'fi' if self.fi else 'en',mode=self.mode)
            if confirmation is None:
                return
        else:
            if QMessageBox.question(self,self.windowTitle(),prompt+self.t(
                    'Kirjoitetaanko simulaattoriin?','Write to simulator?'),
                    QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:
                return
            confirmation='BENCH'
        snapshot=self.snapshot
        self.set_snapshot(None)
        token=uuid4().hex
        self.start(CurveWorker(self.port,self.directory/(token+'-before.json'),self,
            snapshot,approved,self.directory/(token+'-journal.json'),confirmation,
            sim=self.sim,mode=self.mode),self.write_done)

    def write_done(self,result,detail):
        worker = self.worker
        def report_incident():
            show_incident(self, 'curve_write', self.status.text(),
                          snapshot=getattr(worker, 'snapshot', None),
                          journal_path=getattr(worker, 'journal', None),
                          safety_path=getattr(worker, 'path', None),
                          simulated=self.sim is not None, fi=self.fi)
        self.capture_done(result,detail)
        if result is None:
            self.status.setText(self.t('Keskeytetty. Lue nykytila ja tarkista journalointi ennen uutta kirjoitusta. ',
                                      'Interrupted. Read current state and inspect journal before another write. ')+detail)
            report_incident()
            return
        incident = False
        try:
            journal=load(self.worker.journal)
            if journal.get('status')=='not_applied':
                incident = True
                msg=self.t('Muutos ei onnistunut. Todellinen tila luettu. Muuta tarvittaessa säätimestä.',
                           'Change not applied. Actual state read. Change manually on controller if needed.')
            elif journal.get('status')=='complete':
                msg=self.t('Takaisinluku varmennettu. Pysyvyys vaatii uudelleenkäynnistyksen.',
                           'Readback verified. Persistence requires restart verification.')
            else:
                msg=self.t('Tarkista journalointi.','Inspect journal.')
        except (OSError,ValueError,KeyError,TypeError):
            msg=self.t('Nykytila luettu; tarkista journalointi.','Current state read; inspect journal.')
        self.status.setText(msg+' '+detail)
        if incident:
            report_incident()

    def finished_worker(self):
        self.worker.deleteLater()
        self.worker=None
        self.controls()

    def reject(self):
        if self.worker is None and self.confirm_discard():
            super().reject()

    def closeEvent(self,event):
        if self.worker is not None or not self.confirm_discard():
            event.ignore()
        else:
            event.accept()
