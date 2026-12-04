import unittest
from pathlib import Path

from src.ranking import is_semantic_match, rank_results, tokenize
from src.search import SearchResult


class TestHybridRanking(unittest.TestCase):

    def test_tokenizes_identifier_names(self):
        terms = tokenize("authenticateUserProfile")

        self.assertIn("authenticate", terms)
        self.assertIn("user", terms)
        self.assertIn("profile", terms)

    def test_semantic_synonym_matching(self):
        self.assertTrue(is_semantic_match("def login():", "authenticate"))

    def test_rank_prefers_exact_symbol_match(self):
        exact = SearchResult(
            file_path=Path("auth.py"),
            line_number=10,
            line="def authenticate_user():",
            context_before=[],
            context_after=[],
            symbol="authenticate_user",
            symbol_type="function",
        )
        other = SearchResult(
            file_path=Path("auth.py"),
            line_number=20,
            line="token = create_token()",
            context_before=[],
            context_after=[],
        )

        ranked = rank_results([other, exact], "authenticate")

        self.assertIs(ranked[0], exact)
        self.assertGreater(ranked[0].score, 0.0)


if __name__ == "__main__":
    unittest.main()
