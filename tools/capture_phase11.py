"""Capture unobstructed Phase 11 atomic-save and recovery evidence."""
from pathlib import Path
import sys, tkinter as tk
import numpy as np
from PIL import Image, ImageGrab
root_dir=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(root_dir))
from ui.main_window import StudioApplication
out=root_dir/'artifacts'/'phase11'; out.mkdir(parents=True,exist_ok=True)
source=out/'capture-source.png'; saved=out/'capture-atomic-save.png'
Image.fromarray(np.arange(4096,dtype=np.uint8).reshape(64,64)).save(source)
class Dialogs:
    open_path=str(source); save_path=str(saved)
    @classmethod
    def askopenfilename(cls,**_): return cls.open_path
    @classmethod
    def asksaveasfilename(cls,**_): return cls.save_path
class Messages:
    @classmethod
    def showerror(cls,*_,**__): pass
root=tk.Tk(); app=StudioApplication(root,dialogs=Dialogs,messages=Messages); root.geometry('1180x720+20+20'); root.attributes('-topmost',True)
def shot(name):
    root.update(); root.lift(); root.update(); x,y=root.winfo_rootx(),root.winfo_rooty(); w,h=root.winfo_width(),root.winfo_height(); ImageGrab.grab((x,y,x+w,y+h)).save(out/name)
app.open_image(); app.save_as(); shot('TASK-012-atomic-save-success.png')
Dialogs.save_path=str(source); app.save_as(); shot('TASK-012-source-protection-recovery.png')
root.attributes('-topmost',False); app.close(); print('screenshots=2 atomic_saved='+str(saved.exists()))
