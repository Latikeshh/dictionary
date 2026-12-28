import os
import glob
import json
import sqlite3
import unittest
from build_sqlite import build_database
from check_uniqueness import check_uniqueness

class TestShortcutsAndDatabase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Rebuild database to ensure fresh state
        build_database()
        cls.repo_dir = os.path.dirname(os.path.abspath(__file__))
        cls.db_path = os.path.join(cls.repo_dir, "dictionary.db")

    def test_01_read_shortcut_json_files(self):
        """1. Verify reading shortcut JSON files and validating basic structure."""
        shortcut_files = glob.glob(os.path.join(self.repo_dir, "shortcuts", "[a-z].json"))
        self.assertGreater(len(shortcut_files), 0, "No shortcut letter files found.")
        for fpath in shortcut_files:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.assertIn("words", data)
                self.assertIsInstance(data["words"], dict)

    def test_02_extract_shortcut_expansions(self):
        """2. Verify extraction of shortcut expansion 'd' fields."""
        fpath = os.path.join(self.repo_dir, "shortcuts", "b.json")
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)
        words = data.get("words", {})
        self.assertIn("brb", words)
        self.assertEqual(words["brb"].get("d"), "Be right back")

    def test_03_preserve_capitalization_and_punctuation(self):
        """3. Verify preservation of capitalization and punctuation in expansions."""
        samples = [
            ("shortcuts/i.json", "idk", "I don't know"),
            ("shortcuts/y.json", "yw", "You're welcome"),
            ("shortcuts/i.json", "ikr", "I know, right"),
            ("shortcuts/f.json", "fwiw", "For what it's worth")
        ]
        for rel_path, word, expected_d in samples:
            fpath = os.path.join(self.repo_dir, rel_path)
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            val = data["words"][word]
            self.assertEqual(val.get("d"), expected_d)

    def test_04_sqlite_writing_and_schema(self):
        """4. Verify _id column and shortcut expansions are written to SQLite schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(dictionary);")
        columns = {row[1]: row[2] for row in cursor.fetchall()}
        conn.close()

        self.assertIn("_id", columns, "Android IME requires '_id' primary key column.")
        self.assertIn("expansion", columns)
        self.assertEqual(columns["expansion"].upper(), "TEXT")

    def test_05_retrieve_exact_shortcut_expansions(self):
        """5. Verify exact retrieval via SQL and case-insensitive matching (BRB, IK)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT word, frequency, lang, expansion FROM dictionary WHERE word = 'brb' AND lang = 'shortcuts'")
        row = cursor.fetchone()
        cursor.execute("SELECT word, frequency, lang, expansion FROM dictionary WHERE word = 'BRB' AND lang = 'shortcuts'")
        upper_brb_row = cursor.fetchone()
        cursor.execute("SELECT word, frequency, lang, expansion FROM dictionary WHERE word = 'ik' AND lang = 'shortcuts'")
        ik_row = cursor.fetchone()
        cursor.execute("SELECT word, frequency, lang, expansion FROM dictionary WHERE word = 'IK' AND lang = 'shortcuts'")
        upper_ik_row = cursor.fetchone()
        cursor.execute("SELECT word, frequency, lang, expansion FROM dictionary WHERE word = 'ikr' AND lang = 'shortcuts'")
        ikr_row = cursor.fetchone()
        cursor.execute("SELECT COUNT(*) FROM dictionary WHERE word IN ('yaml', 'upi', 'pin', 'otp') AND lang = 'shortcuts'")
        tech_count = cursor.fetchone()[0]
        conn.close()

        self.assertIsNotNone(row)
        self.assertEqual(row[3], "Be right back")

        self.assertIsNotNone(upper_brb_row, "NOCASE collation must match uppercase 'BRB' keyboard inputs.")
        self.assertEqual(upper_brb_row[3], "Be right back")

        self.assertIsNotNone(ik_row)
        self.assertEqual(ik_row[3], "I know")

        self.assertIsNotNone(upper_ik_row, "NOCASE collation must match uppercase 'IK' keyboard inputs.")
        self.assertEqual(upper_ik_row[3], "I know")

        self.assertIsNotNone(ikr_row)
        self.assertEqual(ikr_row[3], "I know, right")

        self.assertEqual(tech_count, 0, "Technical acronyms must be completely purged from shortcuts.")

    def test_06_handle_duplicate_shortcuts_and_primary_key(self):
        """6. Verify composite primary key (word, lang) prevents shortcuts from overwriting English words."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT word, lang, expansion FROM dictionary WHERE word = 'asap'")
        rows = cursor.fetchall()
        conn.close()

        langs = [r[1] for r in rows]
        self.assertIn("en", langs)
        self.assertIn("shortcuts", langs)

        for word, lang, expansion in rows:
            if lang == "en":
                self.assertIsNone(expansion)
            elif lang == "shortcuts":
                self.assertEqual(expansion, "As soon as possible")

    def test_07_handle_missing_expansion_and_malformed_entries(self):
        """7. Verify missing expansions or malformed entries are handled safely."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM dictionary WHERE lang = 'en' AND expansion IS NOT NULL")
        count_en_non_null = cursor.fetchone()[0]
        conn.close()

        self.assertEqual(count_en_non_null, 0, "Non-shortcut entries should have NULL expansion.")

    def test_08_preserve_existing_dictionary_entries(self):
        """8. Verify ordinary English, Hinglish, and Minglish dictionary queries continue working."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT frequency FROM dictionary WHERE word = 'the' AND lang = 'en'")
        the_row = cursor.fetchone()
        cursor.execute("SELECT frequency FROM dictionary WHERE word = 'kya' AND lang = 'hinglish'")
        kya_row = cursor.fetchone()
        cursor.execute("SELECT frequency FROM dictionary WHERE word = 'mhanje' AND lang = 'minglish'")
        minglish_row = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(the_row)
        self.assertIsNotNone(kya_row)
        self.assertIsNotNone(minglish_row)

    def test_09_rebuild_database_without_data_loss(self):
        """9. Verify rebuilding the database retains all shortcut expansions."""
        build_database()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM dictionary WHERE lang = 'shortcuts' AND expansion IS NOT NULL")
        shortcuts_with_expansion = cursor.fetchone()[0]
        conn.close()

        self.assertGreater(shortcuts_with_expansion, 100)

    def test_10_uniqueness_and_sync_check(self):
        """10. Verify dataset integrity using check_uniqueness tool."""
        self.assertTrue(check_uniqueness([os.path.join(self.repo_dir, "shortcuts")]))
        self.assertTrue(check_uniqueness([os.path.join(self.repo_dir, "hinglish")]))
        self.assertTrue(check_uniqueness([os.path.join(self.repo_dir, "names")]))
        self.assertTrue(check_uniqueness([os.path.join(self.repo_dir, "minglish")]))

    def test_11_verify_languages_config(self):
        """11. Verify languages.json configuration file and partition metadata."""
        lang_path = os.path.join(self.repo_dir, "languages.json")
        self.assertTrue(os.path.exists(lang_path))
        with open(lang_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data.get("total_partitions"), 5)
        self.assertIn("languages", data)
        self.assertEqual(len(data["languages"]), 5)


if __name__ == "__main__":
    unittest.main()
