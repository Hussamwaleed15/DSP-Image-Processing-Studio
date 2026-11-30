# Academic and Official Requirements Mapping

## Classifications

- **DIRECTLY COVERED**: explicitly taught in the lectures/tutorials.
- **DERIVED FROM COURSE**: a straightforward image or two-dimensional extension.
- **REQUIRED ADDITIONAL KNOWLEDGE**: needed for approved scope but not explicitly taught.
- **OPTIONAL**: outside the approved baseline.

Z-transform coverage is not treated as explicit DFT or FFT coverage.

## Verified scope mapping

| Approved algorithm or behavior | Official status | Academic classification | Evidence and explanation |
|---|---|---|---|
| Brightness | Official example retained by decision | DERIVED FROM COURSE | Amplitude addition/scaling, Lecture 2 pp17,20. |
| Contrast | Official example retained by decision | DERIVED FROM COURSE | Amplitude scaling, Lecture 2 p20; midpoint mapping is image-specific. |
| Negative | Official example retained by decision | DERIVED FROM COURSE | Amplitude reversal, Lecture 2 p21 and Tutorial 2 p1; image offset is additional. |
| Grayscale | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Lecture 1 p4 identifies brightness images; RGB weighting is absent. |
| Gamma correction | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Nonlinearity is covered in Lecture 4; power-law image mapping is absent. |
| Thresholding | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | No threshold algorithm is supplied. |
| 2D convolution | Supporting core | DERIVED FROM COURSE | 1D convolution: Lecture 5 and Tutorial 5; two spatial indices: Lecture 1 p4. |
| Mean filter | Official example retained by decision | DERIVED FROM COURSE | Moving average, Lecture 2 pp11-13, extended to 2D. |
| Gaussian filter | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Gaussian kernel construction is absent. |
| Median filter | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Order-statistic filtering is absent. |
| Sharpening | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Enhancement is named at Lecture 1 p5; kernels are absent. |
| Edge detection | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Edge effects are named at Lecture 1 p5; gradient kernels are absent. |
| Emboss | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Not present in course material. |
| Histogram count/display | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Intensity frequency counting is absent. |
| Histogram equalization | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | CDF mapping is absent. |
| Contrast stretching | Official example retained by decision | DERIVED FROM COURSE | Amplitude scaling is taught; min/max normalization is image-specific. |
| DFT/IDFT | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Frequency concepts/filter categories: Lecture 2 pp14-16,24. Lecture 6 is Z-transform, not DFT/FFT. |
| Separable 2D DFT | Approved educational method | REQUIRED ADDITIONAL KNOWLEDGE | Separability must be introduced and manually demonstrated. |
| Magnitude spectrum | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Complex magnitude/log display are absent. |
| Low/high-pass masks | Official example retained by decision | DERIVED FROM COURSE | Categories are direct at Lecture 2 p24; 2D masks are additional. |
| Translation | Official example retained by decision | DERIVED FROM COURSE | Shifting: Lecture 2 pp17-18 and Tutorial 2. |
| Scaling/resizing | Official example retained by decision | DERIVED FROM COURSE | Scaling/interpolation: Lecture 2 pp19,28-29; 2D mapping is additional. |
| Nearest-neighbor interpolation | Approved interpolation method | DERIVED FROM COURSE | Zero-order hold, Lecture 2 pp28-29. |
| Bilinear interpolation | Approved interpolation method | DERIVED FROM COURSE | Linear interpolation, Lecture 2 p29, applied along two axes. |
| Rotation/inverse mapping | Official example retained by decision | REQUIRED ADDITIONAL KNOWLEDGE | Rotation matrices and inverse mapping are absent. |
| Downsampling alias demonstration | Approved teaching evidence | DIRECTLY COVERED foundation | Lecture 3 pp2-20 and Tutorial 3. |
| Sequential processing | Official mandatory behavior | REQUIRED ADDITIONAL KNOWLEDGE | GUI state management is outside the DSP lectures. |
| Comparison/save/visualization | Official mandatory output | REQUIRED ADDITIONAL KNOWLEDGE | Integration behavior rather than DSP mathematics. |

## Official trace

The five categories are mandatory under `OFF-CAT-001` to `OFF-CAT-005` in `DSP Projects.pdf` pp14-15. Inputs, outputs, evaluation, restrictions, explanation, and testing obligations appear on pp16-17. Individual operations are examples; retaining all of them is an approved scope decision.

## Phase 3 implementation note

The six point-operation rows are now implemented with the classifications above. `POINT_OPERATIONS.md` gives exact formulas and makes clear that RGB weights, power-law gamma, and binary thresholding are additional required knowledge; it does not upgrade those topics to direct course coverage.

## Phase 4 implementation note

Reusable 2-D convolution and mean blur are **DERIVED FROM COURSE** from one-dimensional convolution/moving-average material plus the additional 2-D image convention. Gaussian blur, median filtering, sharpening kernels, Sobel edges, emboss, and the approved zero-padding boundary are **REQUIRED ADDITIONAL KNOWLEDGE**. The one-dimensional lecture does not by itself teach every two-dimensional kernel or boundary rule.

## Phase 5 implementation note

Histogram counting/display and CDF-min equalization are **REQUIRED ADDITIONAL KNOWLEDGE**: they are retained official Project 6 examples, but the lectures do not supply their algorithms. Contrast stretching is **DERIVED FROM COURSE** amplitude scaling with an explicitly taught image-specific min/max normalization. `HISTOGRAM_PROCESSING.md` introduces these foundations and manual examples before code evidence.

## Additional knowledge to teach before code

Pixel/channel representation, clipping, RGB-to-grayscale coefficients, gamma, thresholds, padding, Gaussian weights, median selection, histogram/CDF processing, complex exponentials, DFT/IDFT, separability, frequency centering/masks, coordinate matrices, inverse mapping, and interpolation require explanations and manual examples before implementation.
