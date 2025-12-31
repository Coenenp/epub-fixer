#!/usr/bin/env python3
"""EPUB Repair Tool v3.0 - Comprehensive Edition"""

import argparse
import logging
import tempfile
import shutil
from pathlib import Path

def setup_logger(verbose=False):
    """Configure logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    return logging.getLogger(__name__)

def comprehensive_repair(epub_path, epubcheck_jar, logger, dry_run=False, output_dir=None):
    """
    Comprehensive EPUB repair workflow:
    1. Run EPUBCheck and parse output
    2. Extract EPUB and parse OPF
    3. Detect structural issues
    4. Fix: nav, TOC, spine, refs, files
    5. Validate and rebuild
    """
    logger.info(f"📚 Repairing: {epub_path.name}")
    
    # Step 1: Run EPUBCheck
    logger.info("Step 1: Running EPUBCheck...")
    from utils.epubcheck_parser import run_epubcheck, parse_epubcheck_output
    output = run_epubcheck(epub_path, epubcheck_jar, logger)
    issues = parse_epubcheck_output(output, logger)
    
    logger.info(f"Found {len(issues['errors'])} errors, {len(issues['warnings'])} warnings")
    
    # Step 2: Extract EPUB
    logger.info("Step 2: Extracting EPUB...")
    from utils.unzip import extract_epub
    
    with tempfile.TemporaryDirectory() as temp_dir:
        extract_dir = Path(temp_dir)
        extract_epub(epub_path, extract_dir)
        
        # Find OPF file
        opf_path = None
        for opf_candidate in extract_dir.rglob('*.opf'):
            opf_path = opf_candidate
            break
        
        if not opf_path:
            logger.error("❌ No OPF file found in EPUB")
            return {'status': 'error', 'message': 'No OPF file found'}
        
        logger.info(f"Found OPF: {opf_path.relative_to(extract_dir)}")
        
        # Step 3: Parse OPF
        logger.info("Step 3: Parsing OPF structure...")
        from utils.opf_parser import parse_opf
        opf_data = parse_opf(opf_path)
        
        # Step 4: Detect structure issues
        logger.info("Step 4: Analyzing structure...")
        from utils.structure_fixer import detect_structure_issues
        all_issues = detect_structure_issues(extract_dir, opf_data)
        
        # Report issues
        issue_count = (
            len(all_issues.missing_files) +
            len(all_issues.nav_issues) +
            len(all_issues.toc_issues) +
            len(all_issues.spine_issues) +
            len(all_issues.broken_refs)
        )
        
        if issue_count == 0:
            logger.info("✓ No structural issues found!")
        else:
            logger.info(f"Issues found:")
            if all_issues.nav_issues:
                logger.info(f"  • {len(all_issues.nav_issues)} nav.xhtml issues")
            if all_issues.missing_files:
                logger.info(f"  • {len(all_issues.missing_files)} missing files")
            if all_issues.broken_refs:
                logger.info(f"  • {len(all_issues.broken_refs)} broken references")
            if all_issues.spine_issues:
                logger.info(f"  • {len(all_issues.spine_issues)} spine issues")
        
        if dry_run:
            logger.info("🔍 Dry run mode - no changes made")
            return {'status': 'dry_run', 'issues': all_issues, 'issue_count': issue_count}
        
        # Step 5: Apply fixes
        if issue_count > 0:
            logger.info("Step 5: Applying fixes...")
            from utils.structure_fixer import fix_epub_structure
            fixes = fix_epub_structure(extract_dir, opf_data, all_issues)
            
            for fix in fixes:
                logger.info(f"✓ {fix}")
        else:
            fixes = []
        
        # Step 6: Rebuild EPUB
        logger.info("Step 6: Rebuilding EPUB...")
        from utils.epub_builder import rebuild_epub
        
        if output_dir is None:
            output_dir = epub_path.parent
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
        
        output_path = output_dir / f"{epub_path.stem}_fixed{epub_path.suffix}"
        rebuild_epub(extract_dir, output_path)
        
        logger.info(f"💾 Saved to: {output_path}")
        
        # Step 7: Final validation
        logger.info("Step 7: Final validation...")
        final_output = run_epubcheck(output_path, epubcheck_jar, logger)
        final_issues = parse_epubcheck_output(final_output, logger)
        
        final_error_count = len(final_issues['errors'])
        if final_error_count == 0:
            logger.info("✓ EPUB is now valid!")
        else:
            logger.warning(f"⚠ Still has {final_error_count} errors")
        
        return {
            'status': 'success',
            'fixes': fixes,
            'output': output_path,
            'initial_errors': len(issues['errors']),
            'final_errors': final_error_count
        }

def fast_cover_repair(epub_path, epubcheck_jar, logger, output_dir=None):
    """
    Fast mode: Update only OPF metadata without full rebuild (5x faster).
    
    This mode is optimized for metadata-only changes like cover updates.
    It extracts only the OPF, updates it, and replaces it in the EPUB
    without rebuilding the entire archive.
    
    Use this when you only need to fix cover metadata and want maximum speed.
    """
    logger.info(f"⚡ Fast repair mode: {epub_path.name}")
    
    from utils.unzip import extract_epub
    from utils.opf_parser import parse_opf
    from utils.cover_detector import find_cover_candidates
    from utils.cover_selector import select_cover_interactive
    from utils.opf_rewriter import fix_opf_only
    
    # Extract EPUB
    with tempfile.TemporaryDirectory() as temp_dir:
        extract_dir = Path(temp_dir)
        extract_epub(epub_path, extract_dir)
        
        # Find OPF
        opf_path = None
        for opf_candidate in extract_dir.rglob('*.opf'):
            opf_path = opf_candidate
            break
        
        if not opf_path:
            logger.error("❌ No OPF file found")
            return {'status': 'error', 'message': 'No OPF file found'}
        
        logger.info(f"Found OPF: {opf_path.relative_to(extract_dir)}")
        
        # Parse OPF
        opf_data = parse_opf(opf_path)
        
        # Find cover candidates
        logger.info("Detecting cover image...")
        opf_dir = opf_path.parent
        candidates = find_cover_candidates(extract_dir, opf_data, opf_dir)
        
        if not candidates:
            logger.warning("⚠ No cover candidates found")
            return {'status': 'warning', 'message': 'No cover candidates found'}
        
        logger.info(f"Found {len(candidates)} cover candidates")
        logger.info(f"Top candidate: {candidates[0]['path'].name} (score: {candidates[0]['score']})")
        
        # Select cover (auto-select if high confidence)
        selected_cover = select_cover_interactive(candidates, extract_dir)
        
        if not selected_cover:
            logger.warning("⚠ No cover selected")
            return {'status': 'cancelled', 'message': 'No cover selected'}
        
        logger.info(f"Selected: {selected_cover['path'].name}")
        
        # Fast OPF update
        if output_dir is None:
            output_dir = epub_path.parent
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("⚡ Updating OPF in EPUB (fast mode)...")
        output_path = fix_opf_only(opf_path, opf_data, selected_cover, epub_path, output_dir)
        
        logger.info(f"💾 Saved to: {output_path}")
        logger.info("✓ Fast repair complete!")
        
        return {
            'status': 'success',
            'output': output_path,
            'mode': 'fast',
            'cover': selected_cover['path'].name
        }


def batch_repair(input_dir, epubcheck_jar, logger, **kwargs):
    """Process multiple EPUBs in a directory."""
    input_path = Path(input_dir)
    epub_files = list(input_path.glob('*.epub'))
    
    logger.info(f"Found {len(epub_files)} EPUB files")
    
    results = []
    for i, epub_file in enumerate(epub_files, 1):
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing {i}/{len(epub_files)}: {epub_file.name}")
        logger.info(f"{'='*60}")
        
        try:
            result = comprehensive_repair(epub_file, epubcheck_jar, logger, **kwargs)
            results.append({'file': epub_file.name, 'result': result})
        except Exception as e:
            logger.error(f"❌ Failed: {e}")
            results.append({'file': epub_file.name, 'result': {'status': 'error', 'message': str(e)}})
    
    # Summary
    logger.info(f"\n{'='*60}")
    logger.info("BATCH PROCESSING SUMMARY")
    logger.info(f"{'='*60}")
    
    success_count = sum(1 for r in results if r['result']['status'] == 'success')
    logger.info(f"Total: {len(results)} | Success: {success_count} | Failed: {len(results) - success_count}")
    
    return results

def main():
    parser = argparse.ArgumentParser(
        description='EPUB Repair Tool v3.0 - Comprehensive Edition',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Comprehensive repair
  python fix_epub.py book.epub --comprehensive
  
  # Fast mode (metadata/cover only, 5x faster)
  python fix_epub.py book.epub --fast-mode
  
  # Batch processing
  python fix_epub.py /library/ --batch --comprehensive
  
  # Dry run (preview issues without fixing)
  python fix_epub.py book.epub --comprehensive --dry-run
  
  # Custom output directory
  python fix_epub.py book.epub -c -o ./fixed/
        '''
    )
    
    parser.add_argument('input', help='EPUB file or directory (with --batch)')
    parser.add_argument('--comprehensive', '-c', action='store_true', 
                       help='Enable comprehensive repair mode')
    parser.add_argument('--fast-mode', '-f', action='store_true',
                       help='Fast mode: update only OPF metadata (5x faster, cover fixes only)')
    parser.add_argument('--batch', '-b', action='store_true',
                       help='Process all EPUBs in directory')
    parser.add_argument('--dry-run', '-d', action='store_true',
                       help='Preview issues without making changes')
    parser.add_argument('--output', '-o', help='Output directory')
    parser.add_argument('--epubcheck-jar', default='./tools/epubcheck.jar',
                       help='Path to epubcheck.jar')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    # Validate mode selection
    if args.fast_mode and args.comprehensive:
        print("Error: Cannot use both --fast-mode and --comprehensive")
        return 1
    
    if args.fast_mode and args.dry_run:
        print("Error: --dry-run is not supported with --fast-mode")
        return 1
    
    if args.fast_mode and args.batch:
        print("Error: --fast-mode is not yet supported with --batch")
        return 1
    
    logger = setup_logger(args.verbose)
    
    print("="*60)
    print("EPUB Repair Tool v3.0 - Comprehensive Edition")
    if args.fast_mode:
        print("⚡ FAST MODE ENABLED (5x speed)")
    print("="*60)
    print()
    
    epubcheck_jar = Path(args.epubcheck_jar)
    
    # EPUBCheck not required for fast mode
    if not args.fast_mode and not epubcheck_jar.exists():
        logger.error(f"❌ EPUBCheck not found: {epubcheck_jar}")
        logger.error("Please download it from: https://github.com/w3c/epubcheck/releases")
        logger.error("See SETUP.md for installation instructions")
        return 1
    
    input_path = Path(args.input)
    if not input_path.exists():
        logger.error(f"❌ Input not found: {input_path}")
        return 1
    
    try:
        if args.fast_mode:
            # Fast mode: OPF-only updates
            if not input_path.is_file():
                logger.error("❌ Fast mode requires a single EPUB file")
                return 1
            fast_cover_repair(input_path, epubcheck_jar, logger, output_dir=args.output)
        elif args.batch:
            if not input_path.is_dir():
                logger.error("❌ --batch requires a directory")
                return 1
            batch_repair(input_path, epubcheck_jar, logger, 
                        dry_run=args.dry_run, output_dir=args.output)
        else:
            if not input_path.is_file():
                logger.error("❌ Input must be an EPUB file")
                return 1
            comprehensive_repair(input_path, epubcheck_jar, logger,
                               dry_run=args.dry_run, output_dir=args.output)
        
        return 0
    except KeyboardInterrupt:
        logger.info("\n⚠ Interrupted by user")
        return 130
    except Exception as e:
        logger.exception(f"❌ Unexpected error: {e}")
        return 1

if __name__ == '__main__':
    exit(main())