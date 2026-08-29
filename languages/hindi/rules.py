import re
from .mapping import VOWELS, VOWEL_SIGNS, CONSONANTS, CONJUNCTS, HALANT, WORD_OVERRIDES

def _sorted_keys(mapping: dict) -> list:
    return sorted(mapping.keys(), key=len, reverse=True)

_CONJUNCT_KEYS = _sorted_keys(CONJUNCTS)
_CONSONANT_KEYS = _sorted_keys(CONSONANTS)
_VOWEL_KEYS = _sorted_keys(VOWELS)

def transliterate_candidates(word: str) -> list[str]:
    """
    Transliterate an English word to Hindi using greedy matching,
    Matras, and Halant logic, generating candidate branches for ambiguous short vowels.
    """
    if not word:
        return []
        
    if word.lower() in WORD_OVERRIDES:
        return [WORD_OVERRIDES[word.lower()]]
        
    results = []
    
    def backtrack(idx, current_str):
        # Prevent combinatorial explosion, cap results
        if len(results) > 32:
            return
            
        if idx == len(word):
            if current_str not in results:
                results.append(current_str)
            return
            
        # 1. Check Conjuncts — treated exactly like consonants so matras attach correctly.
        #    After generating the conjunct base (e.g. त्र, क्ष), look ahead for a vowel
        #    and attach the matra form. Never append a standalone independent vowel.
        conj_match = None
        for k in _CONJUNCT_KEYS:
            if word[idx:].startswith(k) or word[idx:].lower().startswith(k):
                if word[idx:idx+len(k)] == k or (k.islower() and word[idx:idx+len(k)].lower() == k):
                    conj_match = k
                    break

        if conj_match:
            conj_char = CONJUNCTS[conj_match]
            next_idx = idx + len(conj_match)

            # Look ahead for a vowel and attach matra (same pipeline as consonants)
            v_match = None
            if next_idx < len(word):
                for vk in _VOWEL_KEYS:
                    if word[next_idx:].startswith(vk) or word[next_idx:].lower().startswith(vk):
                        if word[next_idx:next_idx+len(vk)] == vk or (vk.islower() and word[next_idx:next_idx+len(vk)].lower() == vk):
                            v_match = vk
                            break

            if v_match:
                matra = VOWEL_SIGNS[v_match]
                is_word_final = (next_idx + len(v_match) == len(word))
                if is_word_final and v_match.lower() == 'a':
                    # Context-aware word-final 'a' after conjunct:
                    # - If there is NO preceding output (conjunct IS the word, e.g. 'tra', 'ksha'),
                    #   drop the schwa (primary: bare conjunct).
                    # - If there IS preceding context (e.g. 'shiksha'), expand to ā (primary).
                    if current_str:
                        backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['aa'])
                        backtrack(next_idx + len(v_match), current_str + conj_char)
                    else:
                        backtrack(next_idx + len(v_match), current_str + conj_char)
                        backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['aa'])
                elif is_word_final and v_match.lower() == 'i':
                    backtrack(next_idx + len(v_match), current_str + conj_char + matra)
                    backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['ii'])
                elif is_word_final and v_match.lower() == 'u':
                    backtrack(next_idx + len(v_match), current_str + conj_char + matra)
                    backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['uu'])
                else:
                    backtrack(next_idx + len(v_match), current_str + conj_char + matra)
                    # Branch for ambiguous short vowels -> also try long form
                    if v_match.lower() == 'a':
                        backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['aa'])
                    elif v_match.lower() == 'i':
                        backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['ii'])
                    elif v_match.lower() == 'u':
                        backtrack(next_idx + len(v_match), current_str + conj_char + VOWEL_SIGNS['uu'])
            else:
                # No following vowel — conjunct stands alone (halant already embedded)
                if next_idx < len(word):
                    is_next_cons = False
                    for ck in _CONSONANT_KEYS + _CONJUNCT_KEYS:
                        if word[next_idx:].startswith(ck) or word[next_idx:].lower().startswith(ck):
                            is_next_cons = True
                            break
                    if is_next_cons:
                        backtrack(next_idx, current_str + conj_char + HALANT)
                    else:
                        backtrack(next_idx, current_str + conj_char)
                else:
                    backtrack(next_idx, current_str + conj_char)
            return
            
        # 2. Check Vowels (Independent)
        vowel_match = None
        for k in _VOWEL_KEYS:
            if word[idx:].startswith(k) or word[idx:].lower().startswith(k):
                if word[idx:idx+len(k)] == k or (k.islower() and word[idx:idx+len(k)].lower() == k):
                    vowel_match = k
                    break
                    
        if vowel_match:
            # Exact Match
            backtrack(idx + len(vowel_match), current_str + VOWELS[vowel_match])
            
            # Branch for short vowels -> long vowels
            if vowel_match.lower() == 'a':
                backtrack(idx + len(vowel_match), current_str + VOWELS['aa'])
            elif vowel_match.lower() == 'i':
                backtrack(idx + len(vowel_match), current_str + VOWELS['ii'])
            elif vowel_match.lower() == 'u':
                backtrack(idx + len(vowel_match), current_str + VOWELS['uu'])
            return
            
        # 3. Check Consonants
        cons_match = None
        for k in _CONSONANT_KEYS:
            if word[idx:].startswith(k) or word[idx:].lower().startswith(k):
                if word[idx:idx+len(k)] == k or (k.islower() and word[idx:idx+len(k)].lower() == k):
                    cons_match = k
                    break
                    
        if cons_match:
            cons_char = CONSONANTS[cons_match]
            next_idx = idx + len(cons_match)
            
            v_match = None
            if next_idx < len(word):
                for vk in _VOWEL_KEYS:
                    if word[next_idx:].startswith(vk) or word[next_idx:].lower().startswith(vk):
                        if word[next_idx:next_idx+len(vk)] == vk or (vk.islower() and word[next_idx:next_idx+len(vk)].lower() == vk):
                            v_match = vk
                            break
                            
            if v_match:
                matra = VOWEL_SIGNS[v_match]
                is_word_final = (next_idx + len(v_match) == len(word))
                if is_word_final and v_match.lower() == 'a':
                    # Word-final 'a': emit ā (long a) as primary candidate,
                    # then bare (schwa deleted) as secondary.
                    backtrack(next_idx + len(v_match), current_str + cons_char + VOWEL_SIGNS['aa'])
                    backtrack(next_idx + len(v_match), current_str + cons_char + matra)
                elif is_word_final and v_match.lower() == 'i':
                    # Word-final 'i': long ī is primary (e.g. paani → पानी)
                    backtrack(next_idx + len(v_match), current_str + cons_char + VOWEL_SIGNS['ii'])
                    backtrack(next_idx + len(v_match), current_str + cons_char + matra)
                elif is_word_final and v_match.lower() == 'u':
                    # Word-final 'u': long ū is primary
                    backtrack(next_idx + len(v_match), current_str + cons_char + VOWEL_SIGNS['uu'])
                    backtrack(next_idx + len(v_match), current_str + cons_char + matra)
                else:
                    backtrack(next_idx + len(v_match), current_str + cons_char + matra)
                    # Branch for Matra
                    if v_match.lower() == 'a':
                        backtrack(next_idx + len(v_match), current_str + cons_char + VOWEL_SIGNS['aa'])
                    elif v_match.lower() == 'i':
                        backtrack(next_idx + len(v_match), current_str + cons_char + VOWEL_SIGNS['ii'])
                    elif v_match.lower() == 'u':
                        backtrack(next_idx + len(v_match), current_str + cons_char + VOWEL_SIGNS['uu'])
            else:
                if next_idx < len(word):
                    is_next_cons = False
                    for ck in _CONSONANT_KEYS + _CONJUNCT_KEYS:
                        if word[next_idx:].startswith(ck) or word[next_idx:].lower().startswith(ck):
                            is_next_cons = True
                            break
                    if is_next_cons:
                        backtrack(next_idx, current_str + cons_char + HALANT)
                    else:
                        backtrack(next_idx, current_str + cons_char)
                else:
                    backtrack(next_idx, current_str + cons_char)
            return
            
        # 4. Fallback
        backtrack(idx + 1, current_str + word[idx])
        
    backtrack(0, "")
    return results

def transliterate_word(word: str) -> str:
    """Fallback backwards-compatible transliteration, returning the first/greedy match."""
    candidates = transliterate_candidates(word)
    return candidates[0] if candidates else ""

def smart_transliterate(tanglish_word: str) -> list[str]:
    """Wrapper that returns multiple phonetic candidates."""
    return transliterate_candidates(tanglish_word)
