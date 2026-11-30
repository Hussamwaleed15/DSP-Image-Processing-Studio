"""Matplotlib-only views for already calculated histogram counts."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np


def _validated_counts(counts: np.ndarray, *, label: str) -> np.ndarray:
    if not isinstance(counts, np.ndarray):
        raise TypeError(f"{label} histogram counts must be a NumPy array.")
    if counts.shape != (256,):
        raise ValueError(f"{label} histogram counts must contain 256 bins.")
    if counts.dtype.kind not in "iu":
        raise TypeError(f"{label} histogram counts must use an integer dtype.")
    if np.any(counts < 0):
        raise ValueError(f"{label} histogram counts cannot be negative.")
    return counts


def plot_histogram(counts: np.ndarray, *, title: str = "Image Histogram"):
    """Plot 256 precomputed bins without calculating histogram data."""
    values = _validated_counts(counts, label="Image")
    figure, axis = plt.subplots()
    axis.bar(np.arange(256), values, width=1.0, color="black")
    axis.set_xlim(0, 255)
    axis.set_xlabel("Pixel Intensity")
    axis.set_ylabel("Pixel Count")
    axis.set_title(title)
    figure.tight_layout()
    return figure, axis


def compare_histograms(original_counts: np.ndarray, processed_counts: np.ndarray):
    """Show original and processed precomputed counts on separate axes."""
    original = _validated_counts(original_counts, label="Original")
    processed = _validated_counts(processed_counts, label="Processed")
    figure, axes = plt.subplots(1, 2, sharey=True)
    for axis, counts, title in zip(axes, (original, processed), ("Original", "Processed")):
        axis.bar(np.arange(256), counts, width=1.0, color="black")
        axis.set_xlim(0, 255)
        axis.set_xlabel("Pixel Intensity")
        axis.set_title(title)
    axes[0].set_ylabel("Pixel Count")
    figure.tight_layout()
    return figure, axes
