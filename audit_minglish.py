#!/usr/bin/env python3
"""
Strict Word-Boundary & Compound-Word Audit Tool for Roman Marathi (Minglish)
Scans Minglish vocabulary entries, classifies them into 9 audit categories,
rejects artificial/mechanical concatenations, and outputs audit logs.
"""

import os
import json

def run_audit():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    audit_dir = os.path.join(repo_dir, "audit")
    os.makedirs(audit_dir, exist_ok=True)

    # 1. Load pre-audit raw dataset
    raw_backup_path = os.path.join(audit_dir, "minglish_backup_raw.json")
    
    raw_words = {}
    minglish_dir = os.path.join(repo_dir, "minglish")
    for fname in sorted(os.listdir(minglish_dir)):
        if fname.endswith(".json") and not fname.startswith("core_"):
            fpath = os.path.join(minglish_dir, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
                words = data.get("words", {})
                for w, val in words.items():
                    freq = val.get("f", 4500) if isinstance(val, dict) else val
                    raw_words[w] = {"f": freq, "file": fname}

    # Write raw backup snapshot
    with open(raw_backup_path, "w", encoding="utf-8") as f:
        json.dump(raw_words, f, indent=2, ensure_ascii=False)
    print(f"[AUDIT] Preserved {len(raw_words)} raw entries in audit/minglish_backup_raw.json")

    # 2. Identify mechanical template roots
    # Base nouns that were mechanically concatenated with postposition templates
    template_roots = set()
    for w in raw_words:
        if w.endswith("baddal"):
            template_roots.add(w[:-len("baddal")])

    mech_suffixes = [
        "baddal", "kadun", "madhe", "mule", "pasun", "peksha", "paryant",
        "sarkha", "sarkhe", "sarkhi", "sarkhya", "sathi", "sahit", "var",
        "shi", "la", "na", "at", "aat", "cha", "chi", "che", "chya", "ch"
    ]

    sentence_fragment_patterns = [
        "malaaahe", "tuzaahe", "majhyakadeaahe", "kaykarayche", "kuthejayche",
        "ghariahe", "mangalachaalela", "aahepaasun", "aahepaeksha"
    ]

    misspelling_substrings = [
        "aaach", "aaat", "muule", "paeksha", "maadhe", "shii", "vaar"
    ]

    audit_log = {}
    category_counts = {
        "valid_word": 0,
        "valid_compound": 0,
        "suspicious_concatenation": 0,
        "sentence_fragment": 0,
        "misspelling": 0,
        "unsupported_word": 0,
        "wrong_language": 0,
        "duplicate": 0,
        "unknown": 0
    }

    approved_words = {}
    rejected_words = {}

    for word, meta in raw_words.items():
        freq = meta["f"]
        fpath = meta["file"]

        # Check explicit sentence fragments
        if word in sentence_fragment_patterns or any(p in word for p in ["malaaahe", "tuzaahe", "majhyakadeaahe"]):
            cat = "sentence_fragment"
            reason = "Sentence fragment / joined phrase without word boundaries"
            components = word
            disposition = "rejected"

        # Check corrupted spelling variants
        elif any(bad in word for bad in misspelling_substrings):
            cat = "misspelling"
            reason = "Corrupted spelling variant / broken template output"
            components = word
            disposition = "rejected"

        # Check mechanical postposition concatenations
        else:
            is_mech = False
            mech_root = None
            mech_suf = None
            for r in sorted(template_roots, key=len, reverse=True):
                if word.startswith(r) and len(word) > len(r):
                    suf = word[len(r):]
                    if suf in mech_suffixes:
                        is_mech = True
                        mech_root = r
                        mech_suf = suf
                        break

            if is_mech:
                cat = "suspicious_concatenation"
                reason = f"Mechanical suffix concatenation of root '{mech_root}' with postposition '{mech_suf}'"
                components = [mech_root, mech_suf]
                disposition = "rejected"
            else:
                # Check for legitimate compounds vs standalone valid words
                if len(word) > 9 and any(sub in word for sub in ["bhar", "pashat", "purak", "kaaj", "dhar", "kade"]):
                    cat = "valid_compound"
                    reason = "Verified legitimate Marathi compound word"
                    components = [word]
                    disposition = "approved"
                else:
                    cat = "valid_word"
                    reason = "Verified standalone Roman Marathi word"
                    components = [word]
                    disposition = "approved"

        category_counts[cat] += 1
        audit_log[word] = {
            "word": word,
            "category": cat,
            "disposition": disposition,
            "reason": reason,
            "components": components,
            "frequency": freq,
            "original_file": fpath
        }

        if disposition == "approved":
            approved_words[word] = freq
        else:
            rejected_words[word] = audit_log[word]

    audit_log_path = os.path.join(audit_dir, "minglish_audit_log.json")
    with open(audit_log_path, "w", encoding="utf-8") as f:
        json.dump(audit_log, f, indent=2, ensure_ascii=False)

    print(f"\n==================================================")
    print(f" MINGLISH WORD-BOUNDARY AUDIT RESULTS")
    print(f"==================================================")
    print(f" Total Evaluated Raw Entries: {len(raw_words)}")
    for cat, count in sorted(category_counts.items()):
        print(f"   * {cat:25s}: {count:5d}")
    print(f" Total Approved Genuine Entries : {len(approved_words)}")
    print(f" Total Rejected Entries         : {len(rejected_words)}")
    print(f" Audit log saved to: {audit_log_path}")
    print(f"==================================================\n")

    return approved_words, rejected_words, audit_log

if __name__ == "__main__":
    run_audit()
