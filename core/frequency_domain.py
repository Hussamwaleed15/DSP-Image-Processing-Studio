"""Educational direct DFT/IDFT fundamentals without FFT or filters."""

from __future__ import annotations

import cmath
import math

import numpy as np

from core.image_manager import validate_image_array


MAX_1D_LENGTH = 64
MAX_IMAGE_DIMENSION = 32


def _validate_signal(signal: np.ndarray, *, label: str) -> np.ndarray:
    if not isinstance(signal, np.ndarray):
        raise TypeError(f"{label} must be a NumPy array.")
    if signal.ndim != 1:
        raise ValueError(f"{label} must be one-dimensional.")
    if signal.size == 0:
        raise ValueError(f"{label} cannot be empty.")
    if signal.dtype.kind not in "iufc" or signal.dtype.kind == "b":
        raise TypeError(f"{label} must contain real or complex numeric values.")
    if not np.all(np.isfinite(signal)):
        raise ValueError(f"{label} cannot contain NaN or infinity.")
    if signal.size > MAX_1D_LENGTH:
        raise ValueError(
            f"{label} length exceeds the educational limit of {MAX_1D_LENGTH}."
        )
    return signal


def _validate_spectrum(spectrum: np.ndarray) -> np.ndarray:
    if not isinstance(spectrum, np.ndarray):
        raise TypeError("Spectrum must be a NumPy array.")
    if spectrum.ndim != 2:
        raise ValueError("Spectrum must be a two-dimensional array.")
    if spectrum.shape[0] == 0 or spectrum.shape[1] == 0:
        raise ValueError("Spectrum dimensions must be positive.")
    if spectrum.dtype.kind not in "iufc" or spectrum.dtype.kind == "b":
        raise TypeError("Spectrum must contain real or complex numeric values.")
    if not np.all(np.isfinite(spectrum)):
        raise ValueError("Spectrum cannot contain NaN or infinity.")
    if max(spectrum.shape) > MAX_IMAGE_DIMENSION:
        raise ValueError(
            "Spectrum dimensions exceed the educational limit of "
            f"{MAX_IMAGE_DIMENSION}x{MAX_IMAGE_DIMENSION}."
        )
    return spectrum


def direct_dft(signal: np.ndarray) -> np.ndarray:
    """Return the direct one-dimensional DFT using its defining sum."""
    values = _validate_signal(signal, label="Signal")
    length = values.size
    result = np.zeros(length, dtype=np.complex128)
    for frequency in range(length):
        total = 0.0 + 0.0j
        for sample in range(length):
            angle = -2.0 * math.pi * frequency * sample / length
            total += complex(values[sample]) * cmath.exp(1j * angle)
        result[frequency] = total
    return result


def direct_idft(spectrum: np.ndarray) -> np.ndarray:
    """Return the direct one-dimensional IDFT with 1/N normalization."""
    values = _validate_signal(spectrum, label="Spectrum")
    length = values.size
    result = np.zeros(length, dtype=np.complex128)
    for sample in range(length):
        total = 0.0 + 0.0j
        for frequency in range(length):
            angle = 2.0 * math.pi * frequency * sample / length
            total += complex(values[frequency]) * cmath.exp(1j * angle)
        result[sample] = total / length
    return result


def dft2(image: np.ndarray) -> np.ndarray:
    """Apply the direct DFT to rows and then columns of a grayscale image."""
    validate_image_array(image)
    if image.ndim != 2:
        raise ValueError("The Phase 6 DFT requires a grayscale (H, W) image.")
    if max(image.shape) > MAX_IMAGE_DIMENSION:
        raise ValueError(
            "Image dimensions exceed the educational direct-DFT limit of "
            f"{MAX_IMAGE_DIMENSION}x{MAX_IMAGE_DIMENSION}."
        )

    height, width = image.shape
    row_transformed = np.zeros((height, width), dtype=np.complex128)
    for row in range(height):
        row_transformed[row, :] = direct_dft(image[row, :])

    result = np.zeros((height, width), dtype=np.complex128)
    for column in range(width):
        result[:, column] = direct_dft(row_transformed[:, column])
    return result


