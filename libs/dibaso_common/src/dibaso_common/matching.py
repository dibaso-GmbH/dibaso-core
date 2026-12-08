"""Rust-backed fuzzy matching primitives (R02)."""

from __future__ import annotations

try:
    import dibaso_rust  # type: ignore[import-not-found]

    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False


def levenshtein(a: str, b: str) -> int:
    if _RUST:
        return dibaso_rust.levenshtein(a, b)
    return _py_levenshtein(a, b)


def jaro_winkler(a: str, b: str) -> float:
    if _RUST:
        return dibaso_rust.jaro_winkler(a, b)
    return _py_jaro_winkler(a, b)


def levenshtein_similarity(a: str, b: str) -> float:
    if _RUST:
        return dibaso_rust.levenshtein_similarity(a, b)
    if not a and not b:
        return 1.0
    d = _py_levenshtein(a, b)
    return 1.0 - d / max(len(a), len(b), 1)


def score_candidates(
    query: str, candidates: list[str], algo: str = "jaro_winkler"
) -> list[tuple[int, float]]:
    if _RUST:
        return dibaso_rust.score_candidates(query, list(candidates), algo)
    f = jaro_winkler if algo == "jaro_winkler" else levenshtein_similarity
    return [(i, f(query, c)) for i, c in enumerate(candidates)]


def top_k_candidates(
    query: str, candidates: list[str], k: int, algo: str = "jaro_winkler"
) -> list[tuple[int, float]]:
    if _RUST:
        return dibaso_rust.top_k_candidates(query, list(candidates), algo, k)
    scored = score_candidates(query, candidates, algo)
    scored.sort(key=lambda t: t[1], reverse=True)
    return scored[:k]


# ── Pure-Python fallbacks ───────────────────────────────────────────────────
def _py_levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = cur
    return prev[-1]


def _py_jaro_winkler(a: str, b: str) -> float:
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if not la or not lb:
        return 0.0
    match_dist = max(la, lb) // 2 - 1
    if match_dist < 0:
        match_dist = 0
    a_match = [False] * la
    b_match = [False] * lb
    matches = 0
    for i in range(la):
        start = max(0, i - match_dist)
        end = min(i + match_dist + 1, lb)
        for j in range(start, end):
            if b_match[j] or a[i] != b[j]:
                continue
            a_match[i] = True
            b_match[j] = True
            matches += 1
            break
    if not matches:
        return 0.0
    transpositions = 0
    k = 0
    for i in range(la):
        if not a_match[i]:
            continue
        while not b_match[k]:
            k += 1
        if a[i] != b[k]:
            transpositions += 1
        k += 1
    transpositions //= 2
    jaro = (matches / la + matches / lb + (matches - transpositions) / matches) / 3
    if jaro <= 0.7:
        return jaro
    prefix = 0
    for ca, cb in zip(a, b, strict=False):
        if ca == cb:
            prefix += 1
            if prefix == 4:
                break
        else:
            break
    return jaro + prefix * 0.1 * (1 - jaro)


__all__ = [
    "levenshtein",
    "jaro_winkler",
    "levenshtein_similarity",
    "score_candidates",
    "top_k_candidates",
]
