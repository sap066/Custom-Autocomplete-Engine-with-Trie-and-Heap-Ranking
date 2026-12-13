import unittest
from pathlib import Path
from autocomplete_engine import AutocompleteEngine

class TestAutocompleteEngine(unittest.TestCase):
    def setUp(self):
        self.engine = AutocompleteEngine()
        self.engine.insert("apple", 10)
        self.engine.insert("application", 20)
        self.engine.insert("apply", 5)
        self.engine.insert("banana", 30)

    def test_prefix_search(self):
        self.assertEqual({w for w, _ in self.engine.search_prefix("app")},
                         {"apple", "application", "apply"})

    def test_top_k_frequency(self):
        result = self.engine.suggest("app", limit=2)
        self.assertEqual([x["word"] for x in result], ["application", "apple"])

    def test_user_history(self):
        self.engine.record_search("student1", "apple")
        self.assertEqual(self.engine.get_recent_searches("student1"), ["apple"])
        self.assertTrue(self.engine.suggest("app", "student1")[0]["personalized"])

if __name__ == "__main__":
    unittest.main()
