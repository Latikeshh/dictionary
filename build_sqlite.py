import os
import json
import sqlite3
import hashlib
import time

def build_database():
    start_time = time.time()
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(repo_dir, "dictionary.db")
    manifest_path = os.path.join(repo_dir, "manifest.json")

    # Remove existing DB if present
    if os.path.exists(db_path):
        os.remove(db_path)

    print(f"Creating SQLite database at: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Enable WAL mode and performance pragmas for fast creation
    cursor.execute("PRAGMA journal_mode = WAL;")
    cursor.execute("PRAGMA synchronous = OFF;")

    cursor.execute("""
        CREATE TABLE dictionary (
            word TEXT NOT NULL PRIMARY KEY,
            frequency INTEGER NOT NULL,
            lang TEXT NOT NULL,
            first_char TEXT NOT NULL
        ) WITHOUT ROWID;
    """)

    cursor.execute("CREATE INDEX idx_first_char ON dictionary(first_char);")
    cursor.execute("CREATE INDEX idx_first_char_lang ON dictionary(first_char, lang);")

    total_words = 0
    en_count = 0
    hinglish_count = 0

    # 1. Process English JSON files
    en_dir = os.path.join(repo_dir, "en")
    if os.path.exists(en_dir):
        for fname in sorted(os.listdir(en_dir)):
            if fname.endswith(".json"):
                fpath = os.path.join(en_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    words = data.get("words", {})
                    rows = []
                    for word, val in words.items():
                        word_str = str(word).strip().lower()
                        if not word_str:
                            continue

                        freq = 1
                        if isinstance(val, (int, float)):
                            freq = int(val)
                        elif isinstance(val, dict):
                            freq = int(val.get("f", 1))

                        first_c = word_str[0]
                        rows.append((word_str, freq, "en", first_c))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char)
                        VALUES (?, ?, ?, ?)
                    """, rows)
                    en_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded {fname}: {len(rows)} words")

    # 2. Process Hinglish JSON files
    hinglish_dir = os.path.join(repo_dir, "hinglish")
    if os.path.exists(hinglish_dir):
        for fname in sorted(os.listdir(hinglish_dir)):
            if fname.endswith(".json"):
                fpath = os.path.join(hinglish_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    words = data.get("words", {})
                    rows = []
                    for word, val in words.items():
                        word_str = str(word).strip().lower()
                        if not word_str:
                            continue

                        freq = 1
                        if isinstance(val, (int, float)):
                            freq = int(val)
                        elif isinstance(val, dict):
                            freq = int(val.get("f", 1))

                        first_c = word_str[0]
                        rows.append((word_str, freq, "hinglish", first_c))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char)
                        VALUES (?, ?, ?, ?)
                    """, rows)
                    hinglish_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded Hinglish {fname}: {len(rows)} words")

    conn.commit()

    # Re-enable standard WAL/synchronous pragmas
    cursor.execute("PRAGMA journal_mode = DELETE;")
    cursor.execute("VACUUM;")
    conn.close()

    db_size_bytes = os.path.getsize(db_path)
    db_size_mb = db_size_bytes / (1024 * 1024)

    # Calculate MD5 hash of dictionary.db
    md5_hash = hashlib.md5()
    with open(db_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_hash.update(chunk)
    db_md5 = md5_hash.hexdigest()

    print(f"\nSuccessfully built dictionary.db!")
    print(f"Total Words: {total_words} (EN: {en_count}, Hinglish: {hinglish_count})")
    print(f"Database Size: {db_size_mb:.2f} MB ({db_size_bytes} bytes)")
    print(f"Database MD5: {db_md5}")

    # Update manifest.json
    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

        manifest["database"] = {
            "file": "dictionary.db",
            "size_bytes": db_size_bytes,
            "size_mb": round(db_size_mb, 2),
            "md5": db_md5,
            "total_words": total_words
        }

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2)
        print("Updated manifest.json with database metadata.")

    elapsed = time.time() - start_time
    print(f"Build completed in {elapsed:.2f} seconds.")

if __name__ == "__main__":
    build_database()
