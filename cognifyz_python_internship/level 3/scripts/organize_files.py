#!/usr/bin/env python3
"""
organize_files.py

Usage examples:
    python organize_files.py "C:\Users\HEMA PRIYA\Downloads" --recursive
    python organize_files.py /home/user/Downloads --dry-run
"""

import argparse
import shutil
from pathlib import Path
import logging
import sys

# --- Customize default mapping if you like ---
DEFAULT_MAP = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp"},
    "Documents": {".pdf", ".doc", ".docx", ".odt", ".txt", ".rtf"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods"},
    "Presentations": {".ppt", ".pptx", ".odp"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Code": {".py", ".js", ".java", ".c", ".cpp", ".html", ".css", ".ipynb"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a"},
    "Video": {".mp4", ".mkv", ".avi", ".mov"},
    "Installs": {".exe", ".msi", ".apk"},
    # fallback will be "Others"
}

def setup_logging(logfile: Path):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(logfile, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

def find_category(suffix: str, mapping: dict):
    for cat, extset in mapping.items():
        if suffix.lower() in extset:
            return cat
    return "Others"

def organize_folder(target: Path, mapping: dict, recursive: bool, dry_run: bool, move_empty_dirs: bool):
    moved = 0
    skipped = 0
    for p in (target.rglob("*") if recursive else target.iterdir()):
        if p.is_dir():
            continue
        suffix = p.suffix.lower()
        # skip hidden or temporary files
        if p.name.startswith(".") or p.name.endswith("~"):
            logging.debug("Skipping hidden/temp: %s", p)
            skipped += 1
            continue
        category = find_category(suffix, mapping)
        dest_dir = target / category
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / p.name
        # avoid overwriting: if exists, add numeric suffix
        if dest.exists():
            base = p.stem
            count = 1
            while True:
                candidate = dest_dir / f"{base} ({count}){p.suffix}"
                if not candidate.exists():
                    dest = candidate
                    break
                count += 1
        if dry_run:
            logging.info("[DRY-RUN] Would move: %s -> %s", p, dest)
        else:
            try:
                shutil.move(str(p), str(dest))
                logging.info("Moved: %s -> %s", p, dest)
                moved += 1
            except Exception as e:
                logging.error("Failed to move %s -> %s (%s)", p, dest, e)
                skipped += 1

    # optionally remove empty directories created by recursive scanning? controlled by move_empty_dirs
    if not dry_run and move_empty_dirs:
        for d in sorted(target.rglob("*"), key=lambda x: -len(str(x))):
            if d.is_dir():
                try:
                    next(d.iterdir())
                except StopIteration:
                    # empty
                    if d != target:
                        try:
                            d.rmdir()
                            logging.info("Removed empty dir: %s", d)
                        except Exception:
                            pass

    logging.info("Summary: moved=%d skipped=%d", moved, skipped)


def parse_args():
    parser = argparse.ArgumentParser(description="Organize files in a folder by extension.")
    parser.add_argument("target", help="Target folder to organize", type=Path)
    parser.add_argument("--recursive", "-r", action="store_true", help="Scan subfolders recursively")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done but don't move files")
    parser.add_argument("--log", default="organize_files.log", help="Log file name (stored in target folder)")
    parser.add_argument("--no-move-empty", action="store_true", help="Do not remove empty folders after organizing")
    return parser.parse_args()

def main():
    args = parse_args()
    target: Path = args.target.expanduser().resolve()
    if not target.exists() or not target.is_dir():
        print("Error: target folder not found:", target)
        return

    logpath = target / args.log
    setup_logging(logpath)
    logging.info("Starting organization for folder: %s", target)
    logging.info("Options: recursive=%s dry_run=%s", args.recursive, args.dry_run)

    organize_folder(target, DEFAULT_MAP, args.recursive, args.dry_run, not args.no_move_empty)
    logging.info("Finished.")

if __name__ == "__main__":
    main()
