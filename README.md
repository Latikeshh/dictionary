# 📚 Open Dictionary & Word Frequency Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Dataset Version](https://img.shields.io/badge/version-1.1-brightgreen.svg)](manifest.json)
[![Words Count](https://img.shields.io/badge/English--Words-383%2C455-orange.svg)](en/core_top10k.json)
[![Hinglish Count](https://img.shields.io/badge/Hinglish--Words-736-purple.svg)](hinglish/core_hinglish.json)

A lightweight, high-performance, letter-partitioned **Open Dictionary & Word Frequency Dataset** engineered for keyboards, NLP applications, search auto-complete engines, spellcheckers, and linguistic research.

---

## 💡 Overview

This repository provides an ultra-fast, structured collection of over **383,000+ English words** and **Hinglish (Romanized Hindi) words**, paired with real-world occurrence frequencies derived from the **HermitDave OpenSubtitles Corpus (1.65M words)** and the **Google Web Trillion Word Corpus**.

### Key Highlights
- 🚀 **Zero-Loss Vocabulary**: 383,455+ English words merged and deduplicated with 0% word loss.
- ⚡ **Letter-Partitioned JSON Architecture**: Download only the letters or sub-dictionaries you need (`en/a.json` .. `en/z.json`) to minimize bandwidth and memory overhead.
- 📊 **Real-World Frequency Scoring**: Every word includes a normalized frequency weight (`10` .. `10,000`) for SymSpell and edit-distance auto-correct algorithms.
- 🌐 **Hinglish & Transliteration Metadata**: Hinglish entries include Devanagari transliteration pairs and associated emoji mappings.
- 📱 **Client-Friendly**: Zero API keys or databases required — fetch directly via GitHub Raw URLs CDN.

---

## 📁 Repository Structure

```
dictionary/
├── README.md                      # Documentation & Integration Guide
├── manifest.json                  # Index manifest with counts, checksums & file paths
├── en/                            # English Dictionary Partition
│   ├── core_top10k.json           # Top 10,000 most common English words (~200KB)
│   ├── a.json                     # Words starting with 'A'
│   ├── b.json                     # Words starting with 'B'
│   └── ... z.json                 # Words starting with 'Z'
└── hinglish/                      # Hinglish (Romanized Hindi) Partition
    ├── core_hinglish.json         # Complete Hinglish dictionary dataset
    ├── a.json                     # Hinglish words starting with 'A'
    └── ... z.json                 # Hinglish words starting with 'Z'
```

---

## 📄 JSON Data Schemas

### 1. Index Manifest (`manifest.json`)
```json
{
  "name": "Open Dictionary Repository",
  "version": 1.1,
  "frequency_source": "HermitDave OpenSubtitles & Google Trillion Word Corpus",
  "total_english_words": 383455,
  "total_hinglish_words": 736,
  "english": {
    "core": "en/core_top10k.json",
    "letters": {
      "a": { "file": "en/a.json", "count": 25412, "md5": "..." }
    }
  }
}
```

### 2. English Dictionary File (`en/a.json`)
```json
{
  "version": 1.1,
  "letter": "a",
  "count": 25412,
  "words": {
    "a": 9600,
    "about": 8595,
    "after": 7741,
    "again": 7758,
    "apple": 6520
  }
}
```

### 3. Hinglish Dictionary File (`hinglish/b.json`)
```json
{
  "version": 1.1,
  "letter": "b",
  "count": 94,
  "words": {
    "bhai": {
      "f": 9500,
      "d": "भाई",
      "e": ["🤝", "❤️"],
      "t": ["greeting", "slang"]
    },
    "badiya": {
      "f": 8200,
      "d": "बढ़िया",
      "e": ["👍", "😄", "👌"],
      "t": ["praise"]
    }
  }
}
```

#### Field Glossary:
- `f` (*Integer*): Frequency score (Range: `10` to `10000`). Higher means more common.
- `d` (*String*): Devanagari transliteration script pair.
- `e` (*Array of Strings*): Relevant emoji suggestions.
- `t` (*Array of Strings*): Linguistic tags (`slang`, `greeting`, `praise`, etc.).

---

## 🚀 How to Use / Integration Guide

### 1. HTTP cURL / Direct Download (GitHub CDN Raw URL)
Base URL: `https://raw.githubusercontent.com/Latikeshh/dictionary/main/`

```bash
# Fetch Manifest
curl -s https://raw.githubusercontent.com/Latikeshh/dictionary/main/manifest.json

# Fetch Top 10,000 English Words
curl -s https://raw.githubusercontent.com/Latikeshh/dictionary/main/en/core_top10k.json

# Fetch English 'A' Words
curl -s https://raw.githubusercontent.com/Latikeshh/dictionary/main/en/a.json
```

---

### 2. Python Integration Example
```python
import urllib.request
import json

BASE_URL = "https://raw.githubusercontent.com/Latikeshh/dictionary/main/"

def load_letter_dictionary(lang="en", letter="a"):
    url = f"{BASE_URL}{lang}/{letter}.json"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode('utf-8'))
        return data["words"]

# Fetch words starting with 'k'
words_k = load_letter_dictionary("en", "k")
print(f"Loaded {len(words_k)} words starting with 'k'")
print("Frequency of 'keyboard':", words_k.get("keyboard"))
```

---

### 3. JavaScript / Node.js / Browser Example
```javascript
const BASE_URL = "https://raw.githubusercontent.com/Latikeshh/dictionary/main/";

async function fetchTopWords() {
  const response = await fetch(`${BASE_URL}en/core_top10k.json`);
  const data = await response.json();
  console.log("Top 10,000 words loaded:", Object.keys(data.words).slice(0, 10));
}

fetchTopWords();
```

---

### 4. Kotlin / Android Example
```kotlin
import java.net.URL
import org.json.JSONObject

fun fetchLetterDictionary(letter: Char): Map<String, Int> {
    val url = "https://raw.githubusercontent.com/Latikeshh/dictionary/main/en/${letter.lowercaseChar()}.json"
    val jsonString = URL(url).readText()
    val jsonObject = JSONObject(jsonString).getJSONObject("words")
    
    val wordMap = mutableMapOf<String, Int>()
    jsonObject.keys().forEach { key ->
        wordMap[key] = jsonObject.getInt(key)
    }
    return wordMap
}
```

---

## 🤝 How to Contribute

We welcome contributions from developers, linguists, and researchers worldwide!

### Ways to Contribute:
1. **Add New Words**: Submit missing English words, Hinglish terms, or regional slang.
2. **Fix Word Frequencies**: Help fine-tune frequency scores for under-represented words.
3. **Add Transliteration Pairs**: Expand Devanagari transliteration pairs and emoji associations for Hinglish terms.
4. **Submit New Languages**: Propose new language datasets (e.g., `marathi/`, `spanish/`).

### Pull Request Workflow:
1. Fork this repository.
2. Make your edits inside `en/*.json` or `hinglish/*.json`.
3. Submit a Pull Request describing your additions.
4. All submissions are validated for JSON syntax and clean formatting before merging.

---

## 📜 License & Citation

Distributed under the **MIT License**. See `LICENSE` for details.

If you use this dataset in your research, app, keyboard, or NLP project, feel free to cite or link back to this repository:
```bibtex
@misc{opendictionary2025,
  author = {Latikesh},
  title = {Open Dictionary & Word Frequency Dataset},
  year = {2025},
  publisher = {GitHub},
  journal = {GitHub repository},
  howpublished = {\url{https://github.com/Latikeshh/dictionary}}
}
```
