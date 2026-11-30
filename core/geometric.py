"""From-scratch inverse-mapped geometric transformations for Phase 8."""

from __future__ import annotations

import math
from numbers import Integral, Real

import numpy as np

from core.image_manager import to_uint8, validate_image_array
from core.spatial_filters import gaussian_blur


def _real(value, label):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        raise TypeError(f"{label} must be a finite real number.")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite.")
    return result


def _interpolation(value):
    if value not in {"nearest", "bilinear"}:
        raise ValueError("Interpolation must be 'nearest' or 'bilinear'.")
    return value


def _fill(image, value):
    if image.ndim == 2:
        values = [value]
    else:
        values = list(value) if isinstance(value, (tuple, list)) else [value] * 3
        if len(values) != 3:
            raise ValueError("RGB fill must contain exactly three values.")
    converted = []
    for item in values:
        number = _real(item, "Fill value")
        if number < 0 or number > 255:
            raise ValueError("Fill values must lie between 0 and 255.")
        converted.append(number)
    return np.array(converted[0] if image.ndim == 2 else converted, dtype=np.float64)


def _sample(image, y, x, interpolation, fill):
    height, width = image.shape[:2]
    if interpolation == "nearest":
        iy, ix = math.floor(y + 0.5), math.floor(x + 0.5)
        if 0 <= iy < height and 0 <= ix < width:
            return image[iy, ix].astype(np.float64) if image.ndim == 3 else float(image[iy, ix])
        return fill
    y0, x0 = math.floor(y), math.floor(x)
    fy, fx = y - y0, x - x0
    total = np.zeros(3, dtype=np.float64) if image.ndim == 3 else 0.0
    for iy, wy in ((y0, 1.0 - fy), (y0 + 1, fy)):
        for ix, wx in ((x0, 1.0 - fx), (x0 + 1, fx)):
            sample = image[iy, ix] if 0 <= iy < height and 0 <= ix < width else fill
            total = total + np.asarray(sample, dtype=np.float64) * wy * wx
    return total


def _render(image, output_shape, inverse, interpolation, fill):
    channels = () if image.ndim == 2 else (3,)
    result = np.zeros(tuple(output_shape) + channels, dtype=np.float64)
    for y in range(output_shape[0]):
        for x in range(output_shape[1]):
            source_x, source_y = inverse(float(x), float(y))
            result[y, x] = _sample(image, source_y, source_x, interpolation, fill)
    return to_uint8(result)


def translate(image, tx, ty, *, interpolation="nearest", fill=0):
    """Translate on the original canvas; positive x/y move right/down."""
    validate_image_array(image); method = _interpolation(interpolation)
    dx, dy = _real(tx, "Horizontal translation"), _real(ty, "Vertical translation")
    background = _fill(image, fill)
    return _render(image, image.shape[:2], lambda x, y: (x - dx, y - dy), method, background)


def scale(image, sx, sy=None, *, interpolation="nearest", antialias=False, fill=0):
    """Scale with pixel-center inverse mapping and half-up output dimensions."""
    validate_image_array(image); method = _interpolation(interpolation)
    scale_x = _real(sx, "Horizontal scale")
    scale_y = scale_x if sy is None else _real(sy, "Vertical scale")
    if scale_x <= 0 or scale_y <= 0:
        raise ValueError("Scale factors must be positive.")
    if not isinstance(antialias, (bool, np.bool_)):
        raise TypeError("Antialias must be boolean.")
    source = image
    if antialias and (scale_x < 1.0 or scale_y < 1.0):
        minimum = min(scale_x, scale_y)
        sigma = max(0.5, 0.5 / minimum)
        size = min(15, max(3, int(math.ceil(6.0 * sigma)) | 1))
        source = gaussian_blur(image, size=size, sigma=sigma)
    height = max(1, math.floor(image.shape[0] * scale_y + 0.5))
    width = max(1, math.floor(image.shape[1] * scale_x + 0.5))
    background = _fill(image, fill)
    return _render(source, (height, width),
                   lambda x, y: ((x + 0.5) / scale_x - 0.5, (y + 0.5) / scale_y - 0.5),
                   method, background)


def rotate(image, angle, *, interpolation="nearest", canvas="same", fill=0):
    """Rotate counter-clockwise visually in image coordinates about pixel centers."""
    validate_image_array(image); method = _interpolation(interpolation)
    degrees = _real(angle, "Angle")
    if canvas not in {"same", "fit"}:
        raise ValueError("Canvas must be 'same' or 'fit'.")
    normalized = degrees % 360.0
    quadrant = round(normalized / 90.0)
    if abs(normalized - quadrant * 90.0) < 1e-12:
        radians = quadrant * math.pi / 2.0
        cosine, sine = round(math.cos(radians)), round(math.sin(radians))
    else:
        radians = math.radians(degrees); cosine, sine = math.cos(radians), math.sin(radians)
    height, width = image.shape[:2]
    source_cx, source_cy = (width - 1) / 2.0, (height - 1) / 2.0
    if canvas == "fit":
        output_width = max(1, math.ceil(abs(width * cosine) + abs(height * sine) - 1e-12))
        output_height = max(1, math.ceil(abs(height * cosine) + abs(width * sine) - 1e-12))
    else:
        output_height, output_width = height, width
    output_cx, output_cy = (output_width - 1) / 2.0, (output_height - 1) / 2.0
    def inverse(x, y):
        dx, dy = x - output_cx, y - output_cy
        return source_cx + cosine * dx - sine * dy, source_cy + sine * dx + cosine * dy
    return _render(image, (output_height, output_width), inverse, method, _fill(image, fill))
