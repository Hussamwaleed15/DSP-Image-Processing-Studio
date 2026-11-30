"""Independent expected-value tests for Member 1 point operations."""

import numpy as np
import pytest

from core.image_manager import ImageStateManager, save_image
from core.point_operations import (
    adjust_brightness,
    adjust_contrast,
    binary_threshold,
    gamma_correction,
    negative,
    rgb_to_grayscale,
)


GRAY = np.array([[0, 64, 128], [192, 240, 255]], dtype=np.uint8)
RGB = np.array([[[0, 10, 20], [100, 150, 200]], [[255, 128, 0], [30, 60, 90]]], dtype=np.uint8)


@pytest.mark.parametrize("amount,expected", [
    (20, [[20, 84, 148], [212, 255, 255]]),
    (0, [[0, 64, 128], [192, 240, 255]]),
    (-70, [[0, 0, 58], [122, 170, 185]]),
])
def test_brightness_grayscale_positive_zero_negative(amount, expected):
    assert adjust_brightness(GRAY, amount).tolist() == expected


def test_brightness_rgb_and_single_pixel_clipping():
    pixel = np.array([[[250, 5, 128]]], dtype=np.uint8)
    assert adjust_brightness(pixel, np.int64(10)).tolist() == [[[255, 15, 138]]]
    assert adjust_brightness(RGB, -20)[0, 0].tolist() == [0, 0, 0]


def test_numpy_real_scalar_parameters_are_accepted():
    sample = np.array([[64]], dtype=np.uint8)
    assert adjust_brightness(sample, np.float32(0.5)).item() == 65
    assert adjust_contrast(sample, np.float64(1.0)).item() == 64
    assert gamma_correction(sample, np.float32(1.0)).item() == 64
    assert binary_threshold(sample, np.float64(64.0)).item() == 255


def test_contrast_neutral_zero_and_two_with_clipping():
    assert np.array_equal(adjust_contrast(GRAY, 1), GRAY)
    assert adjust_contrast(np.array([[0, 64, 128, 192, 255]], np.uint8), 2).tolist() == [[0, 1, 129, 255, 255]]
    # factor 0 maps every sample to 127.5, rounded half upward to 128.
    assert adjust_contrast(np.array([[0, 255]], np.uint8), 0).tolist() == [[128, 128]]


def test_negative_exact_grayscale_and_rgb_values():
    assert negative(np.array([[0, 1, 127, 128, 254, 255]], np.uint8)).tolist() == [[255, 254, 128, 127, 1, 0]]
    assert negative(np.array([[[0, 128, 255]]], np.uint8)).tolist() == [[[255, 127, 0]]]


def test_grayscale_channel_weights_and_order():
    primaries = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]]], dtype=np.uint8)
    # 0.299*255=76.245 -> 76; 0.587*255=149.685 -> 150; 0.114*255=29.07 -> 29.
    assert rgb_to_grayscale(primaries).tolist() == [[76, 150, 29]]


def test_grayscale_mixed_pixel_and_grayscale_copy():
    mixed = np.array([[[10, 20, 30]]], dtype=np.uint8)
    # 2.99 + 11.74 + 3.42 = 18.15 -> 18.
    assert rgb_to_grayscale(mixed).tolist() == [[18]]
    result = rgb_to_grayscale(GRAY)
    assert np.array_equal(result, GRAY) and not np.shares_memory(result, GRAY)


def test_gamma_identity_and_manually_calculated_cases():
    values = np.array([[0, 64, 128, 255]], dtype=np.uint8)
    assert np.array_equal(gamma_correction(values, 1), values)
    # gamma 2: 255*(64/255)^2=16.06 -> 16; 128 gives 64.25 -> 64.
    assert gamma_correction(values, 2).tolist() == [[0, 16, 64, 255]]
    # gamma 0.5: sqrt normalized; 64 -> 127.75 -> 128, 128 -> 180.67 -> 181.
    assert gamma_correction(values, 0.5).tolist() == [[0, 128, 181, 255]]


def test_gamma_rgb_is_per_channel():
    assert gamma_correction(np.array([[[0, 64, 255]]], np.uint8), 2).tolist() == [[[0, 16, 255]]]


def test_threshold_below_equal_above_and_rgb():
    values = np.array([[99, 100, 101]], dtype=np.uint8)
    assert binary_threshold(values, 100).tolist() == [[0, 255, 255]]
    assert binary_threshold(np.array([[[0, 128, 255]]], np.uint8), 128).tolist() == [[[0, 255, 255]]]


@pytest.mark.parametrize("operation,args", [
    (adjust_brightness, (10,)), (adjust_contrast, (1.5,)), (negative, ()),
    (rgb_to_grayscale, ()), (gamma_correction, (2,)), (binary_threshold, (100,)),
])
def test_input_immutability_and_output_independence(operation, args):
    source = RGB.copy()
    before = source.copy()
    result = operation(source, *args)
    assert np.array_equal(source, before)
    assert not np.shares_memory(result, source)


def test_sequential_application_through_state_manager(tmp_path):
    source = tmp_path / "source.png"
    save_image(np.array([[10, 100, 250]], np.uint8), source)
    manager = ImageStateManager()
    manager.load(source)
    manager.apply_result(adjust_brightness(manager.current, 20))
    manager.apply_result(negative(manager.current))
    assert manager.current.tolist() == [[225, 135, 0]]
    assert manager.history_length == 2


@pytest.mark.parametrize("operation,args", [
    (adjust_brightness, (1,)), (adjust_contrast, (1,)), (negative, ()),
    (rgb_to_grayscale, ()), (gamma_correction, (1,)), (binary_threshold, (1,)),
])
def test_all_operations_reject_invalid_images(operation, args):
    with pytest.raises(ValueError, match="shape"):
        operation(np.zeros((2,), dtype=np.uint8), *args)
    with pytest.raises(TypeError, match="uint8"):
        operation(np.zeros((2, 2), dtype=float), *args)


@pytest.mark.parametrize("bad", [True, np.bool_(False), "1", None, np.nan, np.inf, -np.inf, 1 + 2j])
def test_scalar_parameters_reject_malformed_values(bad):
    for operation in (adjust_brightness, adjust_contrast, gamma_correction, binary_threshold):
        with pytest.raises((TypeError, ValueError)):
            operation(GRAY, bad)


@pytest.mark.parametrize("operation,value", [
    (adjust_brightness, -256), (adjust_brightness, 256),
    (adjust_contrast, -0.01), (adjust_contrast, 4.01),
    (gamma_correction, 0.09), (gamma_correction, 10.01),
    (binary_threshold, -1), (binary_threshold, 256),
])
def test_scalar_parameters_reject_out_of_range_values(operation, value):
    with pytest.raises(ValueError, match="between"):
        operation(GRAY, value)
