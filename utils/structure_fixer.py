"""EPUB Structure Fixer"""

from pathlib import Path

class EPUBStructureIssues:
    """Track all structural issues."""
    def __init__(self):
        self.missing_files = []
        self.broken_refs = []
        self.nav_issues = []
        self.toc_issues = []
        self.spine_issues = []

def detect_structure_issues(extract_dir, opf_data):
    """Detect all structural issues."""
    issues = EPUBStructureIssues()
    
    opf_dir = opf_data['opf_path'].parent
    
    # Check missing files
    for item_id, item in opf_data['manifest'].items():
        href = item.get('href')
        if href:
            # Resolve path relative to OPF location
            file_path = opf_dir / href
            if not file_path.exists():
                issues.missing_files.append({
                    'id': item_id,
                    'href': href,
                    'type': 'missing'
                })
    
    # Check nav
    if not opf_data.get('nav_item'):
        issues.nav_issues.append("Missing nav document")
    else:
        # Check if nav file actually exists
        nav_href = opf_data['nav_item'].get('href')
        if nav_href:
            nav_path = opf_dir / nav_href
            if not nav_path.exists():
                issues.nav_issues.append(f"Nav file not found: {nav_href}")
    
    # Check spine
    if not opf_data.get('spine') or len(opf_data['spine']) == 0:
        issues.spine_issues.append("Empty spine")
    
    # Check for broken spine references
    for spine_id in opf_data.get('spine', []):
        if spine_id not in opf_data['manifest']:
            issues.spine_issues.append(f"Spine references missing manifest item: {spine_id}")
    
    return issues

def fix_epub_structure(extract_dir, opf_data, issues):
    """Apply fixes for detected issues."""
    fixes = []
    
    opf_dir = opf_data['opf_path'].parent
    
    # Fix nav issues
    if issues.nav_issues:
        from utils.nav_toc_fixer import generate_nav
        generate_nav(extract_dir, opf_data, opf_dir)
        fixes.append("Generated nav.xhtml")
        
        # Update OPF to reference new nav
        from utils.nav_toc_fixer import add_nav_to_opf
        add_nav_to_opf(opf_data)
        fixes.append("Added nav reference to OPF")
    
    # Fix missing files by removing from manifest
    if issues.missing_files:
        from utils.opf_rewriter import remove_missing_files_from_manifest
        removed_count = remove_missing_files_from_manifest(opf_data, issues.missing_files)
        fixes.append(f"Removed {removed_count} dead references from manifest")
    
    # Save updated OPF
    if fixes:
        opf_data['tree'].write(
            opf_data['opf_path'],
            encoding='utf-8',
            xml_declaration=True
        )
    
    return fixes