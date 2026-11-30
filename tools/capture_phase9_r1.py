"""Capture unobstructed actual Tk evidence for TASK-010-R1."""
from pathlib import Path
import tkinter as tk
import numpy as np
from PIL import ImageGrab
from ui.main_window import StudioApplication

out=Path(__file__).resolve().parents[1]/"artifacts"/"phase9_r1"; out.mkdir(parents=True,exist_ok=True)
root=tk.Tk(); app=StudioApplication(root); root.geometry("1180x720+20+20"); root.attributes("-topmost",True)
image=np.arange(2400,dtype=np.uint8).reshape(40,60); app.state._original=image.copy(); app.state._current=image.copy(); app.original_view.show(image); app.processed_view.show(np.dstack((image,image,image))); app._update_actions()
counts=np.zeros(256,dtype=np.int64); counts[32]=20; counts[128]=50; counts[220]=15
def shot(name):
 root.update(); root.lift(); root.update(); x=root.winfo_rootx(); y=root.winfo_rooty(); w=root.winfo_width(); h=root.winfo_height(); ImageGrab.grab((x,y,x+w,y+h)).save(out/name)
for i,name in enumerate(("point","spatial","histogram_controls","frequency","geometric")):
 app.notebook.select(i); shot(f"TASK-010-R1_{name}.png")
app.visualization.show_histogram(counts); shot("TASK-010-R1_histogram_panel.png")
app.visualization.show_spectrum(np.log1p(np.arange(300,dtype=float).reshape(15,20))); shot("TASK-010-R1_spectrum_panel.png")
app.notebook.select(0); panel=app.operation_panels[0]; panel.selector.current(0); panel._switch(); panel.fields["amount"].value.set("999"); panel.submit(); shot("TASK-010-R1_validation_error.png")
root.geometry("980x650+60+60"); shot("TASK-010-R1_resized.png")
root.attributes("-topmost",False); app.close(); print(f"captured={len(list(out.glob('*.png')))} directory={out}")
