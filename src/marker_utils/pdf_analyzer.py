"""PDF structure analysis for intelligent splitting."""

import re
from typing import Dict, List

import fitz  # PyMuPDF


class PDFStructureAnalyzer:
    """Analyze PDF structure for splitting."""

    # Common chapter/section patterns
    CHAPTER_PATTERNS = [
        r"^Chapter\s+(\d+|[IVX]+)",
        r"^CHAPTER\s+(\d+|[IVX]+)",
        r"^Part\s+(\d+|[IVX]+)",
        r"^PART\s+(\d+|[IVX]+)",
        r"^Section\s+(\d+\.?\d*)",
        r"^SECTION\s+(\d+\.?\d*)",
        r"^Appendix\s+[A-Z]",
        r"^APPENDIX\s+[A-Z]",
        r"^\d+\.\s+[A-Z]",  # 1. Introduction
        r"^\d+\s+[A-Z]",  # 1 Introduction
    ]

    def __init__(self, pdf_path: str):
        """
        Initialize analyzer with PDF document.

        Args:
            pdf_path: Path to PDF file
        """
        self.pdf_path = pdf_path
        self.doc = fitz.open(pdf_path)
        self.bookmarks = self._extract_bookmarks()

    def _extract_bookmarks(self) -> List[Dict]:
        """
        Extract bookmarks/TOC from PDF.

        Returns:
            List of bookmark dictionaries with level, title, and page
        """
        toc = self.doc.get_toc()
        bookmarks = []

        for level, title, page in toc:
            # PyMuPDF uses 1-based page numbers in TOC
            bookmarks.append(
                {
                    "level": level,
                    "title": title,
                    "page": page - 1,  # Convert to 0-based index
                    "original_page": page,  # Keep original for display
                }
            )

        return bookmarks

    def get_bookmarks_by_level(self, level: int) -> List[Dict]:
        """
        Get bookmarks at a specific level.

        Args:
            level: Bookmark level (1=top level, 2=second level, etc.)

        Returns:
            List of bookmarks at the specified level
        """
        return [b for b in self.bookmarks if b["level"] == level]

    def find_split_points_by_bookmarks(
        self, level: int = 1, min_pages: int = 1
    ) -> List[Dict]:
        """
        Find split points based on bookmarks.

        Args:
            level: Bookmark level to split at
            min_pages: Minimum pages per split

        Returns:
            List of split point dictionaries
        """
        level_bookmarks = self.get_bookmarks_by_level(level)

        if not level_bookmarks:
            return []

        split_points = []

        for i, bookmark in enumerate(level_bookmarks):
            # Determine end page
            if i < len(level_bookmarks) - 1:
                end_page = level_bookmarks[i + 1]["page"] - 1
            else:
                end_page = len(self.doc) - 1

            # Check minimum page requirement
            num_pages = end_page - bookmark["page"] + 1
            if num_pages >= min_pages:
                split_points.append(
                    {
                        "title": bookmark["title"],
                        "start_page": bookmark["page"],
                        "end_page": end_page,
                        "num_pages": num_pages,
                        "level": bookmark["level"],
                    }
                )

        return split_points

    def find_split_points_by_patterns(self, min_pages: int = 1) -> List[Dict]:
        """
        Find split points by detecting text patterns.

        Args:
            min_pages: Minimum pages per split

        Returns:
            List of split point dictionaries
        """
        split_points = []
        current_chapter = None

        for page_num in range(len(self.doc)):
            page = self.doc[page_num]
            text = page.get_text()
            lines = text.strip().split("\n")

            # Check first few lines for chapter patterns
            for line in lines[:10]:
                line = line.strip()
                if not line:
                    continue

                # Check against patterns
                for pattern in self.CHAPTER_PATTERNS:
                    if re.match(pattern, line):
                        # Found a chapter/section heading
                        if current_chapter:
                            # Close previous chapter
                            current_chapter["end_page"] = page_num - 1
                            current_chapter["num_pages"] = (
                                current_chapter["end_page"]
                                - current_chapter["start_page"]
                                + 1
                            )

                            # Add if meets minimum page requirement
                            if current_chapter["num_pages"] >= min_pages:
                                split_points.append(current_chapter)

                        # Start new chapter
                        current_chapter = {
                            "title": self._clean_title(line),
                            "start_page": page_num,
                            "end_page": None,
                            "num_pages": None,
                            "level": 1,
                        }
                        break

                # Only check first matching line
                if current_chapter and current_chapter["start_page"] == page_num:
                    break

        # Close last chapter
        if current_chapter:
            current_chapter["end_page"] = len(self.doc) - 1
            current_chapter["num_pages"] = (
                current_chapter["end_page"] - current_chapter["start_page"] + 1
            )

            if current_chapter["num_pages"] >= min_pages:
                split_points.append(current_chapter)

        return split_points

    def find_split_points(
        self, strategy: str = "auto", level: int = 1, min_pages: int = 1
    ) -> List[Dict]:
        """
        Find split points using specified strategy.

        Args:
            strategy: 'auto', 'bookmark', or 'pattern'
            level: Bookmark level (for bookmark strategy)
            min_pages: Minimum pages per split

        Returns:
            List of split point dictionaries
        """
        if strategy == "bookmark":
            return self.find_split_points_by_bookmarks(level, min_pages)
        elif strategy == "pattern":
            return self.find_split_points_by_patterns(min_pages)
        else:  # auto
            # Try bookmarks first
            split_points = self.find_split_points_by_bookmarks(level, min_pages)

            # Fall back to patterns if no bookmarks
            if not split_points:
                split_points = self.find_split_points_by_patterns(min_pages)

            return split_points

    def _clean_title(self, title: str) -> str:
        """
        Clean title for use as filename.

        Args:
            title: Original title

        Returns:
            Cleaned title
        """
        # Remove excessive whitespace
        title = " ".join(title.split())

        # Truncate if too long
        if len(title) > 100:
            title = title[:97] + "..."

        return title

    def close(self):
        """Close the PDF document."""
        if self.doc:
            self.doc.close()
