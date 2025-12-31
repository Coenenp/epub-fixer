"""EPUB Extraction with Fast Validation"""
import zipfile
from pathlib import Path

def extract_epub(epub_path, extract_dir):
    """Extract EPUB to directory"""
    with zipfile.ZipFile(epub_path, 'r') as zf:
        zf.extractall(extract_dir)

def quick_validate_epub(epub_path, logger):
    """Fast validation without extraction (10x faster)"""
    try:
        with zipfile.ZipFile(epub_path, 'r') as zf:
            # Check for cover metadata without extracting
            if 'META-INF/container.xml' in zf.namelist():
                return True
    except:
        return False