#!/usr/bin/env python3
"""
照片数据生成脚本

使用方法:
  python gen_photos.py

功能:
  - photos/ 下的子文件夹名称作为分类名
  - photos/ 根目录下的照片属于"全部"分类
  - 生成 photos_data.js 供前端使用
"""

import os
import json
from pathlib import Path

PHOTOS_DIR = Path('photos')
OUTPUT_FILE = Path('photos_data.js')

def scan_photos():
    """扫描照片目录并生成数据"""
    photos = []

    if not PHOTOS_DIR.exists():
        print(f"📁 创建目录: {PHOTOS_DIR}")
        PHOTOS_DIR.mkdir(exist_ok=True)
        print("⚠️  请在 photos 文件夹中添加照片后再运行此脚本")
        return []

    # 扫描子文件夹作为分类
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

    # 扫描根目录下的照片 (属于"全部"分类)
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
    """生成 JavaScript 数据文件"""
    js_content = f'''// 自动生成的照片数据
// 运行 python gen_photos.py 更新

const photosData = {json.dumps(photos, ensure_ascii=False, indent=2)};
'''
    OUTPUT_FILE.write_text(js_content, encoding='utf-8')
    return js_content

def main():
    print("🔍 扫描照片目录...")
    photos = scan_photos()

    if photos:
        print(f"✅ 找到 {len(photos)} 张照片")

        # 按分类统计
        categories = {}
        for p in photos:
            cat = p['category']
            categories[cat] = categories.get(cat, 0) + 1

        print("\n📊 分类统计:")
        for cat, count in sorted(categories.items()):
            print(f"   {cat}: {count} 张")

        # 生成 JS 文件
        generate_js(photos)
        print(f"\n✅ 已生成: {OUTPUT_FILE}")

        # 提示用户
        print("\n💡 下一步:")
        print("   1. 刷新浏览器页面查看效果")
        print("   2. 添加新照片后重新运行 python gen_photos.py")
    else:
        print("\n📷 未找到照片")
        print("请在 photos/ 目录或其子文件夹中添加照片")

if __name__ == '__main__':
    main()