def idft2(spectrum: np.ndarray) -> np.ndarray:
    """Apply the direct IDFT to rows and then columns of a 2D spectrum."""
    values = _validate_spectrum(spectrum)
    height, width = values.shape
    row_inverted = np.zeros((height, width), dtype=np.complex128)
    for row in range(height):
        row_inverted[row, :] = direct_idft(values[row, :])

    result = np.zeros((height, width), dtype=np.complex128)
    for column in range(width):
        result[:, column] = direct_idft(row_inverted[:, column])
    return result


def magnitude_spectrum(spectrum: np.ndarray, *, centered: bool = True) -> np.ndarray:
    """Return log(1+|F|), optionally shifted so DC is at the display center."""
    values = _validate_spectrum(spectrum)
    height, width = values.shape
    display = np.zeros((height, width), dtype=np.float64)
    row_shift = height // 2 if centered else 0
    column_shift = width // 2 if centered else 0
    for row in range(height):
        for column in range(width):
            target_row = (row + row_shift) % height
            target_column = (column + column_shift) % width
            display[target_row, target_column] = math.log1p(abs(values[row, column]))
    return display


def reconstruct_uint8(spectrum: np.ndarray, *, tolerance: float = 1e-9) -> np.ndarray:
    """Invert a spectrum and convert a near-real result to displayable uint8."""
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)):
        raise TypeError("Tolerance must be a positive finite real number.")
    if not math.isfinite(float(tolerance)) or tolerance <= 0:
        raise ValueError("Tolerance must be a positive finite real number.")
    reconstructed = idft2(spectrum)
    imaginary_residual = float(np.max(np.abs(reconstructed.imag)))
    scale = max(1.0, float(np.max(np.abs(reconstructed.real))))
    if imaginary_residual > float(tolerance) * scale:
        raise ValueError("Inverse result has a material imaginary residual.")

    result = np.zeros(reconstructed.shape, dtype=np.uint8)
    for row in range(reconstructed.shape[0]):
        for column in range(reconstructed.shape[1]):
            value = float(reconstructed[row, column].real)
            value = min(255.0, max(0.0, value))
            result[row, column] = np.uint8(math.floor(value + 0.5))
    return result


def _validate_frequency_shape(shape: tuple[int, int]) -> tuple[int, int]:
    if not isinstance(shape, tuple) or len(shape) != 2:
        raise TypeError("Shape must be a (height, width) tuple.")
    if any(isinstance(value, bool) or not isinstance(value, int) for value in shape):
        raise TypeError("Shape dimensions must be integers.")
    height, width = shape
    if height <= 0 or width <= 0:
        raise ValueError("Shape dimensions must be positive.")
    if max(shape) > MAX_IMAGE_DIMENSION:
        raise ValueError(
            "Mask dimensions exceed the educational limit of "
            f"{MAX_IMAGE_DIMENSION}x{MAX_IMAGE_DIMENSION}."
        )
    return height, width


