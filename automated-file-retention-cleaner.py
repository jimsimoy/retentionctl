#!/usr/bin/env python3
"""
Automated File Retention Cleaner
Deletes files older than the configured retention period per directory.

Usage:
    python automated-file-retention-cleaner.py [--dry-run] [--config config.json]

Flags:
    --dry-run   List files that would be deleted without removing them (default in dev/test)
    --config    Path to config JSON file (default: config.json next to this script)
"""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
LOG_FILE = SCRIPT_DIR / "retention-cleaner.log"


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler(sys.stdout),
        ],
    )


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path) as f:
        return json.load(f)


def is_excluded(filename: str, exclusions: dict) -> bool:
    excluded_names = {n.lower() for n in exclusions.get("filenames", [])}
    excluded_exts = {e.lower() for e in exclusions.get("extensions", [])}
    name_lower = filename.lower()
    if name_lower in excluded_names:
        return True
    _, ext = os.path.splitext(name_lower)
    if ext in excluded_exts:
        return True
    return False


def process_directory(entry: dict, dry_run: bool) -> tuple[int, int, int]:
    """
    Walk a directory and delete files older than retention_days.
    Returns (files_checked, files_deleted, files_skipped).
    """
    dir_path = Path(entry["path"])
    retention_days = int(entry["retention_days"])
    description = entry.get("description", str(dir_path))
    exclusions = entry.get("exclusions", {})

    if not dir_path.exists():
        logging.warning(f"Directory does not exist, skipping: {dir_path}")
        return 0, 0, 0

    if not dir_path.is_dir():
        logging.warning(f"Path is not a directory, skipping: {dir_path}")
        return 0, 0, 0

    cutoff_epoch = time.time() - (retention_days * 86400)
    cutoff_dt = datetime.fromtimestamp(cutoff_epoch, tz=timezone.utc)

    logging.info(
        f"Processing: {description} | path={dir_path} | "
        f"retention={retention_days}d | cutoff={cutoff_dt.strftime('%Y-%m-%d %H:%M:%S UTC')}"
    )

    checked = deleted = skipped = 0

    for item in dir_path.rglob("*"):
        if not item.is_file():
            continue

        checked += 1

        if is_excluded(item.name, exclusions):
            logging.debug(f"  EXCLUDED  {item}")
            skipped += 1
            continue

        try:
            mtime = item.stat().st_mtime
        except OSError as e:
            logging.warning(f"  Cannot stat {item}: {e}")
            skipped += 1
            continue

        if mtime < cutoff_epoch:
            age_days = (time.time() - mtime) / 86400
            if dry_run:
                logging.info(f"  [DRY-RUN] Would delete ({age_days:.0f}d old): {item}")
            else:
                try:
                    item.unlink()
                    logging.info(f"  DELETED   ({age_days:.0f}d old): {item}")
                    deleted += 1
                except OSError as e:
                    logging.error(f"  FAILED to delete {item}: {e}")
                    skipped += 1
                    continue
            deleted += 1 if dry_run else 0  # counted above for actual delete
        else:
            skipped += 1

    return checked, deleted, skipped


def main():
    setup_logging()

    parser = argparse.ArgumentParser(description="Automated file retention cleaner")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Print files that would be deleted without removing them",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=SCRIPT_DIR / "config.json",
        help="Path to config JSON file (default: config.json)",
    )
    args = parser.parse_args()

    if args.dry_run:
        logging.info("=== DRY-RUN MODE: no files will be deleted ===")

    try:
        config = load_config(args.config)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logging.error(f"Failed to load config: {e}")
        sys.exit(1)

    directories = config.get("directories", [])
    if not directories:
        logging.warning("No directories configured. Exiting.")
        sys.exit(0)

    total_checked = total_deleted = total_skipped = 0

    for entry in directories:
        checked, deleted, skipped = process_directory(entry, dry_run=args.dry_run)
        total_checked += checked
        total_deleted += deleted
        total_skipped += skipped

    mode = "DRY-RUN" if args.dry_run else "LIVE"
    logging.info(
        f"=== Done [{mode}] | checked={total_checked} | "
        f"deleted={total_deleted} | skipped/excluded={total_skipped} ==="
    )


if __name__ == "__main__":
    main()
