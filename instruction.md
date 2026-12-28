# 📚 Developer Instruction Guide: Integrating `dictionary.db` into Keyboard Applications

Comprehensive developer integration guide for loading, querying, and displaying dictionary word completions, Roman Hindi/Marathi vocabularies, Indian person names, and **chat shortcut expansions** (`brb` ➔ `"Be right back"`, `ik` ➔ `"I know"`, `nhi` ➔ `"nahi"`) in Android, iOS, and Web keyboard applications.

---

## 🗂️ Master Language Codes & SQL Filter Reference

The `dictionary.db` SQLite database contains **450,022 total words** partitioned across 5 language codes in the `lang` column:

| `lang` Code | Language Name | Type | Word Count | SQL Filter | Use Case in Keyboard |
|---|---|---|---|---|---|
| **`en`** | English | Dictionary | 383,455 | `WHERE lang = 'en'` | Standard English auto-correct & suggestions |
| **`hinglish`** | Roman Hindi | Dictionary | 33,268 | `WHERE lang = 'hinglish'` | Hinglish/Roman Hindi word completions |
| **`minglish`** | Roman Marathi | Dictionary | 10,106 | `WHERE lang = 'minglish'` | Minglish/Roman Marathi word completions |
| **`names`** | Indian Person Names | Names | 22,969 | `WHERE lang = 'names'` | Indian given names & surnames autocomplete |
| **`shortcuts`** | Chat Shortcuts | Shortcuts | 224 | `WHERE lang = 'shortcuts'` | Instant phrase expansion above key bar |

---

## ⚡ How to Load Shortcuts in Keyboard Apps (Step-by-Step)

### ❓ Why Shortcut Suggestions Fail in Keyboards
Shortcut loading usually fails in custom Android/iOS keyboards due to one of 3 reasons:

1. **Not selecting the `expansion` column**: Ordinary words have `expansion = NULL`. Shortcuts have full descriptions in the `expansion` column (`"I know"`, `"Be right back"`). If your query selects only `word`, your keyboard won't see the expanded phrase!
2. **Case Sensitivity**: If the user types `BRB` or `Ik` or `IDK`, querying `WHERE word = 'BRB'` directly will return 0 rows unless `.lowercase().trim()` is applied.
3. **Omitting `lang = 'shortcuts'`**: Some shortcut keys (like `asap`, `aka`, `bae`, `bk`) exist in both `en` and `shortcuts`. Filtering by `lang = 'shortcuts'` ensures you fetch the shortcut expansion.

---

## 🔍 Recommended SQL Query Patterns

### 1. Retrieve Instant Shortcut Expansion (e.g. `ik` ➔ `"I know"`)
When a user finishes typing a word or presses space:
```sql
SELECT word, expansion, frequency 
FROM dictionary 
WHERE lang = 'shortcuts' AND word = LOWER(?);
```

### 2. Combined Auto-Suggestions (Shortcuts + Words)
When a user is typing a word prefix (e.g. `br`):
```sql
SELECT word, frequency, lang, expansion 
FROM dictionary 
WHERE first_char = LOWER(SUBSTR(?, 1, 1)) AND word LIKE LOWER(?) || '%' 
ORDER BY frequency DESC 
LIMIT 10;
```

---

## 💻 Code Examples for Keyboard Integration

### 1. Android (Kotlin Implementation)

