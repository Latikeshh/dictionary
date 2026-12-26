# 📚 Open Dictionary, Names & Chat Shortcuts Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Dataset Version](https://img.shields.io/badge/version-1.1-brightgreen.svg)](manifest.json)
[![English Words](https://img.shields.io/badge/English--Words-383%2C455-orange.svg)](en/a.json)
[![Roman Hindi Words](https://img.shields.io/badge/Roman--Hindi-56%2C332-purple.svg)](hinglish/core_hinglish.json)
[![Indian Names](https://img.shields.io/badge/Indian--Names-22%2C969-blue.svg)](names/core_names.json)
[![Chat Shortcuts](https://img.shields.io/badge/Chat--Shortcuts-452-green.svg)](shortcuts/core_shortcuts.json)
[![SQLite DB Release](https://img.shields.io/badge/SQLite--DB--Release-463%2C208--words-blueviolet.svg)](https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db)

A lightweight, high-performance, letter-partitioned **Open Dictionary, Indian Person Names, and Chat Shortcuts Dataset** engineered for Android/iOS keyboards, NLP applications, search auto-complete engines, spellcheckers, and linguistic research.

---

## 💡 Overview

This repository provides a modular, letter-partitioned collection of over **463,000+ clean entries** across four dedicated partitions:
1. **English Vocabulary (383,455 unique words)**: Derived from the **HermitDave OpenSubtitles Corpus** and the **Google Web Trillion Word Corpus**.
2. **Pure Roman Hindi Vocabulary (56,332 unique words)**: Verified single Roman Hindi words across Tatsama, Tadbhava, Deshaj, colloquial terms, and cultural vocabulary.
3. **Indian Person Names (22,969 unique names)**: Comprehensive collection of Indian male names, female names, regional given names, and surnames.
4. **English & Hinglish Chat Shortcuts (452 items)**: Verified chat shortcuts (`idk`, `brb`, `btw`, `omg`, `smh`, `tysm`, `wyd`, `hbu`), Roman Hindi abbreviations (`h` ➔ `hai`, `nhi` ➔ `nahi`, `kr` ➔ `kar`, `bta` ➔ `bata`, `thk` ➔ `theek`), tech acronyms (`api`, `ui`, `ux`, `pdf`), and digital India shortcuts (`upi`, `cvv`, `otp`) with full phrase description expansions in `"d"`.

### Key Highlights
- 🚀 **Zero-Loss Vocabulary**: 463,208 total words cleanly partitioned and deduplicated.
- ⚡ **Letter-Partitioned JSON Architecture**: Download only the specific letter files you need (`en/a.json`, `hinglish/b.json`, `names/s.json`, `shortcuts/i.json`) to minimize bandwidth and memory overhead.
- 🗄️ **Hosted SQLite Database**: Download the pre-compiled [dictionary.db](https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db) asset (28.24 MB) directly from GitHub Releases for instant SQL queries in mobile apps.
- 📊 **Normalized Frequency Scoring**: Entries include normalized frequency weights (`10` .. `10,000`) for SymSpell and edit-distance auto-correct algorithms.
- 💬 **Smart Phrase Expansion**: Chat shortcuts carry full phrase descriptions in `"d"` (e.g. `"idk"` ➔ `"d": "I don't know"`, `"nhi"` ➔ `"d": "nahi"`) enabling keyboards to render phrase suggestions above the key bar.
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
├── test_shortcuts.py              # Automated test suite for database & shortcuts integrity
├── en/                            # English Dictionary Partition (383,455 words)
│   ├── core_top10k.json           # Top 10,000 most common English words
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── hinglish/                      # Pure Roman Hindi Partition (56,332 words)
│   ├── core_hinglish.json         # Complete Roman Hindi dictionary
│   └── a.json .. z.json           # Letter partitions (A-Z)
├── names/                         # Indian Person Names Partition (22,969 names)
│   ├── core_names.json            # Master Indian names index (given names & surnames)
│   └── a.json .. z.json           # Letter partitions (A-Z)
└── shortcuts/                     # Chat Shortcuts & Acronyms (452 items)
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
  "total_english_words": 383455,
  "total_hinglish_words": 56332,
  "total_names_words": 22969,
  "total_shortcuts_words": 452,
  "english": { "core": "en/core_top10k.json", "letters": { ... } },
  "hinglish": { "core": "hinglish/core_hinglish.json", "letters": { ... } },
  "names": { "core": "names/core_names.json", "letters": { ... } },
  "shortcuts": { "core": "shortcuts/core_shortcuts.json", "letters": { ... } },
  "database": {
    "download_url": "https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db",
    "file": "dictionary.db",
    "size_bytes": 29614080,
    "size_mb": 28.24,
    "md5": "1bffd49780f8641d22ef0c739e718eeb",
    "total_words": 463208
  }
}
```

### 2. Standard Letter JSON Schema (`shortcuts/i.json`)
```json
{
  "version": 1.1,
  "letter": "i",
  "count": 22,
  "words": {
    "idk": {
      "f": 4500,
      "d": "I don't know",
      "e": []
    },
    "ikr": {
      "f": 4500,
      "d": "I know, right",
      "e": []
    }
  }
}
```

---

## 🗄️ SQLite Database Schema (`dictionary.db`)

Download the official release binary from [GitHub Releases Assets](https://github.com/Latikeshh/dictionary/releases/download/v1.1/dictionary.db):

```sql
CREATE TABLE dictionary (
    word TEXT NOT NULL,
    frequency INTEGER NOT NULL,
    lang TEXT NOT NULL,         -- 'en', 'hinglish', 'names', 'shortcuts'
    first_char TEXT NOT NULL,
    expansion TEXT,             -- Full expansion for shortcuts (e.g. 'Be right back', 'nahi')
    PRIMARY KEY (word, lang)
) WITHOUT ROWID;

CREATE INDEX idx_first_char ON dictionary(first_char);
CREATE INDEX idx_first_char_lang ON dictionary(first_char, lang);
```

---

## 💻 Integration Examples

### 1. Android (Kotlin)
```kotlin
data class ShortcutResult(val word: String, val expansion: String?)

class DictionaryRepository(private val db: SQLiteDatabase) {

    // Retrieve full shortcut expansion (e.g., "brb" -> "Be right back")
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

# Get shortcut expansion
cursor.execute("SELECT expansion FROM dictionary WHERE word = ? AND lang = 'shortcuts'", ("idk",))
row = cursor.fetchone()
print("Expansion for 'idk':", row[0] if row else "Not found")
# Output: Expansion for 'idk': I don't know

# Fetch letter JSON partition directly from GitHub Raw CDN
url = "https://raw.githubusercontent.com/Latikeshh/dictionary/main/shortcuts/b.json"
response = urllib.request.urlopen(url)
data = json.loads(response.read().decode("utf-8"))
print("Shortcuts in b.json:", data["words"]["brb"]["d"])
# Output: Be right back
```

### 4. JavaScript / TypeScript (Node.js & Web)
```javascript
// Node.js using better-sqlite3
const Database = require('better-sqlite3');
const db = new Database('dictionary.db');

function getShortcut(shortcutKey) {
  const row = db.prepare("SELECT word, expansion FROM dictionary WHERE word = ? AND lang = 'shortcuts'")
                .get(shortcutKey.toLowerCase().trim());
  return row ? row.expansion : null;
}

console.log('Expansion for brb:', getShortcut('brb'));
// Output: Expansion for brb: Be right back

// Web/Browser: Fetching JSON directly from GitHub Raw CDN
async function fetchLetterShortcuts(letter) {
  const url = `https://raw.githubusercontent.com/Latikeshh/dictionary/main/shortcuts/${letter.toLowerCase()}.json`;
  const res = await fetch(url);
  const data = await res.json();
  return data.words;
}

fetchLetterShortcuts('i').then(words => {
  console.log('idk ->', words['idk']?.d); // Output: I don't know
});
```

---

## 🛠️ Maintenance & Builder Scripts

- **Rebuild SQLite DB & Sync Manifest**:
  ```bash
  python build_sqlite.py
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
  ```

---

## 📜 License

This project is licensed under the **MIT License**. Free for commercial and non-commercial open-source applications.
