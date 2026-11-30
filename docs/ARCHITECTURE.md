# Architecture

## Data flow and isolation

The project is designed to live in its own repository root. No files from unrelated projects belong in this repository.

1. The future GUI selects a file and calls `ImageStateManager.load`.
2. Pillow decodes only; `image_manager` normalizes supported file modes and validates the canonical array.
3. The manager owns distinct original/current copies, path, metadata, and bounded history.
4. The future GUI gives a copy of the current image and explicit parameters to one pure mathematical function.
5. That function returns a new image without GUI dependencies or input mutation.
6. The manager validates the complete result before adding the old current state to history.
7. Save validates the current canonical image and encodes it through Pillow.

`core` never imports `ui`. Histogram counts and complex frequency coefficients use their own data contracts and do not enter `ImageStateManager` as images.

## Module responsibilities

| Module | Owner | Responsibility |
|---|---|---|
| `core/image_manager.py` | Member 6 | Canonical validation, file I/O, safe final conversion, session state, history, undo/reset/save. |
| `core/point_operations.py` | Member 1 | Phase 3 point operations with canonical-input validation. |
| `core/spatial_filters.py` | Member 2 | Approved true convolution and spatial filtering. |
| `core/histogram.py` | Member 3 | Grayscale histogram measurement, CDF-min equalization, and contrast stretching. |
| `core/frequency_domain.py` | Member 4 | Future separable direct-definition DFT/IDFT and filtering. |
| `core/geometric.py` | Member 5 | Future mapping and interpolation. |
| `ui/histogram_view.py` | Members 3/6 boundary | Matplotlib-only views of precomputed histogram counts; no mathematical counting and no final Tkinter integration. |
| Other `ui/*` | Member 6 | Future Tkinter coordination, controls, and image displays. |

## Public infrastructure functions

- `validate_image_array(image) -> None`: strict, non-repairing canonical validation.
- `to_uint8(values) -> ndarray`: finite real image result to clipped, half-up-rounded `uint8`.
- `load_image(path) -> ndarray`: independent canonical decoded image.
- `save_image(image, destination, source_path=None, overwrite=False) -> Path`: validated encoding with overwrite protection.
- `ImageStateManager(history_limit=10)`: cohesive mutable editing-session owner. A class is justified because original/current/history/path/metadata must change atomically.

## State invariants

Original is never changed after a successful load. Current and history never share writable storage with caller arrays. Invalid results are rejected before state/history mutation. Loading creates a clean session. Undo pops the newest prior image. Reset copies original and records the pre-reset current image, making reset undoable. A default 10-state limit bounds memory.

## Phase 5 histogram boundary

Histogram mathematics accepts grayscale `(H,W)` `uint8` images only. Counts are independent `int64[256]` data and never enter image state. Equalization and stretching return canonical independent images that may enter `ImageStateManager`. RGB histogram policy and final GUI integration are intentionally deferred.

## Errors and known limitations

Expected input problems raise `TypeError`, `ValueError`, `FileNotFoundError`, `FileExistsError`, or `RuntimeError`; the future GUI will translate these into user messages. RGBA/palette transparency is flattened on white, high-bit-depth/non-RGB modes are rejected, and save does not create directories. JPEG is lossy. History is in memory and not persisted. There is still no final editor integration.
