import hashlib
import os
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

def scan_folder(folder):
    if not os.path.isdir(folder):
        print("[ERROR] Folder does not exist!")
        return

    print("\n===== SHA-256 FILE SCANNER =====\n")

    for f in sorted(os.listdir(folder)):
        full_address = os.path.join(folder, f)

        if os.path.isfile(full_address):
            file_hash = hash_file(full_address)

            if file_hash:
                print(f"File: {f}")
                print(f"SHA-256: {file_hash}\n")

scan_folder("test_folder")





