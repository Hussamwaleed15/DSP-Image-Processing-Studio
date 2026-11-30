import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

import core.image_manager as manager
from core.frequency_domain import signed_frequency_display
from core.image_manager import ImageStateManager, load_image, save_image
from core.point_operations import negative


GRAY = np.arange(48, dtype=np.uint8).reshape(6, 8)
RGB = np.dstack((GRAY, np.flipud(GRAY), np.fliplr(GRAY)))


@pytest.mark.parametrize("extension", [".png", ".jpg", ".bmp"])
def test_atomic_save_new_destination(extension, tmp_path):
    target = tmp_path / f"new{extension}"
    assert save_image(RGB, target) == target
    assert target.is_file() and load_image(target).shape == RGB.shape
    assert not list(tmp_path.glob(f".{target.stem}.*{extension}"))


@pytest.mark.parametrize("extension", [".png", ".jpg", ".bmp"])
def test_atomic_save_replaces_existing_when_authorized(extension, tmp_path):
    target = tmp_path / f"existing{extension}"
    target.write_bytes(b"old bytes")
    save_image(RGB, target, overwrite=True)
    assert target.read_bytes() != b"old bytes"
    assert load_image(target).shape == RGB.shape


def test_atomic_save_refuses_existing_without_overwrite(tmp_path):
    target = tmp_path / "existing.png"
    target.write_bytes(b"preserve")
    with pytest.raises(FileExistsError):
        save_image(GRAY, target)
    assert target.read_bytes() == b"preserve"


def test_atomic_encoding_failure_preserves_destination_and_cleans_temp(tmp_path, monkeypatch):
    target = tmp_path / "existing.png"
    target.write_bytes(b"preserve")
    def fail(*_args, **_kwargs):
        raise OSError("injected encoding failure")
    monkeypatch.setattr(Image.Image, "save", fail)
    with pytest.raises(ValueError, match="could not be saved"):
        save_image(GRAY, target, overwrite=True)
    assert target.read_bytes() == b"preserve"
    assert list(tmp_path.iterdir()) == [target]


def test_atomic_fsync_failure_preserves_destination_and_cleans_temp(tmp_path, monkeypatch):
    target = tmp_path / "existing.bmp"
    target.write_bytes(b"preserve")
    monkeypatch.setattr(manager.os, "fsync", lambda _fd: (_ for _ in ()).throw(OSError("write failure")))
    with pytest.raises(ValueError):
        save_image(GRAY, target, overwrite=True)
    assert target.read_bytes() == b"preserve"
    assert list(tmp_path.iterdir()) == [target]


def test_atomic_replace_failure_preserves_destination_and_cleans_temp(tmp_path, monkeypatch):
    target = tmp_path / "existing.png"
    target.write_bytes(b"preserve")
    monkeypatch.setattr(manager.os, "replace", lambda *_args: (_ for _ in ()).throw(PermissionError("replace denied")))
    with pytest.raises(ValueError):
        save_image(GRAY, target, overwrite=True)
    assert target.read_bytes() == b"preserve"
    assert list(tmp_path.iterdir()) == [target]


def test_atomic_replace_failure_leaves_no_new_destination(tmp_path, monkeypatch):
    target = tmp_path / "new.png"
    monkeypatch.setattr(manager.os, "replace", lambda *_args: (_ for _ in ()).throw(OSError("replace failed")))
    with pytest.raises(ValueError):
        save_image(GRAY, target)
    assert not target.exists() and not list(tmp_path.iterdir())


def test_source_protection_precedes_temporary_creation(tmp_path):
    source = tmp_path / "source.png"
    Image.fromarray(GRAY).save(source)
    before = source.read_bytes()
    with pytest.raises(ValueError, match="source image"):
        save_image(GRAY, source, source_path=source, overwrite=True)
    assert source.read_bytes() == before and list(tmp_path.iterdir()) == [source]


def test_missing_destination_directory_creates_no_artifact(tmp_path):
    with pytest.raises(ValueError, match="does not exist"):
        save_image(GRAY, tmp_path / "missing" / "x.png")
    assert not (tmp_path / "missing").exists()


@pytest.mark.parametrize("payload", [b"", b"not an image", b"\x89PNG\r\n\x1a\ntruncated"])
def test_empty_corrupt_and_truncated_inputs(payload, tmp_path):
    path = tmp_path / "bad.png"
    path.write_bytes(payload)
    with pytest.raises(ValueError, match="corrupted|cannot be decoded"):
        load_image(path)


def test_failed_load_preserves_active_session(tmp_path):
    valid = tmp_path / "valid.png"
    invalid = tmp_path / "invalid.png"
    Image.fromarray(RGB).save(valid)
    invalid.write_bytes(b"broken")
    state = ImageStateManager()
    state.load(valid)
    state.apply_result(negative(state.current))
    original, current, history = state.original, state.current, state.history_length
    with pytest.raises(ValueError):
        state.load(invalid)
    assert np.array_equal(state.original, original)
    assert np.array_equal(state.current, current)
    assert state.history_length == history


@pytest.mark.parametrize("values,expected", [
    (np.zeros((2, 2)), np.full((2, 2), 128, dtype=np.uint8)),
    (np.array([[-2.0, 0.0, 2.0]]), np.array([[1, 128, 255]], dtype=np.uint8)),
    (np.array([[-4.0, 1.0]]), np.array([[1, 160]], dtype=np.uint8)),
])
def test_signed_display_policy_boundaries(values, expected):
    assert np.array_equal(signed_frequency_display(values), expected)


def test_repeated_state_operations_enforce_history_capacity():
    state = ImageStateManager(history_limit=10)
    state._original = GRAY.copy()
    state._current = GRAY.copy()
    for _ in range(100):
        state.apply_result(negative(state.current))
    assert state.history_length == 10
    for _ in range(10):
        state.undo()
    assert state.history_length == 0


def test_repeated_atomic_saves_leave_no_temporary_files(tmp_path):
    for index in range(50):
        save_image(RGB, tmp_path / f"save-{index}.png")
    assert len(list(tmp_path.glob("save-*.png"))) == 50
    assert not list(tmp_path.glob(".*.png"))
