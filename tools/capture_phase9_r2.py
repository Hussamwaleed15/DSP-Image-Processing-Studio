"""Capture unobstructed actual Tk evidence for TASK-010-R2."""
from pathlib import Path
import math
import tkinter as tk

import numpy as np
from PIL import ImageGrab

from ui.main_window import StudioApplication


out = Path(__file__).resolve().parents[1] / "artifacts" / "phase9_r2"
out.mkdir(parents=True, exist_ok=True)
root = tk.Tk()
app = StudioApplication(root)
root.geometry("1180x720+20+20")
root.attributes("-topmost", True)
image = np.arange(80, dtype=np.uint8).reshape(8, 10)
app.state._original = image.copy()
app.state._current = image.copy()
app.original_view.show(image)
app.processed_view.show(image)
app._update_actions()


def shot(name):
    root.update()
    root.lift()
    root.update()
    x, y = root.winfo_rootx(), root.winfo_rooty()
    w, h = root.winfo_width(), root.winfo_height()
    ImageGrab.grab((x, y, x + w, y + h)).save(out / name)


app.notebook.select(1)
spatial = app.operation_panels[1]
spatial.selector.current(0)
spatial._switch()
spatial.fields["size"].value.set("1")
spatial.submit()
shot("TASK-010-R2_kernel-size-1-valid.png")

app.notebook.select(3)
frequency = app.operation_panels[3]
frequency.selector.current(1)
frequency._switch()
frequency.fields["cutoff"].value.set("999999")
frequency.submit()
shot("TASK-010-R2_cutoff-context-error.png")

maximum = math.hypot(8 // 2, 10 // 2)
frequency.fields["cutoff"].value.set(repr(maximum))
frequency.submit()
shot("TASK-010-R2_cutoff-maximum-valid.png")

root.attributes("-topmost", False)
app.close()
print(f"captured={len(list(out.glob('*.png')))} directory={out}")
