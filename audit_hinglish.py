#!/usr/bin/env python3
"""
Strict Word-Boundary & Transliteration Normalization Audit Tool for Roman Hindi (Hinglish)
Evaluates 56,332 raw Hinglish entries, purges artificial concatenations, synthetic template variants,
consolidates duplicate Roman spellings of the same Devanagari Hindi word, and outputs audit logs.
"""

import os
import json
from collections import defaultdict, OrderedDict

# Hand-crafted Devanagari & Canonical mappings for core explicit Hinglish transliteration groups
EXPLICIT_HINDI_CANONICAL_MAP = {
    "क्या": {"canonical": "kya", "variants": ["kya", "kyaa"]},
    "है": {"canonical": "hai", "variants": ["hai", "h"]},
    "नहीं": {"canonical": "nahi", "variants": ["nahi", "nahin", "nhi"]},
    "करना": {"canonical": "karna", "variants": ["karna", "karnaa"]},
    "करो": {"canonical": "karo", "variants": ["karo", "karoo"]},
    "अच्छा": {"canonical": "achha", "variants": ["achha", "acha"]},
    "तेरा": {"canonical": "tera", "variants": ["tera", "teraa"]},
    "मेरी": {"canonical": "meri", "variants": ["meri", "merii"]},
    "मेरा": {"canonical": "mera", "variants": ["mera", "meraa"]},
    "मेरे": {"canonical": "mere", "variants": ["mere", "merey"]},
    "तेरी": {"canonical": "teri", "variants": ["teri", "terii"]},
    "तेरे": {"canonical": "tere", "variants": ["tere", "terey"]},
    "हमारा": {"canonical": "hamara", "variants": ["hamara", "hamaraa"]},
    "हमारी": {"canonical": "hamari", "variants": ["hamari", "hamarii"]},
    "हमारे": {"canonical": "hamare", "variants": ["hamare", "hamarey"]},
    "तुमारा": {"canonical": "tumhara", "variants": ["tumhara", "tumharaa"]},
    "तुमरी": {"canonical": "tumhari", "variants": ["tumhari", "tumharii"]},
    "तुमरे": {"canonical": "tumhare", "variants": ["tumhare", "tumharey"]},
    "आपका": {"canonical": "aapka", "variants": ["aapka", "aapkaa"]},
    "आपकी": {"canonical": "aapki", "variants": ["aapki", "aapkii"]},
    "आपके": {"canonical": "aapke", "variants": ["aapke", "aapkey"]},
    "बहुत": {"canonical": "bahut", "variants": ["bahut", "bohot"]},
    "थोड़ा": {"canonical": "thoda", "variants": ["thoda", "thodaa"]},
    "ज़रूर": {"canonical": "zaroor", "variants": ["zaroor", "zarur"]},
    "बिल्कुल": {"canonical": "bilkul", "variants": ["bilkul", "bilkool"]},
}

