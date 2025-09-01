"""Tests for rename functionality."""

from marker_utils.utils import generate_unique_filename, sanitize_filename


def test_sanitize_filename():
    """Test filename sanitization."""
    # Test basic sanitization
    assert sanitize_filename("My File.pdf") == "My_File.pdf"
    assert sanitize_filename("File-Name (2024).pdf") == "File_Name__2024_.pdf"
    assert sanitize_filename("G'eron - Hands-On ML.pdf") == "G_eron___Hands_On_ML.pdf"

    # Test special characters
    assert sanitize_filename("File@#$%^&*.pdf") == "File_.pdf"
    assert sanitize_filename("Multiple   Spaces.pdf") == "Multiple_Spaces.pdf"
    assert sanitize_filename("___Leading_Trailing___.pdf") == "Leading_Trailing.pdf"

    # Test edge cases
    assert sanitize_filename("@@@.pdf") == "unnamed.pdf"
    assert sanitize_filename(".pdf") == "unnamed.pdf"

    # Test without extension preservation
    assert sanitize_filename("My File.pdf", preserve_extension=False) == "My_File_pdf"


def test_generate_unique_filename(tmp_path):
    """Test unique filename generation."""
    # Create a test file
    existing_file = tmp_path / "test.pdf"
    existing_file.touch()

    # Test generating unique filename
    unique_path = generate_unique_filename(tmp_path, "test", ".pdf")
    assert unique_path.name == "test_1.pdf"

    # Create the unique file and test again
    unique_path.touch()
    unique_path2 = generate_unique_filename(tmp_path, "test", ".pdf")
    assert unique_path2.name == "test_2.pdf"

    # Test with non-existing filename
    new_path = generate_unique_filename(tmp_path, "new_file", ".pdf")
    assert new_path.name == "new_file.pdf"
