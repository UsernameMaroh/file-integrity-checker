import fnmatch
import hashlib
import json
import logging
import os
import sys
import time

# Configure structured logging to filewatch.log
logging.basicConfig(
    filename="filewatch.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# ANSI colour codes for termibal alerts
RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RESET = "\033[0m"

def load_ignore_patterns(config_file="config.json"):
    if not os.path.exists(config_file):
        return []
    with open(config_file, "r") as f:
        data = json.load(f)
    return data.get("ignore_patterns", [])

def is_ignored(rel_path, patterns):
    normalized = rel_path.replace("\\", "/")
    filename = os.path.basename(normalized)
    for pattern in patterns:
        if fnmatch.fnmatch(normalized, pattern) or fnmatch.fnmatch(filename, pattern):
            return True
    return False

def hash_file(path):
    sha256 = hashlib.sha256()
    try:
        with open(path, "rb") as file:
            while True:
                chunk = file.read(4096)
                if not chunk:
                    break
                sha256.update(chunk)
        return sha256.hexdigest()
    except (FileNotFoundError, PermissionError, OSError) as error:
        logging.warning(f"Skipped {path}: {error}")
        print(f"{YELLOW}[WARNING] Skipped {path}: {error}{RESET}")
        return None

def build_snapshot(folder, ignore_patterns=None):
    if ignore_patterns is None:
        ignore_patterns = []
    snapshot = {}
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if not is_ignored(d, ignore_patterns)]
        for filename in files:
            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, folder)
            if is_ignored(rel_path, ignore_patterns):
                continue
            file_hash = hash_file(full_path)
            if file_hash:
                snapshot[rel_path] = file_hash
    return snapshot

def save_baseline(folder, baseline_file="baseline.json"):
    ignore_patterns = load_ignore_patterns()
    snapshot = build_snapshot(folder, ignore_patterns)
    with open(baseline_file, "w") as f:
        json.dump(snapshot, f, indent=4)
    logging.info(f"Baseline saved to {baseline_file} ({len(snapshot)} files).")
    print(f"{GREEN}Baseline saved to {baseline_file} ({len(snapshot)} files).{RESET}")

def check_integrity(folder, baseline_file="baseline.json", quiet=False):
    if not os.path.exists(baseline_file):
        logging.error(f"{baseline_file} not found.")
        print(f"{RED}[ERROR] {baseline_file} not found. Run 'baseline' first.{RESET}")
        return False

    with open(baseline_file, "r") as f:
        old_snapshot = json.load(f)
    ignore_patterns = load_ignore_patterns()
    new_snapshot = build_snapshot(folder, ignore_patterns)

    old_keys = set(old_snapshot.keys())
    new_keys = set(new_snapshot.keys())

    added = sorted(new_keys - old_keys)
    deleted = sorted(old_keys - new_keys)
    modified = sorted(
        path for path in (old_keys & new_keys)
        if old_snapshot[path] != new_snapshot[path]
    )

    if not added and not deleted and not modified:
        if not quiet:
            print (f"{GREEN}No changes detected.{RESET}") 
        return False
        
    if added:
        print(f"{GREEN}=== ADDED ==={RESET}")
        for path in added:
            logging.info(f"ADDED: {path}")
            print(f"{GREEN} + {path}{RESET}")

    if modified:
        print(f"{YELLOW}=== MODIFIED ==={RESET}")
        for path in modified:
            logging.warning(f"MODIFIED: {path}")
            print(f"{YELLOW} ~ {path}{RESET}")

    if deleted:
        print(f"{RED}=== DELETED ==={RESET}")
        for path in deleted:
            logging.warning(f"DELETED: {path}")
            print(f"{RED} - {path}{RESET}")

    return True


def watch_folder(folder, interval=5, baseline_file="baseline.json"):
    ignore_patterns = load_ignore_patterns()
    if not os.path.exists(baseline_file):
        save_baseline(folder, baseline_file)

    logging.info(f"Started watching '{folder}' every {interval}s.")
    print(f"{GREEN}Watching '{folder}' every {interval}s. Press Ctrl+C to stop.{RESET}")

    try:
        while True:
            check_integrity(folder, baseline_file, quiet=True)
            time.sleep(interval)
    except KeyboardInterrupt:
        logging.info("Monitor stopped by user (Ctrl+C).")
        print(f"\n{YELLOW}Monitor stopped cleanly.{RESET}")


if __name__ == "__main__":
    target_folder = "test_folder"
    if len(sys.argv) < 2:
        print("Usage: python hasher.py [baseline|check|watch]")
        sys.exit(1)
    elif sys.argv[1] == "baseline":
        save_baseline(target_folder)
    elif sys.argv[1] == "check":
        check_integrity(target_folder)
    elif sys.argv[1] == "watch":
        watch_folder(target_folder, interval=5)
    else:
        print("Unknown command. Use 'baseline', 'check', or 'watch'.")
   