```kotlin
import android.database.sqlite.SQLiteDatabase

data class CandidateSuggestion(
    val word: String,
    val expansion: String?,
    val isShortcut: Boolean,
    val frequency: Int
)

class KeyboardDictionaryManager(private val db: SQLiteDatabase) {

    /**
     * Fetch instant shortcut expansion for keyboard suggestion bar.
     * Example: "ik" -> "I know", "brb" -> "Be right back", "nhi" -> "nahi"
     */
    fun getShortcutExpansion(inputText: String): String? {
        val cleanInput = inputText.lowercase().trim()
        if (cleanInput.isEmpty()) return null

        val sql = "SELECT expansion FROM dictionary WHERE lang = 'shortcuts' AND word = ?"
        db.rawQuery(sql, arrayOf(cleanInput)).use { cursor ->
            if (cursor.moveToFirst()) {
                val expansion = cursor.getString(0)
                if (!expansion.isNull_or_empty()) {
                    return expansion
                }
            }
        }
        return null
    }

    /**
     * Fetch top suggestions for a specific language code.
     * @param langCode: "en", "hinglish", "minglish", "names", or "shortcuts"
     */
    fun getSuggestionsByLang(prefix: String, langCode: String, limit: Int = 10): List<CandidateSuggestion> {
        val cleanPrefix = prefix.lowercase().trim()
        if (cleanPrefix.isEmpty()) return emptyList()
        val firstChar = cleanPrefix.take(1)

        val sql = """
            SELECT word, expansion, frequency 
            FROM dictionary 
            WHERE first_char = ? AND lang = ? AND word LIKE ? 
            ORDER BY frequency DESC 
            LIMIT ?
        """.trimIndent()

        val results = mutableListOf<CandidateSuggestion>()
        db.rawQuery(sql, arrayOf(firstChar, langCode, "$cleanPrefix%", limit.toString())).use { cursor ->
            while (cursor.moveToNext()) {
                val word = cursor.getString(0)
                val expansion = if (!cursor.isNull(1)) cursor.getString(1) else null
                val freq = cursor.getInt(2)
                results.add(CandidateSuggestion(word, expansion, langCode == "shortcuts", freq))
            }
        }
        return results
    }

    /**
     * Global keyboard search across ALL languages prioritizing Shortcuts first.
     */
    fun getGlobalKeyboardCandidates(prefix: String, limit: Int = 10): List<CandidateSuggestion> {
        val cleanPrefix = prefix.lowercase().trim()
        if (cleanPrefix.isEmpty()) return emptyList()
        val firstChar = cleanPrefix.take(1)

        // Prioritize shortcuts by boosting frequency order
        val sql = """
            SELECT word, expansion, lang, frequency 
            FROM dictionary 
            WHERE first_char = ? AND word LIKE ? 
            ORDER BY CASE WHEN lang = 'shortcuts' THEN 1 ELSE 2 END, frequency DESC 
            LIMIT ?
        """.trimIndent()

        val results = mutableListOf<CandidateSuggestion>()
        db.rawQuery(sql, arrayOf(firstChar, "$cleanPrefix%", limit.toString())).use { cursor ->
            while (cursor.moveToNext()) {
                val word = cursor.getString(0)
                val expansion = if (!cursor.isNull(1)) cursor.getString(1) else null
                val lang = cursor.getString(2)
                val freq = cursor.getInt(3)
                results.add(CandidateSuggestion(word, expansion, lang == "shortcuts", freq))
            }
        }
        return results
    }
}
```

---

### 2. Android (Java Implementation)

```java
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import java.util.ArrayList;
import java.util.List;

public class KeyboardDictionaryHelper {
    private final SQLiteDatabase db;

    public KeyboardDictionaryHelper(SQLiteDatabase db) {
        this.db = db;
    }

    // Get shortcut expansion (e.g., "brb" -> "Be right back")
    public String getShortcut(String input) {
        if (input == null || input.trim().isEmpty()) return null;
        String cleanInput = input.toLowerCase().trim();

        String query = "SELECT expansion FROM dictionary WHERE lang = 'shortcuts' AND word = ?";
        try (Cursor cursor = db.rawQuery(query, new String[]{cleanInput})) {
            if (cursor.moveToFirst() && !cursor.isNull(0)) {
                return cursor.getString(0);
            }
        }
        return null;
    }

    // Query specific partition (en, hinglish, minglish, names, shortcuts)
    public List<String> getWordsByLanguage(String prefix, String langCode, int limit) {
        List<String> list = new ArrayList<>();
        if (prefix == null || prefix.trim().isEmpty()) return list;

        String cleanPrefix = prefix.toLowerCase().trim();
        String firstChar = cleanPrefix.substring(0, 1);

        String query = "SELECT word FROM dictionary WHERE first_char = ? AND lang = ? AND word LIKE ? ORDER BY frequency DESC LIMIT ?";
        try (Cursor cursor = db.rawQuery(query, new String[]{firstChar, langCode, cleanPrefix + "%", String.valueOf(limit)})) {
            while (cursor.moveToNext()) {
                list.add(cursor.getString(0));
            }
        }
        return list;
    }
}
```