def _validate_cutoff(shape: tuple[int, int], cutoff: float) -> float:
    height, width = _validate_frequency_shape(shape)
    if isinstance(cutoff, bool) or not isinstance(cutoff, (int, float)):
        raise TypeError("Cutoff must be a finite real number.")
    cutoff_value = float(cutoff)
    if not math.isfinite(cutoff_value):
        raise ValueError("Cutoff must be finite.")
    maximum = math.hypot(height // 2, width // 2)
    if cutoff_value < 0.0 or cutoff_value > maximum:
        raise ValueError(f"Cutoff must be between 0 and {maximum}.")
    return cutoff_value


def ideal_low_pass_mask(shape: tuple[int, int], cutoff: float) -> np.ndarray:
    """Return a centered circular ideal low-pass mask, inclusive at cutoff."""
    height, width = _validate_frequency_shape(shape)
    cutoff_value = _validate_cutoff(shape, cutoff)
    center_row = height // 2
    center_column = width // 2
    mask = np.zeros((height, width), dtype=np.float64)
    for row in range(height):
        for column in range(width):
            distance = math.hypot(row - center_row, column - center_column)
            if distance <= cutoff_value:
                mask[row, column] = 1.0
    return mask


def ideal_high_pass_mask(shape: tuple[int, int], cutoff: float) -> np.ndarray:
    """Return the exact complement of the inclusive centered low-pass mask."""
    return 1.0 - ideal_low_pass_mask(shape, cutoff)


def apply_centered_mask(spectrum: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Multiply an unshifted DFT by a centered display-layout frequency mask."""
    values = _validate_spectrum(spectrum)
    if not isinstance(mask, np.ndarray):
        raise TypeError("Mask must be a NumPy array.")
    if mask.ndim != 2 or mask.shape != values.shape:
        raise ValueError("Mask shape must match the two-dimensional spectrum.")
    if mask.dtype.kind not in "iuf" or mask.dtype.kind == "b":
        raise TypeError("Mask must contain real numeric values.")
    if not np.all(np.isfinite(mask)):
        raise ValueError("Mask cannot contain NaN or infinity.")
    if np.any(mask < 0.0) or np.any(mask > 1.0):
        raise ValueError("Mask values must lie in the closed interval [0, 1].")

    height, width = values.shape
    result = np.zeros(values.shape, dtype=np.complex128)
    row_shift = height // 2
    column_shift = width // 2
    for row in range(height):
        for column in range(width):
            mask_row = (row + row_shift) % height
            mask_column = (column + column_shift) % width
            result[row, column] = values[row, column] * float(
                mask[mask_row, mask_column]
            )
    return result


def frequency_filter(
    image: np.ndarray, cutoff: float, *, mode: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return spectrum, centered mask, filtered spectrum, and complex inverse."""
    if mode not in {"low-pass", "high-pass"}:
        raise ValueError("Mode must be 'low-pass' or 'high-pass'.")
    spectrum = dft2(image)
    if mode == "low-pass":
        mask = ideal_low_pass_mask(image.shape, cutoff)
    else:
        mask = ideal_high_pass_mask(image.shape, cutoff)
    filtered = apply_centered_mask(spectrum, mask)
    reconstructed = idft2(filtered)
    return spectrum, mask, filtered, reconstructed


def reconstructed_real(
    spectrum: np.ndarray, *, tolerance: float = 1e-9
) -> np.ndarray:
    """Return a near-real inverse as signed float64 without clipping information."""
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)):
        raise TypeError("Tolerance must be a positive finite real number.")
    if not math.isfinite(float(tolerance)) or tolerance <= 0:
        raise ValueError("Tolerance must be a positive finite real number.")
    reconstructed = idft2(spectrum)
    residual = float(np.max(np.abs(reconstructed.imag)))
    scale = max(1.0, float(np.max(np.abs(reconstructed.real))))
    if residual > float(tolerance) * scale:
        raise ValueError("Inverse result has a material imaginary residual.")
    return reconstructed.real.astype(np.float64, copy=True)


def signed_frequency_display(values: np.ndarray) -> np.ndarray:
    """Map signed real filter output to uint8 with mathematical zero at 128."""
    if not isinstance(values, np.ndarray):
        raise TypeError("Values must be a NumPy array.")
    if values.ndim != 2 or 0 in values.shape:
        raise ValueError("Values must be a nonempty two-dimensional array.")
    if values.dtype.kind not in "iuf" or values.dtype.kind == "b":
        raise TypeError("Values must contain real numeric samples.")
    if not np.all(np.isfinite(values)):
        raise ValueError("Values cannot contain NaN or infinity.")
    maximum = float(np.max(np.abs(values)))
    if maximum == 0.0:
        return np.full(values.shape, 128, dtype=np.uint8)
    display = np.zeros(values.shape, dtype=np.uint8)
    for row in range(values.shape[0]):
        for column in range(values.shape[1]):
            mapped = 128.0 + 127.0 * float(values[row, column]) / maximum
            mapped = min(255.0, max(0.0, mapped))
            display[row, column] = np.uint8(math.floor(mapped + 0.5))
    return display
