# marker-utils

A powerful Python utility tool for PDF file management with two main features:
- **Rename**: Convert PDF filenames to safe, filesystem-friendly names
- **Cut**: Intelligently split PDF files by chapters or sections

## Features

### 📝 Rename Command
- Sanitizes filenames by replacing spaces, special characters, and dashes with underscores
- Handles both single files and entire directories
- Prevents naming conflicts with automatic counter suffixes
- Preserves file extensions

### ✂️ Cut Command
- **Smart Detection**: Automatically detects chapter/section boundaries using:
  - PDF bookmarks/table of contents (primary method)
  - Text pattern recognition (fallback method)
- **Flexible Splitting**: Configure splitting depth (chapters, sections, subsections)
- **Multiple Strategies**: Choose between automatic, bookmark-based, or pattern-based splitting
- **Batch Processing**: Process single PDFs or entire directories
- **Organized Output**: Creates structured output directories with numbered, descriptive filenames

## Installation

### Prerequisites
- Python 3.10 or higher
- PyMuPDF (automatically installed)

### Install from source
```bash
git clone https://github.com/yourusername/marker-utils.git
cd marker-utils
uv pip install -e .
```

Or using pip:
```bash
cd marker-utils
pip install -e .
```

## Usage

### Basic Commands

#### Rename PDFs

**Single file:**
```bash
marker_util rename --input_dir "My Book (2024).pdf" --output_dir ./
# Output: My_Book__2024_.pdf
```

**Directory of PDFs:**
```bash
marker_util rename --input_dir /path/to/pdfs/ --output_dir ./renamed/
```

#### Cut PDFs

**Single PDF by chapters:**
```bash
marker_util cut --input_dir book.pdf --output_dir ./chapters/
```

**Directory of PDFs:**
```bash
marker_util cut --input_dir /pdf/folder/ --output_dir ./split/
```

### Advanced Options

#### Cut Command Options

**Split by different levels:**
```bash
# Split by top-level chapters (default)
marker_util cut --input_dir book.pdf --output_dir ./chapters/ --level 1

# Split by sections (second level)
marker_util cut --input_dir book.pdf --output_dir ./sections/ --level 2

# Split by subsections (third level)
marker_util cut --input_dir book.pdf --output_dir ./subsections/ --level 3
```

**Choose splitting strategy:**
```bash
# Automatic (try bookmarks first, fall back to patterns)
marker_util cut --input_dir book.pdf --output_dir ./output/ --strategy auto

# Use only bookmarks
marker_util cut --input_dir book.pdf --output_dir ./output/ --strategy bookmark

# Use only text pattern detection
marker_util cut --input_dir book.pdf --output_dir ./output/ --strategy pattern
```

**Set minimum pages per split:**
```bash
# Only create splits with at least 5 pages
marker_util cut --input_dir book.pdf --output_dir ./output/ --min_pages 5
```

**Verbose output:**
```bash
marker_util cut --input_dir book.pdf --output_dir ./output/ --verbose
```

### Output Structure

When cutting a PDF, the tool creates an organized directory structure:

```
output_dir/
├── Think_Bayes/
│   ├── 00_Copyright.pdf
│   ├── 01_Table_of_Contents.pdf
│   ├── 02_Preface.pdf
│   ├── 03_Chapter_1_Probability.pdf
│   ├── 04_Chapter_2_Bayes_Theorem.pdf
│   └── ...
└── Programming_Rust/
    ├── 00_Cover.pdf
    ├── 01_Preface.pdf
    ├── 02_Chapter_1_Systems_Programmers.pdf
    └── ...
```

## Examples

### Example 1: Clean up PDF filenames in a directory

```bash
# Original files:
# - "Allen B. Downey - Think Bayes (2021).pdf"
# - "G'eron - Hands-On ML 3rd Ed.pdf"
# - "Murphy - Probabilistic ML@2022.pdf"

marker_util rename --input_dir ./books/ --output_dir ./clean_books/

# Result:
# - "Allen_B__Downey___Think_Bayes__2021_.pdf"
# - "G_eron___Hands_On_ML_3rd_Ed.pdf"
# - "Murphy___Probabilistic_ML_2022.pdf"
```

### Example 2: Split a textbook by chapters

```bash
marker_util cut --input_dir "Think_Bayes.pdf" --output_dir ./study_materials/

# Creates:
# study_materials/Think_Bayes/
#   00_Copyright.pdf (pages 1-4)
#   01_Table_of_Contents.pdf (pages 5-10)
#   02_Preface.pdf (pages 11-16)
#   03_Chapter_1_Probability.pdf (pages 17-30)
#   04_Chapter_2_Bayes_Theorem.pdf (pages 31-45)
#   ...
```

