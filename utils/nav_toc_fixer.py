"""Nav and TOC Fixer"""

import xml.etree.ElementTree as ET

def generate_nav(extract_dir, opf_data, opf_dir):
    """Generate nav.xhtml from spine."""
    nav_content = '''<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
<title>Navigation</title>
</head>
<body>
<nav epub:type="toc" id="toc">
<h1>Table of Contents</h1>
<ol>
'''
    
    for i, spine_id in enumerate(opf_data.get('spine', []), 1):
        if spine_id in opf_data['manifest']:
            href = opf_data['manifest'][spine_id]['href']
            # Extract title from file if possible, otherwise use generic
            title = f"Chapter {i}"
            nav_content += f'  <li><a href="{href}">{title}</a></li>\n'
    
    nav_content += '''</ol>
</nav>
</body>
</html>'''
    
    # Save nav.xhtml in same directory as OPF
    nav_path = opf_dir / 'nav.xhtml'
    nav_path.write_text(nav_content, encoding='utf-8')
    
    return nav_path

def add_nav_to_opf(opf_data):
    """Add nav.xhtml reference to OPF manifest."""
    root = opf_data['root']
    
    # Find manifest element
    manifest = root.find('.//{http://www.idpf.org/2007/opf}manifest')
    if not manifest:
        manifest = root.find('.//manifest')
    
    if not manifest:
        return
    
    # Check if nav already exists
    if 'nav' in opf_data['manifest']:
        return
    
    # Add nav item to manifest
    nav_item = ET.SubElement(manifest, 'item')
    nav_item.set('id', 'nav')
    nav_item.set('href', 'nav.xhtml')
    nav_item.set('media-type', 'application/xhtml+xml')
    nav_item.set('properties', 'nav')
    
    # Update opf_data
    opf_data['manifest']['nav'] = {
        'href': 'nav.xhtml',
        'media-type': 'application/xhtml+xml',
        'properties': 'nav'
    }
    opf_data['nav_item'] = opf_data['manifest']['nav']