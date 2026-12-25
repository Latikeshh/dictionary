#!/usr/bin/env python3
"""
Dictionary Uniqueness & Integrity Checker
Verifies word uniqueness across single or multiple JSON dictionary files.
Usage:
    python check_uniqueness.py hinglish/
    python check_uniqueness.py hinglish/core_hinglish.json hinglish/a.json
"""

import sys
import os
import json
import glob
from collections import defaultdict

def check_uniqueness(target_paths):
    json_files = []
    
    for path in target_paths:
        if os.path.isdir(path):
            found = sorted(glob.glob(os.path.join(path, "*.json")))
            json_files.extend(found)
        elif os.path.isfile(path) and path.endswith(".json"):
            json_files.append(path)
        else:
            print(f"[WARNING] Path '{path}' is not a valid JSON file or directory.")

    if not json_files:
        print("[ERROR] No JSON files found to check.")
        return False

    print(f"==================================================")
    print(f" Checking Uniqueness across {len(json_files)} file(s)...")
    print(f"==================================================")

    word_locations = defaultdict(list)
    word_frequencies = {}
    formatting_issues = []
    core_file = None
    letter_files = []

    for fpath in json_files:
        fname = os.path.basename(fpath)
        if "core" in fname:
            core_file = fpath
        else:
            letter_files.append(fpath)

        try:
            with open(fpath, "r", encoding="utf-8") as f:
                content = json.load(f)

            words_dict = content.get("words", {})
            if not isinstance(words_dict, dict):
                print(f"[ERROR] File '{fname}' does not contain a valid 'words' object.")
                continue

            for word, data in words_dict.items():
                # Check for formatting issues (case, whitespace)
                if word != word.strip():
                    formatting_issues.append((fpath, word, "Leading/trailing whitespace"))
                if word != word.lower():
                    formatting_issues.append((fpath, word, "Not lowercase"))

                word_locations[word].append(fpath)
                
                # Check frequency entry
                if isinstance(data, dict):
                    freq = data.get("f", None)
                    if freq is not None:
                        if word in word_frequencies and word_frequencies[word] != freq:
                            print(f"[WARNING] Frequency mismatch for '{word}': {word_frequencies[word]} vs {freq}")
                        word_frequencies[word] = freq

        except Exception as e:
            print(f"[ERROR] Failed to read '{fpath}': {e}")
            return False

    # 1. Cross-letter-file duplicate check (excluding core vs letter comparison)
    letter_word_locations = defaultdict(list)
    for word, locations in word_locations.items():
        partition_locs = [loc for loc in locations if "core" not in os.path.basename(loc)]
        if len(partition_locs) > 1:
            letter_word_locations[word] = partition_locs

    # 2. Core vs Partition Sync Check
    core_words = set()
    partition_words = set()

    if core_file:
        with open(core_file, "r", encoding="utf-8") as f:
            core_words = set(json.load(f).get("words", {}).keys())

    for lf in letter_files:
        with open(lf, "r", encoding="utf-8") as f:
            partition_words.update(json.load(f).get("words", {}).keys())

    has_errors = False

    if formatting_issues:
        print("\n--- Formatting Issues Found ---")
        for fpath, word, issue in formatting_issues:
            print(f"  [{os.path.basename(fpath)}] '{word}': {issue}")
        has_errors = True

    if letter_word_locations:
        print(f"\n--- Duplicate Words Across Letter Partitions ({len(letter_word_locations)}) ---")
        for word, locs in letter_word_locations.items():
            files_str = ", ".join([os.path.basename(l) for l in locs])
            print(f"  * Duplicate '{word}' found in: {files_str}")
        has_errors = True

    if core_file and letter_files:
        missing_in_letter = core_words - partition_words
        missing_in_core = partition_words - core_words

        if missing_in_letter:
            print(f"\n--- Words in Core but missing in Letter Partitions ({len(missing_in_letter)}) ---")
            print(f"  Samples: {sorted(list(missing_in_letter))[:20]}")
            has_errors = True

        if missing_in_core:
            print(f"\n--- Words in Letter Partitions but missing in Core ({len(missing_in_core)}) ---")
            print(f"  Samples: {sorted(list(missing_in_core))[:20]}")
            has_errors = True

    print("\n==================================================")
    print(f" Total Unique Words Evaluated: {len(word_locations)}")
    if not has_errors:
        print(" [SUCCESS] All words are unique, correctly formatted, and synchronized!")
        print("==================================================")
        return True
    else:
        print(" [FAILURE] Uniqueness or synchronization issues detected.")
        print("==================================================")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python check_uniqueness.py <file_or_directory_path> ...")
        sys.exit(1)
    
    success = check_uniqueness(sys.argv[1:])
    sys.exit(0 if success else 1)
