"""Cover Detection with Spine Heuristics"""
from pathlib import Path
from PIL import Image
import re

def scan_spine_for_images(spine_item, opf_dir):
    """Scan first spine item XHTML for image references."""
    images = []
    
    if not spine_item or 'href' not in spine_item:
        return images
    
    spine_path = opf_dir / spine_item['href']
    
    if not spine_path.exists():
        return images
    
    try:
        content = spine_path.read_text(encoding='utf-8')
        
        # Find all img src attributes
        img_pattern = r'<img[^>]+src=["\']([^"\']+)["\']'
        matches = re.findall(img_pattern, content, re.IGNORECASE)
        
        for match in matches:
            # Resolve relative path
            img_path = (spine_path.parent / match).resolve()
            if img_path.exists():
                images.append(img_path)
    
    except Exception:
        pass
    
    return images

def find_cover_candidates(extract_dir, opf_data, opf_dir):
    """Enhanced with spine item scanning"""
    candidates = []
    
    # Check first spine item for images
    spine_images = []
    if opf_data.get('spine_items'):
        first_spine = opf_data['spine_items'][0]
        spine_images = scan_spine_for_images(first_spine, opf_dir)
    
    # Collect all image files
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.gif']
    all_images = []
    
    for ext in image_extensions:
        all_images.extend(extract_dir.rglob(ext))
    
    # Scan all images with heuristics
    for img_path in all_images:
        try:
            score = 0
            reasons = []
            
            # Heuristic 1: Filename contains "cover"
            if 'cover' in img_path.stem.lower():
                score += 100
                reasons.append("filename=cover")
            
            # Heuristic 2: In first spine item
            if img_path in spine_images:
                score += 90
                reasons.append("in first spine item")
            
            # Heuristic 3: In root or images directory
            if img_path.parent.name.lower() in ['', 'images', 'image', 'img']:
                score += 50
                reasons.append("in images dir")
            
            # Heuristic 4: Image dimensions (covers are usually portrait)
            try:
                with Image.open(img_path) as img:
                    width, height = img.size
                    aspect_ratio = height / width if width > 0 else 0
                    
                    # Portrait orientation (typical for book covers)
                    if aspect_ratio > 1.2:
                        score += 40
                        reasons.append("portrait orientation")
                    
                    # Large image
                    if width >= 600 and height >= 800:
                        score += 30
                        reasons.append("large size")
            except Exception:
                pass
            
            # Heuristic 5: Check manifest for cover property
            for item_id, item in opf_data.get('manifest', {}).items():
                if item.get('href') and img_path.name in item['href']:
                    props = item.get('properties', '')
                    if 'cover' in props.lower():
                        score += 150
                        reasons.append("marked as cover in OPF")
                    break
            
            candidates.append({
                'path': img_path,
                'score': score,
                'reasons': reasons,
                'relative_path': img_path.relative_to(extract_dir)
            })
        
        except Exception:
            continue
    
    return sorted(candidates, key=lambda x: x['score'], reverse=True)