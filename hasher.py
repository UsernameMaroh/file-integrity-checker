import hashlib
import os
import json
import sys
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
        print(f"[ERROR] {path}: {error}")
        return None

def build_snapshot(folder):
    snapshot = {}
    for root, dirs, files in os.walk(folder):
        for filename in files:
            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, folder)
            file_hash = hash_file(full_path)
            if file_hash:
                snapshot[rel_path] = file_hash
    return snapshot

def save_baseline(folder, baseline_file="baseline.json"):
    snapshot = build_snapshot(folder)
    with open(baseline_file, "w") as f:
        json.dump(snapshot, f, indent=4)
    print(f"Baseline saved to {baseline_file} ({len(snapshot)} files).")

def check_integrity(folder, baseline_file="baseline.json"):
    if not os.path.exists(baseline_file):
        print(f"[ERROR] {baseline_file} not found. Run 'baseline' first.")
        return

    with open(baseline_file, "r") as f:
        old_snapshot = json.load(f)

    new_snapshot = build_snapshot(folder)

    old_keys = set(old_snapshot.keys())
    new_keys = set(new_snapshot.keys())

    added = sorted(new_keys - old_keys)
    deleted = sorted(old_keys - new_keys)
    modified = sorted(
        path for path in (old_keys & new_keys)
        if old_snapshot[path] != new_snapshot[path]
    )

    if not added and not deleted and not modified:
        print ("No changes detected.")
        return

    print("=== ADDED ===")
    for path in added:
        print(f" + {path}")

    print("=== MODIFIED ===")
    for path in modified:
        print(f"~ {path}")

    print ("=== DELETED ===")
    for path in deleted:
        print(f"- {path}")

if __name__ == "__main__":
    target_folder = "test_folder"
    if len(sys.argv) <2:
        print("Usage: python hasher.py [baseline|check]")
        sys.exit(1)
    elif sys.argv[1] == "baseline":
        save_baseline(target_folder)
    elif sys.argv[1] == "check":
        check_integrity(target_folder)
    else:
            print("Unknown command. Use 'baseline' or 'check'.")










