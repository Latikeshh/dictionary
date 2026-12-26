#!/usr/bin/env python3
"""
Transliteration Normalization & Audit Tool for Roman Marathi (Minglish)
Identifies duplicate Roman spellings representing the exact same Devanagari word,
selects one canonical spelling per lexical entry based on repository conventions,
combines frequency weights, and generates audit logs.
"""

import os
import json
from collections import defaultdict, OrderedDict

# Hand-crafted Devanagari & Canonical mappings for explicit transliteration groups
EXPLICIT_DEVANAGARI_CANONICAL_MAP = {
    "आनंदात": {"canonical": "aanandat", "variants": ["aanandat", "aanandaat"]},
    "आहे": {"canonical": "aahe", "variants": ["aahe", "ahe"]},
    "आहेत": {"canonical": "aahet", "variants": ["aahet", "ahet"]},
    "आणि": {"canonical": "aani", "variants": ["aani", "ani"]},
    "आमचा": {"canonical": "aamcha", "variants": ["aamcha", "amcha"]},
    "आमची": {"canonical": "aamchi", "variants": ["aamchi", "amchi"]},
    "आमचे": {"canonical": "aamche", "variants": ["aamche", "amche"]},
    "भीती": {"canonical": "bhiti", "variants": ["bhiti", "bheeti"]},
    "दुकान": {"canonical": "dukan", "variants": ["dukan", "dookan"]},
    "खूप": {"canonical": "khup", "variants": ["khup", "khoop"]},
    "पाणी": {"canonical": "paani", "variants": ["paani", "pani"]},
    "शाळा": {"canonical": "shala", "variants": ["shala", "shaala"]},
    "रात्र": {"canonical": "raatra", "variants": ["raatra", "ratra"]},
    "वेळ": {"canonical": "vel", "variants": ["vel", "weel", "wel"]},
    "नाही": {"canonical": "nahi", "variants": ["nahi", "naahi"]},
    "काय": {"canonical": "kaay", "variants": ["kaay", "kay"]},
    "इथे": {"canonical": "ithe", "variants": ["ithe", "ithey"]},
    "तिथे": {"canonical": "tithe", "variants": ["tithe", "tithey"]},
    "कुठे": {"canonical": "kuthe", "variants": ["kuthe", "kuthey"]},
    "कधी": {"canonical": "kadhi", "variants": ["kadhi", "kadhii"]},
}

def run_transliteration_audit():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    audit_dir = os.path.join(repo_dir, "audit")
    os.makedirs(audit_dir, exist_ok=True)

    # 1. Load current Minglish entries
    words_dict = {}
    minglish_dir = os.path.join(repo_dir, "minglish")
    for fname in sorted(os.listdir(minglish_dir)):
        if fname.endswith(".json") and not fname.startswith("core_"):
            with open(os.path.join(minglish_dir, fname), "r", encoding="utf-8") as f:
                data = json.load(f)
                for w, v in data.get("words", {}).items():
                    freq = v.get("f", 4500) if isinstance(v, dict) else v
                    words_dict[w] = freq

    print(f"[TRANSLIT AUDIT] Processing {len(words_dict)} Minglish entries.")

    # 2. Algorithmic grouping of suffix variants (-naar vs -nar, -oon vs -un)
    # Group words by phonetic key
    def get_norm_key(w):
        k = w.lower()
        if k.endswith("naar"):
            k = k[:-4] + "nar"
        elif k.endswith("oon"):
            k = k[:-3] + "un"
        elif k.endswith("aat") and not k.endswith("raat"):
            k = k[:-3] + "at"
        return k

    groups = defaultdict(list)
    for w in sorted(words_dict.keys()):
        key = get_norm_key(w)
        groups[key].append(w)

    audit_records = []
    variant_mappings = OrderedDict()
    canonical_vocab = {}

    processed_words = set()

    for key, items in groups.items():
        if len(items) == 1:
            word = items[0]
            canonical_vocab[word] = words_dict[word]
            processed_words.add(word)
        else:
            # Multi-spelling variant group!
            # Select canonical spelling: prefer shorter/standard suffix (-nar over -naar, -un over -oon, -at over -aat)
            sorted_items = sorted(items, key=lambda x: (
                0 if x.endswith("nar") or x.endswith("un") or x.endswith("at") else 1,
                len(x),
                -words_dict[x]
            ))
            canonical = sorted_items[0]

            # Exception rules for core explicit map
            for devanagari, meta in EXPLICIT_DEVANAGARI_CANONICAL_MAP.items():
                if any(v in items for v in meta["variants"]):
                    if meta["canonical"] in items:
                        canonical = meta["canonical"]

            variants = [x for x in items if x != canonical]
            combined_freq = max(words_dict[x] for x in items)

            canonical_vocab[canonical] = combined_freq
            variant_mappings[canonical] = variants

            record = {
                "canonical_spelling": canonical,
                "variant_spellings_removed": variants,
                "combined_frequency": combined_freq,
                "original_frequencies": {x: words_dict[x] for x in items},
                "phonetic_group_key": key,
                "rationale": f"Selected '{canonical}' as canonical Roman Marathi spelling for group {items}"
            }
            audit_records.append(record)
            for x in items:
                processed_words.add(x)

    # Save audit log & variant mapping
    audit_path = os.path.join(audit_dir, "minglish_transliteration_audit.json")
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(audit_records, f, indent=2, ensure_ascii=False)

    variants_map_path = os.path.join(audit_dir, "minglish_transliteration_variants.json")
    with open(variants_map_path, "w", encoding="utf-8") as f:
        json.dump(variant_mappings, f, indent=2, ensure_ascii=False)

    print(f"\n==================================================")
    print(f" TRANSLITERATION NORMALIZATION AUDIT RESULTS")
    print(f"==================================================")
    print(f" Total Input Words Audited     : {len(words_dict)}")
    print(f" Transliteration Groups Formed : {len(audit_records)}")
    print(f" Variant Spellings Removed     : {sum(len(r['variant_spellings_removed']) for r in audit_records)}")
    print(f" Total Clean Canonical Words   : {len(canonical_vocab)}")
    print(f" Saved audit log to: {audit_path}")
    print(f" Saved variants mapping to: {variants_map_path}")
    print(f"==================================================\n")

    return canonical_vocab, audit_records

if __name__ == "__main__":
    run_transliteration_audit()