### Example 3: Split by sections for detailed study

```bash
marker_util cut --input_dir "Programming_Rust.pdf" --output_dir ./rust_sections/ --level 2

# Creates more granular splits:
# rust_sections/Programming_Rust/
#   00_Cover.pdf
#   01_Preface_Who_Should_Read_This_Book.pdf
#   02_Preface_Why_We_Wrote_This_Book.pdf
#   03_Chapter_1_Rust_Shoulders_the_Load.pdf
#   04_Chapter_1_Parallel_Programming_Is_Tamed.pdf
#   ...
```

### Example 4: Process PDFs without bookmarks

```bash
# For PDFs without bookmarks, use pattern detection
marker_util cut --input_dir old_scan.pdf --output_dir ./chapters/ --strategy pattern

# The tool will look for patterns like:
# - "Chapter 1", "CHAPTER 1"
# - "Part I", "PART I"
# - "Section 1.1", "SECTION 1.1"
# - "Appendix A", "APPENDIX A"
# - "1. Introduction", "1 Introduction"
```

## Pattern Detection

When PDFs lack bookmarks, the tool uses intelligent pattern matching to find chapter boundaries:

### Supported Patterns
- **Chapters**: `Chapter 1`, `CHAPTER 1`, `Chapter IV`
- **Parts**: `Part 1`, `PART I`, `Part One`
- **Sections**: `Section 1.1`, `SECTION 2.3.4`
- **Appendices**: `Appendix A`, `APPENDIX B`
- **Numbered headings**: `1. Introduction`, `2.3 Methods`

## Command Reference

### Global Options
- `--help`: Show help message
- `--version`: Show version

### Rename Command
```bash
marker_util rename [OPTIONS]

Options:
  -i, --input_dir PATH   Input PDF file or directory [required]
  -o, --output_dir PATH  Output directory (default: current directory)
  -v, --verbose         Show detailed progress
```

### Cut Command
```bash
marker_util cut [OPTIONS]

Options:
  -i, --input_dir PATH    Input PDF file or directory [required]
  -o, --output_dir PATH   Output directory [required]
  -l, --level INTEGER     Bookmark level (1-5, default: 1)
  -s, --strategy TEXT     Strategy: auto|bookmark|pattern (default: auto)
  -m, --min_pages INTEGER Minimum pages per split (default: 1)
  -v, --verbose          Show detailed progress
```

## Tips and Best Practices

1. **Test with verbose mode first**: Use `--verbose` to see what will be created before processing large batches

2. **Start with level 1**: When cutting PDFs, start with `--level 1` to split by main chapters, then increase if needed

3. **Check PDF structure**: Some PDFs have deeply nested bookmarks. Use `--level 2` or `--level 3` for more granular splits

4. **Minimum pages**: Set `--min_pages` to avoid creating very small PDF files (e.g., single-page splits)

5. **Backup important files**: Always keep backups of original PDFs before processing

6. **Pattern detection**: If automatic detection fails, try `--strategy pattern` for older or scanned PDFs

## Troubleshooting

### Common Issues

**No splits created:**
- Check if the PDF has bookmarks: Try `--strategy pattern`
- Reduce the level: Try `--level 1` instead of higher levels
- Check minimum pages: Reduce `--min_pages` value

**Filename conflicts:**
- The tool automatically adds counters (_1, _2, etc.) to prevent overwrites
- Use different output directories for different processing runs

**Memory issues with large PDFs:**
- Process PDFs one at a time instead of entire directories
- Close other applications to free up memory

**Pattern detection not working:**
- Ensure chapter headings are at the beginning of pages
- Check if text is selectable (not scanned images)
- Some PDFs may need OCR processing first

## Development

### Running Tests
```bash
pytest tests/
```

### Project Structure
```
marker-utils/
├── src/
│   ├── marker_utils/
│   │   ├── __init__.py
│   │   ├── cli.py              # CLI entry point
│   │   ├── rename.py           # Rename functionality
│   │   ├── cut.py              # Cut functionality
│   │   ├── pdf_analyzer.py     # PDF structure analysis
│   │   └── utils.py            # Shared utilities
├── tests/
│   ├── test_rename.py
│   └── test_pdf_analyzer.py
├── pyproject.toml
└── README.md
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [PyMuPDF](https://pymupdf.readthedocs.io/) for PDF processing
- Uses [Click](https://click.palletsprojects.com/) for CLI interface
- Enhanced with [Rich](https://rich.readthedocs.io/) for better terminal output