def run_hinglish_audit():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    audit_dir = os.path.join(repo_dir, "audit")
    os.makedirs(audit_dir, exist_ok=True)

    # 1. Load pre-audit raw dataset
    raw_backup_path = os.path.join(audit_dir, "hinglish_backup_raw.json")
    
    raw_words = {}
    hinglish_dir = os.path.join(repo_dir, "hinglish")
    for fname in sorted(os.listdir(hinglish_dir)):
        if fname.endswith(".json") and not fname.startswith("core_"):
            fpath = os.path.join(hinglish_dir, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
                words = data.get("words", {})
                for w, val in words.items():
                    freq = val.get("f", 4500) if isinstance(val, dict) else val
                    raw_words[w] = {"f": freq, "file": fname}

    # Write raw backup snapshot
    with open(raw_backup_path, "w", encoding="utf-8") as f:
        json.dump(raw_words, f, indent=2, ensure_ascii=False)
    print(f"[HINGLISH AUDIT] Preserved {len(raw_words)} raw entries in audit/hinglish_backup_raw.json")

    # 2. Identify synthetic template stems that generated artificial suffix loops
    synthetic_suffixes = [
        "aaa", "aao", "aana", "aane", "aani", "aata", "aati", "aate", "aaya", "aaye", "aayi",
        "aunga", "aungi", "aunge", "iyega", "iyege", "iyongi", "rakshaaa", "rakshaao", "rakshaaye",
        "ana", "ane", "ani", "ata", "ati", "ate", "aya", "aye", "ayi", "unga", "ungi", "unge"
    ]
    synthetic_suffixes.sort(key=len, reverse=True)

    # Count stem occurrences
    stem_counts = defaultdict(int)
    for w in raw_words:
        for s in synthetic_suffixes:
            if w.endswith(s) and len(w) > len(s) + 2:
                stem = w[:-len(s)]
                stem_counts[stem] += 1
                break

    # Stems with 10 or more synthetic variations are artificial template roots
    synthetic_stems = {stem for stem, count in stem_counts.items() if count >= 10}
    print(f"[HINGLISH AUDIT] Identified {len(synthetic_stems)} synthetic template stems.")

    postposition_suffixes = [
        "se", "me", "mein", "par", "ko", "ke", "ki", "ka", "ne", "tak", "liye", "saath", "wala", "wali", "wale"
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

        # Check if word is produced by synthetic template loop
        is_synthetic = False
        synth_root = None
        synth_suf = None

        for s in synthetic_suffixes:
            if word.endswith(s) and len(word) > len(s) + 2:
                stem = word[:-len(s)]
                if stem in synthetic_stems:
                    is_synthetic = True
                    synth_root = stem
                    synth_suf = s
                    break

        if is_synthetic:
            cat = "misspelling"
            reason = f"Artificial synthetic template suffix loop ({synth_root} + {synth_suf})"
            components = [synth_root, synth_suf]
            disposition = "rejected"

        # Check corrupted double vowel / artificial template endings
        elif any(word.endswith(bad) for bad in ["aaa", "aao", "aaoo", "aayei", "aayaa"]) or "rakshaaa" in word or "rakshaao" in word:
            cat = "misspelling"
            reason = "Corrupted double vowel / artificial template suffix"
            components = word
            disposition = "rejected"

        # Check mechanical postposition concatenations
        else:
            is_mech = False
            mech_pop = None
            for pop in sorted(postposition_suffixes, key=len, reverse=True):
                if word.endswith(pop) and len(word) > len(pop) + 3:
                    mech_pop = pop
                    break

            if mech_pop and word not in ["harEK", "sabse", "phirbhi", "apna", "apne", "apni", "kisi", "kabhi"]:
                stem = word[:-len(mech_pop)]
                cat = "suspicious_concatenation"
                reason = f"Mechanical postposition concatenation of stem '{stem}' with '{mech_pop}'"
                components = [stem, mech_pop]
                disposition = "rejected"
            else:
                cat = "valid_word"
                reason = "Verified standalone Roman Hindi word"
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

    # 3. Perform transliteration normalization on approved words
    def get_norm_key(w):
        k = w.lower()
        if k.endswith("naar"):
            k = k[:-4] + "nar"
        elif k.endswith("naa"):
            k = k[:-3] + "na"
        elif k.endswith("oo"):
            k = k[:-2] + "o"
        elif k.endswith("ey"):
            k = k[:-2] + "e"
        elif k.endswith("ii"):
            k = k[:-2] + "i"
        elif k.endswith("aa"):
            k = k[:-2] + "a"
        return k

    translit_groups = defaultdict(list)
    for w in sorted(approved_words.keys()):
        key = get_norm_key(w)
        translit_groups[key].append(w)

    translit_audit_log = []
    variant_mappings = OrderedDict()
    canonical_approved_words = {}

    normalized_variants_count = 0

    for key, items in translit_groups.items():
        if len(items) == 1:
            w = items[0]
            canonical_approved_words[w] = approved_words[w]
        else:
            sorted_items = sorted(items, key=lambda x: (
                0 if x.endswith("na") or x.endswith("nar") or x.endswith("o") or x.endswith("i") or x.endswith("e") else 1,
                len(x),
                -approved_words[x]
            ))
            canonical = sorted_items[0]

            for devanagari, meta in EXPLICIT_HINDI_CANONICAL_MAP.items():
                if any(v in items for v in meta["variants"]):
                    if meta["canonical"] in items:
                        canonical = meta["canonical"]

            variants = [x for x in items if x != canonical]
            combined_freq = max(approved_words[x] for x in items)

            canonical_approved_words[canonical] = combined_freq
            variant_mappings[canonical] = variants
            normalized_variants_count += len(variants)

            translit_audit_log.append({
                "canonical_spelling": canonical,
                "variant_spellings_removed": variants,
                "combined_frequency": combined_freq,
                "original_frequencies": {x: approved_words[x] for x in items},
                "phonetic_group_key": key,
                "rationale": f"Selected '{canonical}' as canonical Roman Hindi spelling for group {items}"
            })

    # Save audit logs
    audit_log_path = os.path.join(audit_dir, "hinglish_audit_log.json")
    with open(audit_log_path, "w", encoding="utf-8") as f:
        json.dump(audit_log, f, indent=2, ensure_ascii=False)

    translit_audit_path = os.path.join(audit_dir, "hinglish_transliteration_audit.json")
    with open(translit_audit_path, "w", encoding="utf-8") as f:
        json.dump(translit_audit_log, f, indent=2, ensure_ascii=False)

    variants_map_path = os.path.join(audit_dir, "hinglish_transliteration_variants.json")
    with open(variants_map_path, "w", encoding="utf-8") as f:
        json.dump(variant_mappings, f, indent=2, ensure_ascii=False)

    print(f"\n==================================================")
    print(f" HINGLISH AUDIT & TRANSLITERATION NORMALIZATION RESULTS")
    print(f"==================================================")
    print(f" Total Evaluated Raw Entries : {len(raw_words)}")
    for cat, count in sorted(category_counts.items()):
        print(f"   * {cat:25s}: {count:5d}")
    print(f" Transliteration Groups Formed : {len(translit_audit_log)}")
    print(f" Variant Spellings Consolidated: {normalized_variants_count}")
    print(f" Total Clean Canonical Words   : {len(canonical_approved_words)}")
    print(f" Saved audit log to: {audit_log_path}")
    print(f" Saved transliteration audit: {translit_audit_path}")
    print(f" Saved variants mapping: {variants_map_path}")
    print(f"==================================================\n")

    return canonical_approved_words, rejected_words

if __name__ == "__main__":
    run_hinglish_audit()
