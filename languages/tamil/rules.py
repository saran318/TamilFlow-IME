"""
transliterator.py — Tanglish -> Tamil transliteration engine.

Hybrid multi-layer architecture:
  1. Word Override Layer     — instant lookup for known words
  2. Typing Memory Layer     — user history (handled by keyboard_hook)
  3. Context-Aware Engine    — smart n/zh/th resolution (12+ rules)
  4. Candidate Generator     — branching at ambiguous points
  5. Dictionary Validator    — validate against 80K-word dictionary
  6. Suggestion Ranker       — composite scoring (handled by candidate_ranker)

Engine features:
  - Longest-match-first greedy parsing
  - Context-aware 'n' resolution (ன / ந / ண / ங / ஞ)
  - Candidate branching for ambiguous inputs (nn, n+consonant)
  - LRU transliteration cache for real-time performance
  - Sentence-level transliteration preserving delimiters
"""

from .mapping import (
    VOWELS,
    AYTHAM,
    VOWEL_SIGNS,
    CONSONANTS,
    GRANTHA,
    WORD_OVERRIDES,
    SPECIAL_SYMBOLS,
    TAMIL_NUMERALS,
    PASSTHROUGH_CHARS,
    PULLI,
)

VOWELS_INDEPENDENT = {**VOWELS, **AYTHAM}
VOWEL_MARKS = VOWEL_SIGNS
CONSONANTS_MERGED = {**CONSONANTS, **GRANTHA}
import config_manager

SMART_TYPING = config_manager.load_config().get("smart_typing", True)

def set_smart_typing(enabled: bool):
    global SMART_TYPING
    SMART_TYPING = enabled


# ──────────────────────────────────────────────
# Pre-compute sorted key lists (longest first)
# ──────────────────────────────────────────────
def _sorted_keys(mapping: dict) -> list:
    return sorted(mapping.keys(), key=len, reverse=True)

_CONSONANT_KEYS = _sorted_keys(CONSONANTS_MERGED)
_ALL_VOWEL_KEYS = _sorted_keys({**VOWELS_INDEPENDENT, **VOWEL_MARKS})
_SPECIAL_KEYS = _sorted_keys(SPECIAL_SYMBOLS)

# Set of vowel key characters for context detection
_VOWEL_CHARS = set('aeiouAEIOU')


# ──────────────────────────────────────────────
# LRU Transliteration Cache
# ──────────────────────────────────────────────
_candidate_cache: dict = {}
MAX_CACHE_SIZE = 2000

def _cache_get(word: str):
    return _candidate_cache.get(word)

