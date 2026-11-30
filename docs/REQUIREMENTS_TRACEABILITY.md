# Official Requirements Traceability

## Source

`DSP Projects.pdf`, Project 6 - Image Processing Studio, PDF pages 14-17.

## Requirement matrix

| ID | Type | Verified requirement | Source | Planned evidence |
|---|---|---|---|---|
| OFF-CAT-001 | Category | Point operations | p14 | Point module, formulas, tests, GUI group. |
| OFF-CAT-002 | Category | Spatial filtering | pp14-15 | Convolution/filter module and asymmetric-kernel tests. |
| OFF-CAT-003 | Category | Histogram processing | p15 | Histogram/equalization module, plots and constant-image tests. |
| OFF-CAT-004 | Category | Frequency processing | p15 | DFT/IDFT module, reconstruction tests and spectrum views. |
| OFF-CAT-005 | Category | Geometric transformations | p15 | Mapping/interpolation module and tests. |
| OFF-IN-001 | Input | User-selected image | p16 | Open-image workflow test. |
| OFF-IN-002 | Input | Formats including PNG/JPEG/BMP | p16 | Load tests for the three approved formats. |
| OFF-FLOW-001 | Workflow | Multiple operations on one image | pp16-17 | Sequential integration/history test. |
| OFF-FLOW-002 | Demonstration | Individual and combined effects | p17 | Demonstration plan and screenshots. |
| OFF-TEST-001 | Testing | Different grayscale and color images | p17 | Parametrized tests and test report. |
| OFF-OUT-001 | Output | Processed image | p16 | Processed display and saved result. |
| OFF-OUT-002 | Output | Original/processed comparison | p16 | Two display panels and GUI test. |
| OFF-OUT-003 | Output | Save result | p16 | Save/reopen integration test. |
| OFF-OUT-004 | Output | Histograms/spectra where relevant | p16 | Plot panels and visualization tests. |
| OFF-IMP-001 | Restriction | Core operations from scratch | p16 | Source and library compliance audit. |
| OFF-IMP-002 | Restriction | No ready-made required processing | p16 | Static import/call audit. |
| OFF-IMP-003 | Permission | Basic load/display/save allowed | p16 | Pillow restricted to I/O/display. |
| OFF-IMP-004 | Permission | Basic numerical operations/data structures allowed | p16 | NumPy use checked against policy. |
| OFF-IMP-005 | Restriction | Students’ own mathematical implementation | p16 | Formula-to-code trace and oral guide. |
| OFF-IMP-006 | Restriction | Existing processing calls do not count | p17 | Release compliance audit. |
| OFF-EXPL-001 | Explanation | Explain mathematical principles | p17 | Algorithm docs and discussion guide. |
| OFF-EVAL-001 | Evaluation | Correctness | p16 | Independently calculated tests. |
| OFF-EVAL-002 | Evaluation | Image quality | p16 | Visual comparisons and limitations. |
| OFF-EVAL-003 | Evaluation | DSP understanding | p16 | Course mapping and manual examples. |
| OFF-EVAL-004 | Evaluation | Combined operations | p16 | Sequential workflow tests. |
| OFF-EVAL-005 | Evaluation | Speed/efficiency | p16 | Timings and complexity report. |
| OFF-EVAL-006 | Evaluation | Usability/presentation | p16 | GUI review and screenshots. |

## Phase 2 verified evidence

| Requirement | Phase 2 status and evidence |
|---|---|
| OFF-IN-001, OFF-IN-002 | PASS: `load_image` and tests cover PNG, JPEG/JPG, BMP, grayscale, RGB, RGBA/palette normalization, and invalid files. |
| OFF-FLOW-001 | INFRASTRUCTURE PASS: sequential current-state updates and bounded undo are tested; mathematical chaining awaits later phases. |
| OFF-OUT-001, OFF-OUT-003 | INFRASTRUCTURE PASS: canonical result state and validated save/reopen behavior exist. |
| OFF-IMP-001 through OFF-IMP-005 | PASS for Phase 2: Pillow is I/O-only; NumPy use is basic storage/numerics; no required processing algorithm or prohibited call was introduced. |
| OFF-EVAL-001, OFF-EVAL-004 | PARTIAL by phase: 27 independently constructed infrastructure tests pass, including session chaining. Algorithm correctness awaits responsible phases. |

