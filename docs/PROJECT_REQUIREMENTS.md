# DSP Image Processing Studio Verified Requirements

## Authoritative source

The official assignment is `DSP Projects.pdf`, Project 6, **Image Processing Studio**, PDF pages 14-17. The project title is “Build Your Own Digital Image Editor Using DSP.”

The source requires operations from five categories. The operations beneath each category are introduced by **Examples**; the categories are mandatory, but every listed example is not independently mandatory. The approved project baseline nevertheless retains the complete example set as a deliberate team scope decision.

## Official mandatory requirements

### Mandatory processing categories

| ID | Requirement | Source |
|---|---|---|
| OFF-CAT-001 | Provide point operations that modify individual pixel values. | DSP Projects.pdf p14 |
| OFF-CAT-002 | Provide spatial filtering using neighboring pixels. | pp14-15 |
| OFF-CAT-003 | Provide histogram processing that analyzes or modifies intensity distributions. | p15 |
| OFF-CAT-004 | Provide frequency-domain image processing. | p15 |
| OFF-CAT-005 | Provide geometric transformations. | p15 |

### Mandatory input, workflow, and output behavior

| ID | Requirement | Source |
|---|---|---|
| OFF-IN-001 | Accept an image selected by the user. | p16 |
| OFF-IN-002 | Support common formats; PNG, JPEG, and BMP are named. | p16 |
| OFF-FLOW-001 | Allow multiple operations on one image. | pp16-17 |
| OFF-FLOW-002 | Demonstrate individual and combined operations. | p17 |
| OFF-TEST-001 | Test different grayscale and color images. | p17 |
| OFF-OUT-001 | Produce the processed image. | p16 |
| OFF-OUT-002 | Show original and processed images for visual comparison. | p16 |
| OFF-OUT-003 | Allow the result to be saved. | p16 |
| OFF-OUT-004 | For selected operations, show relevant histograms or frequency spectra. | p16 |

### Mandatory implementation restrictions

| ID | Requirement | Source |
|---|---|---|
| OFF-IMP-001 | Implement core image-processing operations from scratch. | p16 |
| OFF-IMP-002 | Do not use ready-made image-processing functions for required operations. | p16 |
| OFF-IMP-003 | Basic image loading, display, and saving libraries are allowed. | p16 |
| OFF-IMP-004 | Basic numerical operations and data structures are allowed. | p16 |
| OFF-IMP-005 | The mathematical implementation must be the students’ own. | p16 |
| OFF-IMP-006 | Calling an existing image-processing function does not count as implementation. | p17 |
| OFF-EXPL-001 | Explain the mathematical principles behind implementations. | p17 |

### Official evaluation criteria

| ID | Criterion | Source |
|---|---|---|
| OFF-EVAL-001 | Correctness of operations. | p16 |
| OFF-EVAL-002 | Quality of resulting images. | p16 |
| OFF-EVAL-003 | Understanding of DSP concepts. | p16 |
| OFF-EVAL-004 | Ability to combine operations. | p16 |
| OFF-EVAL-005 | Processing speed and computational efficiency. | p16 |
| OFF-EVAL-006 | Usability and visual presentation. | p16 |

## Official examples

| Category | Examples in the source | Source |
|---|---|---|
| Point | Brightness/contrast, negative, grayscale, gamma, thresholding | p14 |
| Spatial | Mean/Gaussian blur, median, sharpening, edge detection, emboss | pp14-15 |
| Histogram | Generation/visualization, equalization, contrast stretching | p15 |
| Frequency | 2D Fourier transform, magnitude spectrum, low/high-pass filters, inverse transform | p15 |
| Geometry | Rotation, scaling/resizing, translation, interpolation | p15 |

## Approved decisions beyond the official minimum

The supervisor-approved baseline retains every official example because it gives Members 1-5 balanced, coherent academic contributions. Member 6 owns the GUI and system integration. Python, Tkinter/ttk, NumPy for basic numerical work, Pillow for I/O/display, Matplotlib for visualization, and pytest for tests are approved team decisions rather than official mandates.

Sequential history, undo, reset, processing-time display, image information, validation, error handling, and preservation of the original are approved integration features. They support usability and evidence but are not separate official requirements.

Optional enhancements excluded from the baseline include FFT, advanced/adaptive filters, high-order interpolation, machine learning, GPU frameworks, databases, cloud services, authentication, and decorative features unrelated to mathematical demonstration.

Removing an approved baseline operation requires explicit supervisor approval even though the official operation lists are examples.
