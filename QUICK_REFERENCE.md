# EPUB Repair Tool v3.0 - Quick Reference

## ✅ Project Status: PRODUCTION READY

All functionality has been reviewed, fixed, and documented.

---

## 📋 Quick Start

### 1. Install Dependencies

```bash
pip install Pillow Flask lxml
```

### 2. Setup EPUBCheck

```bash
mkdir tools
cd tools
# Download from: https://github.com/w3c/epubcheck/releases
# Place epubcheck.jar in tools/ directory
```

### 3. Run Repair

```bash
# Single file
python fix_epub.py book.epub --comprehensive

# Batch processing
python fix_epub.py /library/ --batch --comprehensive

# Preview only (no changes)
python fix_epub.py book.epub --comprehensive --dry-run
```

---

## 🔧 All Available Functions

### Main Functions (fix_epub.py)

| Function                 | Purpose                       | Usage                |
|--------------------------|-------------------------------|----------------------|
| `comprehensive_repair()` | Complete EPUB repair workflow | Main repair function |
| `batch_repair()`         | Process multiple EPUBs        | Batch processing     |
| `setup_logger()`         | Configure logging             | Logging setup        |

### Utility Modules

#### 1. EPUBCheck Integration (epubcheck_parser.py)

- `run_epubcheck()` - Execute EPUBCheck validation
- `parse_epubcheck_output()` - Parse validation results
- `categorize_issue()` - Map error codes to fix types

#### 2. Structure Analysis (structure_fixer.py)

- `detect_structure_issues()` - Find structural problems
- `fix_epub_structure()` - Apply automated repairs
- `EPUBStructureIssues` - Issue tracking class

#### 3. OPF Handling (opf_parser.py, opf_rewriter.py)

- `parse_opf()` - Parse EPUB manifest/spine
- `remove_missing_files_from_manifest()` - Clean broken refs
- `fix_cover_metadata()` - Update cover metadata

#### 4. Navigation (nav_toc_fixer.py)

- `generate_nav()` - Create nav.xhtml from spine
- `add_nav_to_opf()` - Update manifest with nav

#### 5. Cover Detection (cover_detector.py, cover_selector.py)

- `find_cover_candidates()` - Intelligent cover detection
- `select_cover_interactive()` - GUI for cover selection
- `scan_spine_for_images()` - Extract images from XHTML

#### 6. EPUB Building (epub_builder.py, unzip.py)

- `extract_epub()` - Extract EPUB to directory
- `rebuild_epub()` - Create valid EPUB from files
- `quick_validate_epub()` - Fast validation check

---

## 📖 Complete Documentation

### Available Documentation Files

1. **README.md** - Project overview and quick start
2. **SETUP.md** - EPUBCheck installation guide
3. **USER_GUIDE.md** - Complete reference manual (NEW)
4. **IMPLEMENTATION_REVIEW.md** - Technical review report (NEW)
5. **QUICK_REFERENCE.md** - This file (NEW)

---

## 🎯 What Gets Fixed

### Automatically Repaired Issues

✅ **Missing Navigation** (nav.xhtml)

- Generates proper EPUB 3.0 navigation
- Adds to manifest with correct properties

✅ **Broken References**

- Removes missing files from manifest
- Cleans spine references

✅ **Missing Files**

- Detects unreferenced files
- Removes dead manifest entries

✅ **Invalid Spine**

- Validates spine item references
- Reports broken spine entries

✅ **Cover Metadata**

- Intelligent cover detection (6 heuristics)
- Updates OPF metadata

---

## 💻 Command-Line Options

```bash
python fix_epub.py INPUT [OPTIONS]

Required:
  INPUT                 EPUB file or directory (with --batch)

Options:
  -c, --comprehensive   Enable comprehensive repair mode
  -b, --batch          Process all EPUBs in directory
  -d, --dry-run        Preview issues without making changes
  -o, --output DIR     Output directory for fixed files
  -v, --verbose        Enable detailed logging
  --epubcheck-jar PATH Path to epubcheck.jar (default: ./tools/epubcheck.jar)
```

---

## 🐍 Python API Examples

### Simple Repair

```python
from pathlib import Path
from fix_epub import comprehensive_repair, setup_logger

logger = setup_logger()
result = comprehensive_repair(
    epub_path=Path("book.epub"),
    epubcheck_jar=Path("./tools/epubcheck.jar"),
    logger=logger
)
print(f"Status: {result['status']}")
```

### Using Utilities Directly

