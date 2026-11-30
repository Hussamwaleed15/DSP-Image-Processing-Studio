"""Launch the final DSP Image Processing Studio desktop application."""

from ui.main_window import create_studio_window


def main() -> None:
    """Create the Phase 9 window and enter Tkinter's event loop."""
    window, _application = create_studio_window()
    window.mainloop()


if __name__ == "__main__":
    main()
