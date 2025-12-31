"""Enhanced OPF Parser"""

import xml.etree.ElementTree as ET

def parse_opf(opf_path):
    """Parse OPF with nav/TOC/spine detection."""
    tree = ET.parse(opf_path)
    root = tree.getroot()
    
    opf_data = {
        'tree': tree,
        'root': root,
        'opf_path': opf_path,
        'manifest': {},
        'spine': [],
        'spine_items': [],
        'nav_item': None
    }
    
    # Parse manifest
    manifest = root.find('.//{http://www.idpf.org/2007/opf}manifest')
    if not manifest:
        manifest = root.find('.//manifest')
    
    if manifest:
        for item in manifest.findall('.//{http://www.idpf.org/2007/opf}item'):
            item_id = item.get('id')
            props = item.get('properties', '')
            
            opf_data['manifest'][item_id] = {
                'href': item.get('href'),
                'media-type': item.get('media-type'),
                'properties': props
            }
            
            if props and 'nav' in props:
                opf_data['nav_item'] = opf_data['manifest'][item_id]
        
        # Fallback for items without namespace
        for item in manifest.findall('.//item'):
            item_id = item.get('id')
            if item_id and item_id not in opf_data['manifest']:
                props = item.get('properties', '')
                
                opf_data['manifest'][item_id] = {
                    'href': item.get('href'),
                    'media-type': item.get('media-type'),
                    'properties': props
                }
                
                if props and 'nav' in props:
                    opf_data['nav_item'] = opf_data['manifest'][item_id]
    
    # Parse spine
    spine = root.find('.//{http://www.idpf.org/2007/opf}spine')
    if not spine:
        spine = root.find('.//spine')
    
    if spine:
        for itemref in spine.findall('.//{http://www.idpf.org/2007/opf}itemref'):
            idref = itemref.get('idref')
            if idref:
                opf_data['spine'].append(idref)
                if idref in opf_data['manifest']:
                    opf_data['spine_items'].append(opf_data['manifest'][idref])
        
        # Fallback for itemref without namespace
        for itemref in spine.findall('.//itemref'):
            idref = itemref.get('idref')
            if idref and idref not in opf_data['spine']:
                opf_data['spine'].append(idref)
                if idref in opf_data['manifest']:
                    opf_data['spine_items'].append(opf_data['manifest'][idref])
    
    return opf_data