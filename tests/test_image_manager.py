"""Independent tests for Phase 2 image infrastructure."""

import numpy as np
import pytest
from PIL import Image

from core.image_manager import ImageStateManager, load_image, save_image, to_uint8, validate_image_array

GRAY = np.array([[0, 64, 255], [12, 128, 240]], dtype=np.uint8)
RGB = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]],
                [[10, 20, 30], [40, 50, 60], [70, 80, 90]]], dtype=np.uint8)


@pytest.mark.parametrize("suffix", [".png", ".bmp"])
@pytest.mark.parametrize("array", [GRAY, RGB])
def test_lossless_round_trip(tmp_path, suffix, array):
    path = tmp_path / f"roundtrip{suffix}"
    save_image(array, path)
    assert np.array_equal(load_image(path), array)


def test_grayscale_non_square_and_rgb_channel_order(tmp_path):
    gray_path, rgb_path = tmp_path / "gray.png", tmp_path / "rgb.png"
    Image.fromarray(GRAY, mode="L").save(gray_path)
    Image.fromarray(RGB, mode="RGB").save(rgb_path)
    assert load_image(gray_path).shape == (2, 3)
    rgb = load_image(rgb_path)
    assert rgb.shape == (2, 3, 3)
    assert rgb[0].tolist() == [[255, 0, 0], [0, 255, 0], [0, 0, 255]]


def test_single_pixel_images(tmp_path):
    cases = [(np.array([[17]], dtype=np.uint8), "g.png"),
             (np.array([[[1, 2, 3]]], dtype=np.uint8), "c.png")]
    for array, name in cases:
        save_image(array, tmp_path / name)
        assert np.array_equal(load_image(tmp_path / name), array)


def test_jpeg_is_supported_but_lossy(tmp_path):
    source = np.indices((16, 16)).sum(axis=0) % 2 * 255
    rgb = np.stack((source, 255 - source, source), axis=2).astype(np.uint8)
    path = tmp_path / "lossy.jpg"
    save_image(rgb, path)
    decoded = load_image(path)
    assert decoded.shape == rgb.shape and decoded.dtype == np.uint8
    assert not np.array_equal(decoded, rgb)
    assert np.count_nonzero(decoded != rgb) > 0


def test_rgba_and_palette_normalization(tmp_path):
    rgba = np.array([[[100, 50, 0, 255], [0, 0, 0, 0]]], dtype=np.uint8)
    alpha_path = tmp_path / "alpha.png"
    Image.fromarray(rgba, mode="RGBA").save(alpha_path)
    assert load_image(alpha_path).tolist() == [[[100, 50, 0], [255, 255, 255]]]
    palette = Image.new("P", (1, 1))
    colors = [0] * 768
    colors[3:6] = [7, 8, 9]
    palette.putpalette(colors)
    palette.putdata([1])
    palette_path = tmp_path / "palette.png"
    palette.save(palette_path)
    assert load_image(palette_path).tolist() == [[[7, 8, 9]]]


def test_partial_palette_transparency_and_one_bit_normalization(tmp_path):
    palette = Image.new("P", (1, 1))
    colors = [0] * 768
    colors[3:6] = [10, 20, 30]
    palette.putpalette(colors)
    palette.putdata([1])
    palette_path = tmp_path / "partial-alpha.png"
    palette.save(palette_path, transparency=bytes([255, 128]))
    # alpha=128 over white, independently calculated per channel.
    assert load_image(palette_path).tolist() == [[[132, 137, 142]]]

    one_bit = Image.new("1", (2, 1))
    one_bit.putdata([0, 1])
    one_bit_path = tmp_path / "one-bit.png"
    one_bit.save(one_bit_path)
    normalized = load_image(one_bit_path)
    assert normalized.dtype == np.uint8
    assert normalized.shape == (1, 2)
    assert normalized.tolist() == [[0, 255]]


def test_missing_corrupt_empty_unsupported_and_high_depth(tmp_path):
    with pytest.raises(FileNotFoundError, match="does not exist"):
        load_image(tmp_path / "missing.png")
    corrupt = tmp_path / "bad.png"
    corrupt.write_bytes(b"not an image")
    with pytest.raises(ValueError, match="corrupted"):
        load_image(corrupt)
    with pytest.raises(ValueError, match="cannot be empty"):
        load_image("")
    with pytest.raises(ValueError, match="Unsupported image format"):
        load_image(tmp_path / "image.gif")
    deep = tmp_path / "deep.png"
    Image.fromarray(np.array([[1024]], dtype=np.uint16)).save(deep)
    with pytest.raises(ValueError, match="Unsupported image mode"):
        load_image(deep)


@pytest.mark.parametrize("invalid,error,message", [
    ([1, 2], TypeError, "NumPy"),
    (np.zeros((2,), dtype=np.uint8), ValueError, "shape"),
    (np.zeros((2, 2, 1), dtype=np.uint8), ValueError, "3 channels"),
    (np.zeros((2, 2, 4), dtype=np.uint8), ValueError, "3 channels"),
    (np.zeros((0, 2), dtype=np.uint8), ValueError, "positive"),
    (np.zeros((2, 2), dtype=np.float64), TypeError, "uint8"),
])
def test_canonical_validation_rejects_invalid_inputs(invalid, error, message):
    with pytest.raises(error, match=message):
        validate_image_array(invalid)


