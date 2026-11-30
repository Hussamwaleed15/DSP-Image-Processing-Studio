"""From-scratch grayscale histogram processing for Phase 5."""

from __future__ import annotations

import numpy as np

from core.image_manager import validate_image_array


def _validate_grayscale(image: np.ndarray) -> None:
    """Require the canonical, nonempty Phase 5 grayscale image contract."""
    validate_image_array(image)
    if image.ndim != 2:
        raise ValueError("Phase 5 histogram processing requires a grayscale (H, W) image.")


def compute_histogram(image: np.ndarray) -> np.ndarray:
    """Return explicit counts h(k) for all uint8 intensities k=0..255."""
    _validate_grayscale(image)
    counts = np.zeros(256, dtype=np.int64)
    for row in image:
        for value in row:
            counts[int(value)] += 1
    return counts


def histogram_equalization(image: np.ndarray) -> np.ndarray:
    """Equalize grayscale intensities with explicit CDF-min normalization."""
    _validate_grayscale(image)
    counts = compute_histogram(image)

    occupied_levels = 0
    for count in counts:
        if count > 0:
            occupied_levels += 1
    if occupied_levels == 1:
        return image.copy()

    cdf = np.zeros(256, dtype=np.int64)
    running_count = 0
    cdf_min = 0
    for level in range(256):
        running_count += int(counts[level])
        cdf[level] = running_count
        if cdf_min == 0 and running_count > 0:
            cdf_min = running_count

    total = int(image.shape[0] * image.shape[1])
    denominator = total - cdf_min
    lookup = np.zeros(256, dtype=np.uint8)
    for level in range(256):
        mapped = 255.0 * (float(cdf[level]) - float(cdf_min)) / float(denominator)
        if mapped < 0.0:
            mapped = 0.0
        elif mapped > 255.0:
            mapped = 255.0
        lookup[level] = np.uint8(np.floor(mapped + 0.5))

    result = np.zeros(image.shape, dtype=np.uint8)
    for y in range(image.shape[0]):
        for x in range(image.shape[1]):
            result[y, x] = lookup[int(image[y, x])]
    return result


def contrast_stretching(image: np.ndarray) -> np.ndarray:
    """Stretch a nonconstant grayscale image from its extrema to 0..255."""
    _validate_grayscale(image)
    minimum = 255
    maximum = 0
    for row in image:
        for value in row:
            intensity = int(value)
            if intensity < minimum:
                minimum = intensity
            if intensity > maximum:
                maximum = intensity

    if minimum == maximum:
        return image.copy()

    result = np.zeros(image.shape, dtype=np.uint8)
    denominator = maximum - minimum
    for y in range(image.shape[0]):
        for x in range(image.shape[1]):
            numerator = 255 * (int(image[y, x]) - minimum)
            # Exact nonnegative rational half-up rounding avoids 127.5 becoming
            # 127.499999... in binary floating-point arithmetic.
            rounded = (2 * numerator + denominator) // (2 * denominator)
            result[y, x] = np.uint8(rounded)
    return result
