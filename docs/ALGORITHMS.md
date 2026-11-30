# Algorithm Inventory and Interfaces

## Implemented in Phase 3

`core/point_operations.py` contains six stateless Member 1 functions: `adjust_brightness`, `adjust_contrast`, `negative`, `rgb_to_grayscale`, `gamma_correction`, and `binary_threshold`. Equations, parameters, manual examples, academic classifications, limitations, and oral questions are in `POINT_OPERATIONS.md`.

All accept canonical arrays, never mutate inputs, and return independent canonical images. Scalar functions accept finite Python/NumPy real scalars but reject booleans. Invalid images or parameters raise `TypeError` or `ValueError`.

## Implemented in Phase 4

`core/spatial_filters.py` provides `convolve2d`, `mean_blur`, `gaussian_kernel`, `gaussian_blur`, `median_filter`, `sharpen`, `edge_detection`, and `emboss`. The public image contract, true-convolution convention, approved zero-padding boundary, formulas, manual examples, and complexity are documented in `SPATIAL_FILTERING.md`.

## Implemented in Phase 5

`core/histogram.py` provides `compute_histogram`, `histogram_equalization`, and `contrast_stretching` for canonical grayscale `uint8` images. The count array is `int64[256]`; equalization uses explicit CDF-min normalization; stretching maps observed extrema to 0 and 255; and constant transforms return independent unchanged copies. Equations and examples are in `HISTOGRAM_PROCESSING.md`. `ui/histogram_view.py` visualizes precomputed counts only.

## Implemented in Phase 6

`core/frequency_domain.py` provides `direct_dft`, `direct_idft`, `dft2`, `idft2`, `magnitude_spectrum`, and `reconstruct_uint8`. The transform definitions are direct complex sums; the 2D implementation is separable across rows and columns; coefficients remain complex until explicit reconstruction. `ui/spectrum_view.py` displays a precomputed real spectrum image only. Equations, examples, conventions, limits, and academic classification are in `FOURIER_FUNDAMENTALS.md`.

## Future contracts — not implemented

| Module | Proposed contract | Non-image results |
|---|---|---|
| `geometric.py` | `operation(image, geometry/interpolation parameters) -> ndarray` | Coordinates and weights may remain floating internally. |

Frequency filtering and geometric operations remain unimplemented. Mathematical modules remain independent of Tkinter and `ImageStateManager`.
