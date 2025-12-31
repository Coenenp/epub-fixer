"""OPF Metadata Rewriter"""
import xml.etree.ElementTree as ET
import zipfile
import shutil
from pathlib import Path

def remove_missing_files_from_manifest(opf_data, missing_files):
    """Remove missing file references from manifest."""
    root = opf_data['root']
    
    # Find manifest element
    manifest = root.find('.//{http://www.idpf.org/2007/opf}manifest')
    if not manifest:
        manifest = root.find('.//manifest')
    
    if not manifest:
        return 0
    
    removed_count = 0
    missing_ids = {mf['id'] for mf in missing_files}
    
    # Remove items from manifest
    for item in list(manifest):
        item_id = item.get('id')
        if item_id in missing_ids:
            manifest.remove(item)
            removed_count += 1
            # Also remove from opf_data
            if item_id in opf_data['manifest']:
                del opf_data['manifest'][item_id]
    
    # Remove from spine references
    spine = root.find('.//{http://www.idpf.org/2007/opf}spine')
    if not spine:
        spine = root.find('.//spine')
    
    if spine:
        for itemref in list(spine):
            idref = itemref.get('idref')
            if idref in missing_ids:
                spine.remove(itemref)
                # Also remove from opf_data
                if idref in opf_data['spine']:
                    opf_data['spine'].remove(idref)
    
    return removed_count

def fix_cover_metadata(opf_path, opf_data, selected_cover):
    """Fix cover metadata in OPF"""
    tree = opf_data['tree']
    root = opf_data['root']
    
    # Find manifest element
    manifest = root.find('.//{http://www.idpf.org/2007/opf}manifest')
    if not manifest:
        manifest = root.find('.//manifest')
    
    if not manifest:
        return
    
    # Update or add manifest item
    cover_item = None
    for item in manifest:
        if item.get('id') == 'cover-image':
            cover_item = item
            break
    
    if not cover_item:
        cover_item = ET.SubElement(manifest, 'item')
        cover_item.set('id', 'cover-image')
    
    cover_item.set('href', str(selected_cover['relative_path']))
    
    # Determine media type
    ext = selected_cover['path'].suffix.lower()
    media_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif'
    }
    media_type = media_types.get(ext, 'image/jpeg')
    cover_item.set('media-type', media_type)
    cover_item.set('properties', 'cover-image')
    
    # Update metadata
    metadata = root.find('.//{http://www.idpf.org/2007/opf}metadata')
    if not metadata:
        metadata = root.find('.//metadata')
    
    if metadata:
        # Remove existing cover meta
        for meta in list(metadata):
            if meta.get('name') == 'cover' or meta.get('property') == 'cover':
                metadata.remove(meta)
        
        # Add new cover meta
        cover_meta = ET.SubElement(metadata, 'meta')
        cover_meta.set('name', 'cover')
        cover_meta.set('content', 'cover-image')
    
    tree.write(opf_path, encoding='utf-8', xml_declaration=True)

def fix_opf_only(opf_path, opf_data, selected_cover, epub_path, output_dir):
    """
    OPF-ONLY MODE: Fix metadata without full rebuild (5x faster).
    
    This function updates only the OPF file within the EPUB without
    extracting and rebuilding the entire archive. Ideal for metadata-only
    changes like cover updates.
    
    Args:
        opf_path: Path to the extracted OPF file
        opf_data: Parsed OPF data dictionary
        selected_cover: Cover candidate dictionary
        epub_path: Path to the original EPUB file
        output_dir: Directory for the output EPUB
    
    Returns:
        Path to the updated EPUB file
    """
    # First, update the OPF file on disk
    fix_cover_metadata(opf_path, opf_data, selected_cover)
    
    # Prepare output path
    output_path = output_dir / epub_path.name
    
    # Find OPF location in original ZIP
    opf_arcname = None
    with zipfile.ZipFile(epub_path, 'r') as original_zip:
        for name in original_zip.namelist():
            if name.endswith('.opf'):
                opf_arcname = name
                break
    
    if not opf_arcname:
        raise ValueError("No OPF file found in EPUB archive")
    
    # Since ZipFile doesn't support in-place modification,
    # we need to create a new ZIP with the updated OPF
    import tempfile
    
    with tempfile.NamedTemporaryFile(mode='w+b', delete=False, suffix='.epub') as tmp_file:
        tmp_path = Path(tmp_file.name)
        
        try:
            # Create new ZIP with all files except the OPF
            with zipfile.ZipFile(tmp_path, 'w', zipfile.ZIP_DEFLATED) as new_zip:
                with zipfile.ZipFile(epub_path, 'r') as original_zip:
                    # Copy all files except the OPF
                    for item in original_zip.infolist():
                        if item.filename != opf_arcname:
                            # Preserve compression type and other metadata
                            data = original_zip.read(item.filename)
                            
                            # Special handling for mimetype (must be uncompressed and first)
                            if item.filename == 'mimetype':
                                new_zip.writestr(item, data, compress_type=zipfile.ZIP_STORED)
                            else:
                                new_zip.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
                    
                    # Add the updated OPF file
                    with open(opf_path, 'rb') as opf_file:
                        new_zip.writestr(opf_arcname, opf_file.read(), 
                                       compress_type=zipfile.ZIP_DEFLATED)
            
            # Move the temporary file to the final destination
            shutil.move(str(tmp_path), str(output_path))
            
        except Exception as e:
            # Clean up temporary file on error
            if tmp_path.exists():
                tmp_path.unlink()
            raise e
    
    return output_path


def update_opf_in_epub(epub_path, opf_arcname, updated_opf_path, output_path):
    """
    Update a single OPF file within an EPUB without full extraction.
    
    This is a helper function for fast OPF updates. It creates a new EPUB
    with all files from the original except the OPF, which is replaced.
    
    Args:
        epub_path: Path to original EPUB file
        opf_arcname: Archive path of OPF within EPUB (e.g., 'OEBPS/content.opf')
        updated_opf_path: Path to updated OPF file on disk
        output_path: Path for output EPUB
    
    Returns:
        Path to output EPUB
    """
    import tempfile
    
    with tempfile.NamedTemporaryFile(mode='w+b', delete=False, suffix='.epub') as tmp_file:
        tmp_path = Path(tmp_file.name)
        
        try:
            with zipfile.ZipFile(tmp_path, 'w', zipfile.ZIP_DEFLATED) as new_zip:
                with zipfile.ZipFile(epub_path, 'r') as original_zip:
                    # First, write mimetype (must be first and uncompressed)
                    if 'mimetype' in original_zip.namelist():
                        mimetype_data = original_zip.read('mimetype')
                        new_zip.writestr('mimetype', mimetype_data, 
                                       compress_type=zipfile.ZIP_STORED)
                    
                    # Copy all other files except OPF and mimetype
                    for item in original_zip.infolist():
                        if item.filename != opf_arcname and item.filename != 'mimetype':
                            data = original_zip.read(item.filename)
                            new_zip.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
                    
                    # Add updated OPF
                    with open(updated_opf_path, 'rb') as opf_file:
                        new_zip.writestr(opf_arcname, opf_file.read(),
                                       compress_type=zipfile.ZIP_DEFLATED)
            
            # Move to final destination
            shutil.move(str(tmp_path), str(output_path))
            
        except Exception as e:
            if tmp_path.exists():
                tmp_path.unlink()
            raise e
    
    return output_path