# AI Engineering Assistant

A production-oriented Python code search assistant with a command-line interface and a FastAPI HTTP API. It recursively indexes source files, extracts Python symbols, and performs fast, case-insensitive text searches with surrounding context.

## Features

- Recursive source-file discovery with `.git`, virtual environments, dependencies, build output, caches, hidden files, and symlinks excluded
- Multi-language file recognition for Python, JavaScript/TypeScript, Java, Go, Rust, C/C++, C#, Ruby, PHP, Swift, Kotlin, Scala, and shell files
- Case-insensitive full-text search
- Local hybrid semantic ranking using identifier normalization, synonym expansion, similarity scoring, and symbol-name boosts
- Configurable lexical or hybrid search mode, result limits, and context lines
- Python class, function, async function, method, async method, and nested symbol extraction
- Enclosing-symbol metadata and code chunks in search results
- Persistent JSON index with automatic file add, update, and deletion detection
- Atomic index writes and recovery from invalid index files
- CLI and FastAPI interface
- Input validation and clear error responses

## Requirements

- Python 3.10 or newer
- pip

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Command-Line Usage

Search a directory:

```bash
python -m src.main "def authenticate" ./src
```

Search the current directory and include two context lines:

```bash
python -m src.main "hello" --context 2
```

Limit the number of matches:

```bash
python -m src.main "TODO" ./src --max-results 25
```

CLI options:

- `query`: text to search for
- `directory`: directory to scan (optional; defaults to `.`)
- `--max-results`: maximum matches to return (default: `50`)
- `--context`: lines of context before and after each match (default: `0`)
- `--mode`: `lexical` for exact matching or `hybrid` for local semantic ranking (default: `hybrid`)

## HTTP API

Start the development server:

```bash
python -m uvicorn src.api:app --reload
```

OpenAPI documentation is available at `http://127.0.0.1:8000/docs`.

### Health check

```bash
curl http://127.0.0.1:8000/health
```

Response:

```json
{"status":"ok"}
```

### Search

```bash
curl --get http://127.0.0.1:8000/search \
  --data-urlencode 'query=authenticate' \
  --data-urlencode 'directory=./src' \
  --data-urlencode 'max_results=20' \
  --data-urlencode 'context=2' \
  --data-urlencode 'search_mode=hybrid'
```

Example response:

```json
{
  "query": "authenticate",
  "total": 1,
  "results": [
    {
      "file_path": "src/auth.py",
      "line_number": 12,
      "line": "    def authenticate(self):",
      "context_before": ["class AuthService:"],
      "context_after": ["        return True"],
      "language": "python",
      "symbol": "authenticate",
      "symbol_type": "method",
      "symbol_parent": "AuthService",
      "score": 2.85
    }
  ]
}
```

Invalid directories return HTTP `400`. Invalid query or numeric parameters return FastAPI validation HTTP `422` or application HTTP `400`.

## Index Behavior

The first search builds `.code-index.json` inside the requested directory. Subsequent searches reuse and incrementally update it. Unchanged files are retained, changed files are re-extracted, and deleted or unsupported files are removed.

The index is an implementation detail and is excluded by `.gitignore`. Delete it at any time to force a complete rebuild.

## Project Structure

```text
.
├── src/
│   ├── api.py          # FastAPI application
│   ├── chunker.py      # Symbol code chunk creation
│   ├── indexer.py      # Persistent index and incremental updates
│   ├── language.py     # File-extension language detection
│   ├── main.py         # Command-line entry point
│   ├── ranking.py      # Local hybrid semantic ranking
│   ├── scanner.py      # Recursive file discovery and filtering
│   ├── search.py       # Text search and symbol association
│   ├── service.py      # Shared search/index service
│   └── symbols.py      # Python AST symbol extraction
├── tests/
├── requirements.txt
└── README.md
```

## Testing

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

## Current Scope

Symbol extraction is AST-based and currently implemented for Python. For other languages, the scanner and language detector work, but search results have no symbol metadata yet.
