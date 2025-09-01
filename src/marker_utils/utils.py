"""Shared utilities for marker-utils."""

import os
import re
from pathlib import Path
from typing import List


def ensure_output_dir(output_dir: Path) -> None:
    """Create output directory if it doesn't exist."""
    output_dir.mkdir(parents=True, exist_ok=True)


def is_pdf_file(file_path: Path) -> bool:
    """Check if a file is a PDF."""
    return file_path.is_file() and file_path.suffix.lower() == ".pdf"


def find_pdf_files(input_path: Path) -> List[Path]:
    """Find all PDF files in a directory or return single PDF."""
    if input_path.is_file():
        if is_pdf_file(input_path):
            return [input_path]
        else:
            raise ValueError(f"Not a PDF file: {input_path}")
    elif input_path.is_dir():
        pdf_files = list(input_path.glob("*.pdf"))
        pdf_files.extend(list(input_path.glob("*.PDF")))
        return sorted(set(pdf_files))
    else:
        raise ValueError(f"Path does not exist: {input_path}")


def sanitize_filename(filename: str, preserve_extension: bool = True) -> str:
    """
    Sanitize filename by replacing special characters with underscores.

    Args:
        filename: Original filename
        preserve_extension: Whether to preserve file extension

    Returns:
        Sanitized filename
    """
    if preserve_extension and "." in filename:
        name, ext = os.path.splitext(filename)
    else:
        name = filename
        ext = ""

    # Replace various special characters with underscore
    # Keep alphanumeric, underscore
    sanitized = re.sub(r"[^\w\s]", "_", name)

    # Replace spaces with underscore
    sanitized = re.sub(r"\s+", "_", sanitized)

    # Replace multiple underscores with single underscore
    sanitized = re.sub(r"_+", "_", sanitized)

    # Remove leading/trailing underscores
    sanitized = sanitized.strip("_")

    # Ensure filename is not empty
    if not sanitized:
        sanitized = "unnamed"

    return sanitized + ext


def generate_unique_filename(
    output_dir: Path, base_name: str, extension: str = ".pdf"
) -> Path:
    """
    Generate a unique filename by adding counter if necessary.

    Args:
        output_dir: Directory where file will be saved
        base_name: Base name for the file
        extension: File extension

    Returns:
        Unique file path
    """
    output_path = output_dir / f"{base_name}{extension}"

    if not output_path.exists():
        return output_path

    counter = 1
    while True:
        output_path = output_dir / f"{base_name}_{counter}{extension}"
        if not output_path.exists():
            return output_path
        counter += 1

        # Safety check to avoid infinite loop
        if counter > 1000:
            raise RuntimeError(f"Could not generate unique filename for {base_name}")


def format_page_range(start: int, end: int) -> str:
    """Format page range for display."""
    if start == end:
        return f"p{start}"
    return f"p{start}-{end}"
