"""EPUB Repair Tool Utils - v3.0"""

__version__ = '3.0.0'

# Core extraction and building
from .unzip import extract_epub, quick_validate_epub
from .epub_builder import rebuild_epub

# OPF parsing and manipulation
from .opf_parser import parse_opf
from .opf_rewriter import (
    fix_cover_metadata, 
    fix_opf_only,
    update_opf_in_epub,
    remove_missing_files_from_manifest
)

# Structure detection and fixing
from .structure_fixer import (
    EPUBStructureIssues,
    detect_structure_issues,
    fix_epub_structure
)

# Navigation and TOC
from .nav_toc_fixer import generate_nav, add_nav_to_opf

# Cover detection and selection
from .cover_detector import find_cover_candidates, scan_spine_for_images
from .cover_selector import select_cover_interactive, CoverSelectorGUI

# EPUBCheck integration
from .epubcheck_parser import (
    run_epubcheck,
    parse_epubcheck_output,
    categorize_issue
)

__all__ = [
    # Version
    '__version__',
    
    # Core
    'extract_epub',
    'quick_validate_epub',
    'rebuild_epub',
    
    # OPF
    'parse_opf',
    'fix_cover_metadata',
    'fix_opf_only',
    'update_opf_in_epub',
    'remove_missing_files_from_manifest',
    
    # Structure
    'EPUBStructureIssues',
    'detect_structure_issues',
    'fix_epub_structure',
    
    # Navigation
    'generate_nav',
    'add_nav_to_opf',
    
    # Cover
    'find_cover_candidates',
    'scan_spine_for_images',
    'select_cover_interactive',
    'CoverSelectorGUI',
    
    # EPUBCheck
    'run_epubcheck',
    'parse_epubcheck_output',
    'categorize_issue',
]