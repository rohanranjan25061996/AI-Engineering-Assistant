from pathlib import Path


SUPPORTED_EXTENSIONS = {
    ".py", ".pyi",
    ".js", ".jsx", ".mjs", ".cjs",
    ".ts", ".tsx", ".mts", ".cts",
    ".java", ".go", ".rs",
    ".cpp", ".cc", ".cxx", ".hpp", ".hxx", ".h",
    ".cs", ".rb", ".php", ".swift", ".kt", ".kts",
    ".c", ".scala", ".sh", ".bash", ".zsh",
}


IGNORED_DIRECTORIES = {
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".next",
}


def scan_directory(
    directory: str | Path,
) -> list[Path]:

    root = Path(directory)

    # The caller provided a directory that does not exist.
    if not root.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {root}"
        )

    # The caller provided a file instead of a directory.
    if not root.is_dir():
        raise NotADirectoryError(
            f"Not a directory: {root}"
        )

    files: list[Path] = []

    for path in root.rglob("*"):

        relative_path = path.relative_to(root)

        # Ignore hidden files and hidden directories.
        if any(
            part.startswith(".")
            for part in relative_path.parts
        ):
            continue

        # Ignore files/directories inside ignored directories.
        if any(
            part in IGNORED_DIRECTORIES
            for part in relative_path.parts
        ):
            continue

        # We only want regular files; symlinks are skipped to avoid
        # accidentally scanning content outside of the selected directory.
        if path.is_symlink() or not path.is_file():
            continue

        # Only scan supported source-code files.
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        files.append(path)

    return sorted(files)