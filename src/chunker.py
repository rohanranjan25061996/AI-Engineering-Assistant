from dataclasses import dataclass
from pathlib import Path

from src.symbols import Symbol


@dataclass
class CodeChunk:
    file_path: Path
    symbol: Symbol
    code: str


def create_code_chunk(
    file_path: Path,
    symbol: Symbol,
) -> CodeChunk | None:

    try:
        lines = file_path.read_text(
            encoding="utf-8"
        ).splitlines()

    except (UnicodeDecodeError, OSError):
        return None

    start = symbol.line_number - 1
    end = symbol.end_line_number

    code = "\n".join(
        lines[start:end]
    )

    return CodeChunk(
        file_path=file_path,
        symbol=symbol,
        code=code,
    )