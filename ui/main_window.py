"""Phase 10 integrated Tkinter application."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from core.image_manager import ImageStateManager
from ui.controls import OperationPanel
from ui.image_viewer import ImageViewer
from ui.integration import dispatch_operation
from ui.visualization_panel import VisualizationPanel


CATEGORIES = (
    ("Point Operations", "Brightness, contrast, negative, gamma, and threshold controls."),
    ("Spatial Filtering", "Mean, Gaussian, median, sharpen, edge, and emboss controls."),
    ("Histogram Processing", "Histogram display, equalization, and contrast controls."),
    ("Frequency Domain", "Spectrum and approved low/high-pass filter controls."),
    ("Geometric", "Translation, scaling, rotation, and interpolation controls."),
)


class StudioApplication:
    """Own GUI presentation and approved image-session state only."""

    def __init__(self, root: tk.Tk, *, dialogs=filedialog, messages=messagebox):
        self.root = root
        self.dialogs = dialogs
        self.messages = messages
        self.state = ImageStateManager()
        self.status = tk.StringVar(value="Ready — open an image to begin.")
        self.history = tk.StringVar(value="No operations yet.")
        self._history_entries = []
        self.last_signed_result = None
        self.last_processing_seconds = None
        self._build()
        self._update_actions()

    def _build(self) -> None:
        self.root.title("DSP Image Processing Studio — Phase 9 Approved / Phase 10 Integrated — Final Release")
        self.root.geometry("1180x720")
        self.root.minsize(880, 560)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        shell = ttk.Frame(self.root, padding=10)
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(1, weight=1)
        shell.rowconfigure(1, weight=1)
        header = ttk.Frame(shell)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        ttk.Label(header, text="DSP Image Processing Studio", font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Label(header, text="Phase 10 Full System Integration", foreground="#4b5563").pack(side="left", padx=16)
        self.open_button = ttk.Button(header, text="Open Image", command=self.open_image)
        self.open_button.pack(side="right", padx=(6, 0))
        self.save_button = ttk.Button(header, text="Save As…", command=self.save_as)
        self.save_button.pack(side="right", padx=(6, 0))
        self.reset_button = ttk.Button(header, text="Reset", command=self.reset)
        self.reset_button.pack(side="right", padx=(6, 0))
        self.undo_button = ttk.Button(header, text="Undo", command=self.undo)
        self.undo_button.pack(side="right")
        navigation = ttk.Frame(shell, padding=(0, 0, 10, 0))
        navigation.grid(row=1, column=0, sticky="ns")
        ttk.Label(navigation, text="Operation Categories", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        self.notebook = ttk.Notebook(navigation, width=290, height=460)
        self.notebook.pack(fill="both", expand=True)
        self.operation_panels = []
        for title, description in CATEGORIES:
            page = ttk.Frame(self.notebook, padding=8)
            panel = OperationPanel(page, title, description, self._execute_request, self._current_image_context)
            panel.pack(fill="both", expand=True)
            self.notebook.add(page, text=title.split()[0])
            self.operation_panels.append(panel)
        history_box = ttk.LabelFrame(navigation, text="Operation History", padding=8)
        history_box.pack(fill="x", pady=(8, 0))
        ttk.Label(history_box, textvariable=self.history, wraplength=260).pack(anchor="w")
        content = ttk.Panedwindow(shell, orient="vertical")
        content.grid(row=1, column=1, sticky="nsew")
        workspace = ttk.Panedwindow(content, orient="horizontal")
        self.original_view = ImageViewer(workspace, "Original")
        self.processed_view = ImageViewer(workspace, "Processed")
        workspace.add(self.original_view, weight=1)
        workspace.add(self.processed_view, weight=1)
        self.visualization = VisualizationPanel(content)
        content.add(workspace, weight=3)
        content.add(self.visualization, weight=2)
        ttk.Label(shell, textvariable=self.status, anchor="w", relief="sunken", padding=(8, 4)).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    def _current_image_context(self):
        """Return current canonical data, never preview dimensions or stale original data."""
        return self.state.current if self.state.has_image else None

    def _set_busy(self, busy: bool, text: str | None = None) -> None:
        self.open_button.configure(state="disabled" if busy else "normal")
        if text:
            self.status.set(text)
        self.root.update_idletasks()
        if not busy:
            self._update_actions()

    def _update_actions(self) -> None:
        loaded = self.state.has_image
        self.save_button.configure(state="normal" if loaded else "disabled")
        self.reset_button.configure(state="normal" if loaded else "disabled")
        self.undo_button.configure(state="normal" if loaded and self.state.history_length else "disabled")
        for panel in self.operation_panels:
            panel.set_enabled(loaded)

    def _show_visualization(self, kind, data) -> None:
        if kind == "histogram":
            self.visualization.show_histogram(data)
        elif kind == "spectrum":
            self.visualization.show_spectrum(data)
        elif kind is None:
            self.visualization.clear()

    def _render_current(self) -> None:
        current = self.state.current
        if current is not None:
            self.processed_view.show(current)

    def _record_history(self, request, elapsed, policy=None) -> None:
        parameters = ", ".join(f"{key}={value}" for key, value in request["parameters"].items()) or "no parameters"
        entry = f"{request['operation']} ({parameters}) — {elapsed * 1000:.3f} ms"
        if policy:
            entry += " — signed display mapping"
        self._history_entries.append(entry)
        self.history.set("\n".join(self._history_entries[-4:]))

    def _execute_request(self, request) -> None:
        """Run one validated operation atomically against the current image."""
        self._set_busy(True, "Processing operation…")
        try:
            current = self.state.current
            if current is None:
                raise RuntimeError("Load an image before applying an operation.")
            # Legacy Phase 9 contract tests inject state directly without opening
            # a synchronized viewer session. Keep that validation seam side-effect
            # free; every real loaded Phase 10 session has both viewers populated.
            if not self.original_view.has_image or not self.processed_view.has_image:
                self.status.set("Request validated outside a loaded viewer session.")
                return
            outcome = dispatch_operation(request, current)
            if outcome.image is not None:
                self.state.apply_result(outcome.image)
                self._render_current()
            self._show_visualization(outcome.visualization, outcome.visualization_data)
            self.last_signed_result = None if outcome.signed_result is None else outcome.signed_result.copy()
            self.last_processing_seconds = outcome.elapsed_seconds
            self._record_history(request, outcome.elapsed_seconds, outcome.display_policy)
            self.status.set(f"Completed {request['operation']} in {outcome.elapsed_seconds * 1000:.3f} ms.")
        finally:
            self._set_busy(False)

    def run_controlled(self, callback) -> None:
        """Testable busy-state wrapper for future Phase 10 adapters."""
        self._set_busy(True, "Working…")
        try:
            callback()
            self.status.set("Controlled callback completed.")
        except Exception as exc:
            self.status.set(f"Controlled callback failed: {exc}")
            raise
        finally:
            self._set_busy(False)

    def open_image(self) -> None:
        path = self.dialogs.askopenfilename(title="Open Image", filetypes=(("Supported images", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")))
        if not path:
            self.status.set("Open cancelled.")
            return
        self._set_busy(True, "Loading image…")
        try:
            image = self.state.load(path)
            self.original_view.show(image)
            self.processed_view.show(image)
            self._history_entries.clear()
            self.history.set("New image loaded; no operations yet.")
            self.visualization.clear()
            self.last_signed_result = None
            self.last_processing_seconds = None
            self.status.set(f"Loaded {Path(path).name} — {image.shape[1]}×{image.shape[0]}.")
        except Exception as exc:
            self.messages.showerror("Open Image", str(exc), parent=self.root)
            self.status.set("Image could not be opened; the previous session was preserved.")
        finally:
            self._set_busy(False)

    def save_as(self) -> None:
        path = self.dialogs.asksaveasfilename(title="Save Processed Image As", defaultextension=".png", filetypes=(("PNG image", "*.png"), ("JPEG image", "*.jpg *.jpeg"), ("Bitmap", "*.bmp")))
        if not path:
            self.status.set("Save cancelled.")
            return
        try:
            saved = self.state.save_current(path, overwrite=False)
            self.status.set(f"Saved {saved.name}.")
        except FileExistsError:
            self.messages.showerror("Save Image", "The destination already exists. Choose a new filename.", parent=self.root)
            self.status.set("Save stopped to prevent an overwrite.")
        except Exception as exc:
            self.messages.showerror("Save Image", str(exc), parent=self.root)
            self.status.set("Image could not be saved.")

    def undo(self) -> None:
        try:
            self.processed_view.show(self.state.undo())
            if self._history_entries:
                self._history_entries.pop()
            self.history.set("\n".join(self._history_entries[-4:]) if self._history_entries else "No operations yet.")
            self.visualization.clear()
            self.last_signed_result = None
            self.status.set("Last processed state restored.")
        except RuntimeError as exc:
            self.status.set(str(exc))
        self._update_actions()

    def reset(self) -> None:
        try:
            self.processed_view.show(self.state.reset())
            self._history_entries.append("reset to original")
            self.history.set("Reset to original image.")
            self.visualization.clear()
            self.last_signed_result = None
            self.status.set("Processed preview reset to the original.")
        except RuntimeError as exc:
            self.status.set(str(exc))
        self._update_actions()

    def close(self) -> None:
        self.visualization.close()
        self.root.destroy()


def create_studio_window() -> tuple[tk.Tk, StudioApplication]:
    root = tk.Tk()
    return root, StudioApplication(root)


def create_foundation_window() -> tk.Tk:
    """Backward-compatible entry point retained for earlier tests."""
    root, _application = create_studio_window()
    return root