---

### 3. Python Integration

```python
import sqlite3

class KeyboardEngine:
    def __init__(self, db_path="dictionary.db"):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def get_shortcut(self, text):
        """Lookup shortcut expansion (e.g. 'ik' -> 'I know')"""
        clean_text = text.lower().strip()
        self.cursor.execute("SELECT expansion FROM dictionary WHERE lang = 'shortcuts' AND word = ?", (clean_text,))
        row = self.cursor.fetchone()
        return row[0] if row and row[0] else None

    def get_suggestions(self, prefix, lang=None, limit=10):
        clean_prefix = prefix.lower().strip()
        if not clean_prefix:
            return []
        first_char = clean_prefix[0]

        if lang:
            sql = "SELECT word, expansion FROM dictionary WHERE first_char = ? AND lang = ? AND word LIKE ? ORDER BY frequency DESC LIMIT ?"
            params = (first_char, lang, clean_prefix + '%', limit)
        else:
            sql = "SELECT word, expansion FROM dictionary WHERE first_char = ? AND word LIKE ? ORDER BY frequency DESC LIMIT ?"
            params = (first_char, clean_prefix + '%', limit)

        self.cursor.execute(sql, params)
        return self.cursor.fetchall()

# Example Usage:
kb = KeyboardEngine("dictionary.db")
print("Shortcut for 'ik':", kb.get_shortcut("ik"))       # Output: I know
print("Shortcut for 'nhi':", kb.get_shortcut("nhi"))     # Output: nahi
print("Shortcut for 'bgh':", kb.get_shortcut("bgh"))     # Output: bagh
```

---

### 4. JavaScript / TypeScript Integration (Node.js & Web)

```javascript
const Database = require('better-sqlite3');
const db = new Database('dictionary.db');

// 1. Fetch shortcut expansion
function getShortcutExpansion(inputKey) {
  const cleanKey = inputKey.toLowerCase().trim();
  const row = db.prepare("SELECT expansion FROM dictionary WHERE lang = 'shortcuts' AND word = ?").get(cleanKey);
  return row ? row.expansion : null;
}

// 2. Fetch language suggestions (en, hinglish, minglish, names, shortcuts)
function getSuggestions(prefix, langCode = 'en', limit = 10) {
  const cleanPrefix = prefix.toLowerCase().trim();
  if (!cleanPrefix) return [];
  const firstChar = cleanPrefix[0];

  const rows = db.prepare(`
    SELECT word, expansion, frequency 
    FROM dictionary 
    WHERE first_char = ? AND lang = ? AND word LIKE ? 
    ORDER BY frequency DESC 
    LIMIT ?
  `).all(firstChar, langCode, `${cleanPrefix}%`, limit);

  return rows;
}

console.log('Shortcut "brb":', getShortcutExpansion('brb')); // Output: Be right back
console.log('Minglish Suggestions for "mh":', getSuggestions('mh', 'minglish'));
```

---

## 🛠️ Common Integration Checklist & Troubleshooting

| Problem | Cause | Solution |
|---|---|---|
| **Shortcut expansion is `null`** | Selected only `word` column in `SELECT` statement. | Update query to select `expansion` column: `SELECT word, expansion FROM dictionary...` |
| **Uppercase input fails (`BRB`, `IK`)** | Input string was not lowercased before query. | Call `input.lowercase().trim()` or use `word = LOWER(?)` in SQL. |
| **Typo in language code** | Querying wrong string (e.g., `'shortcut'` instead of `'shortcuts'`). | Always use exact string literal `'shortcuts'`. |
| **No candidate returned for `bgh` or `nhi`** | `lang` filter was omitted or set to `'en'`. | Use `lang = 'shortcuts'` or query without `lang` filter using `ORDER BY CASE WHEN lang = 'shortcuts' THEN 1 ELSE 2 END`. |
