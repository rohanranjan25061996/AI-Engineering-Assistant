import math
import re
from collections import Counter
from pathlib import Path

from src.search import SearchResult


_TERM_PATTERN = re.compile(r"[A-Za-z0-9]+")

_SYNONYMS = {
    "auth": {"authenticate", "authentication", "login", "signin", "authorize", "authorization"},
    "authenticate": {"auth", "authentication", "login", "signin", "authorize"},
    "authentication": {"auth", "authenticate", "login", "signin"},
    "login": {"auth", "authenticate", "signin", "sign_in"},
    "signin": {"auth", "authenticate", "login", "sign_in"},
    "search": {"find", "lookup", "query", "retrieve"},
    "find": {"search", "lookup", "query", "retrieve"},
    "create": {"add", "insert", "new", "make"},
    "delete": {"remove", "destroy", "erase"},
    "remove": {"delete", "destroy", "erase"},
    "update": {"change", "modify", "edit", "set"},
    "fetch": {"get", "retrieve", "load"},
    "get": {"fetch", "retrieve", "load"},
    "user": {"account", "member", "customer"},
}


def tokenize(text: str) -> list[str]:
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    text = text.replace("_", " ").replace("-", " ").replace(".", " ")

    terms: list[str] = []
    for raw_term in _TERM_PATTERN.findall(text.lower()):
        if len(raw_term) > 2:
            terms.append(raw_term)
        if raw_term.endswith("ing") and len(raw_term) > 5:
            terms.append(raw_term[:-3])
        if raw_term.endswith("ed") and len(raw_term) > 4:
            terms.append(raw_term[:-2])
        if raw_term.endswith("s") and len(raw_term) > 3:
            terms.append(raw_term[:-1])

    return terms


def semantic_terms(query: str) -> set[str]:
    terms = set(tokenize(query))
    expanded = set(terms)
    for term in terms:
        expanded.update(_SYNONYMS.get(term, set()))
    return expanded


def is_semantic_match(text: str, query: str) -> bool:
    query_terms = semantic_terms(query)
    text_terms = set(tokenize(text))
    if not query_terms:
        return False

    # Require at least one meaningful normalized term; exact text matches
    # remain the strongest signal and are handled by the normal search path.
    return bool(query_terms & text_terms)


def cosine_similarity(left: list[str], right: list[str]) -> float:
    if not left or not right:
        return 0.0

    left_counts = Counter(left)
    right_counts = Counter(right)

    dot = sum(count * right_counts.get(term, 0) for term, count in left_counts.items())
    left_norm = math.sqrt(sum(count * count for count in left_counts.values()))
    right_norm = math.sqrt(sum(count * count for count in right_counts.values()))

    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def rank_results(results: list[SearchResult], query: str) -> list[SearchResult]:
    if not results:
        return []

    query_terms = tokenize(query)
    query_lower = query.lower().strip()

    scored: list[tuple[float, SearchResult]] = []
    for result in results:
        candidate_text = "\n".join([
            result.line,
            " ".join(result.context_before),
            " ".join(result.context_after),
            result.symbol or "",
            result.symbol_parent or "",
        ])
        candidate_terms = tokenize(candidate_text)

        lexical = 1.0 if query_lower in result.line.lower() else 0.0
        similarity = cosine_similarity(query_terms, candidate_terms)

        symbol_boost = 0.0
        if result.symbol:
            symbol_terms = set(tokenize(result.symbol))
            if set(query_terms) & symbol_terms:
                symbol_boost = 0.35

        score = (lexical * 2.0) + similarity + symbol_boost
        result.score = score
        scored.append((score, result))

    scored.sort(key=lambda item: (-item[0], str(item[1].file_path), item[1].line_number))
    return [result for _, result in scored]