def test_safe_conversion_clips_rounds_and_prevents_overflow():
    values = np.array([[-10, 0, .49, .5, 254.49, 254.5, 255, 300]], dtype=float)
    assert to_uint8(values).tolist() == [[0, 0, 0, 1, 254, 255, 255, 255]]
    assert to_uint8(np.array([[250]], dtype=np.int16) + 10).item() == 255


@pytest.mark.parametrize("bad", [np.array([[np.nan]]), np.array([[np.inf]]), np.array([[-np.inf]])])
def test_safe_conversion_rejects_nonfinite_values(bad):
    with pytest.raises(ValueError, match="NaN or infinity"):
        to_uint8(bad)


def test_safe_conversion_rejects_complex_bool_and_bad_shape():
    with pytest.raises(TypeError, match="real numeric"):
        to_uint8(np.array([[1 + 2j]]))
    with pytest.raises(TypeError, match="real numeric"):
        to_uint8(np.array([[True]]))
    with pytest.raises(ValueError, match="3 channels"):
        to_uint8(np.zeros((1, 1, 2), dtype=float))


def _source(tmp_path, name="source.png", array=GRAY):
    path = tmp_path / name
    save_image(array, path)
    return path


def test_session_uses_independent_copies_and_preserves_original(tmp_path):
    manager = ImageStateManager()
    loaded = manager.load(_source(tmp_path))
    loaded[0, 0] = 99
    exposed = manager.current
    exposed[0, 0] = 88
    assert manager.original[0, 0] == 0 and manager.current[0, 0] == 0
    assert not np.shares_memory(manager.original, manager.current)
    assert manager.metadata["width"] == 3


def test_sequential_updates_undo_and_reset(tmp_path):
    manager = ImageStateManager()
    manager.load(_source(tmp_path))
    first, second = np.full((2, 3), 10, np.uint8), np.full((2, 3), 20, np.uint8)
    manager.apply_result(first)
    manager.apply_result(second)
    assert np.array_equal(manager.undo(), first)
    manager.apply_result(second)
    assert np.array_equal(manager.reset(), GRAY)
    assert np.array_equal(manager.undo(), second)
    assert np.array_equal(manager.original, GRAY)


def test_history_limit(tmp_path):
    manager = ImageStateManager(history_limit=2)
    manager.load(_source(tmp_path))
    for value in (1, 2, 3):
        manager.apply_result(np.full(GRAY.shape, value, np.uint8))
    assert manager.history_length == 2
    assert manager.undo()[0, 0] == 2 and manager.undo()[0, 0] == 1
    with pytest.raises(RuntimeError, match="No undo"):
        manager.undo()


def test_new_session_and_invalid_update(tmp_path):
    manager = ImageStateManager()
    manager.load(_source(tmp_path, "one.png", GRAY))
    manager.apply_result(np.ones_like(GRAY))
    manager.load(_source(tmp_path, "two.png", RGB))
    assert manager.history_length == 0 and manager.metadata["channels"] == 3
    before = manager.current
    with pytest.raises(TypeError, match="uint8"):
        manager.apply_result(np.ones(RGB.shape, dtype=float))
    assert np.array_equal(manager.current, before) and manager.history_length == 0


def test_failed_load_preserves_existing_session(tmp_path):
    manager = ImageStateManager()
    source = _source(tmp_path)
    manager.load(source)
    manager.apply_result(np.full(GRAY.shape, 77, dtype=np.uint8))
    before_original = manager.original
    before_current = manager.current
    before_path = manager.source_path
    before_metadata = manager.metadata
    before_history = manager.history_length

    corrupt = tmp_path / "corrupt.png"
    corrupt.write_bytes(b"not a decodable image")
    with pytest.raises(ValueError, match="corrupted"):
        manager.load(corrupt)

    assert np.array_equal(manager.original, before_original)
    assert np.array_equal(manager.current, before_current)
    assert manager.source_path == before_path
    assert manager.metadata == before_metadata
    assert manager.history_length == before_history


def test_state_actions_require_loaded_image():
    manager = ImageStateManager()
    with pytest.raises(RuntimeError, match="No image"):
        manager.apply_result(GRAY)
    with pytest.raises(RuntimeError, match="No image"):
        manager.reset()


def test_save_does_not_silently_overwrite(tmp_path):
    source = _source(tmp_path)
    manager = ImageStateManager()
    manager.load(source)
    with pytest.raises(ValueError, match="source image"):
        manager.save_current(source, overwrite=True)
    output = tmp_path / "output.png"
    manager.save_current(output)
    with pytest.raises(FileExistsError, match="already exists"):
        manager.save_current(output)
    manager.save_current(output, overwrite=True)


def test_save_validates_destination_and_image(tmp_path):
    with pytest.raises(ValueError, match="Unsupported image format"):
        save_image(GRAY, tmp_path / "out.gif")
    with pytest.raises(ValueError, match="does not exist"):
        save_image(GRAY, tmp_path / "missing" / "out.png")
    with pytest.raises(TypeError, match="uint8"):
        save_image(GRAY.astype(float), tmp_path / "out.png")
