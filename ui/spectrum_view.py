"""Matplotlib-only display for a precomputed two-dimensional spectrum image."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np


def plot_spectrum(display: np.ndarray, *, title: str = "Magnitude Spectrum"):
    """Draw an already calculated 2D finite real display array."""
    if not isinstance(display, np.ndarray):
        raise TypeError("Spectrum display must be a NumPy array.")
    if display.ndim != 2 or display.shape[0] == 0 or display.shape[1] == 0:
        raise ValueError("Spectrum display must be a nonempty two-dimensional array.")
    if display.dtype.kind not in "iuf" or display.dtype.kind == "b":
        raise TypeError("Spectrum display must contain real numeric values.")
    if not np.all(np.isfinite(display)):
        raise ValueError("Spectrum display cannot contain NaN or infinity.")

    figure, axis = plt.subplots()
    image = axis.imshow(display, cmap="gray", origin="upper")
    axis.set_xlabel("Horizontal Frequency Index")
    axis.set_ylabel("Vertical Frequency Index")
    axis.set_title(title)
    figure.colorbar(image, ax=axis, label="log(1 + magnitude)")
    figure.tight_layout()
    return figure, axis
