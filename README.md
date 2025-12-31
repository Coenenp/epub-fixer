# EPUB Repair Tool v3.0

**Comprehensive EPUB repair with EPUBCheck integration**

## Features

Fixes ALL common EPUB issues:

- ✅ Missing/invalid covers
- ✅ Broken nav.xhtml
- ✅ Invalid TOC entries
- ✅ Spine ordering
- ✅ Missing files
- ✅ Broken references
- ✅ Invalid media types
- ✅ Malformed XHTML

## Quick Start

### 1. Install

```bash
pip install Pillow Flask lxml
```

### 2. Setup EPUBCheck

```bash
mkdir tools
cd tools
wget https://github.com/w3c/epubcheck/releases/download/v5.1.0/epubcheck-5.1.0.zip
unzip epubcheck-5.1.0.zip
mv epubcheck-5.1.0/epubcheck.jar .
```

### 3. Run

```bash
# Comprehensive repair (full validation and fixes)
python fix_epub.py book.epub --comprehensive

# Fast mode (cover updates only, 5x faster)
python fix_epub.py book.epub --fast-mode

# Batch processing
python fix_epub.py /library/ --batch --comprehensive

# Dry run (preview without changes)
python fix_epub.py book.epub --comprehensive --dry-run
```

## Speed Modes

### Comprehensive Mode (Default)

- Full EPUBCheck validation
- Fixes all structural issues
- Complete rebuild
- Time: ~5-10 seconds

### Fast Mode

- Cover metadata updates only
- No full rebuild (5x faster)
- Time: ~1-2 seconds
- Usage: `python fix_epub.py book.epub --fast-mode`
- See [FAST_MODE.md](FAST_MODE.md) for details

## EPUBCheck Integration

Parses error codes into repair actions:

- **RSC-005** (File not found) → Remove reference
- **OPF-062** (Nav missing) → Generate nav.xhtml
- **OPF-012** (Spine issue) → Fix spine order
- **HTM-014** (Malformed XHTML) → Repair markup

## Example Output

```
Step 1: Running EPUBCheck...
Found 5 errors, 2 warnings

Step 2: Analyzing structure...
Issues found:
  • 1 nav.xhtml issues
  • 2 broken references
  • 1 spine issues

Step 3: Applying fixes...
✓ Generated nav.xhtml
✓ Removed 2 dead references
✓ Fixed spine ordering

Step 4: Rebuilding EPUB...

Step 5: Final validation...
✓ EPUB is now valid!
```

## License

MIT - v3.0.0
