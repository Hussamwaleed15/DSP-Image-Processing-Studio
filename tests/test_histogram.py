import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pytest

from core.histogram import compute_histogram, contrast_stretching, histogram_equalization
from core.image_manager import ImageStateManager, save_image
from ui.histogram_view import compare_histograms, plot_histogram


EXAMPLE = np.array([[0, 0, 100], [100, 200, 255]], dtype=np.uint8)


def test_histogram_manual_example_and_sum():
    counts = compute_histogram(EXAMPLE)
    assert counts.shape == (256,) and counts.dtype == np.int64
    assert counts[0] == 2 and counts[100] == 2
    assert counts[200] == 1 and counts[255] == 1
    assert np.count_nonzero(counts) == 4 and int(counts.sum()) == 6


def test_histogram_missing_repeated_non_square_and_independent_storage():
    image = np.array([[4, 4, 4], [9, 9, 20]], dtype=np.uint8)
    first = compute_histogram(image)
    second = compute_histogram(image)
    assert (first[4], first[9], first[20], first[5]) == (3, 2, 1, 0)
    assert not np.shares_memory(first, second)


def test_histogram_single_pixel_and_all_levels():
    assert compute_histogram(np.array([[77]], dtype=np.uint8))[77] == 1
    levels = np.arange(256, dtype=np.uint8).reshape(16, 16)
    assert np.array_equal(compute_histogram(levels), np.ones(256, dtype=np.int64))


def test_equalization_cdf_min_manual_example():
    expected = np.array([[0, 0, 128], [128, 191, 255]], dtype=np.uint8)
    assert np.array_equal(histogram_equalization(EXAMPLE), expected)


def test_equalization_mapping_is_monotonic_and_half_up():
    image = np.array([[10, 20, 20, 30]], dtype=np.uint8)
    result = histogram_equalization(image)
    assert result.tolist() == [[0, 170, 170, 255]]
    assert np.all(np.diff(result.reshape(-1).astype(np.int16)) >= 0)


def test_contrast_stretching_manual_example_and_extrema():
    image = np.array([[50, 100, 150], [75, 125, 150]], dtype=np.uint8)
    expected = np.array([[0, 128, 255], [64, 191, 255]], dtype=np.uint8)
    result = contrast_stretching(image)
    assert np.array_equal(result, expected)
    assert result.min() == 0 and result.max() == 255


@pytest.mark.parametrize("operation", [histogram_equalization, contrast_stretching])
def test_constant_images_are_unchanged_independent_copies(operation):
    image = np.full((2, 3), 80, dtype=np.uint8)
    before = image.copy()
    result = operation(image)
    assert np.array_equal(result, before)
    assert not np.shares_memory(result, image)
    assert np.array_equal(image, before)


@pytest.mark.parametrize("operation", [histogram_equalization, contrast_stretching])
def test_output_contract_and_input_immutability(operation):
    image = np.array([[10, 30, 90], [20, 70, 200]], dtype=np.uint8)
    before = image.copy()
    result = operation(image)
    assert result.dtype == np.uint8 and result.shape == image.shape
    assert 0 <= int(result.min()) <= int(result.max()) <= 255
    assert not np.shares_memory(result, image)
    assert np.array_equal(image, before)


@pytest.mark.parametrize("operation", [compute_histogram, histogram_equalization, contrast_stretching])
@pytest.mark.parametrize("bad", [
    np.zeros((2, 2), dtype=np.float64),
    np.zeros((0, 2), dtype=np.uint8),
    np.zeros((2,), dtype=np.uint8),
    np.zeros((2, 2, 3), dtype=np.uint8),
    [[0, 1]],
])
def test_invalid_inputs_are_rejected(operation, bad):
    with pytest.raises((TypeError, ValueError)):
        operation(bad)


def test_visualization_uses_precomputed_256_bins():
    counts = np.zeros(256, dtype=np.int64); counts[10] = 4
    figure, axis = plot_histogram(counts, title="Manual")
    assert len(axis.patches) == 256
    assert axis.get_xlabel() == "Pixel Intensity"
    assert axis.get_ylabel() == "Pixel Count"
    assert axis.get_title() == "Manual"
    plt.close(figure)


def test_histogram_comparison_and_validation():
    original = np.zeros(256, dtype=np.int64); original[0] = 2
    processed = np.zeros(256, dtype=np.int64); processed[255] = 2
    figure, axes = compare_histograms(original, processed)
    assert len(axes) == 2 and all(len(axis.patches) == 256 for axis in axes)
    plt.close(figure)
    with pytest.raises(ValueError):
        plot_histogram(np.zeros(255, dtype=np.int64))
    with pytest.raises(TypeError):
        plot_histogram(np.zeros(256, dtype=np.float64))


def test_sequential_processing_through_state_manager(tmp_path):
    image = np.array([[20, 40, 80], [40, 100, 160]], dtype=np.uint8)
    path = tmp_path / "histogram-source.png"
    save_image(image, path)
    manager = ImageStateManager(); manager.load(path)
    manager.apply_result(contrast_stretching(manager.current))
    manager.apply_result(histogram_equalization(manager.current))
    assert manager.history_length == 2
    assert manager.current.dtype == np.uint8 and manager.current.shape == image.shape
