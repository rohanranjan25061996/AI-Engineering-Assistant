import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.indexer import (
    CodeIndex,
    FileIndex,
    build_index,
)


class TestBuildIndex(unittest.TestCase):

    def test_builds_index(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            (root / "users.py").write_text(
                "class User:\n"
                "    def save(self):\n"
                "        pass\n"
            )

            (root / "auth.py").write_text(
                "def login():\n"
                "    return True\n"
            )

            index = build_index(
                root
            )

            self.assertIsInstance(
                index,
                CodeIndex,
            )

            self.assertEqual(
                index.total_files,
                2,
            )

            self.assertEqual(
                index.total_symbols,
                3,
            )

    def test_indexes_file_language(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "def hello():\n"
                "    return True\n"
            )

            index = build_index(
                root
            )

            self.assertEqual(
                len(index.files),
                1,
            )

            file_index = index.files[0]

            self.assertIsInstance(
                file_index,
                FileIndex,
            )

            self.assertEqual(
                file_index.file_path,
                file_path,
            )

            self.assertEqual(
                file_index.language,
                "python",
            )

    def test_indexes_symbols(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "class User:\n"
                "    def save(self):\n"
                "        pass\n"
            )

            index = build_index(
                root
            )

            symbols = index.files[0].symbols

            self.assertEqual(
                len(symbols),
                2,
            )

            self.assertEqual(
                symbols[0].name,
                "User",
            )

            self.assertEqual(
                symbols[0].symbol_type,
                "class",
            )

            self.assertEqual(
                symbols[1].name,
                "save",
            )

            self.assertEqual(
                symbols[1].symbol_type,
                "method",
            )

            self.assertEqual(
                symbols[1].parent,
                "User",
            )

    def test_empty_directory(self):
        with TemporaryDirectory() as temp_dir:

            index = build_index(
                temp_dir
            )

            self.assertEqual(
                index.total_files,
                0,
            )

            self.assertEqual(
                index.total_symbols,
                0,
            )

    def test_find_symbols(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            (root / "auth.py").write_text(
                "class AuthService:\n"
                "    def authenticate(self):\n"
                "        pass\n"
            )

            (root / "users.py").write_text(
                "def create_user():\n"
                "    pass\n"
            )

            index = build_index(
                root
            )

            from src.indexer import find_symbols

            results = find_symbols(
                index,
                "auth",
            )

            self.assertEqual(
                len(results),
                2,
            )

            names = [
                symbol.name
                for _, symbol in results
            ]

            self.assertIn(
                "AuthService",
                names,
            )

            self.assertIn(
                "authenticate",
                names,
            )


if __name__ == "__main__":
    unittest.main()