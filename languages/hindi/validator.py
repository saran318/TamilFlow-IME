import os
import json
from . import rules

# Global caches
_overrides = {}
_dictionary = set()
_dictionary_prefixes = {}

def initialize():
    """Load dictionary and overrides for Hindi."""
    global _overrides, _dictionary, _dictionary_prefixes
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Load overrides
    overrides_path = os.path.join(base_dir, "overrides.json")
    if os.path.exists(overrides_path):
        with open(overrides_path, "r", encoding="utf-8") as f:
            _overrides = json.load(f)
            
    # Load dictionary
    dict_path = os.path.join(base_dir, "dictionary.txt")
    if os.path.exists(dict_path):
        with open(dict_path, "r", encoding="utf-8") as f:
            for line in f:
                word = line.strip()
                if word:
                    _dictionary.add(word)
                    # Simple prefix hash for fast lookup
                    prefix = word[:2]
                    if prefix not in _dictionary_prefixes:
                        _dictionary_prefixes[prefix] = []
                    _dictionary_prefixes[prefix].append(word)

def get_candidates(tanglish_word: str) -> list[str]:
    """
    Returns a ranked list of Hindi candidates.
    Ranking Priority:
    1. Exact Overrides Match
    2. Valid Dictionary Phonetic Matches (using generated candidates)
    3. Remaining Phonetic Candidates
    4. Dictionary fallbacks based on prefix matching
    """
    tanglish_word = tanglish_word.lower()
    candidates = []
    
    # 1. Exact Overrides
    if tanglish_word in _overrides and _overrides[tanglish_word] not in candidates:
        candidates.append(_overrides[tanglish_word])
        
    # Generate all possible phonetic candidates via branching (handles aa vs a ambiguity)
    phonetic_list = rules.smart_transliterate(tanglish_word)
    
    # 2. Phonetic Transliterations that are valid Dictionary words
    for phonetic in phonetic_list:
        if (phonetic in _dictionary or phonetic in _overrides.values()) and phonetic not in candidates:
            candidates.append(phonetic)
            
    # 3. Remaining Phonetic Transliterations (greedily matched first)
    for phonetic in phonetic_list:
        if phonetic not in candidates:
            candidates.append(phonetic)
            
    # 4. Dictionary Alternatives
    if phonetic_list:
        # Use the first greedy phonetic match to find alternatives
        first_phonetic = phonetic_list[0]
        if first_phonetic not in _dictionary:
            prefix = first_phonetic[:2]
            if prefix in _dictionary_prefixes:
                for dict_word in _dictionary_prefixes[prefix]:
                    if abs(len(dict_word) - len(first_phonetic)) <= 2 and dict_word not in candidates:
                        candidates.append(dict_word)
                        if len(candidates) >= 5:
                            break
                            
    return candidates
