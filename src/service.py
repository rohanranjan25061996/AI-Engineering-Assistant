from pathlib import Path

from src.indexer import CodeIndex, load_or_build_index
from src.search import SearchResult, search_file


class SearchService:

    def __init__(self):
        self._indexes: dict[str, CodeIndex] = {}

    def get_index(
        self,
        directory: str | Path,
    ) -> CodeIndex:

        directory_path = Path(directory).expanduser()

        if not directory_path.exists():
            raise FileNotFoundError(
                f"Directory does not exist: {directory_path}"
            )

        if not directory_path.is_dir():
            raise NotADirectoryError(
                f"Not a directory: {directory_path}"
            )

        key = str(directory_path.resolve())

        index = load_or_build_index(
            directory_path
        )

        self._indexes[key] = index

        return index

    def search(
        self,
        directory: str,
        query: str,
        max_results: int = 50,
        context: int = 0,
        search_mode: str = "hybrid",
    ) -> list[SearchResult]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if max_results <= 0:
            raise ValueError("max_results must be greater than 0.")

        if context < 0:
            raise ValueError("context cannot be negative.")

        if search_mode not in {"lexical", "hybrid"}:
            raise ValueError("search_mode must be 'lexical' or 'hybrid'.")

        index = self.get_index(
            directory
        )

        results: list[SearchResult] = []

        for file_index in index.files:

            file_results = search_file(
                file_index.file_path,
                query,
                context=context,
                search_mode=search_mode,
            )

            results.extend(
                file_results
            )

            if len(results) >= max_results * 10:
                break

        if search_mode == "hybrid":
            from src.ranking import rank_results

            results = rank_results(results, query)

        return results[:max_results]