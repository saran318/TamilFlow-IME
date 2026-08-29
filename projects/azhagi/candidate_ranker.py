"""
candidate_ranker.py — Candidate scoring and ranking engine for the hybrid transliterator.

Scores Tamil word candidates using a composite formula:
  score = W_dict × dict_valid + W_freq × log(frequency) + W_mem × memory_score + W_ctx × context_confidence

Integrates with:
  - spell_checker.py (dictionary validation + frequency)
  - typing_memory.py (user history scores)
"""

import math
from dataclasses import dataclass, field


# ──────────────────────────────────────────────
# Scoring weights
# ──────────────────────────────────────────────
W_DICT = 50     # Dictionary-valid words get a massive boost
W_FREQ = 10     # Common words rank higher (log-scaled)
W_MEM  = 30     # User history is the strongest personalization signal
W_CTX  = 10     # Phonetic context confidence as tiebreaker


@dataclass
class Candidate:
    """A single Tamil word candidate with scoring metadata."""
    tamil: str                          # The Tamil word
    dict_valid: bool = False            # Is it in the dictionary?
    dict_frequency: int = 999999        # Word frequency rank (lower = more common)
    memory_frequency: int = 0           # Times the user has selected this
    context_confidence: float = 0.5     # 0.0-1.0, how well context rules match
    score: float = field(default=0.0, init=False)   # Computed composite score

    def compute_score(self):
        """Calculate the composite ranking score."""
        self.score = (
            W_DICT * int(self.dict_valid)
            + W_FREQ * math.log1p(999999 - self.dict_frequency if self.dict_valid else 0)
            + W_MEM * math.log1p(self.memory_frequency)
            + W_CTX * self.context_confidence
        )
        return self.score


# ──────────────────────────────────────────────
# Validation cache — avoids redundant dictionary lookups
# ──────────────────────────────────────────────
_validation_cache: dict = {}
MAX_VALIDATION_CACHE = 5000


def _check_dictionary(tamil_word: str) -> tuple:
    """
    Check dictionary validity and frequency for a Tamil word.
    Returns (is_valid, frequency_rank).
    Uses a cache to avoid repeated lookups.
    """
    if tamil_word in _validation_cache:
        return _validation_cache[tamil_word]

    import spell_checker
    is_valid = spell_checker.is_in_dictionary(tamil_word)
    freq_rank = spell_checker.get_frequency_rank(tamil_word)
    result = (is_valid, freq_rank)

    # Cache management
    if len(_validation_cache) >= MAX_VALIDATION_CACHE:
        # Simple eviction: clear half the cache
        keys = list(_validation_cache.keys())
        for k in keys[:len(keys) // 2]:
            del _validation_cache[k]

    _validation_cache[tamil_word] = result
    return result


def _check_memory(tanglish: str, tamil_word: str) -> int:
    """
    Check typing memory for how many times the user has selected this word.
    Returns the frequency count (0 if never selected).
    """
    import typing_memory
    cache = typing_memory._memory_cache
    tanglish_lower = tanglish.lower()
    if tanglish_lower in cache and tamil_word in cache[tanglish_lower]:
        return cache[tanglish_lower][tamil_word].get("frequency", 0)
    return 0


def rank_candidates(
    tanglish: str,
    tamil_candidates: list,
    context_scores: dict = None
) -> list:
    """
    Score and rank a list of Tamil candidate words.

    Args:
        tanglish: The original Tanglish input
        tamil_candidates: List of Tamil strings to rank
        context_scores: Optional dict of {tamil_word: confidence_float}

    Returns:
        Sorted list of Candidate objects (highest score first), deduplicated.
    """
    if not tamil_candidates:
        return []

    if context_scores is None:
        context_scores = {}

    # Deduplicate while preserving order
    seen = set()
    unique_candidates = []
    for tc in tamil_candidates:
        if tc not in seen:
            seen.add(tc)
            unique_candidates.append(tc)

    # Build Candidate objects with full metadata
    ranked = []
    for tamil_word in unique_candidates:
        is_valid, freq_rank = _check_dictionary(tamil_word)
        mem_freq = _check_memory(tanglish, tamil_word)
        ctx_conf = context_scores.get(tamil_word, 0.5)

        c = Candidate(
            tamil=tamil_word,
            dict_valid=is_valid,
            dict_frequency=freq_rank,
            memory_frequency=mem_freq,
            context_confidence=ctx_conf,
        )
        c.compute_score()
        ranked.append(c)

    # Sort by score descending
    ranked.sort(key=lambda c: c.score, reverse=True)
    return ranked


def get_top_candidate(tanglish: str, tamil_candidates: list, context_scores: dict = None) -> str:
    """
    Convenience function: rank candidates and return the top Tamil word.
    Returns empty string if no candidates.
    """
    ranked = rank_candidates(tanglish, tamil_candidates, context_scores)
    return ranked[0].tamil if ranked else ""


def clear_cache():
    """Clear the validation cache (call when dictionary changes)."""
    global _validation_cache
    _validation_cache = {}
