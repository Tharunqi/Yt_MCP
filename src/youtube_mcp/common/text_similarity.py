"""Shared text normalization and similarity primitives for discovery features."""

import re
from collections.abc import Collection
from typing import AbstractSet

_TOKEN_PATTERN = re.compile(r"[^\W_][\w+#]*", flags=re.UNICODE)


def token_sequence(value: str) -> list[str]:
    """Return case-folded tokens in source order, preserving repeated terms."""
    return _TOKEN_PATTERN.findall(value.casefold())


def token_set(value: str, *, stop_words: Collection[str] = ()) -> set[str]:
    """Return unique normalized tokens, excluding the caller's stop words."""
    return {token for token in token_sequence(value) if token not in stop_words}


def ordered_tokens(value: str, *, stop_words: Collection[str] = ()) -> list[str]:
    """Return unique normalized tokens in first-seen order, excluding stop words."""
    return list(
        dict.fromkeys(token for token in token_sequence(value) if token not in stop_words)
    )


def ordered_overlap(left: str, right: str, overlap: AbstractSet[str]) -> list[str]:
    """Return shared tokens in first-seen order across both source strings."""
    ordered = dict.fromkeys(token_sequence(left) + token_sequence(right))
    return [token for token in ordered if token in overlap]


def jaccard_similarity(left: AbstractSet[str], right: AbstractSet[str]) -> float:
    """Return intersection-over-union similarity, or zero for empty inputs."""
    union = left | right
    return len(left & right) / len(union) if union else 0.0
