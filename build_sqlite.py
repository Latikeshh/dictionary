import os
import json
import sqlite3
import hashlib
import time
from collections import OrderedDict

import sys

RELEASE_DOWNLOAD_URL = "https://github.com/Latikeshh/dictionary/releases/download/v1.0/dictionary.db"

def build_database():
    start_time = time.time()
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(repo_dir, "dictionary.db")
    manifest_path = os.path.join(repo_dir, "manifest.json")

    # Read current version from manifest.json
    current_version = 1
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as mf:
                old_m = json.load(mf)
                v_val = old_m.get("version", 1)
                current_version = int(v_val) if isinstance(v_val, (int, float)) else 1
        except Exception:
            current_version = 1

    if "--increment-version" in sys.argv:
        current_version += 1
        print(f"Incremented build version to: {current_version}")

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
            _id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL COLLATE NOCASE,
            frequency INTEGER NOT NULL,
            lang TEXT NOT NULL,
            first_char TEXT NOT NULL,
            expansion TEXT,
            UNIQUE(word, lang)
        );
    """)

    cursor.execute("CREATE INDEX idx_word ON dictionary(word);")
    cursor.execute("CREATE INDEX idx_lang ON dictionary(lang);")
    cursor.execute("CREATE INDEX idx_word_lang ON dictionary(word, lang);")
    cursor.execute("CREATE INDEX idx_first_char_lang ON dictionary(first_char, lang);")

    total_words = 0
    en_count = 0
    hinglish_count = 0
    names_count = 0
    shortcuts_count = 0
    minglish_count = 0

    # 1. Process English JSON files
    en_dir = os.path.join(repo_dir, "en")
    if os.path.exists(en_dir):
        for fname in sorted(os.listdir(en_dir)):
            if fname.endswith(".json") and not fname.startswith("core_"):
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
                        rows.append((word_str, freq, "en", first_c, None))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char, expansion)
                        VALUES (?, ?, ?, ?, ?)
                    """, rows)
                    en_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded English {fname}: {len(rows)} words")

    # 2. Process Hinglish JSON files
    hinglish_dir = os.path.join(repo_dir, "hinglish")
    if os.path.exists(hinglish_dir):
        for fname in sorted(os.listdir(hinglish_dir)):
            if fname.endswith(".json") and not fname.startswith("core_"):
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
                        rows.append((word_str, freq, "hinglish", first_c, None))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char, expansion)
                        VALUES (?, ?, ?, ?, ?)
                    """, rows)
                    hinglish_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded Hinglish {fname}: {len(rows)} words")

    # 3. Process Indian Names JSON files
    names_dir = os.path.join(repo_dir, "names")
    if os.path.exists(names_dir):
        for fname in sorted(os.listdir(names_dir)):
            if fname.endswith(".json") and not fname.startswith("core_"):
                fpath = os.path.join(names_dir, fname)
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
                            freq = int(val.get("f", 2500))

                        first_c = word_str[0]
                        rows.append((word_str, freq, "names", first_c, None))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char, expansion)
                        VALUES (?, ?, ?, ?, ?)
                    """, rows)
                    names_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded Names {fname}: {len(rows)} words")

    # 4. Process Shortcuts JSON files
    shortcuts_dir = os.path.join(repo_dir, "shortcuts")
    if os.path.exists(shortcuts_dir):
        for fname in sorted(os.listdir(shortcuts_dir)):
            if fname.endswith(".json") and not fname.startswith("core_"):
                fpath = os.path.join(shortcuts_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    words = data.get("words", {})
                    rows = []
                    for word, val in words.items():
                        word_str = str(word).strip().lower()
                        if not word_str:
                            continue

                        freq = 4500
                        expansion = None
                        if isinstance(val, (int, float)):
                            freq = int(val)
                        elif isinstance(val, dict):
                            freq = int(val.get("f", 4500))
                            expansion = val.get("d")

                        first_c = word_str[0]
                        rows.append((word_str, freq, "shortcuts", first_c, expansion))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char, expansion)
                        VALUES (?, ?, ?, ?, ?)
                    """, rows)
                    shortcuts_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded Shortcuts {fname}: {len(rows)} words")

    # 5. Process Minglish (Roman Marathi) JSON files
    minglish_dir = os.path.join(repo_dir, "minglish")
    if os.path.exists(minglish_dir):
        for fname in sorted(os.listdir(minglish_dir)):
            if fname.endswith(".json") and not fname.startswith("core_"):
                fpath = os.path.join(minglish_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    words = data.get("words", {})
                    rows = []
                    for word, val in words.items():
                        word_str = str(word).strip().lower()
                        if not word_str:
                            continue

                        freq = 4500
                        if isinstance(val, (int, float)):
                            freq = int(val)
                        elif isinstance(val, dict):
                            freq = int(val.get("f", 4500))

                        first_c = word_str[0]
                        rows.append((word_str, freq, "minglish", first_c, None))

                    cursor.executemany("""
                        INSERT OR REPLACE INTO dictionary (word, frequency, lang, first_char, expansion)
                        VALUES (?, ?, ?, ?, ?)
                    """, rows)
                    minglish_count += len(rows)
                    total_words += len(rows)
                    print(f"Loaded Minglish {fname}: {len(rows)} words")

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
    print(f"Total Words: {total_words} (EN: {en_count}, Hinglish: {hinglish_count}, Names: {names_count}, Shortcuts: {shortcuts_count}, Minglish: {minglish_count})")
    print(f"Database Size: {db_size_mb:.2f} MB ({db_size_bytes} bytes)")
    print(f"Database MD5: {db_md5}")

    # Update manifest.json cleanly keeping sorted structure & database at bottom
    if os.path.exists(manifest_path):
        def build_partition_metadata(folder_name):
            core_file = f"{folder_name}/core_{folder_name}.json"
            if folder_name == "english":
                core_file = "en/core_top10k.json"
                folder_path = os.path.join(repo_dir, "en")
            else:
                folder_path = os.path.join(repo_dir, folder_name)

            letters_dict = OrderedDict()
            for char in [chr(c) for c in range(ord('a'), ord('z')+1)]:
                fpath = os.path.join(folder_path, f"{char}.json")
                if os.path.exists(fpath):
                    with open(fpath, "rb") as lf:
                        content = lf.read()
                        md5_h = hashlib.md5(content).hexdigest()
                        d = json.loads(content.decode("utf-8"))
                        count = d.get("count", len(d.get("words", {})))
                        letters_dict[char] = {
                            "file": f"en/{char}.json" if folder_name == "english" else f"{folder_name}/{char}.json",
                            "count": count,
                            "md5": md5_h
                        }

            return {
                "core": core_file,
                "letters": letters_dict
            }

        new_manifest = OrderedDict()
        new_manifest["name"] = "Open Dictionary Repository"
        new_manifest["version"] = current_version
        new_manifest["frequency_source"] = "HermitDave OpenSubtitles & Google Trillion Word Corpus"
        new_manifest["languages_config"] = "languages.json"
        new_manifest["total_english_words"] = en_count
        new_manifest["total_hinglish_words"] = hinglish_count
        new_manifest["total_names_words"] = names_count
        new_manifest["total_shortcuts_words"] = shortcuts_count
        new_manifest["total_minglish_words"] = minglish_count

        new_manifest["english"] = build_partition_metadata("english")
        new_manifest["hinglish"] = build_partition_metadata("hinglish")
        new_manifest["names"] = build_partition_metadata("names")
        new_manifest["shortcuts"] = build_partition_metadata("shortcuts")
        new_manifest["minglish"] = build_partition_metadata("minglish")

        new_manifest["database"] = {
            "download_url": RELEASE_DOWNLOAD_URL,
            "file": "dictionary.db",
            "size_bytes": db_size_bytes,
            "size_mb": round(db_size_mb, 2),
            "md5": db_md5,
            "total_words": total_words
        }

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(new_manifest, f, indent=2, ensure_ascii=False)
        print("Updated manifest.json cleanly with database release URL.")

    # Update languages.json cleanly with exact counts
    languages_path = os.path.join(repo_dir, "languages.json")
    if os.path.exists(languages_path):
        lang_config = {
            "version": current_version,
            "description": "Master Supported Languages & Dataset Partitions Registry",
            "total_partitions": 5,
            "total_repository_words": total_words,
            "languages": [
                {
                    "code": "en",
                    "name": "English",
                    "native_name": "English Vocabulary",
                    "type": "dictionary",
                    "total_words": en_count,
                    "core_file": "en/core_top10k.json",
                    "letters_dir": "en/",
                    "sql_filter": "lang = 'en'",
                    "description": "Derived from OpenSubtitles & Google Trillion Word Corpus."
                },
                {
                    "code": "hinglish",
                    "name": "Roman Hindi",
                    "native_name": "Hinglish (रोमन हिंदी)",
                    "type": "dictionary",
                    "total_words": hinglish_count,
                    "core_file": "hinglish/core_hinglish.json",
                    "letters_dir": "hinglish/",
                    "sql_filter": "lang = 'hinglish'",
                    "description": "Pure Roman Hindi single vocabulary words across colloquial and cultural terms."
                },
                {
                    "code": "minglish",
                    "name": "Roman Marathi",
                    "native_name": "Minglish (रोमन मराठी)",
                    "type": "dictionary",
                    "total_words": minglish_count,
                    "core_file": "minglish/core_minglish.json",
                    "letters_dir": "minglish/",
                    "sql_filter": "lang = 'minglish'",
                    "description": "Verified Roman Marathi words covering daily conversation, verbs, and inflections."
                },
                {
                    "code": "names",
                    "name": "Indian Person Names",
                    "native_name": "Indian Names",
                    "type": "names",
                    "total_words": names_count,
                    "core_file": "names/core_names.json",
                    "letters_dir": "names/",
                    "sql_filter": "lang = 'names'",
                    "description": "Comprehensive collection of Indian given names and surnames."
                },
                {
                    "code": "shortcuts",
                    "name": "Chat Shortcuts",
                    "native_name": "Shortcuts & Acronyms",
                    "type": "shortcuts",
                    "total_words": shortcuts_count,
                    "core_file": "shortcuts/core_shortcuts.json",
                    "letters_dir": "shortcuts/",
                    "sql_filter": "lang = 'shortcuts'",
                    "description": "High-frequency chat shortcuts, acronyms, and Roman Hindi/Marathi abbreviations with full expansions."
                }
            ]
        }
        with open(languages_path, "w", encoding="utf-8") as f:
            json.dump(lang_config, f, indent=2, ensure_ascii=False)
        print("Updated languages.json cleanly with exact counts.")

    elapsed = time.time() - start_time
    print(f"Build completed in {elapsed:.2f} seconds.")

if __name__ == "__main__":
    build_database()
