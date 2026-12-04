import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.service import SearchService


class TestSearchService(unittest.TestCase):

    def test_search(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "def hello():\n"
                "    return True\n"
            )

            service = SearchService()

            results = service.search(
                str(root),
                "hello",
            )

            self.assertEqual(
                len(results),
                1,
            )

            self.assertEqual(
                results[0].line_number,
                1,
            )

            self.assertEqual(
                results[0].symbol,
                "hello",
            )

    def test_creates_index(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "def hello():\n"
                "    return True\n"
            )

            service = SearchService()

            service.search(
                str(root),
                "hello",
            )

            index_path = (
                root / ".code-index.json"
            )

            self.assertTrue(
                index_path.exists()
            )

    def test_search_with_context(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "line 1\n"
                "line 2\n"
                "find this\n"
                "line 4\n"
                "line 5\n"
            )

            service = SearchService()

            results = service.search(
                str(root),
                "find this",
                context=1,
            )

            self.assertEqual(
                len(results),
                1,
            )

            result = results[0]

            self.assertEqual(
                result.line_number,
                3,
            )

            self.assertEqual(
                result.context_before,
                ["line 2"],
            )

            self.assertEqual(
                result.context_after,
                ["line 4"],
            )

    def test_respects_max_results(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "hello one\n"
                "hello two\n"
                "hello three\n"
            )

            service = SearchService()

            results = service.search(
                str(root),
                "hello",
                max_results=2,
            )

            self.assertEqual(
                len(results),
                2,
            )

    def test_uses_indexed_files(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            file_path = root / "example.py"

            file_path.write_text(
                "def hello():\n"
                "    return True\n"
            )

            service = SearchService()

            index = service.get_index(
                str(root)
            )

            self.assertEqual(
                index.total_files,
                1,
            )

            self.assertEqual(
                index.total_symbols,
                1,
            )

            self.assertEqual(
                index.files[0].file_path,
                file_path,
            )

    def test_new_file_is_added_to_index(self):
        with TemporaryDirectory() as temp_dir:

            root = Path(temp_dir)

            first_file = root / "first.py"

            first_file.write_text(
                "def first():\n"
                "    return True\n"
            )

            service = SearchService()

            service.get_index(
                str(root)
            )

            second_file = root / "second.py"

            second_file.write_text(
                "def second():\n"
                "    return True\n"
            )

            results = service.search(
                str(root),
                "second",
            )

            self.assertEqual(
                len(results),
                1,
            )

            self.assertEqual(
                results[0].symbol,
                "second",
            )


if __name__ == "__main__":
    unittest.main()