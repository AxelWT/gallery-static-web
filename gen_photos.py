#!/usr/bin/env python3
"""
Photo Data Generator Script

Usage:
  python gen_photos.py

Features:
  - Subfolder names in photos/ become category names
  - Photos in photos/ root belong to "all" category
  - Generates photos_data.js for frontend
"""

import os
import json
from pathlib import Path

PHOTOS_DIR = Path('photos')
OUTPUT_FILE = Path('photos_data.js')

def scan_photos():
    """Scan photo directory and generate data"""
    photos = []

    if not PHOTOS_DIR.exists():
        print(f"Creating directory: {PHOTOS_DIR}")
        PHOTOS_DIR.mkdir(exist_ok=True)
        print("Please add photos to the photos folder before running this script")
        return []

    # Scan subfolders as categories
    subdirs = [d for d in PHOTOS_DIR.iterdir() if d.is_dir() and not d.name.startswith('.')]

    for subdir in sorted(subdirs):
        category = subdir.name
        for file in sorted(subdir.iterdir()):
            if file.is_file() and file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']:
                name = file.stem
                photos.append({
                    'src': f'photos/{category}/{file.name}',
                    'category': category,
                    'name': name
                })

    # Scan root directory photos (belong to "all" category)
    for file in sorted(PHOTOS_DIR.iterdir()):
        if file.is_file() and file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']:
            name = file.stem
            photos.append({
                'src': f'photos/{file.name}',
                'category': '全部',
                'name': name
            })

    return photos

def generate_js(photos):
    """Generate JavaScript data file"""
    js_content = f'''// Auto-generated photo data
// Run python gen_photos.py to update

const photosData = {json.dumps(photos, ensure_ascii=False, indent=2)};
'''
    OUTPUT_FILE.write_text(js_content, encoding='utf-8')
    return js_content

def main():
    print("Scanning photo directory...")
    photos = scan_photos()

    if photos:
        print(f"Found {len(photos)} photos")

        # Count by category
        categories = {}
        for p in photos:
            cat = p['category']
            categories[cat] = categories.get(cat, 0) + 1

        print("\nCategory statistics:")
        for cat, count in sorted(categories.items()):
            print(f"   {cat}: {count} photos")

        # Generate JS file
        generate_js(photos)
        print(f"\nGenerated: {OUTPUT_FILE}")

        # Next steps
        print("\nNext steps:")
        print("   1. Refresh browser to see changes")
        print("   2. Add new photos and run python gen_photos.py again")
    else:
        print("\nNo photos found")
        print("Please add photos to the photos/ directory or its subfolders")

if __name__ == '__main__':
    main()