import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.chunker import CodeChunk, create_code_chunk
from src.symbols import Symbol


class TestCreateCodeChunk(unittest.TestCase):

    def test_creates_function_chunk(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "example.py"

            file_path.write_text(
                "def hello():\n"
                "    message = 'hello'\n"
                "    return message\n"
            )

            symbol = Symbol(
                name="hello",
                symbol_type="function",
                line_number=1,
                end_line_number=3,
                parent=None,
            )

            chunk = create_code_chunk(
                file_path,
                symbol,
            )

            self.assertIsInstance(
                chunk,
                CodeChunk,
            )

            self.assertEqual(
                chunk.code,
                "def hello():\n"
                "    message = 'hello'\n"
                "    return message",
            )

    def test_creates_method_chunk(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "example.py"

            file_path.write_text(
                "class UserService:\n"
                "    def authenticate(self):\n"
                "        return True\n"
            )

            symbol = Symbol(
                name="authenticate",
                symbol_type="method",
                line_number=2,
                end_line_number=3,
                parent="UserService",
            )

            chunk = create_code_chunk(
                file_path,
                symbol,
            )

            self.assertEqual(
                chunk.code,
                "    def authenticate(self):\n"
                "        return True",
            )

    def test_invalid_utf8(self):
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "invalid.py"

            file_path.write_bytes(
                b"\xff\xfe\xfd"
            )

            symbol = Symbol(
                name="hello",
                symbol_type="function",
                line_number=1,
                end_line_number=1,
                parent=None,
            )

            chunk = create_code_chunk(
                file_path,
                symbol,
            )

            self.assertIsNone(chunk)


if __name__ == "__main__":
    unittest.main()