def _cache_put(word: str, candidates: list):
    if len(_candidate_cache) >= MAX_CACHE_SIZE:
        # Evict oldest half
        keys = list(_candidate_cache.keys())
        for k in keys[:len(keys) // 2]:
            del _candidate_cache[k]
    _candidate_cache[word] = candidates

def clear_transliteration_cache():
    """Clear the transliteration cache (call when mappings change)."""
    global _candidate_cache
    _candidate_cache = {}


def _match_vowel(word: str, pos: int) -> str | None:
    """Try to match a vowel key at position, longest first."""
    for vk in _ALL_VOWEL_KEYS:
        seg = word[pos:pos + len(vk)]
        if seg == vk:
            return vk
        if vk.islower() and seg.lower() == vk:
            return vk
    return None


def _match_consonant(word: str, pos: int) -> str | None:
    """Try to match a consonant key at position, longest first.
    
    Exact case match is prioritized. Case-insensitive fallback only
    applies for all-lowercase keys (so 'S'->ஸ is not overridden by 's'->ச).
    """
    # Pass 1: Exact match only
    for ck in _CONSONANT_KEYS:
        seg = word[pos:pos + len(ck)]
        if seg == ck:
            return ck

    # Pass 2: Case-insensitive fallback (only for lowercase keys)
    for ck in _CONSONANT_KEYS:
        if ck.islower():
            seg = word[pos:pos + len(ck)]
            if seg.lower() == ck:
                return ck

    return None


# ──────────────────────────────────────────────
# Context-Aware 'n' Resolution — 12-Rule System
# ──────────────────────────────────────────────
def _resolve_n_context(word: str, pos: int) -> list:
    """
    Resolve ambiguous 'n' at position `pos` in `word`.
    
    Returns a list of (consonant_key, confidence, consume_length, extra_consonant) tuples.
      - consonant_key: which Tamil consonant to use
      - confidence: 0.0-1.0 context score
      - consume_length: how many English characters to consume
      - extra_consonant: if not None, an additional consonant to append (for nn → ண்ண)
    
    Tamil phonotactic rules for nasal consonants:
      ங (NG) — velar nasal, before க/k, g
      ஞ (nj) — palatal nasal, before ச/ch, j
      ண (N)  — retroflex nasal, before ட/T, d (and in nn clusters)
      ந (n)  — dental nasal, word-initial, before த/th, dh, p, b
      ன (n2) — alveolar nasal, default mid-word/word-final
    """
    n = len(word)
    next1 = word[pos + 1:pos + 2].lower() if pos + 1 < n else ''
    next2 = word[pos + 1:pos + 3].lower() if pos + 2 < n else ''
    prev1 = word[pos - 1:pos].lower() if pos > 0 else ''

    # Rule 1: n + g → NG (ங) — velar nasal before velar stop
    # e.g., anga → அங்க, sangu → சங்கு
    # Consume both 'n' and 'g' (2 chars) since 'ng' together = ங followed by க (k)
    # UNLESS followed by 'x', then it's an explicit pure consonant ங்.
    if next1 == 'g':
        if next2 == 'gx':
            return [('NG', 0.95, 2, None)]
        return [('NG', 0.95, 2, 'k')]

    # Rule 1b: n + k → NG (ங) — velar nasal before க
    # e.g., anka → அங்க, vanakkam → வணக்கம் (but that's an override)
    if next1 == 'k':
        return [('NG', 0.95, 1, None)]   # Consume only 'n'; 'k' becomes next consonant

    # Rule 2: n + ch → ஞ (palatal nasal) or n + j → ஞ
    # e.g., anchu → அஞ்சு, panjam → பஞ்சம்
    if next2 == 'ch' or next1 == 'j':
        return [('nj', 0.95, 1, None)]

    # Rule 3: n + th/dh → ந (dental nasal before dental stop)
    # e.g., antham → அந்தம், vandhu → வந்து
    if next2 in ('th', 'dh'):
        return [('n', 0.95, 1, None)]

    # Rule 4: n + T (uppercase, retroflex) → ண
    if pos + 1 < n and word[pos + 1] == 'T':
        return [('N', 0.95, 1, None)]

    # Rule 5: nn (double n) → AMBIGUOUS (ண்ண OR ன்ன)
    # Consume 2 characters and produce double consonant
    # e.g., kannan → கண்ணன் OR கன்னன்
    if next1 == 'n':
        return [
            ('N', 0.6, 2, 'N'),     # ண்ண — consume 'nn', produce ண + pulli + ண
            ('n2', 0.4, 2, 'n2'),   # ன்ன — consume 'nn', produce ன + pulli + ன
        ]

    # Rule 6: n + d/t (lowercase) → ண (retroflex nasal before retroflex stop)
    # e.g., andu → அண்டு, pandal → பண்டல்
    if next1 in ('d', 't') and next2 not in ('th', 'dh'):
        return [('N', 0.85, 1, None)]

    # Rule 7: Word-initial n → ந (dental nasal)
    # e.g., naan → நான், nee → நீ
    if pos == 0:
        return [('n', 0.9, 1, None)]

    # Rule 8: n + p/b → ன (alveolar before labial)
    # e.g., anbu → அன்பு, inbam → இன்பம்
    if next1 in ('p', 'b'):
        return [('n2', 0.9, 1, None)]

    # Rule 9: n + r/R/l/L → ன (alveolar before liquid)
    # e.g., nanri → நன்றி, anru → அன்று
    if next1 in ('r', 'l') or (pos + 1 < n and word[pos + 1] in ('R', 'L')):
        return [('n2', 0.9, 1, None)]

    # Rule 10: n + vowel (mid-word) → ன (alveolar)
    # e.g., manam → மனம், pani → பனி
    if next1 in _VOWEL_CHARS:
        return [('n2', 0.8, 1, None)]

    # Rule 11: n at word-end → ன் (alveolar)
    # e.g., avan → அவன், paiyan → பையன்
    if next1 == '':
        return [('n2', 0.9, 1, None)]

    # Rule 12: Default → ன (alveolar)
    return [('n2', 0.7, 1, None)]


# ──────────────────────────────────────────────
# Core: transliterate a single Tanglish word (backward-compatible)
# Returns the SINGLE best result.
# ──────────────────────────────────────────────
def transliterate_word(word: str) -> str:
    """
    Convert a single Tanglish word to Tamil Unicode.
    Returns the single best candidate (backward-compatible API).
    """
    candidates = generate_candidates(word, limit=1)
    return candidates[0] if candidates else ""


# ──────────────────────────────────────────────
# Candidate Generator: multi-output transliteration
# ──────────────────────────────────────────────
def generate_candidates(word: str, limit: int = 5) -> list:
    """
    Generate multiple Tamil candidate words for a Tanglish input.
    Uses branching at ambiguous points (n, nn) to produce all valid variants.
    """
    if not word:
        return [""]

    # 1. Word-level overrides (will be injected at the top of candidate list)
    lower = word.lower()
    override_candidates = []
    if lower in WORD_OVERRIDES:
        override_candidates = [WORD_OVERRIDES[lower]]

    # 2. Special symbols
    if word in SPECIAL_SYMBOLS:
        return [SPECIAL_SYMBOLS[word]]

    # 3. Check cache
    cached = _cache_get(word)
    if cached is not None:
        return cached[:limit]

    # 4. Parse with branching
    # Each branch: (pos, result_parts, last_was_consonant, confidence)
    initial_branch = (0, [], False, 1.0)
    active_branches = [initial_branch]
    completed = []
    n = len(word)

    MAX_BRANCHES = 20

    while active_branches:
        new_branches = []

        for (pos, result, last_was_consonant, confidence) in active_branches:
            if pos >= n:
                final_result = list(result)
                if last_was_consonant:
                    final_result.append(PULLI)
                completed.append((''.join(final_result), confidence))
                continue

            ch = word[pos]

            # Explicit Pulli support using 'x'
            if ch.lower() == 'x' and last_was_consonant:
                new_result = list(result)
                new_result.append(PULLI)
                new_branches.append((pos + 1, new_result, False, confidence))
                continue

            # Try consonant match (longest first)
            ck = _match_consonant(word, pos)

            # Context-aware 'n' handling (Smart Typing)
            if SMART_TYPING and ck == 'n':
                n_options = _resolve_n_context(word, pos)

                for resolved_ck, ctx_conf, consume_len, extra_consonant in n_options:
                    if len(new_branches) >= MAX_BRANCHES:
                        break
                    new_result = list(result)
                    if last_was_consonant:
                        new_result.append(PULLI)
                    new_result.append(CONSONANTS_MERGED[resolved_ck])

                    # Handle double consonant (nn → ண்ண or ன்ன)
                    if extra_consonant is not None:
                        new_result.append(PULLI)
                        new_result.append(CONSONANTS_MERGED[extra_consonant])

                    new_branches.append((pos + consume_len, new_result, True, confidence * ctx_conf))

                continue

            if ck:
                new_result = list(result)
                if last_was_consonant:
                    new_result.append(PULLI)
                new_result.append(CONSONANTS_MERGED[ck])
                new_branches.append((pos + len(ck), new_result, True, confidence))
                continue

            # Try vowel match
            vk = _match_vowel(word, pos)
            if vk:
                new_result = list(result)
                if last_was_consonant:
                    mark = VOWEL_MARKS.get(vk, '')
                    new_result.append(mark)
                else:
                    new_result.append(VOWELS_INDEPENDENT.get(vk, ''))
                new_branches.append((pos + len(vk), new_result, False, confidence))
                continue

            # Unrecognised character — pass through
            new_result = list(result)
            if last_was_consonant:
                new_result.append(PULLI)

            if ch in TAMIL_NUMERALS:
                new_result.append(TAMIL_NUMERALS[ch])
            else:
                new_result.append(ch)

            new_branches.append((pos + 1, new_result, False, confidence))

        active_branches = new_branches

    # Sort by confidence, deduplicate
    completed.sort(key=lambda x: x[1], reverse=True)

    seen = set()
    unique_results = []
    
    # 1. Prioritize word-level overrides if they exist
    for tamil_word in override_candidates:
        if tamil_word not in seen:
            seen.add(tamil_word)
            unique_results.append(tamil_word)

    # 2. Add phonetically generated candidates
    for tamil_word, conf in completed:
        if tamil_word not in seen:
            seen.add(tamil_word)
            unique_results.append(tamil_word)
            if len(unique_results) >= 15:  # Collect and cache up to 15 candidates
                break

    # If no completed branches (shouldn't happen), return the input as-is or override
    if not unique_results:
        unique_results = override_candidates if override_candidates else [word]

    # Cache the results
    _cache_put(word, unique_results)

    return unique_results[:limit]


# ──────────────────────────────────────────────
# Sentence-level transliteration
# ──────────────────────────────────────────────
def transliterate_sentence(text: str) -> str:
    """Transliterate a full sentence, preserving spaces & punctuation."""
    if not text:
        return ""

    result = []
    current_word = []

    for ch in text:
        if ch in PASSTHROUGH_CHARS:
            if current_word:
                result.append(transliterate_word(''.join(current_word)))
                current_word = []
            result.append(ch)
        else:
            current_word.append(ch)

    if current_word:
        result.append(transliterate_word(''.join(current_word)))

    return ''.join(result)


# ──────────────────────────────────────────────
# Test suite
# ──────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')

    test_cases = [
        # --- Word override tests ---
        ("vanakkam",          "வணக்கம்",     "Override: greeting"),
        ("amma",              "அம்மா",       "Override: mother"),
        ("naan",              "நான்",        "Override: I/me"),
        ("palli",             "பள்ளி",       "Override: school"),
        ("eppadi",            "எப்படி",      "Override: how"),
        ("irukeenga",         "இருக்கீங்க",  "Override: are you"),
        ("tamil",             "தமிழ்",       "Override: Tamil"),
        ("tamizh",            "தமிழ்",       "Override: Tamil (alt)"),
        ("nanri",             "நன்றி",       "Override: thanks"),
        ("thangam",           "தங்கம்",      "Override: gold"),
        ("anbu",              "அன்பு",       "Override: love"),
        ("nee",               "நீ",          "Override: you"),
        ("kovil",             "கோவில்",      "Override: temple"),

        # --- Engine tests with Smart Mapping ---
        ("ka",                "க",           "Engine: k+a"),
        ("ki",                "கி",          "Engine: k+i"),
        ("ku",                "கு",          "Engine: k+u"),
        ("kaa",               "கா",          "Engine: k+aa"),
        ("kee",               "கே",          "Engine: k+ee"),
        ("koo",               "கோ",          "Engine: k+oo"),
        ("cha",               "ச",           "Engine: ch+a -> ச"),
        ("zha",               "ழ",           "Engine: zh+a -> ழ"),

        # --- Context-aware n tests ---
        ("na",                "ந",           "Context-n: word-initial n -> ந"),
        ("manam",             "மனம்",        "Context-n: mid-word n+vowel -> ன"),
        ("anga",              "அங்க",        "Context-n: n+k -> ங"),
        ("antham",            "அந்தம்",       "Context-n: n+th -> ந"),

        # --- Sentence tests ---
        ("kaalai vanakkam",   "காலை வணக்கம்", "Sentence: morning greeting"),
        ("eppadi irukeenga",  "எப்படி இருக்கீங்க", "Sentence: how are you"),
        
        # --- Explicit Pulli 'x' tests ---
        ("kx",                "க்",           "Pulli: kx -> க்"),
        ("ngx",               "ங்",           "Pulli: ngx -> ங்"),
        ("cx",                "ச்",           "Pulli: cx -> ச்"),
        ("jx",                "ஜ்",           "Pulli: jx -> ஜ்"),
        ("tx",                "ட்",           "Pulli: tx -> ட்"),
        ("Tx",                "ட்",           "Pulli: Tx -> ட்"),
        ("px",                "ப்",           "Pulli: px -> ப்"),
        ("mx",                "ம்",           "Pulli: mx -> ம்"),
        ("yx",                "ய்",           "Pulli: yx -> ய்"),
        ("rx",                "ர்",           "Pulli: rx -> ர்"),
        ("lx",                "ல்",           "Pulli: lx -> ல்"),
        ("vx",                "வ்",           "Pulli: vx -> வ்"),
        ("zhx",               "ழ்",           "Pulli: zhx -> ழ்"),
        ("Lx",                "ள்",           "Pulli: Lx -> ள்"),
        ("Rx",                "ற்",           "Pulli: Rx -> ற்"),
        ("nx",                "ந்",           "Pulli: nx -> ந்"),
        ("Nx",                "ண்",           "Pulli: Nx -> ண்"),
        ("kalx",              "கல்",          "Pulli: kalx -> கல்"),
        ("solx",              "ஸொல்",         "Pulli: solx -> ஸொல்"),
        ("naaLx",             "நாள்",         "Pulli: naaLx -> நாள்"),
        ("tamizhx",           "டமிழ்",        "Pulli: tamizhx -> டமிழ்"),
        ("iLx",               "இள்",          "Pulli: iLx -> இள்"),
        ("maRx",              "மற்",          "Pulli: maRx -> மற்"),
    ]

    print("=" * 75)
    print("  AZHAGI - Hybrid Transliteration Engine Test Suite")
    print("  Multi-candidate engine with context-aware n-resolution")
    print("=" * 75)

    passed = 0
    failed = 0
    for tanglish, expected, desc in test_cases:
        if ' ' in tanglish:
            output = transliterate_sentence(tanglish)
        else:
            output = transliterate_word(tanglish)

        if output == expected:
            status = "PASS"
            passed += 1
        else:
            status = "FAIL"
            failed += 1

        line = f"  [{status}]  {tanglish:20s} -> {output:15s}"
        if output != expected:
            line += f"  (EXPECTED: {expected})"
        else:
            line += f"  | {desc}"
        print(line)

    print("=" * 75)

    # Candidate generation tests
    print("\n  CANDIDATE GENERATION TESTS:")
    print("-" * 75)
    candidate_tests = [
        "kannan",   # Should produce கண்ணன் and கன்னன்
        "annan",    # Should produce அண்ணன் and அன்னன்
        "ponnu",    # Should produce பொண்ணு and பொன்னு
        "manam",    # Should produce மனம்
        "anga",     # Should produce அங்க
    ]
    for word in candidate_tests:
        candidates = generate_candidates(word, limit=5)
        print(f"  {word:15s} -> {candidates}")

    print("=" * 75)
    print(f"  Results: {passed} passed, {failed} failed out of {len(test_cases)}")
    if failed == 0:
        print("  ALL TESTS PASSED!")
    else:
        print("  Some tests failed - review mapping rules.")
    print()

    # Interactive mode
    print("-" * 75)
    print("  INTERACTIVE MODE - Type Tanglish, see Tamil!")
    print("  Press Ctrl+C to exit.")
    print("-" * 75)
    print()
    try:
        while True:
            text = input("  Tanglish > ")
            tamil = transliterate_sentence(text)
            candidates = generate_candidates(text, limit=5)
            print(f"  Tamil    > {tamil}")
            if len(candidates) > 1:
                print(f"  Candidates: {candidates}")
            print()
    except (KeyboardInterrupt, EOFError):
        print("\n  Goodbye!")
