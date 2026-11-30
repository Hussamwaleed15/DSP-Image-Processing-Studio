"""Foundation smoke tests; no mathematical image processing is tested here."""

import importlib
import sys
import tkinter

import matplotlib
import numpy as np
from PIL import Image


CORE_MODULES = (
    "core.image_manager",
    "core.point_operations",
    "core.spatial_filters",
    "core.histogram",
    "core.frequency_domain",
    "core.geometric",
)

UI_MODULES = ("ui.main_window", "ui.controls", "ui.image_viewer")


def test_supported_python_interpreter() -> None:
    assert sys.version_info[:2] == (3, 12)


def test_tkinter_and_tcl_are_available() -> None:
    assert tkinter.TkVersion > 0
    assert tkinter.TclVersion > 0


def test_numpy_basic_array_creation() -> None:
    array = np.array([[1, 2], [3, 4]], dtype=np.uint8)
    assert array.shape == (2, 2)
    assert array.dtype == np.uint8


def test_pillow_basic_image_creation() -> None:
    image = Image.new("RGB", (3, 2), color=(10, 20, 30))
    assert image.size == (3, 2)
    assert image.mode == "RGB"


def test_matplotlib_is_available() -> None:
    assert matplotlib.__version__


def test_core_modules_import() -> None:
    for module_name in CORE_MODULES:
        assert importlib.import_module(module_name)


def test_ui_modules_import() -> None:
    for module_name in UI_MODULES:
        assert importlib.import_module(module_name)
