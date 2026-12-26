# 📚 Open Dictionary, Names & Chat Shortcuts Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Dataset Version](https://img.shields.io/badge/version-1.1-brightgreen.svg)](manifest.json)
[![English Words](https://img.shields.io/badge/English--Words-393%2C455-orange.svg)](en/core_top10k.json)
[![Roman Hindi Words](https://img.shields.io/badge/Roman--Hindi-56%2C329-purple.svg)](hinglish/core_hinglish.json)
[![Indian Names](https://img.shields.io/badge/Indian--Names-22%2C969-blue.svg)](names/core_names.json)
[![Chat Shortcuts](https://img.shields.io/badge/Chat--Shortcuts-2%2C826-green.svg)](shortcuts/core_shortcuts.json)
[![SQLite DB Release](https://img.shields.io/badge/SQLite--DB--Release-557%2C703--words-blueviolet.svg)](https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db)

A lightweight, high-performance, letter-partitioned **Open Dictionary, Indian Person Names, and Chat Shortcuts Dataset** engineered for Android/iOS keyboards, NLP applications, search auto-complete engines, spellcheckers, and linguistic research.

---

## 💡 Overview

This repository provides a modular, letter-partitioned collection of over **557,000+ total entries** across four dedicated partitions:
1. **English Vocabulary (393,455 words)**: Derived from the **HermitDave OpenSubtitles Corpus** and the **Google Web Trillion Word Corpus**.
2. **Pure Roman Hindi Vocabulary (56,329 unique words)**: Verified single Roman Hindi words across Tatsama, Tadbhava, Deshaj, colloquial terms, and cultural vocabulary.
3. **Indian Person Names (22,969 unique names)**: Comprehensive collection of Indian male names, female names, regional given names, and surnames.
4. **English Chat Shortcuts & Acronyms (2,826 items)**: High-frequency chat shortcuts (`idk`, `idc`, `tbh`, `brb`, `btw`, `omg`, `smh`), tech acronyms (`api`, `ui`, `ux`, `pdf`), and digital India shortcuts (`upi`, `cvv`, `otp`) with full phrase description expansions in `"d"`.

### Key Highlights
- 🚀 **Zero-Loss Vocabulary**: 557,703 total words cleanly partitioned and deduplicated.
- ⚡ **Letter-Partitioned JSON Architecture**: Download only the specific letter files you need (`en/a.json`, `hinglish/b.json`, `names/s.json`, `shortcuts/i.json`) to minimize bandwidth and memory overhead.
- 🗄️ **Hosted SQLite Database**: Download the pre-compiled [dictionary.db](https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db) asset (25.90 MB) directly from GitHub Releases for instant SQL queries in mobile apps.
- 📊 **Normalized Frequency Scoring**: Entries include normalized frequency weights (`10` .. `10,000`) for SymSpell and edit-distance auto-correct algorithms.
- 💬 **Smart Phrase Expansion**: Chat shortcuts carry full phrase descriptions in `"d"` (e.g. `"idk"` ➔ `"d": "I don't know"`) enabling keyboards to render phrase suggestions above the key bar.
- 📱 **Client-Friendly**: Zero API keys required — fetch directly via GitHub Raw URLs CDN or Release downloads.

---

## 📁 Repository Structure

```
dictionary/
├── README.md                      # Documentation & Integration Guide
├── manifest.json                  # Master Index manifest with counts, checksums & file paths
├── .gitignore                     # Git ignore rules (dictionary.db binary excluded from git)
├── .github/workflows/release.yml  # Automated GitHub Action to build DB & publish Releases
├── build_sqlite.py                # Database compiler & manifest sync script
├── check_uniqueness.py            # Dataset integrity & uniqueness validator tool
├── en/                            # English Dictionary Partition (393,455 words)
│   ├── core_top10k.json           # Top 10,000 most common English words
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── hinglish/                      # Pure Roman Hindi Partition (56,329 words)
│   ├── core_hinglish.json         # Complete Roman Hindi dictionary
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── names/                         # Indian Person Names Partition (22,969 names)
│   ├── core_names.json            # Master Indian names index (given names & surnames)
│   └── a.json .. z.json           # Letter partitions (A-Z)
└── shortcuts/                     # English Chat Shortcuts & Acronyms (2,826 items)
    ├── core_shortcuts.json        # Master shortcuts index with phrase descriptions
    └── a.json .. z.json           # Letter partitions (A-Z)
```

---

## 📄 JSON Data Schemas

### 1. Master Manifest (`manifest.json`)
```json
{
  "name": "Open Dictionary Repository",
  "version": 1.1,
  "frequency_source": "HermitDave OpenSubtitles & Google Trillion Word Corpus",
  "total_english_words": 393455,
  "total_hinglish_words": 112658,
  "total_names_words": 45938,
  "total_shortcuts_words": 5652,
  "english": { "core": "en/core_top10k.json", "letters": { ... } },
  "hinglish": { "core": "hinglish/core_hinglish.json", "letters": { ... } },
  "names": { "core": "names/core_names.json", "letters": { ... } },
  "shortcuts": { "core": "shortcuts/core_shortcuts.json", "letters": { ... } },
  "database": {
    "download_url": "https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db",
    "file": "dictionary.db",
    "size_bytes": 27156480,
    "size_mb": 25.9,
    "md5": "2ca538645c43d98213fc55bf60086a21",
    "total_words": 557703
  }
}
```

### 2. Standard Letter JSON Schema (`shortcuts/i.json`)
```json
{
  "version": 1.1,
  "letter": "i",
  "count": 113,
  "words": {
    "idk": {
      "f": 4500,
      "d": "I don't know",
      "e": []
    },
    "idc": {
      "f": 4500,
      "d": "I don't care",
      "e": []
    }
  }
}
```

---

## 🗄️ SQLite Database Release Asset (`dictionary.db`)

Download the official release binary from [GitHub Releases Assets](https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db):

```sql
CREATE TABLE dictionary (
    word TEXT NOT NULL,
    frequency INTEGER NOT NULL,
    lang TEXT NOT NULL,         -- 'en', 'hinglish', 'names', 'shortcuts'
    first_char TEXT NOT NULL,
    expansion TEXT,             -- Full expansion for shortcuts (e.g., 'Be right back')
    PRIMARY KEY (word, lang)
) WITHOUT ROWID;

CREATE INDEX idx_first_char ON dictionary(first_char);
CREATE INDEX idx_first_char_lang ON dictionary(first_char, lang);
```

### Android Kotlin Query Example:
```kotlin
fun getAutoSuggestions(prefix: String): List<String> {
    val firstChar = prefix.lowercase().take(1)
    val query = "SELECT word FROM dictionary WHERE first_char = ? AND word LIKE ? ORDER BY frequency DESC LIMIT 10"
    
    val cursor = db.rawQuery(query, arrayOf(firstChar, "$prefix%"))
    val results = mutableListOf<String>()
    while (cursor.moveToNext()) {
        results.add(cursor.getString(0))
    }
    cursor.close()
    return results
}
```

---

## 🛠️ Maintenance & Builder Scripts

- **Rebuild SQLite DB & Sync Manifest**:
  ```bash
  python build_sqlite.py
  ```

- **Verify Dataset Integrity & Uniqueness**:
  ```bash
  python check_uniqueness.py hinglish/
  python check_uniqueness.py names/
  python check_uniqueness.py shortcuts/
  ```

---

## 📜 License

This project is licensed under the **MIT License**. Free for commercial and non-commercial open-source applications.
