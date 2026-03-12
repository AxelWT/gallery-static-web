#!/usr/bin/env python3
"""
Photo Folder Watcher

Usage:
  python watch_photos.py

Features:
  Watches the photos folder for changes and auto-runs gen_photos.py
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
        self.cooldown = 1  # Prevent duplicate runs within 1 second

    def on_any_event(self, event):
        # Ignore hidden files and directories
        if event.is_directory:
            return
        if Path(event.src_path).name.startswith('.'):
            return

        # Ignore non-image files
        if Path(event.src_path).suffix.lower() not in ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp']:
            return

        # Prevent rapid repeated triggers
        now = time.time()
        if now - self.last_run < self.cooldown:
            return
        self.last_run = now

        print(f"\n[INFO] Detected change: {event.event_type} - {Path(event.src_path).name}")
        self.run_generator()

    def run_generator(self):
        print("[RUNNING] Regenerating data...")
        try:
            result = subprocess.run(
                [sys.executable, str(SCRIPT_PATH)],
                capture_output=True,
                text=True,
                cwd=SCRIPT_PATH.parent
            )
            if result.returncode == 0:
                print(result.stdout)
                print("[SUCCESS] Data updated, please refresh the page")
            else:
                print(f"[ERROR] Generation failed: {result.stderr}")
        except Exception as e:
            print(f"[ERROR] Exception: {e}")

def main():
    print("[WATCHING] Starting to monitor photos folder...")
    print("   Press Ctrl+C to stop watching\n")

    if not PHOTOS_DIR.exists():
        print(f"[INFO] Creating directory: {PHOTOS_DIR}")
        PHOTOS_DIR.mkdir(exist_ok=True)

    event_handler = PhotoHandler()
    observer = Observer()
    observer.schedule(event_handler, str(PHOTOS_DIR), recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n[STOPPED] Stopped watching")
        observer.stop()
    observer.join()

if __name__ == '__main__':
    # Check if watchdog is installed
    try:
        from watchdog.observers import Observer
    except ImportError:
        print("watchdog library not installed:")
        print("  pip install watchdog")
        sys.exit(1)

    main()