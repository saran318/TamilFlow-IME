import os
from functools import lru_cache
from spylls.hunspell import Dictionary
import config_manager

_ta_dictionary = None
_hi_dictionary = None
_user_dictionary = set()
_loaded = False

def _get_asset_path(filename: str) -> str:
    """Resolve path to dictionary assets."""
    local_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", filename)
    return local_path

def load_dictionary():
    """Load Hunspell dictionaries and user dictionary into memory."""
    global _ta_dictionary, _hi_dictionary, _user_dictionary, _loaded
    if _loaded:
        return

    # Load User Dictionary
    user_dict_path = config_manager.get_file_path("user_dictionary.txt")
    if os.path.exists(user_dict_path):
        try:
            with open(user_dict_path, "r", encoding="utf-8") as f:
                for line in f:
                    word = line.strip()
                    if word:
                        _user_dictionary.add(word)
        except Exception as e:
            print(f"[SpellCheck] Error loading user dictionary: {e}")

    # Load Tamil Dictionary
    ta_path = _get_asset_path("ta_IN")
    try:
        if os.path.exists(ta_path + ".dic") and os.path.exists(ta_path + ".aff"):
            _ta_dictionary = Dictionary.from_files(ta_path)
            print("[SpellCheck] Loaded Tamil Hunspell dictionary.")
        else:
            print(f"[SpellCheck] Warning: Tamil dictionary not found at {ta_path}")
    except Exception as e:
        print(f"[SpellCheck] Error loading Tamil dictionary: {e}")

    # Load Hindi Dictionary
    hi_path = _get_asset_path("hi_IN")
    try:
        if os.path.exists(hi_path + ".dic") and os.path.exists(hi_path + ".aff"):
            _hi_dictionary = Dictionary.from_files(hi_path)
            print("[SpellCheck] Loaded Hindi Hunspell dictionary.")
        else:
            print(f"[SpellCheck] Warning: Hindi dictionary not found at {hi_path}")
    except Exception as e:
        print(f"[SpellCheck] Error loading Hindi dictionary: {e}")

    _loaded = True

@lru_cache(maxsize=1024)
def is_valid_tamil(word: str) -> bool:
    """Check if a Tamil word is valid according to Hunspell."""
    if not _loaded:
        load_dictionary()
    
    word = word.strip()
    if len(word) <= 1:
        return True
    
    if word in _user_dictionary:
        return True
        
    if _ta_dictionary:
        try:
            return _ta_dictionary.lookup(word)
        except Exception:
            return False
    return True # Graceful fallback

@lru_cache(maxsize=1024)
def is_valid_hindi(word: str) -> bool:
    """Check if a Hindi word is valid according to Hunspell."""
    if not _loaded:
        load_dictionary()
        
    word = word.strip()
    if len(word) <= 1:
        return True
        
    if word in _user_dictionary:
        return True
        
    if _hi_dictionary:
        try:
            return _hi_dictionary.lookup(word)
        except Exception:
            return False
    return True # Graceful fallback

def is_in_dictionary(word: str) -> bool:
    """For candidate ranker (assumes Tamil)."""
    return is_valid_tamil(word)

def get_frequency_rank(word: str) -> int:
    """Mock frequency rank for candidate ranker since Hunspell doesn't provide this."""
    return 0 if is_in_dictionary(word) else 999999

def add_words_to_dictionary(words: list, persist: bool = False):
    """Add words to custom user dictionary. If persist=True, saves to disk."""
    global _user_dictionary
    if not _loaded:
        load_dictionary()
        
    _user_dictionary.update(words)
    
    # Invalidate cache
    is_valid_tamil.cache_clear()
    is_valid_hindi.cache_clear()
    
    if persist:
        # Save to file
        user_dict_path = config_manager.get_file_path("user_dictionary.txt")
        try:
            with open(user_dict_path, "w", encoding="utf-8") as f:
                for word in _user_dictionary:
                    f.write(f"{word}\n")
        except Exception as e:
            print(f"[SpellCheck] Error saving user dictionary: {e}")

def get_corrections(word: str, limit: int = 3, lang: str = 'Tamil') -> list:
    """Get spelling suggestions from Hunspell."""
    if not _loaded:
        load_dictionary()
        
    dictionary = _ta_dictionary if lang == 'Tamil' else _hi_dictionary
    if not dictionary or not word:
        return []
        
    try:
        suggestions = list(dictionary.suggest(word))
        return suggestions[:limit]
    except Exception:
        return []

def get_dictionary_size() -> int:
    return len(_user_dictionary) # Hunspell doesn't expose easy full count
