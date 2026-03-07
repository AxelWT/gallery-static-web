#!/usr/bin/env python3
"""
照片文件夹监听器

使用:
  python watch_photos.py

功能:
  监听 photos 文件夹的变化，自动运行 gen_photos.py
"""

import time
import subprocess
import sys
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

PHOTOS_DIR = Path('photos')
SCRIPT_PATH = Path(__file__).parent / 'gen_photos.py'

class PhotoHandler(FileSystemEventHandler):
    def __init__(self):
        self.last_run = 0
        self.cooldown = 1  # 1秒内不重复运行

    def on_any_event(self, event):
        # 忽略隐藏文件和目录本身的变化
        if event.is_directory:
            return
        if Path(event.src_path).name.startswith('.'):
            return

        # 忽略非图片文件
        if Path(event.src_path).suffix.lower() not in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']:
            return

        # 防止短时间内重复触发
        now = time.time()
        if now - self.last_run < self.cooldown:
            return
        self.last_run = now

        print(f"\n📁 检测到变化: {event.event_type} - {Path(event.src_path).name}")
        self.run_generator()

    def run_generator(self):
        print("🔄 重新生成数据...")
        try:
            result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH)],
                capture_output=True,
                text=True,
                cwd=SCRIPT_PATH.parent
            )
            if result.returncode == 0:
                print(result.stdout)
                print("✅ 数据已更新，请刷新页面")
            else:
                print(f"❌ 生成失败: {result.stderr}")
        except Exception as e:
            print(f"❌ 错误: {e}")

def main():
    print("👀 开始监听 photos 文件夹...")
    print("   按 Ctrl+C 停止监听\n")

    if not PHOTOS_DIR.exists():
        print(f"📁 创建目录: {PHOTOS_DIR}")
        PHOTOS_DIR.mkdir(exist_ok=True)

    event_handler = PhotoHandler()
    observer = Observer()
    observer.schedule(event_handler, str(PHOTOS_DIR), recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 停止监听")
        observer.stop()
    observer.join()

if __name__ == '__main__':
    # 检查 watchdog 是否安装
    try:
        from watchdog.observers import Observer
    except ImportError:
        print("需要安装 watchdog 库:")
        print("  pip install watchdog")
        sys.exit(1)

    main()