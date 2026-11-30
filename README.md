# DSP Image Processing Studio

## Final release status

DSP Image Processing Studio is a complete university desktop project for studying image processing through readable, from-scratch implementations. All fourteen project phases have completed their technical work. Phases 0–12 received independent approval; Phase 13 is the final packaging, clean-installation, synchronization, and release-readiness phase.

The application implements 21 integrated operations across all five required categories from `DSP Projects.pdf`, Project 6, pages 14–17:

1. Point operations: brightness, contrast, negative, RGB-to-grayscale, gamma correction, and thresholding.
2. Spatial filtering: mean, Gaussian, median, sharpening, Sobel edge detection, and emboss.
3. Histogram processing: histogram generation, equalization, and contrast stretching.
4. Frequency-domain processing: magnitude spectrum, ideal low-pass, and ideal high-pass filtering using a direct separable DFT/IDFT.
5. Geometric transformations: translation, scaling, and rotation with nearest-neighbor or bilinear interpolation where applicable.

The original image is immutable. Operations can be chained on the current image, with bounded undo history, reset, validation, visualizations, and atomic saving.

## Academic and implementation boundaries

- Core processing algorithms are implemented from scratch.
- NumPy is used for arrays and basic numerical operations; `numpy.fft` is not used.
- Pillow is limited to image input, output, and display preparation.
- Matplotlib is limited to visualization.
- OpenCV, SciPy processing functions, scikit-image, and equivalent processing substitutes are not used.
- Frequency processing is intentionally grayscale-only and limited to 32×32 because the direct educational DFT is computationally expensive.
- Original course PDFs are verification references and are not included in the public repository.

## Requirements

- Windows 11
- Python 3.12
- Tk 8.6 through the Python installation
- Packages pinned in `requirements.txt`

## Clean installation

Open PowerShell in the project directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

## Run the application

```powershell
.\.venv\Scripts\python.exe main.py
```

Load a PNG, JPEG, or BMP image, choose a category and operation, enter the required parameters, and select **Apply Operation**. Frequency operations require a grayscale image no larger than 32×32.

## Verification

Run the complete unique regression suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest-final-full
```

Expected result: `466 passed`.

Run the four actual-Tk shards separately in clean processes:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_phase10_integration.py --basetemp=.pytest-final-tk-a
.\.venv\Scripts\python.exe -m pytest -q tests/test_gui_phase9.py --basetemp=.pytest-final-tk-b
.\.venv\Scripts\python.exe -m pytest -q tests/test_gui_phase9_r1.py --basetemp=.pytest-final-tk-c
.\.venv\Scripts\python.exe -m pytest -q tests/test_gui_phase9_r2.py --basetemp=.pytest-final-tk-d
```

Expected results: `29 + 21 + 6 + 68 = 124 passed`. These tests overlap the 466-test suite and must not be added to it.

Additional checks:

```powershell
.\.venv\Scripts\python.exe -m compileall -q main.py core ui tests tools
.\.venv\Scripts\python.exe -m pip check
```

## Project map

- `main.py` — application entry point.
- `core/` — image state and mathematical processing implementations.
- `ui/` — Tkinter controls, dispatch, main window, and visualizations.
- `tests/` — independently calculated unit, integration, GUI, robustness, and QA tests.
- `tools/` — benchmark, stress, and controlled screenshot helpers.
- `docs/` — architecture, contracts, mathematics, traceability, limitations, phase reports, and audit history.
- `artifacts/` — approved test and demonstration evidence retained for traceability.

## Six-member defense allocation

1. Point operations.
2. Spatial filtering and convolution.
3. Histogram processing.
4. Direct DFT/IDFT and frequency filtering.
5. Geometric transformations and interpolation.
6. GUI, image state, integration, validation, evidence, and demonstration coordination.

The separate academic submission package contains the editable report and presentation, six member guides, mathematical appendix, viva preparation, live demonstration script, Arabic study guide, and reproduction guide.

## Known limitations

- Direct DFT and some educational pixel loops are synchronous and may temporarily pause the GUI.
- Zero padding can darken borders, and ideal frequency masks can introduce ringing.
- JPEG output is lossy.
- Atomic replacement avoids partial visible files but does not claim directory-synchronized power-loss durability.
- Student names, IDs, section, academic year, and submission date remain administrative placeholders until supplied by the team.

## Publication status

The repository contents are prepared for publication, but no staging, commit, remote creation, push, merge, or publication is authorized without explicit project-owner approval.

