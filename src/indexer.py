import json
from dataclasses import dataclass, field
from pathlib import Path

from src.language import detect_language
from src.scanner import scan_directory
from src.symbols import Symbol, extract_symbols


INDEX_FILENAME = ".code-index.json"


@dataclass
class FileIndex:
    file_path: Path
    language: str
    symbols: list[Symbol] = field(default_factory=list)
    modified_time: float = 0.0
    file_size: int = 0


@dataclass
class CodeIndex:
    directory: Path
    files: list[FileIndex] = field(default_factory=list)

    @property
    def total_files(self) -> int:
        return len(self.files)

    @property
    def total_symbols(self) -> int:
        return sum(
            len(file.symbols)
            for file in self.files
        )


def build_file_index(
    file_path: Path,
) -> FileIndex:

    language = detect_language(
        file_path
    )

    symbols = extract_symbols(
        file_path
    )

    stat = file_path.stat()

    return FileIndex(
        file_path=file_path,
        language=language,
        symbols=symbols,
        modified_time=stat.st_mtime,
        file_size=stat.st_size,
    )


def build_index(
    directory: str | Path,
) -> CodeIndex:

    directory_path = Path(directory)

    files = scan_directory(
        directory_path
    )

    index = CodeIndex(
        directory=directory_path
    )

    for file_path in files:

        file_index = build_file_index(
            file_path
        )

        index.files.append(
            file_index
        )

    return index


def find_symbols(
    index: CodeIndex,
    query: str,
) -> list[tuple[FileIndex, Symbol]]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    query_lower = query.lower()

    matches = []

    for file_index in index.files:

        for symbol in file_index.symbols:

            if query_lower in symbol.name.lower():

                matches.append(
                    (
                        file_index,
                        symbol,
                    )
                )

    return matches


def _serialize_symbol(
    symbol: Symbol,
) -> dict:

    return {
        "name": symbol.name,
        "symbol_type": symbol.symbol_type,
        "line_number": symbol.line_number,
        "end_line_number": symbol.end_line_number,
        "parent": symbol.parent,
    }


def _serialize_file(
    file_index: FileIndex,
) -> dict:

    return {
        "file_path": str(
            file_index.file_path
        ),
        "language": file_index.language,
        "modified_time": file_index.modified_time,
        "file_size": file_index.file_size,
        "symbols": [
            _serialize_symbol(symbol)
            for symbol in file_index.symbols
        ],
    }


def save_index(
    index: CodeIndex,
    index_path: str | Path | None = None,
) -> Path:

    if index_path is None:
        index_path = (
            index.directory / INDEX_FILENAME
        )

    index_path = Path(index_path)
    index_path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "directory": str(
            index.directory
        ),
        "files": [
            _serialize_file(file_index)
            for file_index in index.files
        ],
    }

    temporary_path = index_path.with_name(
        f".{index_path.name}.tmp"
    )

    try:
        temporary_path.write_text(
            json.dumps(data, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        temporary_path.replace(index_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    return index_path


def _deserialize_symbol(
    data: dict,
) -> Symbol:

    return Symbol(
        name=data["name"],
        symbol_type=data["symbol_type"],
        line_number=data["line_number"],
        end_line_number=data["end_line_number"],
        parent=data.get("parent"),
    )


def _deserialize_file(
    data: dict,
) -> FileIndex:

    return FileIndex(
        file_path=Path(
            data["file_path"]
        ),
        language=data["language"],
        modified_time=data["modified_time"],
        file_size=data.get("file_size", 0),
        symbols=[
            _deserialize_symbol(symbol)
            for symbol in data["symbols"]
        ],
    )


def load_index(
    index_path: str | Path,
) -> CodeIndex:

    index_path = Path(index_path)

    data = json.loads(
        index_path.read_text(
            encoding="utf-8"
        )
    )

    if not isinstance(data, dict):
        raise ValueError("Index root must be a JSON object.")

    if "directory" not in data or not isinstance(data.get("files", []), list):
        raise ValueError("Index has an invalid structure.")

    return CodeIndex(
        directory=Path(
            data["directory"]
        ),
        files=[
            _deserialize_file(file)
            for file in data["files"]
        ],
    )


def update_index(
    index: CodeIndex,
) -> CodeIndex:

    existing_files = {
        file_index.file_path: file_index
        for file_index in index.files
    }

    current_files = set(
        scan_directory(
            index.directory
        )
    )

    updated_files = []

    for file_path in current_files:

        existing = existing_files.get(
            file_path
        )

        # New file
        if existing is None:

            updated_files.append(
                build_file_index(
                    file_path
                )
            )

            continue

        try:

            stat = file_path.stat()

        except OSError:

            continue

        # mtime and size together detect content changes even when
        # timestamps are coarse or restored to an earlier value.
        if (
            stat.st_mtime != existing.modified_time
            or stat.st_size != existing.file_size
        ):

            updated_files.append(
                build_file_index(
                    file_path
                )
            )

        # File unchanged
        else:

            updated_files.append(
                existing
            )

    index.files = sorted(
        updated_files,
        key=lambda file: str(
            file.file_path
        ),
    )

    return index


def load_or_build_index(
    directory: str | Path,
) -> CodeIndex:

    directory_path = Path(
        directory
    )

    index_path = (
        directory_path / INDEX_FILENAME
    )

    # Existing index
    if index_path.exists():

        try:

            index = load_index(
                index_path
            )

            # Always bind a loaded index to the directory that is
            # being requested, including if an index was moved.
            index.directory = directory_path

            update_index(
                index
            )

            save_index(
                index,
                index_path,
            )

            return index

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            json.JSONDecodeError,
        ):
            pass

    # No index or invalid index
    index = build_index(
        directory_path
    )

    save_index(
        index,
        index_path,
    )

    return index