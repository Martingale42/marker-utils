"""PDF cutting/splitting functionality."""

from pathlib import Path
from typing import List, Optional, Tuple

import fitz  # PyMuPDF
from rich.progress import Progress

from marker_utils.pdf_analyzer import PDFStructureAnalyzer
from marker_utils.utils import (
    ensure_output_dir,
    find_pdf_files,
    format_page_range,
    sanitize_filename,
)


def cut_command(
    input_path: Path,
    output_path: Path,
    level: int = 1,
    strategy: str = "auto",
    min_pages: int = 1,
    verbose: bool = False,
    progress: Optional[Progress] = None,
    task_id: Optional[int] = None,
) -> List[Tuple[str, int]]:
    """
    Cut PDF files into chapters/sections.

    Args:
        input_path: Input PDF file or directory
        output_path: Output directory for split PDFs
        level: Bookmark level to split at
        strategy: Splitting strategy ('auto', 'bookmark', 'pattern')
        min_pages: Minimum pages per split
        verbose: Show detailed progress
        progress: Rich progress object
        task_id: Progress task ID

    Returns:
        List of (pdf_name, num_splits) tuples
    """
    ensure_output_dir(output_path)

    # Find all PDF files to process
    pdf_files = find_pdf_files(input_path)

    if not pdf_files:
        return []

    results = []

    for pdf_file in pdf_files:
        if progress and task_id is not None:
            progress.update(task_id, description=f"Processing {pdf_file.name}...")

        try:
            # Process single PDF
            num_splits = process_single_pdf(
                pdf_file,
                output_path,
                level=level,
                strategy=strategy,
                min_pages=min_pages,
                verbose=verbose,
            )

            results.append((pdf_file.name, num_splits))

        except Exception as e:
            if verbose:
                print(f"Error processing {pdf_file.name}: {str(e)}")
            continue

    return results


def process_single_pdf(
    pdf_path: Path,
    output_dir: Path,
    level: int = 1,
    strategy: str = "auto",
    min_pages: int = 1,
    verbose: bool = False,
) -> int:
    """
    Process a single PDF file for cutting.

    Args:
        pdf_path: Path to PDF file
        output_dir: Output directory
        level: Bookmark level to split at
        strategy: Splitting strategy
        min_pages: Minimum pages per split
        verbose: Show detailed progress

    Returns:
        Number of parts created
    """
    # Create analyzer
    analyzer = PDFStructureAnalyzer(str(pdf_path))

    try:
        # Find split points
        split_points = analyzer.find_split_points(
            strategy=strategy, level=level, min_pages=min_pages
        )

        if not split_points:
            if verbose:
                print(f"No valid split points found in {pdf_path.name}")
            return 0

        # Create output directory for this PDF
        base_name = sanitize_filename(pdf_path.stem, preserve_extension=False)
        pdf_output_dir = output_dir / base_name
        ensure_output_dir(pdf_output_dir)

        # Split the PDF
        num_splits = 0

        for i, split_point in enumerate(split_points):
            # Format filename
            chapter_num = str(i).zfill(2)
            chapter_title = sanitize_filename(
                split_point["title"], preserve_extension=False
            )

            # Limit title length for filename
            if len(chapter_title) > 50:
                chapter_title = chapter_title[:47] + "___"

            output_filename = f"{chapter_num}_{chapter_title}.pdf"
            output_path = pdf_output_dir / output_filename

            # Extract pages
            extract_pages(
                analyzer.doc,
                output_path,
                split_point["start_page"],
                split_point["end_page"],
            )

            if verbose:
                page_range = format_page_range(
                    split_point["start_page"] + 1, split_point["end_page"] + 1
                )
                print(f"  Created: {output_filename} ({page_range})")

            num_splits += 1

        return num_splits

    finally:
        analyzer.close()


def extract_pages(
    doc: fitz.Document, output_path: Path, start_page: int, end_page: int
) -> None:
    """
    Extract pages from PDF and save to new file.

    Args:
        doc: Source PDF document
        output_path: Output file path
        start_page: Starting page index (0-based)
        end_page: Ending page index (0-based, inclusive)
    """
    # Create new PDF with selected pages
    output_doc = fitz.open()

    # Insert pages from source document
    output_doc.insert_pdf(doc, from_page=start_page, to_page=end_page)

    # Save the new PDF
    output_doc.save(str(output_path))
    output_doc.close()