The five `OFF-CAT-*` category requirements remain unimplemented by design. Phase 2 only establishes their shared contracts. The approved six-member allocation below is unchanged.

## Phase 3 point-operation evidence

| Trace | Status and evidence |
|---|---|
| OFF-CAT-001 | **PASS for approved point scope:** all six retained point examples are implemented from scratch in `core/point_operations.py`. |
| EX-POINT-001 | Brightness, contrast, negative, RGB-to-grayscale, gamma correction, and thresholding have formulas, manual examples, classification, tests, and oral explanations. |
| OFF-IMP-001–005 | Basic NumPy arithmetic only; no ready-made processing, Pillow operation, FFT, or prohibited dependency. |
| OFF-EXPL-001, OFF-EVAL-003 | `POINT_OPERATIONS.md` maps every operation to course/extra knowledge and supplies 20 English/Egyptian-Arabic Q&A. |
| OFF-TEST-001, OFF-EVAL-001 | 41 Phase 3 tests cover grayscale/RGB, expected values, boundaries, scalar conventions, invalid data, immutability, and chaining. |

Independent approval evidence: `docs/audits/PHASE_3_INDEPENDENT_AUDIT_DECISION.md` records **PASS / APPROVED** on 2026-11-28 for TASK-004 SHA-256 `24FD8F3D775A2E2546B23E65808EDBC2072E8F530D6F522CAD9798BEB3E7B9BE`. The original suite passed 77/77 and independent Phase 3 tests passed 9/9. F-003 is closed.

`OFF-CAT-002` through `OFF-CAT-005` remain unimplemented and outside Phase 3. Member 1 owns this phase; the remaining five-member responsibilities are unchanged.

## Phase 4 spatial-filtering evidence

| Trace | Status and evidence |
|---|---|
| OFF-CAT-002 | **PASS for approved spatial scope:** reusable true convolution, mean, Gaussian, median, sharpening, edge detection, and emboss implemented. |
| EX-SPATIAL-001 | All retained examples have formulas, kernels, the approved zero-padding policy, manual examples, RGB/grayscale tests, and bilingual oral guidance. R2 explicitly distinguishes fully supported Gaussian/Sobel neighborhoods from zero-padding edge and corner effects. |
| OFF-IMP-001–005 | Explicit loops/basic NumPy only; no ready-made convolution/filter/padding/median or prohibited dependency. |
| OFF-EXPL-001, OFF-EVAL-003 | `SPATIAL_FILTERING.md` distinguishes derived moving-average material from additional 2-D/kernel/boundary knowledge. |
| OFF-TEST-001, OFF-EVAL-001 | 18 focused Phase 4 tests plus all earlier regressions pass. |

`OFF-CAT-003` through `OFF-CAT-005` remain unimplemented and outside Phase 4.

Independent Phase 4 R2 approval evidence is preserved in `docs/audits/PHASE_4_R2_PASS_CONVERSATION_EXPORT.md`, with provenance in `docs/audits/README_EVIDENCE_PROVENANCE.md` and separately labeled reproduced checks in `docs/audits/PHASE_4_R2_REPRODUCED_VERIFICATION_2026-11-28.md`. The final decision is **PASS / APPROVED**: 162/162 regressions, 6/6 boundary checks, 47/47 manifest coverage, and 12/12 unchanged application files. Phase 5 is authorized; later phases are not.

## Phase 5 histogram-processing evidence

