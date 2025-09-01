"""Tests for PDF analyzer functionality."""

from marker_utils.pdf_analyzer import PDFStructureAnalyzer


def test_clean_title():
    """Test title cleaning for filenames."""
    analyzer = PDFStructureAnalyzer.__new__(PDFStructureAnalyzer)

    # Test basic cleaning
    assert analyzer._clean_title("Chapter 1: Introduction") == "Chapter 1: Introduction"
    assert analyzer._clean_title("  Multiple   Spaces  ") == "Multiple Spaces"

    # Test long title truncation
    long_title = "A" * 150
    cleaned = analyzer._clean_title(long_title)
    assert len(cleaned) == 100
    assert cleaned.endswith("...")

    # Test newlines and tabs
    assert analyzer._clean_title("Title\nWith\tWhitespace") == "Title With Whitespace"


def test_chapter_patterns():
    """Test chapter pattern matching."""
    import re

    patterns = PDFStructureAnalyzer.CHAPTER_PATTERNS

    # Test cases that should match
    test_matches = [
        "Chapter 1",
        "CHAPTER 10",
        "Chapter IV",
        "Part 1",
        "PART III",
        "Section 1.2",
        "SECTION 3.4.5",
        "Appendix A",
        "APPENDIX B",
        "1. Introduction",
        "10 Methods",
    ]

    for test_str in test_matches:
        matched = False
        for pattern in patterns:
            if re.match(pattern, test_str):
                matched = True
                break
        assert matched, f"'{test_str}' should match a chapter pattern"

    # Test cases that should NOT match
    test_no_matches = [
        "chapter 1",  # lowercase
        "In Chapter 1",  # Not at start
        "Section",  # No number
        "1.2.3.4",  # Just numbers
    ]

    for test_str in test_no_matches:
        matched = False
        for pattern in patterns:
            if re.match(pattern, test_str):
                matched = True
                break
        assert not matched, f"'{test_str}' should NOT match a chapter pattern"
