"""EPUB Builder and Validator"""
import zipfile
from pathlib import Path

def rebuild_epub(extract_dir, output_path):
    """Rebuild EPUB with correct structure"""
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # Step 1: mimetype first (uncompressed)
        mimetype = extract_dir / 'mimetype'
        if mimetype.exists():
            zf.write(mimetype, 'mimetype', compress_type=zipfile.ZIP_STORED)
        
        # Step 2: all other files (compressed)
        for file_path in extract_dir.rglob('*'):
            if file_path.is_file() and file_path.name != 'mimetype':
                arcname = str(file_path.relative_to(extract_dir))
                zf.write(file_path, arcname, compress_type=zipfile.ZIP_DEFLATED)