| Trace | Status and evidence |
|---|---|
| OFF-CAT-003, EX-HIST-001 | **PASS / INDEPENDENTLY APPROVED:** explicit 256-bin histogram, CDF-min equalization, contrast stretching, and precomputed-count visualization. |
| OFF-OUT-004 | Matplotlib single/comparison histogram views receive counts from `compute_histogram`; no `plt.hist` calculation or final GUI integration. |
| OFF-IMP-001–005 | Explicit loops/basic NumPy only; prohibited histogram helpers and processing libraries absent. |
| OFF-EXPL-001, OFF-EVAL-003 | `HISTOGRAM_PROCESSING.md` contains notation, derivations, manual examples, limitations, classifications, and bilingual oral guidance. |
| OFF-TEST-001, OFF-EVAL-001 | 28 focused Phase 5 tests and 190 full regressions pass, including invalid/RGB rejection, immutability, exact mappings, visualization, and chaining. |

Phase 5 independent approval is preserved in `docs/audits/PHASE_5_INDEPENDENT_AUDIT_DECISION.md` after 190/190 regressions, 28/28 focused tests, and 6/6 additional mathematical audit groups passed.

## Phase 6 Fourier-fundamentals evidence

| Trace | Status and evidence |
|---|---|
| OFF-CAT-004, EX-FREQ-001 | **PARTIAL CATEGORY / REVIEW HOLD:** direct DFT/IDFT, separable 2D transform, magnitude spectrum, and reconstruction are implemented; required low/high-pass filtering remains deliberately deferred beyond TASK-007. |
| OFF-OUT-004 | Matplotlib spectrum view receives precomputed display data; transform, centering, magnitude, and log preparation remain in the mathematical module. |
| OFF-IMP-001–005 | Direct complex sums and basic NumPy storage only; no FFT, ready-made Fourier transform, or prohibited processing library. |
| OFF-EXPL-001, OFF-EVAL-003 | `FOURIER_FUNDAMENTALS.md` documents definitions, separability, conventions, examples, complexity, limitations, classification, and bilingual oral guidance. |
| OFF-TEST-001, OFF-EVAL-001 | Focused tests cover known coefficients, complex and 2D reconstruction, symmetry, linearity, invalid data, limits, spectrum preparation, and visualization. |

`OFF-CAT-004` is not yet complete because frequency filters are out of TASK-007 scope. `OFF-CAT-005` remains unimplemented. Phase 6 awaits independent review; Phase 7 is not authorized.

## Example identifiers and disposition

| ID | Official examples | Source | Approved disposition |
|---|---|---|---|
| EX-POINT-001 | Brightness, contrast, negative, grayscale, gamma, threshold | p14 | Retain all for Member 1. |
| EX-SPATIAL-001 | Mean, Gaussian, median, sharpening, edge detection, emboss | pp14-15 | Retain all plus reusable convolution for Member 2. |
| EX-HIST-001 | Histogram/display, equalization, stretching | p15 | Retain all for Member 3. |
| EX-FREQ-001 | 2D Fourier, spectrum, low/high-pass, inverse transform | p15 | Retain all using separable educational DFT for Member 4. |
| EX-GEO-001 | Rotation, scaling/resizing, translation, interpolation | p15 | Retain all; nearest-neighbor and bilinear for Member 5. |

## Six-member allocation

| Member | Responsibility | Trace |
|---|---|---|
| 1 | Point operations | OFF-CAT-001, EX-POINT-001 |
| 2 | Spatial filtering and 2D convolution | OFF-CAT-002, EX-SPATIAL-001 |
| 3 | Histogram processing | OFF-CAT-003, EX-HIST-001 |
| 4 | Frequency-domain processing | OFF-CAT-004, EX-FREQ-001 |
| 5 | Geometric transformations | OFF-CAT-005, EX-GEO-001 |
| 6 | GUI, input/output, sequential integration, visualization and system tests | OFF-IN-*, OFF-FLOW-*, OFF-OUT-*, OFF-TEST-001 |
