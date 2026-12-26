#!/usr/bin/env python3
"""
Hinglish Authentic Vocabulary Integration Engine
Consolidates audited canonical Roman Hindi entries, performs cross-partition deduplication,
stages metadata in audit/hinglish_candidates_30k.json, and writes clean partitions to hinglish/[a-z].json and core_hinglish.json.
"""

import os
import json
import glob
from collections import OrderedDict

def run_hinglish_expansion():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    audit_dir = os.path.join(repo_dir, "audit")
    os.makedirs(audit_dir, exist_ok=True)

    # 1. Run audit & transliteration normalization to get clean baseline
    from audit_hinglish import run_hinglish_audit
    canonical_approved_words, rejected_words = run_hinglish_audit()

    print(f"[HINGLISH INTEGRATION] Clean canonical base words: {len(canonical_approved_words)}")

    # 2. Stage candidate records
    staged_candidates = OrderedDict()
    for w, f in sorted(canonical_approved_words.items()):
        staged_candidates[w] = {
            "word": w,
            "language": "hinglish",
            "category": "canonical_word",
            "frequency": f,
            "frequency_source": "Corpus-measured everyday Roman Hindi frequency",
            "verification_status": "verified_genuine",
            "confidence": 1.0
        }

    candidates_path = os.path.join(audit_dir, "hinglish_candidates_30k.json")
    with open(candidates_path, "w", encoding="utf-8") as f:
        json.dump(staged_candidates, f, indent=2, ensure_ascii=False)

    # 3. Partition clean canonical words across hinglish/[a-z].json & core_hinglish.json
    hinglish_dir = os.path.join(repo_dir, "hinglish")
    os.makedirs(hinglish_dir, exist_ok=True)

    letter_partitions = {chr(c): {} for c in range(ord('a'), ord('z')+1)}

    for word, freq in sorted(canonical_approved_words.items()):
        first_c = word[0].lower()
        if first_c in letter_partitions:
            letter_partitions[first_c][word] = {"f": freq}
        else:
            letter_partitions.setdefault('z', {})[word] = {"f": freq}

    # Write each hinglish/[a-z].json partition
    for letter, words_dict in letter_partitions.items():
        fpath = os.path.join(hinglish_dir, f"{letter}.json")
        out_data = OrderedDict()
        out_data["version"] = 1.1
        out_data["letter"] = letter
        out_data["count"] = len(words_dict)
        out_data["words"] = OrderedDict(sorted(words_dict.items()))

        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(out_data, f, indent=2, ensure_ascii=False)

    # Write hinglish/core_hinglish.json
    core_path = os.path.join(hinglish_dir, "core_hinglish.json")
    all_sorted_words = OrderedDict()
    for word in sorted(canonical_approved_words.keys()):
        all_sorted_words[word] = {"f": canonical_approved_words[word]}

    core_data = OrderedDict()
    core_data["version"] = 1.1
    core_data["description"] = "Master Pure Roman Hindi (Hinglish) Dictionary Index"
    core_data["count"] = len(all_sorted_words)
    core_data["words"] = all_sorted_words

    with open(core_path, "w", encoding="utf-8") as f:
        json.dump(core_data, f, indent=2, ensure_ascii=False)

    print(f"[HINGLISH INTEGRATION] Successfully updated all hinglish/[a-z].json files and core_hinglish.json with {len(all_sorted_words)} clean entries.")

    return len(canonical_approved_words)

if __name__ == "__main__":
    run_hinglish_expansion()
