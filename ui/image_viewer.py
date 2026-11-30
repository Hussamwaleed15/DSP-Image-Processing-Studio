"""Aspect-preserving, display-only Tk image preview widgets."""

from __future__ import annotations

from tkinter import ttk

import numpy as np
from PIL import Image, ImageTk

from core.image_manager import validate_image_array


def preview_size(image_shape, available_width: int, available_height: int) -> tuple[int, int]:
    height, width = image_shape[:2]
    if height <= 0 or width <= 0:
        raise ValueError("Image dimensions must be positive.")
    if available_width <= 0 or available_height <= 0:
        raise ValueError("Preview dimensions must be positive.")
    factor = min(1.0, available_width / width, available_height / height)
    return max(1, round(width * factor)), max(1, round(height * factor))


def make_preview_image(image: np.ndarray, width: int, height: int) -> Image.Image:
    validate_image_array(image)
    target = preview_size(image.shape, width, height)
    mode = "L" if image.ndim == 2 else "RGB"
    display = Image.fromarray(image.copy(), mode=mode)
    if display.size != target:
        display = display.resize(target, resample=Image.Resampling.BILINEAR)
    return display


class ImageViewer(ttk.LabelFrame):
    def __init__(self, parent, title: str, *, empty_text: str = "No image loaded"):
        super().__init__(parent, text=title, padding=8)
        self.empty_text = empty_text
        self._canonical: np.ndarray | None = None
        self._photo = None
        self.label = ttk.Label(self, text=empty_text, anchor="center")
        self.label.pack(fill="both", expand=True)
        self.label.bind("<Configure>", self._on_resize)

    @property
    def has_image(self) -> bool:
        return self._canonical is not None

    def clear(self) -> None:
        self._canonical = None
        self._photo = None
        self.label.configure(image="", text=self.empty_text)

    def show(self, image: np.ndarray) -> None:
        validate_image_array(image)
        self._canonical = image.copy()
        self._refresh()

    def _on_resize(self, _event=None) -> None:
        if self._canonical is not None:
            self.after_idle(self._refresh)

    def _refresh(self) -> None:
        if self._canonical is None or not self.winfo_exists():
            return
        preview = make_preview_image(self._canonical, max(1, self.label.winfo_width() - 8), max(1, self.label.winfo_height() - 8))
        self._photo = ImageTk.PhotoImage(preview, master=self)
        self.label.configure(image=self._photo, text="")
