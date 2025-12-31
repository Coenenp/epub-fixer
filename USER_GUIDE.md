# EPUB Repair Tool v3.0 - Complete User Guide

## Table of Contents

1. [Overview](#overview)
2. [Installation](#installation)
3. [Available Functions](#available-functions)
4. [Command-Line Usage](#command-line-usage)
5. [Python API Usage](#python-api-usage)
6. [Utility Modules Reference](#utility-modules-reference)
7. [Troubleshooting](#troubleshooting)

---

## Overview

The EPUB Repair Tool is a comprehensive solution for detecting and fixing common EPUB validation errors. It integrates with EPUBCheck to identify issues and automatically applies repairs.

### What It Fixes

- ✅ Missing or invalid navigation documents (nav.xhtml)
- ✅ Broken file references in the manifest
- ✅ Missing files referenced in the OPF
- ✅ Invalid spine structure
- ✅ Cover image detection and metadata
- ✅ Malformed OPF files
- ✅ Invalid XHTML structure

---

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Required packages:

- **Pillow** (≥10.0.0) - For image processing and cover detection
- **Flask** (≥3.0.0) - For the web dashboard (optional)

### 2. Install EPUBCheck

EPUBCheck is required for validation:

```bash
mkdir tools
cd tools
wget https://github.com/w3c/epubcheck/releases/download/v5.1.0/epubcheck-5.1.0.zip
unzip epubcheck-5.1.0.zip
mv epubcheck-5.1.0/epubcheck.jar .
```

### 3. Install Java

EPUBCheck requires Java Runtime Environment:

```bash
# Ubuntu/Debian
sudo apt install default-jre

# macOS
brew install java

# Verify
java -version
```

---

## Available Functions

### Main Script: `fix_epub.py`

The main entry point for EPUB repair operations.

#### Core Functions

**1. `comprehensive_repair(epub_path, epubcheck_jar, logger, dry_run=False, output_dir=None)`**

   - **Purpose**: Complete EPUB repair workflow
   - **Parameters**:
     - `epub_path` (Path): Path to EPUB file
     - `epubcheck_jar` (Path): Path to epubcheck.jar
     - `logger` (Logger): Python logger instance
     - `dry_run` (bool): Preview issues without making changes
     - `output_dir` (Path, optional): Output directory for fixed EPUB
   - **Returns**: Dictionary with status, fixes, and error counts
   - **Steps**:
     1. Run EPUBCheck validation
     2. Extract EPUB and parse OPF
     3. Detect structural issues
     4. Apply automated fixes
     5. Rebuild EPUB
     6. Validate repaired EPUB

**2. `batch_repair(input_dir, epubcheck_jar, logger, **kwargs)`**

   - **Purpose**: Process multiple EPUBs in a directory
   - **Parameters**:
     - `input_dir` (Path): Directory containing EPUB files
     - `epubcheck_jar` (Path): Path to epubcheck.jar
     - `logger` (Logger): Python logger instance
     - `**kwargs`: Additional arguments passed to comprehensive_repair
   - **Returns**: List of results for each EPUB processed

**3. `setup_logger(verbose=False)`**
   - **Purpose**: Configure logging
   - **Parameters**:
     - `verbose` (bool): Enable debug-level logging
   - **Returns**: Configured logger instance

---

## Command-Line Usage

### Basic Repair

Repair a single EPUB file:

```bash
python fix_epub.py book.epub --comprehensive
```

Output: `book_fixed.epub` in the same directory

### Batch Processing

Process all EPUBs in a directory:

```bash
python fix_epub.py /path/to/library/ --batch --comprehensive
```

### Dry Run

Preview issues without making changes:

```bash
python fix_epub.py book.epub --comprehensive --dry-run
```

### Custom Output Directory

Save fixed EPUB to a specific location:

```bash
python fix_epub.py book.epub -c -o ./repaired/
```

### Verbose Logging

Enable detailed logging for debugging:

```bash
python fix_epub.py book.epub -c -v
```

### Custom EPUBCheck Location

Specify a custom path to epubcheck.jar:

```bash
python fix_epub.py book.epub -c --epubcheck-jar /custom/path/epubcheck.jar
```

### Command-Line Options

| Option                 | Short    | Description                      |
|------------------------|----------|----------------------------------|
| `--comprehensive`      | `-c`     | Enable comprehensive repair mode |
| `--batch`              | `-b`     | Process all EPUBs in directory   |
| `--dry-run`            | `-d`     | Preview issues without fixing    |
| `--output DIR`         | `-o DIR` | Output directory                 |
| `--epubcheck-jar PATH` | -        | Path to epubcheck.jar            |
| `--verbose`            | `-v`     | Enable verbose logging           |

---

## Python API Usage

You can use the tool programmatically in your Python scripts.

### Example: Simple Repair

```python
from pathlib import Path
import logging
from fix_epub import comprehensive_repair, setup_logger

# Setup
logger = setup_logger(verbose=True)
epub_path = Path("book.epub")
epubcheck_jar = Path("./tools/epubcheck.jar")

# Repair
result = comprehensive_repair(
    epub_path=epub_path,
    epubcheck_jar=epubcheck_jar,
    logger=logger,
    dry_run=False
)

# Check result
if result['status'] == 'success':
    print(f"Repaired! Output: {result['output']}")
    print(f"Applied {len(result['fixes'])} fixes")
    print(f"Errors: {result['initial_errors']} → {result['final_errors']}")
```

### Example: Batch Processing

```python
from pathlib import Path
from fix_epub import batch_repair, setup_logger

logger = setup_logger()
results = batch_repair(
    input_dir=Path("/library/"),
    epubcheck_jar=Path("./tools/epubcheck.jar"),
    logger=logger,
    output_dir=Path("./fixed/")
)

# Analyze results
for r in results:
    print(f"{r['file']}: {r['result']['status']}")
```

---

## Utility Modules Reference

### 1. `utils.epubcheck_parser`

Parse EPUBCheck output and categorize issues.

**Functions:**

- **`run_epubcheck(epub_path, epubcheck_jar, logger)`**
  - Runs EPUBCheck on an EPUB file
  - Returns: Raw output string

- **`parse_epubcheck_output(output, logger)`**
  - Parses EPUBCheck output into structured data
  - Returns: Dictionary with `errors`, `warnings`, and `hints` lists

- **`categorize_issue(code, message)`**
  - Categorizes EPUBCheck error codes
  - Returns: Category string (e.g., 'missing_file', 'nav_missing')

**Error Code Mapping:**

- `RSC-005` → missing_file
- `RSC-012` → broken_reference
- `OPF-062` → nav_missing
- `OPF-012` → spine_issue
- `HTM-014` → malformed_xhtml

### 2. `utils.structure_fixer`

Detect and fix structural issues in EPUB.

**Classes:**

- **`EPUBStructureIssues`**
  - Tracks all structural issues
  - Attributes:
    - `missing_files`: List of missing file references
    - `broken_refs`: List of broken references
    - `nav_issues`: List of navigation problems
    - `toc_issues`: List of TOC problems
    - `spine_issues`: List of spine problems

**Functions:**

- **`detect_structure_issues(extract_dir, opf_data)`**
  - Scans EPUB for structural problems
  - Returns: EPUBStructureIssues instance

- **`fix_epub_structure(extract_dir, opf_data, issues)`**
  - Applies fixes for detected issues
  - Returns: List of fix descriptions

### 3. `utils.opf_parser`

Parse and manipulate OPF (Open Packaging Format) files.

**Functions:**

- **`parse_opf(opf_path)`**
  - Parses OPF file with namespace support
  - Returns: Dictionary with:
    - `tree`: ElementTree object
    - `root`: Root XML element
    - `opf_path`: Path to OPF file
    - `manifest`: Dictionary of manifest items
    - `spine`: List of spine item IDs
    - `spine_items`: List of spine item data
    - `nav_item`: Navigation document info

### 4. `utils.opf_rewriter`

Modify OPF metadata and structure.

**Functions:**

- **`remove_missing_files_from_manifest(opf_data, missing_files)`**
  - Removes dead references from manifest
  - Returns: Count of removed items

- **`fix_cover_metadata(opf_path, opf_data, selected_cover)`**
  - Updates cover image metadata in OPF
  - Returns: None (modifies OPF file)

- **`fix_opf_only(opf_path, opf_data, selected_cover, epub_path, output_dir)`**
  - Fast repair: updates only OPF without full rebuild
  - Returns: Path to output EPUB

### 5. `utils.nav_toc_fixer`

Generate and fix navigation documents.

**Functions:**

- **`generate_nav(extract_dir, opf_data, opf_dir)`**
  - Creates nav.xhtml from spine structure
  - Returns: Path to generated nav file

- **`add_nav_to_opf(opf_data)`**
  - Adds nav reference to OPF manifest
  - Returns: None (modifies opf_data)

### 6. `utils.cover_detector`

Intelligent cover image detection.

**Functions:**

- **`scan_spine_for_images(spine_item, opf_dir)`**
  - Scans first spine XHTML for images
  - Returns: List of image paths

- **`find_cover_candidates(extract_dir, opf_data, opf_dir)`**
  - Finds and scores potential cover images
  - Scoring heuristics:
    - Filename contains "cover": +100 points
    - In first spine item: +90 points
    - In images directory: +50 points
    - Portrait orientation: +40 points
    - Large size (≥600x800): +30 points
    - Marked as cover in OPF: +150 points
  - Returns: Sorted list of candidates (highest score first)

### 7. `utils.cover_selector`

Interactive GUI for cover selection.

**Classes:**

- **`CoverSelectorGUI`**
  - Tkinter-based GUI for cover selection
  - Shows thumbnails, scores, and reasons
  - Methods:
    - `show()`: Display GUI and return selected cover

**Functions:**

- **`select_cover_interactive(candidates, extract_dir)`**
  - Shows GUI for cover selection
  - Auto-selects if score ≥200
  - Returns: Selected cover dictionary

### 8. `utils.epub_builder`

Rebuild EPUB with correct structure.

**Functions:**

- **`rebuild_epub(extract_dir, output_path)`**
  - Creates valid EPUB from extracted files
  - Ensures correct mimetype handling (uncompressed, first file)
  - Returns: None (creates file at output_path)

### 9. `utils.unzip`

EPUB extraction and validation.

**Functions:**

- **`extract_epub(epub_path, extract_dir)`**
  - Extracts EPUB to directory
  - Returns: None

- **`quick_validate_epub(epub_path, logger)`**
  - Fast validation without extraction
  - Returns: Boolean (True if valid)

---

## Dashboard

### Web Dashboard: `dashboard.py`

Real-time monitoring dashboard for batch operations.

**Starting the Dashboard:**

```bash
python dashboard.py
```

Access at: http://localhost:8080

**Note**: Currently displays static demo data. For production use, integrate with batch_repair() to track real statistics.

---

## Troubleshooting

### EPUBCheck Not Found

**Error**: `❌ EPUBCheck not found`

**Solution**:

1. Verify epubcheck.jar exists: `ls tools/epubcheck.jar`
2. Download if missing (see [Installation](#installation))
3. Use `--epubcheck-jar` to specify custom path

### Java Not Installed

**Error**: `java: command not found`

**Solution**:

```bash
# Install Java
sudo apt install default-jre  # Ubuntu/Debian
brew install java             # macOS

# Verify
java -version
```

### Permission Denied

**Error**: `Permission denied` when writing output

**Solution**:

```bash
# Ensure write permissions
chmod +w output_directory/

# Or specify different output directory
python fix_epub.py book.epub -c -o ~/Documents/fixed/
```

### Missing Dependencies

**Error**: `ModuleNotFoundError: No module named 'PIL'`

**Solution**:

```bash
pip install -r requirements.txt
```

### EPUB Still Has Errors

If the repaired EPUB still has errors:

1. **Check the log output** - Some errors may require manual intervention
2. **Run verbose mode** - `python fix_epub.py book.epub -c -v`
3. **Check EPUBCheck output** - `java -jar tools/epubcheck.jar book_fixed.epub`
4. **Known limitations**:
   - Malformed XHTML may require manual correction
   - Some proprietary DRM issues cannot be fixed
   - Severe structural damage may need manual reconstruction

---

## Advanced Usage Examples

### Custom Repair Pipeline

```python
from pathlib import Path
from utils import *

# Step 1: Extract
extract_dir = Path("temp/extracted")
extract_epub(Path("book.epub"), extract_dir)

# Step 2: Parse OPF
opf_path = next(extract_dir.rglob("*.opf"))
opf_data = parse_opf(opf_path)

# Step 3: Detect issues
issues = detect_structure_issues(extract_dir, opf_data)

# Step 4: Custom fixes
if issues.nav_issues:
    nav_path = generate_nav(extract_dir, opf_data, opf_path.parent)
    add_nav_to_opf(opf_data)

# Step 5: Rebuild
rebuild_epub(extract_dir, Path("book_fixed.epub"))
```

### Cover Image Selection

```python
from utils import find_cover_candidates, select_cover_interactive

# Find candidates
candidates = find_cover_candidates(extract_dir, opf_data, opf_path.parent)

# Show top 3
for i, c in enumerate(candidates[:3], 1):
    print(f"{i}. {c['path'].name} - Score: {c['score']}")
    print(f"   Reasons: {', '.join(c['reasons'])}")

# Interactive selection
selected = select_cover_interactive(candidates, extract_dir)
if selected:
    print(f"Selected: {selected['path']}")
```

---

## Version History

### v3.0.0 (Current)

- Complete implementation of all core functions
- Enhanced error handling and logging
- Namespace-aware OPF parsing
- Improved cover detection heuristics
- Batch processing support
- Dry-run mode
- Comprehensive documentation

### v2.0.0

- Initial modular structure
- Basic EPUBCheck integration
- Cover detection prototype

---

## License

MIT License - See LICENSE file for details

## Support

For issues and feature requests, please check:

1. This user guide
2. SETUP.md for installation help
3. README.md for quick start

---

**Happy EPUB Fixing! 📚✨**
