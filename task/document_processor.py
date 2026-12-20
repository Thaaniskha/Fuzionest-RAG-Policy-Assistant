"""Read a policy PDF and split its text into page-aware sections."""

import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader


def _looks_like_heading(line: str) -> bool:
    """Recognize common numbered and all-caps PDF section headings."""
    line = line.strip()
    if not line or len(line) > 120:
        return False
    if re.match(r"^(?:\d+(?:\.\d+)+[.)]?|\d+[.)])\s+\S", line):
        return True

    letters = [character for character in line if character.isalpha()]
    return (
        len(line.split()) <= 14
        and len(letters) >= 3
        and line == line.upper()
        and not line.endswith((".", "!", "?"))
    )


def _split_section(text: str, max_characters: int = 1200) -> list[str]:
    """Split a section at sentence or paragraph boundaries with small overlap."""
    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text)
        if sentence.strip()
    ]
    chunks: list[str] = []
    current: list[str] = []

    for sentence in sentences:
        candidate = " ".join([*current, sentence])
        if current and len(candidate) > max_characters:
            chunks.append(" ".join(current))
            previous_sentence = current[-1]
            current = [previous_sentence] if len(previous_sentence) <= 180 else []
        current.append(sentence)

    if current:
        chunks.append(" ".join(current))
    return chunks


def process_pdf(pdf_path: str | Path) -> list[dict[str, Any]]:
    """Extract text, keeping the PDF page number and nearest section heading."""
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"Policy PDF was not found: {path}")

    reader = PdfReader(str(path))
    chunks: list[dict[str, Any]] = []
    chunk_number = 0
    current_section = "Introduction"

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if not page_text.strip():
            continue

        section_lines: list[str] = []

        def save_section() -> None:
            nonlocal chunk_number
            section_text = "\n".join(section_lines).strip()
            if not section_text or section_text == current_section:
                return
            for text in _split_section(section_text):
                chunk_number += 1
                chunks.append(
                    {
                        "id": f"page-{page_number}-chunk-{chunk_number}",
                        "text": text,
                        "page_number": page_number,
                        "section": current_section,
                    }
                )

        for line in page_text.splitlines():
            clean_line = line.strip()
            if not clean_line:
                continue
            if _looks_like_heading(clean_line):
                save_section()
                current_section = clean_line
                section_lines = []
            else:
                section_lines.append(clean_line)

        save_section()

    if not chunks:
        raise ValueError(
            f"No selectable text was found in {path.name}. "
            "The PDF may contain scanned images instead of text."
        )
    return chunks
