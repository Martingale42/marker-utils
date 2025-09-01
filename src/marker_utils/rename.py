"""PDF rename functionality."""

import shutil
from pathlib import Path
from typing import List, Tuple

from marker_utils.utils import (
    ensure_output_dir,
    find_pdf_files,
    generate_unique_filename,
    sanitize_filename,
)


def rename_command(
    input_path: Path, output_path: Path, verbose: bool = False
) -> List[Tuple[str, str]]:
    """
    Rename PDF files to safe filenames.

    Args:
        input_path: Input PDF file or directory
        output_path: Output directory
        verbose: Show detailed progress

    Returns:
        List of (old_name, new_name) tuples for renamed files
    """
    ensure_output_dir(output_path)

    # Find all PDF files to process
    pdf_files = find_pdf_files(input_path)

    if not pdf_files:
        return []

    renamed_files = []

    for pdf_file in pdf_files:
        old_name = pdf_file.name

        # Sanitize the filename
        new_name = sanitize_filename(old_name)

        # Skip if name doesn't change
        if new_name == old_name and input_path == output_path:
            if verbose:
                print(f"Skipping {old_name} (already sanitized)")
            continue

        # Generate unique output path
        output_file = generate_unique_filename(output_path, new_name[:-4], ".pdf")

        # Copy or move the file
        if input_path == output_path:
            # If same directory, rename in place
            if pdf_file != output_file:
                shutil.move(str(pdf_file), str(output_file))
                renamed_files.append((old_name, output_file.name))
        else:
            # Copy to new directory
            shutil.copy2(str(pdf_file), str(output_file))
            renamed_files.append((old_name, output_file.name))

        if verbose:
            print(f"Renamed: {old_name} → {output_file.name}")

    return renamed_files