```python
from utils import *

# Extract EPUB
extract_dir = Path("temp")
extract_epub(Path("book.epub"), extract_dir)

# Parse OPF
opf_path = next(extract_dir.rglob("*.opf"))
opf_data = parse_opf(opf_path)

# Detect issues
issues = detect_structure_issues(extract_dir, opf_data)

# Fix structure
if issues.nav_issues:
    generate_nav(extract_dir, opf_data, opf_path.parent)
    add_nav_to_opf(opf_data)

# Rebuild
rebuild_epub(extract_dir, Path("fixed.epub"))
```

---

## 🔍 Cover Detection Heuristics

The tool uses intelligent scoring to find the best cover:

| Heuristic                 | Score | Description                 |
|---------------------------|-------|-----------------------------|
| OPF cover property        | +150  | Marked as cover in manifest |
| Filename contains "cover" | +100  | cover.jpg, Cover.png, etc.  |
| In first spine item       | +90   | Image in first chapter      |
| Portrait orientation      | +40   | Height > Width × 1.2        |
| Large size (≥600×800)     | +30   | High resolution             |
| In images directory       | +50   | Located in /images/         |

**Auto-selection**: If top candidate scores ≥200, it's selected automatically.

---

## 🔧 Repair Workflow

The tool follows a 7-step process:

```
Step 1: Run EPUBCheck
   ↓ Parse validation output
Step 2: Extract EPUB
   ↓ Unzip to temporary directory
Step 3: Parse OPF
   ↓ Extract manifest, spine, nav info
Step 4: Detect Issues
   ↓ Analyze structure
Step 5: Apply Fixes
   ↓ Generate nav, clean refs, etc.
Step 6: Rebuild EPUB
   ↓ Create valid EPUB file
Step 7: Final Validation
   ↓ Verify repairs worked
```

---

## ⚠️ Known Limitations

1. **Content Repair**: Fixes structure, not malformed XHTML content
2. **DRM**: Cannot process DRM-protected EPUBs
3. **GUI**: Cover selector requires display (use SSH X11 forwarding for remote)
4. **Memory**: Large EPUBs (>100MB) may be slow

---

## 🐛 Troubleshooting

### Common Issues

**"EPUBCheck not found"**

- Download from: https://github.com/w3c/epubcheck/releases
- Place in `./tools/epubcheck.jar`

**"java: command not found"**

```bash
sudo apt install default-jre  # Ubuntu
brew install java             # macOS
```

**"ModuleNotFoundError: No module named 'PIL'"**

```bash
pip install -r requirements.txt
```

**Still has errors after repair**

- Check verbose output: `python fix_epub.py book.epub -c -v`
- Some errors may need manual correction
- Run EPUBCheck on output: `java -jar tools/epubcheck.jar book_fixed.epub`

---

## 📊 What Was Fixed

### Summary of Implementation Fixes

1. ✅ Complete workflow in fix_epub.py
2. ✅ Proper logging configuration
3. ✅ Namespace-aware OPF parsing
4. ✅ Complete cover detection with 6 heuristics
5. ✅ Interactive cover selector GUI
6. ✅ Navigation generation and OPF integration
7. ✅ Manifest cleanup for broken references
8. ✅ All utility functions implemented

**Total Issues Fixed**: 8 critical implementation issues

---

## 🚀 Next Steps

### For Users

1. Install dependencies (see Quick Start)
2. Download EPUBCheck
3. Test with a sample EPUB
4. Read USER_GUIDE.md for advanced usage

### For Developers

1. Review IMPLEMENTATION_REVIEW.md for technical details
2. Add unit tests for reliability
3. Consider implementing type hints
4. Test with diverse EPUB samples

---

## 📞 Support

**Documentation**:

- Quick Start: README.md
- Setup Help: SETUP.md
- Complete Guide: USER_GUIDE.md
- Technical Review: IMPLEMENTATION_REVIEW.md

**Testing**:

- Dry-run mode: `--dry-run`
- Verbose logging: `--verbose`
- EPUBCheck: `java -jar tools/epubcheck.jar file.epub`

---

## ✨ Key Features

- 🔍 EPUBCheck integration for validation
- 🔧 Automated structural repairs
- 📚 Batch processing support
- 👁️ Dry-run preview mode
- 🎨 Intelligent cover detection
- 🖥️ Interactive cover selector GUI
- 📝 Comprehensive logging
- 🐍 Python API for scripting

---

**Version**: 3.0.0  
**Status**: Production Ready  
**Last Updated**: December 29, 2025

---

**Happy EPUB Fixing! 📚**
