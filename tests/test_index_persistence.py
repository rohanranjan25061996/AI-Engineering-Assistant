import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.indexer import (
    INDEX_FILENAME,
    build_index,
    load_index,
    load_or_build_index,
    save_index,
)


class TestIndexPersistence(unittest.TestCase):

    def test_save_and_load_index(self):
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

            index_path = save_index(
                index
            )

            self.assertTrue(
                index_path.exists()
            )

            loaded = load_index(
                index_path
            )

            self.assertEqual(
                loaded.total_files,
                1,
            )

            self.assertEqual(
                loaded.total_symbols,
                1,
            )

            self.assertEqual(
                loaded.files[0].file_path,
                file_path,
            )

            self.assertEqual(
                loaded.files[0].symbols[0].name,
                "hello",
            )

    def test_index_file_is_valid_json(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            (root / "example.py").write_text(
                "def hello():\n"
                "    return True\n"
            )

            index = build_index(
                root
            )

            index_path = save_index(
                index
            )

            data = json.loads(
                index_path.read_text(
                    encoding="utf-8"
                )
            )

            self.assertIn(
                "directory",
                data,
            )

            self.assertIn(
                "files",
                data,
            )

            self.assertEqual(
                len(data["files"]),
                1,
            )

    def test_load_or_build_creates_index(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            (root / "example.py").write_text(
                "def hello():\n"
                "    return True\n"
            )

            index = load_or_build_index(
                root
            )

            self.assertEqual(
                index.total_files,
                1,
            )

            index_path = (
                root / INDEX_FILENAME
            )

            self.assertTrue(
                index_path.exists()
            )

    def test_load_or_build_uses_existing_index(self):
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

            save_index(
                index
            )

            loaded = load_or_build_index(
                root
            )

            self.assertEqual(
                loaded.total_files,
                1,
            )

            self.assertEqual(
                loaded.total_symbols,
                1,
            )

    def test_updated_file_is_reindexed(self):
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

            save_index(
                index
            )

            file_path.write_text(
                "def hello():\n"
                "    return True\n"
                "\n"
                "def goodbye():\n"
                "    return False\n"
            )

            updated = load_or_build_index(
                root
            )

            self.assertEqual(
                updated.total_symbols,
                2,
            )

            names = [
                symbol.name
                for symbol in updated.files[0].symbols
            ]

            self.assertIn(
                "hello",
                names,
            )

            self.assertIn(
                "goodbye",
                names,
            )

    def test_deleted_file_is_removed(self):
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

            save_index(
                index
            )

            file_path.unlink()

            updated = load_or_build_index(
                root
            )

            self.assertEqual(
                updated.total_files,
                0,
            )

            self.assertEqual(
                updated.total_symbols,
                0,
            )


if __name__ == "__main__":
    unittest.main()