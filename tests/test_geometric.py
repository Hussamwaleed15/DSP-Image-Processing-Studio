import numpy as np
import pytest

from core.geometric import rotate, scale, translate


GRAY = np.array([[1, 2, 3], [4, 5, 6]], dtype=np.uint8)


@pytest.mark.parametrize("tx,ty", [(0, 0), (0.0, -0.0)])
def test_translation_identity(tx, ty):
    result = translate(GRAY, tx, ty)
    assert np.array_equal(result, GRAY) and result is not GRAY


def test_integer_translation_and_fill():
    assert np.array_equal(translate(GRAY, 1, 1, fill=9), [[9, 9, 9], [9, 1, 2]])
    assert np.array_equal(translate(GRAY, -1, -1), [[5, 6, 0], [0, 0, 0]])
    assert np.array_equal(translate(GRAY, 20, -20), np.zeros_like(GRAY))


def test_rgb_translation_and_tuple_fill():
    image = np.dstack((GRAY, GRAY + 10, GRAY + 20))
    result = translate(image, 1, 0, fill=(7, 8, 9))
    assert result.shape == image.shape
    assert np.array_equal(result[:, 0], [[7, 8, 9], [7, 8, 9]])
    assert np.array_equal(result[:, 1:], image[:, :-1])


def test_nearest_translation_half_up_tie():
    assert np.array_equal(translate(np.array([[10, 20, 30]], dtype=np.uint8), -.5, 0), [[20, 30, 0]])


def test_bilinear_translation_weighting():
    image = np.array([[0, 100], [200, 255]], dtype=np.uint8)
    assert translate(image, -.5, -.5, interpolation="bilinear")[0, 0] == 139


@pytest.mark.parametrize("method", ["nearest", "bilinear"])
def test_scale_identity(method):
    assert np.array_equal(scale(GRAY, 1, interpolation=method), GRAY)


def test_nearest_upscale_exact():
    image = np.array([[1, 2], [3, 4]], dtype=np.uint8)
    expected = np.array([[1, 1, 2, 2], [1, 1, 2, 2], [3, 3, 4, 4], [3, 3, 4, 4]])
    assert np.array_equal(scale(image, 2), expected)


def test_scale_dimensions_rectangular_and_fractional():
    assert scale(np.zeros((3, 5), dtype=np.uint8), 1.5, .5).shape == (2, 8)
    assert scale(np.zeros((4, 6), dtype=np.uint8), .5, .5).shape == (2, 3)


def test_bilinear_scale_integer_and_half_coordinates():
    image = np.array([[0, 100], [200, 255]], dtype=np.uint8)
    result = scale(image, 2, interpolation="bilinear")
    assert result.shape == (4, 4)
    assert result[1, 1] == 72
    assert result.dtype == np.uint8


@pytest.mark.parametrize("shape", [(1, 4), (4, 1), (1, 1)])
def test_single_axis_and_single_pixel(shape):
    image = np.full(shape, 23, dtype=np.uint8)
    result = scale(image, 2, interpolation="nearest")
    assert result.shape == (shape[0] * 2, shape[1] * 2)
    assert np.all(result == 23)


@pytest.mark.parametrize("angle", [0, 360, -360, 720])
def test_rotation_identity(angle):
    assert np.array_equal(rotate(GRAY, angle), GRAY)


@pytest.mark.parametrize("angle,expected", [
    (90, [[3, 6], [2, 5], [1, 4]]),
    (-90, [[4, 1], [5, 2], [6, 3]]),
    (180, [[6, 5, 4], [3, 2, 1]]),
    (270, [[4, 1], [5, 2], [6, 3]]),
])
def test_right_angle_fit_matches_manual_quarter_turns(angle, expected):
    assert np.array_equal(rotate(GRAY, angle, canvas="fit"), expected)


def test_same_canvas_shape_and_fill():
    image = np.zeros((3, 5), dtype=np.uint8); image[1, 2] = 255
    result = rotate(image, 45, canvas="same", fill=7)
    assert result.shape == image.shape and result.dtype == np.uint8
    assert result[1, 2] == 255


def test_fit_canvas_arbitrary_angle():
    result = rotate(np.zeros((2, 4), dtype=np.uint8), 45, canvas="fit")
    assert result.shape == (5, 5)


def test_rgb_rotation_channels_remain_aligned():
    rgb = np.dstack((GRAY, GRAY + 20, GRAY + 40))
    result = rotate(rgb, 180, canvas="fit")
    assert np.array_equal(result, rgb[::-1, ::-1])


def test_input_immutability_and_output_independence():
    image = GRAY.copy(); original = image.copy()
    result = scale(image, 2); result[0, 0] = 99
    assert np.array_equal(image, original)


def test_antialias_reduces_checkerboard_variation():
    checker = ((np.indices((16, 16)).sum(axis=0) % 2) * 255).astype(np.uint8)
    plain = scale(checker, .4, interpolation="nearest", antialias=False)
    filtered = scale(checker, .4, interpolation="nearest", antialias=True)
    assert filtered.std() < plain.std()


def test_antialias_rgb_and_compatibility():
    rgb = np.dstack((np.tile([0, 255], (8, 4)),) * 3).astype(np.uint8)
    result = scale(rgb, .5, antialias=True)
    assert result.shape == (4, 4, 3) and result.dtype == np.uint8


@pytest.mark.parametrize("bad", [0, -1, np.nan, np.inf])
def test_invalid_scale(bad):
    with pytest.raises(ValueError): scale(GRAY, bad)


@pytest.mark.parametrize("call,exception", [
    (lambda: scale(GRAY, "2"), TypeError),
    (lambda: scale(GRAY, 2, interpolation="cubic"), ValueError),
    (lambda: scale(GRAY, 2, antialias=1), TypeError),
    (lambda: translate(GRAY, np.nan, 0), ValueError),
    (lambda: translate(GRAY, 0, 0, fill=300), ValueError),
    (lambda: rotate(GRAY, "90"), TypeError),
    (lambda: rotate(GRAY, 90, canvas="large"), ValueError),
    (lambda: rotate([[1]], 0), TypeError),
    (lambda: rotate(GRAY.astype(float), 0), TypeError),
])
def test_invalid_parameters(call, exception):
    with pytest.raises(exception): call()
