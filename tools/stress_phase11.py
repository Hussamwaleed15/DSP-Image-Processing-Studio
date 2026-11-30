"""Controlled actual-Tk repeated-use evidence for Phase 11."""
import gc, json, sys, tempfile, tkinter as tk, tracemalloc
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

root_dir=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(root_dir))
from ui.main_window import StudioApplication

def select(panel,key):
    for i,s in enumerate(panel.specs):
        if s.key==key: panel.selector.current(i); panel._switch(); return
    raise AssertionError(key)

out=root_dir/'artifacts'/'phase11'; out.mkdir(parents=True,exist_ok=True)
gray=np.arange(64,dtype=np.uint8).reshape(8,8)*4
rgb=np.dstack((gray,np.flipud(gray),np.fliplr(gray)))
source=out/'stress-source.png'; Image.fromarray(rgb).save(source)

class Dialogs:
    open_path=str(source); save_path=''
    @classmethod
    def askopenfilename(cls,**_): return cls.open_path
    @classmethod
    def asksaveasfilename(cls,**_): return cls.save_path
class Messages:
    errors=[]
    @classmethod
    def showerror(cls,*args,**_): cls.errors.append(str(args))

tracemalloc.start(); before=tracemalloc.get_traced_memory(); figures_before=len(plt.get_fignums())
root=tk.Tk(); root.withdraw(); app=StudioApplication(root,dialogs=Dialogs,messages=Messages); app.open_image()
point,histogram,frequency=app.operation_panels[0],app.operation_panels[2],app.operation_panels[3]
select(point,'negative')
for _ in range(100): assert point.submit() is not None
for _ in range(10): app.undo()
for _ in range(20): app.reset(); app.undo()
for _ in range(50):
    app.state._original=gray.copy(); app.state._current=gray.copy(); app.original_view.show(gray); app.processed_view.show(gray)
    select(histogram,'histogram'); assert histogram.submit() is not None
    select(frequency,'spectrum');
    assert frequency.submit() is not None
for i in range(50): root.geometry(f"{900+i%10*10}x{600+i%7*10}"); root.update_idletasks()
with tempfile.TemporaryDirectory(dir=out) as td:
    for i in range(25): Dialogs.save_path=str(Path(td)/f'save-{i}.png'); app.save_as()
    temp_debris=[p.name for p in Path(td).glob('.*')]
history_length=app.state.history_length; figures_during=len(plt.get_fignums()); app.close(); gc.collect()
after=tracemalloc.get_traced_memory(); tracemalloc.stop(); figures_after=len(plt.get_fignums())

for _ in range(20):
    r=tk.Tk(); r.withdraw(); a=StudioApplication(r); a.close()

result={'operation_callbacks':100,'undo':10,'reset_undo_cycles':20,'histogram_updates':50,'spectrum_updates':50,
        'window_resizes':50,'atomic_saves':25,'startup_shutdown_cycles':20,'history_limit_observed':history_length,
        'temporary_debris':temp_debris,'dialog_errors':Messages.errors,'figures_before':figures_before,
        'figures_during':figures_during,'figures_after_close':figures_after,
        'python_tracemalloc_before':before,'python_tracemalloc_after_gc':after,
        'limitations':'Successful bounded run is not proof that no memory leak exists; tracemalloc excludes native/Tk allocations.'}
(out/'TASK-012_STRESS_RAW.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
