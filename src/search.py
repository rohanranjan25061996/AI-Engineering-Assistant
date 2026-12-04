from dataclasses import dataclass
from pathlib import Path

from src.chunker import CodeChunk, create_code_chunk
from src.language import detect_language
from src.scanner import scan_directory
from src.symbols import Symbol, extract_symbols


@dataclass
class SearchResult:
    file_path: Path
    line_number: int
    line: str
    context_before: list[str]
    context_after: list[str]
    language: str = "unknown"
    symbol: str | None = None
    symbol_type: str | None = None
    symbol_parent: str | None = None
    code_chunk: CodeChunk | None = None
    score: float = 0.0


def find_enclosing_symbol(
    symbols: list[Symbol],
    line_number: int,
) -> Symbol | None:
    """
    Find the smallest symbol that contains the given line.
    """

    matching_symbols = [
        symbol
        for symbol in symbols
        if (
            symbol.line_number <= line_number
            and line_number <= symbol.end_line_number
        )
    ]

    if not matching_symbols:
        return None

    return min(
        matching_symbols,
        key=lambda symbol: (
            symbol.end_line_number - symbol.line_number
        ),
    )


def search_file(
    file_path: Path,
    query: str,
    context: int = 0,
    search_mode: str = "lexical",
) -> list[SearchResult]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if context < 0:
        raise ValueError("context cannot be negative.")

    if search_mode not in {"lexical", "hybrid"}:
        raise ValueError("search_mode must be 'lexical' or 'hybrid'.")

    try:
        lines = file_path.read_text(
            encoding="utf-8"
        ).splitlines()

    except (UnicodeDecodeError, OSError):
        return []

    query_lower = query.lower()

    language = detect_language(
        file_path
    )

    symbols = extract_symbols(
        file_path
    )

    results = []

    for index, line in enumerate(lines):

        matches = query_lower in line.lower()

        if search_mode == "hybrid" and not matches:
            from src.ranking import is_semantic_match

            matches = is_semantic_match(line, query)

        if not matches:
            continue

        line_number = index + 1

        context_before = lines[
            max(0, index - context):index
        ]

        context_after = lines[
            index + 1:index + 1 + context
        ]

        matched_symbol = find_enclosing_symbol(
            symbols,
            line_number,
        )

        code_chunk = None

        if matched_symbol is not None:

            code_chunk = create_code_chunk(
                file_path,
                matched_symbol,
            )

        results.append(
            SearchResult(
                file_path=file_path,
                line_number=line_number,
                line=line,
                context_before=context_before,
                context_after=context_after,
                language=language,
                symbol=(
                    matched_symbol.name
                    if matched_symbol
                    else None
                ),
                symbol_type=(
                    matched_symbol.symbol_type
                    if matched_symbol
                    else None
                ),
                symbol_parent=(
                    matched_symbol.parent
                    if matched_symbol
                    else None
                ),
                code_chunk=code_chunk,
            )
        )

    return results


def search_directory(
    directory: str | Path,
    query: str,
    max_results: int = 50,
    context: int = 0,
    search_mode: str = "lexical",
) -> list[SearchResult]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if max_results <= 0:
        raise ValueError("max_results must be greater than 0.")

    if context < 0:
        raise ValueError("context cannot be negative.")

    if search_mode not in {"lexical", "hybrid"}:
        raise ValueError("search_mode must be 'lexical' or 'hybrid'.")

    directory_path = Path(directory)

    if not directory_path.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory}"
        )

    if not directory_path.is_dir():
        raise NotADirectoryError(
            f"Not a directory: {directory}"
        )

    results = []

    # Use the same scanner used by the indexing system.
    # This keeps file filtering consistent across
    # indexing and searching.
    files = scan_directory(
        directory_path
    )

    for file_path in files:

        file_results = search_file(
            file_path,
            query,
            context=context,
            search_mode=search_mode,
        )

        results.extend(
            file_results
        )

        if len(results) >= max_results:
            break

    if search_mode == "hybrid":
        from src.ranking import rank_results

        results = rank_results(results, query)

    return results[:max_results]