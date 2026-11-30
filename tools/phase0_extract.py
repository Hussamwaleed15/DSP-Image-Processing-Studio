"""Extract PDF text and build low-resolution page contact sheets for Phase 0 review."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw


DOWNLOADS = Path.home() / "Downloads"
PROJECT = Path(__file__).resolve().parents[1]
EVIDENCE = PROJECT / "docs" / "phase0_evidence"
PDF_NAMES = [
    "Lecture 1 - Basic Concepts.pdf",
    "Lecture 2 - Basic Concepts.pdf",
    "Lecture 3 - Sampling.pdf",
    "Lecture 4 - System Properties.pdf",
    "Lecture 5 - Convolution Sum.pdf",
    "Lecture 6 - Z-Transform.pdf",
    "Tutorial 1 - Basic Concepts.pdf",
    "Tutorial 2 - Basic Concepts.pdf",
    "Tutorial 3 - Sampling.pdf",
    "Tutorial 4 - System Properties.pdf",
    "Tutorial 5 - Convolution.pdf",
]


def safe_stem(name: str) -> str:
    return Path(name).stem.lower().replace(" ", "_").replace("-", "_")


def extract_text(pdf_path: Path, output_path: Path) -> None:
    from pypdf import PdfReader

    reader = PdfReader(pdf_path)
    parts: list[str] = []
    for page_number, page in enumerate(reader.pages, start=1):
        parts.append(f"\n===== PDF PAGE {page_number} =====\n")
        parts.append(page.extract_text() or "[NO EXTRACTABLE TEXT]")
        parts.append("\n")
    output_path.write_text("".join(parts), encoding="utf-8")


def render_pages(pdf_path: Path, page_dir: Path) -> list[Path]:
    page_dir.mkdir(parents=True, exist_ok=True)
    prefix = page_dir / "page"
    subprocess.run(
        ["pdftoppm", "-jpeg", "-r", "55", str(pdf_path), str(prefix)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    return sorted(page_dir.glob("page-*.jpg"))


def build_contact_sheets(page_paths: list[Path], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    per_sheet = 12
    columns = 3
    cell_width = 310
    cell_height = 450
    for offset in range(0, len(page_paths), per_sheet):
        group = page_paths[offset : offset + per_sheet]
        rows = (len(group) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * cell_width, rows * cell_height), "white")
        draw = ImageDraw.Draw(sheet)
        for index, page_path in enumerate(group):
            image = Image.open(page_path).convert("RGB")
            image.thumbnail((cell_width - 20, cell_height - 35))
            x = (index % columns) * cell_width + (cell_width - image.width) // 2
            y = (index // columns) * cell_height + 25
            sheet.paste(image, (x, y))
            page_number = offset + index + 1
            draw.text((x, 5 + (index // columns) * cell_height), f"Page {page_number}", fill="black")
        sheet_number = offset // per_sheet + 1
        sheet.save(output_dir / f"contact_{sheet_number:02d}.jpg", quality=88)


def build_document_overview(contact_dir: Path, output_path: Path) -> None:
    contacts = [Image.open(path).convert("RGB") for path in sorted(contact_dir.glob("contact_*.jpg"))]
    if not contacts:
        return
    target_width = 930
    resized: list[Image.Image] = []
    for contact in contacts:
        height = round(contact.height * target_width / contact.width)
        resized.append(contact.resize((target_width, height)))
    overview = Image.new("RGB", (target_width, sum(image.height for image in resized)), "white")
    y = 0
    for image in resized:
        overview.paste(image, (0, y))
        y += image.height
    overview.save(output_path, quality=90)


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    for name in PDF_NAMES:
        pdf_path = DOWNLOADS / name
        if not pdf_path.exists():
            print(f"MISSING: {pdf_path}")
            continue
        stem = safe_stem(name)
        document_dir = EVIDENCE / stem
        document_dir.mkdir(parents=True, exist_ok=True)
        extract_text(pdf_path, document_dir / "extracted_text.txt")
        pages = render_pages(pdf_path, document_dir / "pages")
        build_contact_sheets(pages, document_dir / "contacts")
        build_document_overview(document_dir / "contacts", document_dir / "overview.jpg")
        print(f"PROCESSED: {name} ({len(pages)} pages)")


if __name__ == "__main__":
    sys.path.insert(0, os.environ["DSP_PHASE0_PYPDF"])
    main()
