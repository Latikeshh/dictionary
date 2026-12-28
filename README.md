# 📚 Open Dictionary, Names & Chat Shortcuts Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Dataset Version](https://img.shields.io/badge/version-1-brightgreen.svg)](manifest.json)
[![English Words](https://img.shields.io/badge/English--Words-383%2C455-orange.svg)](en/a.json)
[![Roman Hindi Words](https://img.shields.io/badge/Roman--Hindi-33%2C268-purple.svg)](hinglish/core_hinglish.json)
[![Roman Marathi Words](https://img.shields.io/badge/Roman--Marathi-10%2C106-teal.svg)](minglish/core_minglish.json)
[![Indian Names](https://img.shields.io/badge/Indian--Names-22%2C969-blue.svg)](names/core_names.json)
[![Chat Shortcuts](https://img.shields.io/badge/Chat--Shortcuts-224-green.svg)](shortcuts/core_shortcuts.json)
[![SQLite DB Release](https://img.shields.io/badge/SQLite--DB--Release-450%2C022--words-blueviolet.svg)](https://github.com/Latikeshh/dictionary/releases/download/v1.0/dictionary.db)

A lightweight, high-performance, letter-partitioned **Open Dictionary, Indian Person Names, and Chat Shortcuts Dataset** engineered for Android/iOS keyboards, NLP applications, search auto-complete engines, spellcheckers, and linguistic research.

---

## 💡 Overview

This repository provides a modular, letter-partitioned collection of over **450,000+ clean entries** across five dedicated partitions:
1. **English Vocabulary (383,455 unique words)**: Derived from the **HermitDave OpenSubtitles Corpus** and the **Google Web Trillion Word Corpus**.
2. **Pure Roman Hindi Vocabulary (33,268 unique words)**: Verified single Roman Hindi words across Tatsama, Tadbhava, Deshaj, colloquial terms, and cultural vocabulary. Transliteration variants normalized and mechanical concatenations purged.
3. **Pure Roman Marathi / Minglish Vocabulary (10,106 unique words)**: Rigorously verified Roman Marathi words across everyday conversation, family, daily activities, verb conjugations (*-la*, *-li*, *-nar*, *-aycha*), and postpositional inflections (*-madhe*, *-sathi*, *-cha*, *-var*). All mechanical/artificial concatenations (e.g. `aahepaasun`, `aahepaeksha`) are strictly rejected.
4. **Indian Person Names (22,969 unique names)**: Comprehensive collection of Indian male names, female names, regional given names, and surnames.
5. **English & Hinglish Chat Shortcuts (224 items)**: Verified conversational chat shortcuts (`idk`, `brb`, `btw`, `omg`, `smh`, `tysm`, `wyd`, `hbu`), Roman Hindi abbreviations (`h` ➔ `hai`, `nhi` ➔ `nahi`, `kr` ➔ `kar`, `bta` ➔ `bata`, `thk` ➔ `theek`, `yr` ➔ `yaar`), and Roman Marathi shortcuts (`bgh` ➔ `bagh`, `nko` ➔ `nako`, `ahe` ➔ `aahe`) with full phrase description expansions in `"d"`. Zero technical jargon (`yaml`, `upi`, `pin`, `otp`) and zero single-letter keys (`len(key) >= 2`).

### Key Highlights
- 🚀 **Zero-Loss Vocabulary**: 450,022 total words cleanly partitioned and deduplicated.
- ⚡ **Letter-Partitioned JSON Architecture**: Download only the specific letter files you need (`en/a.json`, `hinglish/b.json`, `minglish/m.json`, `names/s.json`, `shortcuts/i.json`) to minimize bandwidth and memory overhead.
- 🗄️ **Hosted SQLite Database**: Download the pre-compiled [dictionary.db](https://github.com/Latikeshh/dictionary/releases/download/v1.0/dictionary.db) asset (27.24 MB) directly from GitHub Releases for instant SQL queries in mobile apps.
- 📊 **Normalized Frequency Scoring**: Entries include normalized frequency weights (`10` .. `10,000`) for SymSpell and edit-distance auto-correct algorithms.
- 💬 **Smart Phrase Expansion**: Chat shortcuts carry full phrase descriptions in `"d"` (e.g. `"idk"` ➔ `"d": "I don't know"`, `"nhi"` ➔ `"d": "nahi"`, `"ik"` ➔ `"d": "I know"`, `"ikr"` ➔ `"d": "I know, right"`) enabling keyboards to render phrase suggestions above the key bar.
- 📖 **Developer Keyboard Guide**: See **[instruction.md](instruction.md)** for complete step-by-step code snippets (Kotlin, Java, Python, JavaScript) to load language codes and shortcut expansions in mobile keyboards.
- 🤖 **Automated CI/CD Auto-Versioning Pipeline**: Every push to `main` automatically purges all previous releases, recreates Release `v1.0`, increments the dataset `"version"` integer, and publishes updated assets.
- 📱 **Client-Friendly**: Zero API keys required — fetch directly via GitHub Raw URLs CDN or Release downloads.

---

## 🚀 Automated CI/CD Release Pipeline & Versioning Architecture

Whenever code or dataset files are pushed to `main`, GitHub Actions (`.github/workflows/release.yml`) automatically executes in the cloud:

1. **Purge Previous Releases**: Deletes ALL previous GitHub releases and remote tags (`gh release delete --cleanup-tag`).
2. **Auto-Increment Dataset Version**: Executes `build_sqlite.py --increment-version` to increment the single `"version"` integer (e.g. `1` ➔ `2` ➔ `3`...) in `manifest.json` and `languages.json`.
3. **Run Automated Integrity & Test Suite**: Executes `check_uniqueness.py` across all partitions and runs `test_shortcuts.py`.
4. **Commit Version Sync Back to Main**: Pushes updated `manifest.json` and `languages.json` back to `main` with `[skip ci]`.
5. **Recreate Fresh v1.0 Release Asset**: Recreates Release `v1.0` and attaches `dictionary.db`, `manifest.json`, and `languages.json`. The download URL remains **fixed and constant**: `https://github.com/Latikeshh/dictionary/releases/download/v1.0/dictionary.db`.

---

## 📁 Repository Structure

```
dictionary/
├── README.md                      # Documentation & Overview
├── instruction.md                 # Complete Developer Keyboard Integration Guide
├── manifest.json                  # Master Index manifest with counts, checksums & file paths
├── languages.json                 # Master Supported Languages & Partition Registry
├── .gitignore                     # Git ignore rules (dictionary.db binary excluded from git)
├── .github/workflows/release.yml  # Automated GitHub Action to build DB & publish Releases
├── build_sqlite.py                # Database compiler & manifest sync script
├── check_uniqueness.py            # Dataset integrity & uniqueness validator tool
├── test_shortcuts.py              # Automated test suite for database & shortcuts integrity
├── en/                            # English Dictionary Partition (383,455 words)
│   ├── core_top10k.json           # Top 10,000 most common English words
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── hinglish/                      # Pure Roman Hindi Partition (33,268 words)
│   ├── core_hinglish.json         # Complete Roman Hindi dictionary
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── minglish/                      # Pure Roman Marathi Partition (10,106 words)
│   ├── core_minglish.json         # Complete Roman Marathi dictionary
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── names/                         # Indian Person Names Partition (22,969 names)
│   ├── core_names.json            # Master Indian names index (given names & surnames)
│   └── a.json .. z.json           # Letter partitions (A-Z)
└── shortcuts/                     # Chat Shortcuts & Acronyms (224 items)
    ├── core_shortcuts.json        # Master shortcuts index with phrase descriptions
    └── a.json .. z.json           # Letter partitions (A-Z)
```

---

## 📄 JSON Data Schemas

### 1. Master Manifest (`manifest.json`)
```json
{
  "name": "Open Dictionary Repository",
  "version": 3,
  "frequency_source": "HermitDave OpenSubtitles & Google Trillion Word Corpus",
  "languages_config": "languages.json",
  "total_english_words": 383455,
  "total_hinglish_words": 33268,
  "total_names_words": 22969,
  "total_shortcuts_words": 224,
  "total_minglish_words": 10106,
  "english": { "core": "en/core_top10k.json", "letters": { ... } },
  "hinglish": { "core": "hinglish/core_hinglish.json", "letters": { ... } },
  "names": { "core": "names/core_names.json", "letters": { ... } },
  "shortcuts": { "core": "shortcuts/core_shortcuts.json", "letters": { ... } },
  "minglish": { "core": "minglish/core_minglish.json", "letters": { ... } },
  "database": {
    "download_url": "https://github.com/Latikeshh/dictionary/releases/download/v1.0/dictionary.db",
    "file": "dictionary.db",
    "size_bytes": 28561408,
    "size_mb": 27.24,
    "md5": "d527a1cd4280876209d5348ed8d9a08c",
    "total_words": 450022
  }
}
```

### 2. Languages Registry (`languages.json`)
```json
{
  "version": 1,
  "description": "Master Supported Languages & Dataset Partitions Registry",
  "total_partitions": 5,
  "total_repository_words": 450022,
  "languages": [
    {
      "code": "en",
      "name": "English",
      "native_name": "English Vocabulary",
      "type": "dictionary",
      "total_words": 383455,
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
      "total_words": 33268,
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
      "total_words": 10106,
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
      "total_words": 22969,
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
      "total_words": 224,
      "core_file": "shortcuts/core_shortcuts.json",
      "letters_dir": "shortcuts/",
      "sql_filter": "lang = 'shortcuts'",
      "description": "High-frequency chat shortcuts, acronyms, and Roman Hindi/Marathi abbreviations with full expansions."
    }
  ]
}
```

### 3. Standard Letter JSON Schema (`shortcuts/i.json`)
```json
{
  "version": 1.1,
  "letter": "i",
  "count": 5,
  "words": {
    "idk": {
      "f": 9000,
      "d": "I don't know",
      "e": []
    },
    "ik": {
      "f": 8800,
      "d": "I know",
      "e": []
    },
    "ikr": {
      "f": 8700,
      "d": "I know, right",
      "e": []
    }
  }
}
```

---

## 🗄️ SQLite Database Schema (`dictionary.db`)

Download the official release binary from [GitHub Releases Assets](https://github.com/Latikeshh/dictionary/releases/download/v1.0/dictionary.db):

```sql
CREATE TABLE dictionary (
    word TEXT NOT NULL,
    frequency INTEGER NOT NULL,
    lang TEXT NOT NULL,         -- 'en', 'hinglish', 'names', 'shortcuts', 'minglish'
    first_char TEXT NOT NULL,
    expansion TEXT,             -- Full expansion for shortcuts (e.g. 'Be right back', 'nahi')
    PRIMARY KEY (word, lang)
) WITHOUT ROWID;

CREATE INDEX idx_first_char_lang ON dictionary(first_char, lang);
```

---

## 💻 Integration Examples

### 1. Android (Kotlin)
```kotlin
data class ShortcutResult(val word: String, val expansion: String?)

class DictionaryRepository(private val db: SQLiteDatabase) {

    // Retrieve full shortcut expansion (e.g., "ik" -> "I know")
    fun getShortcutExpansion(input: String): String? {
        val query = "SELECT expansion FROM dictionary WHERE word = ? AND lang = 'shortcuts'"
        db.rawQuery(query, arrayOf(input.lowercase().trim())).use { cursor ->
            if (cursor.moveToFirst()) {
                return cursor.getString(0)
            }
        }
        return null
    }

    // Retrieve word suggestions ordered by frequency
    fun getAutoSuggestions(prefix: String, limit: Int = 10): List<String> {
        val cleanPrefix = prefix.lowercase().trim()
        if (cleanPrefix.isEmpty()) return emptyList()
        val firstChar = cleanPrefix.take(1)

        val query = """
            SELECT word FROM dictionary 
            WHERE first_char = ? AND word LIKE ? 
            ORDER BY frequency DESC LIMIT ?
        """.trimIndent()

        val results = mutableListOf<String>()
        db.rawQuery(query, arrayOf(firstChar, "$cleanPrefix%", limit.toString())).use { cursor ->
            while (cursor.moveToNext()) {
                results.add(cursor.getString(0))
            }
        }
        return results
    }
}
```

### 2. Android (Java)
```java
public class DictionaryHelper {
    private final SQLiteDatabase db;

    public DictionaryHelper(SQLiteDatabase db) {
        this.db = db;
    }

    public String getShortcutExpansion(String shortcut) {
        String query = "SELECT expansion FROM dictionary WHERE word = ? AND lang = 'shortcuts'";
        try (Cursor cursor = db.rawQuery(query, new String[]{shortcut.toLowerCase().trim()})) {
            if (cursor.moveToFirst()) {
                return cursor.getString(0);
            }
        }
        return null;
    }
}
```

### 3. Python (`sqlite3` & JSON)
```python
import sqlite3
import json
import urllib.request

# Query local SQLite database
conn = sqlite3.connect("dictionary.db")
cursor = conn.cursor()

# Get Minglish word
cursor.execute("SELECT word, frequency FROM dictionary WHERE word = ? AND lang = 'minglish'", ("mhanje",))
row = cursor.fetchone()
print("Minglish word 'mhanje':", row if row else "Not found")

# Fetch letter JSON partition directly from GitHub Raw CDN
url = "https://raw.githubusercontent.com/Latikeshh/dictionary/main/shortcuts/i.json"
response = urllib.request.urlopen(url)
data = json.loads(response.read().decode("utf-8"))
print("Words in shortcuts/i.json:", 'ik' in data["words"])
# Output: True
```

### 4. JavaScript / TypeScript (Node.js & Web)
```javascript
// Node.js using better-sqlite3
const Database = require('better-sqlite3');
const db = new Database('dictionary.db');

function getMinglishWord(wordKey) {
  const row = db.prepare("SELECT word, frequency FROM dictionary WHERE word = ? AND lang = 'minglish'")
                .get(wordKey.toLowerCase().trim());
  return row ? row : null;
}

console.log('QueryResult for mhanje:', getMinglishWord('mhanje'));

// Web/Browser: Fetching JSON directly from GitHub Raw CDN
async function fetchLetterShortcuts(letter) {
  const url = `https://raw.githubusercontent.com/Latikeshh/dictionary/main/shortcuts/${letter.toLowerCase()}.json`;
  const res = await fetch(url);
  const data = await res.json();
  return data.words;
}

fetchLetterShortcuts('i').then(words => {
  console.log('ik ->', words['ik']?.d); // Output: I know
});
```

---

## 🛠️ Maintenance & Builder Scripts

- **Rebuild SQLite DB & Sync Manifest**:
  ```bash
  python build_sqlite.py
  ```

- **Rebuild SQLite DB & Auto-Increment Version**:
  ```bash
  python build_sqlite.py --increment-version
  ```

- **Run Automated Test Suite**:
  ```bash
  python test_shortcuts.py
  ```

- **Verify Dataset Integrity & Uniqueness**:
  ```bash
  python check_uniqueness.py shortcuts/
  python check_uniqueness.py hinglish/
  python check_uniqueness.py names/
  python check_uniqueness.py minglish/
  ```

---

## 📜 License

This project is licensed under the **MIT License**. Free for commercial and non-commercial open-source applications.
