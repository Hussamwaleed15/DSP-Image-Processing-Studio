# Phase 9 GUI Architecture

## TASK-010-R2 validation context

`OperationPanel` remains a presentation/request-construction component and does not dispatch algorithms. `StudioApplication` supplies a read-only copy of the current canonical image for approved image-dependent validation. Frequency cutoffs therefore use current processing dimensions, never the original image or resized preview. Histogram and frequency requests enforce the approved grayscale and educational DFT dimension contracts. Production processing remains deferred to Phase 10.

The interface uses Python Tkinter/ttk and keeps five concerns separate:

1. `core/` remains the approved mathematical and image-state layer.
2. `ui/image_viewer.py` creates display-only, aspect-preserving Pillow previews from copies.
3. `ui/controls.py` contains reusable fields and pure parameter parsers.
4. `ui/main_window.py` owns layout, dialogs, status, session presentation, and safe file actions.
5. Full operation dispatch is intentionally deferred to Phase 10.

The window contains five clearly labeled operation-category tabs, original and processed viewers, open/save/reset/undo controls, history presentation, and a status bar. Category panels explicitly state that dispatch is deferred; no unconnected control is presented as functional.

Image previews never replace or resize canonical arrays. Open failures preserve the previous `ImageStateManager` session. Save uses the approved manager with `overwrite=False`, so an existing destination is rejected rather than silently replaced.

The busy helper disables the open action during loading and restores action state in a `finally` block. Phase 10 may extend this seam for long-running operation dispatch without moving mathematics into GUI callbacks.

R1 adds schema-driven operation configuration panels for all five categories and a vertically embedded `VisualizationPanel` backed by a single reusable `FigureCanvasTkAgg`. Validated request payloads terminate at a controlled Phase 9 callback seam; no mathematical dispatch occurs. The visualization panel accepts only precomputed histogram or spectrum arrays and owns clear/replacement/cleanup behavior.
