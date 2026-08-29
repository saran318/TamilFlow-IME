"""
custom_key_mapping_manager.py — Plugin layer for Custom Key Mappings.

Architecture:
  - Completely standalone. Does NOT touch any language module.
  - Sits above the transliteration engines as a pre-check interceptor.
  - O(1) lookup via plain Python dict.
  - Thread-safe: all mutations go through a threading.Lock.
  - Persistent storage in custom_key_mappings.json (user's working directory).
"""

import json
import os
import threading
from typing import Optional

def _get_storage_path() -> str:
    import sys
    if getattr(sys, 'frozen', False):
        app_data = os.path.join(
            os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
            "TamilTransliterator"
        )
        os.makedirs(app_data, exist_ok=True)
        return os.path.join(app_data, "custom_key_mappings.json")
    else:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_key_mappings.json")

# In-memory cache {language_lower: {key: output}}
_cache: dict[str, dict[str, str]] = {
    "tamil": {},
    "hindi": {},
}
_lock = threading.Lock()

def load_mappings():
    """Load mappings from JSON into memory cache. Called once at startup."""
    path = _get_storage_path()
    if not os.path.exists(path):
        _save_to_disk({"tamil": {}, "hindi": {}})
        return
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        with _lock:
            _cache['tamil'] = {str(k): str(v) for k, v in data.get('tamil', {}).items()}
            _cache['hindi'] = {str(k): str(v) for k, v in data.get('hindi', {}).items()}
        print(f"  [CustomMappings] Loaded {len(_cache['tamil'])} Tamil + {len(_cache['hindi'])} Hindi custom mappings.", flush=True)
    except Exception as e:
        print(f"  [CustomMappings] Warning: could not load mappings: {e}", flush=True)

def _save_to_disk(data):
    path = _get_storage_path()
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"  [CustomMappings] Warning: could not save mappings: {e}", flush=True)

def save_mappings():
    """Persist current in-memory cache to disk."""
    with _lock:
        data = {
            "tamil": dict(_cache["tamil"]),
            "hindi": dict(_cache["hindi"])
        }
    _save_to_disk(data)

def lookup(language: str, key: str) -> Optional[str]:
    """
    Check if there is a custom mapping for this key in this language.
    Returns the mapped output string, or None if no match.
    This is O(1) dict lookup and is safe to call from any thread.
    """
    lang = language.lower()
    if lang not in _cache:
        return None
    return _cache[lang].get(key)

def add_mapping(language: str, key: str, output: str):
    """
    Add a new mapping. Returns (success, error_message).
    Rejects: empty key, empty output, duplicate key.
    """
    lang = language.lower()
    key = key.strip()
    output = output.strip()
    if not key:
        return (False, 'Input key cannot be empty.')
    if not output:
        return (False, 'Output text cannot be empty.')
    if lang not in _cache:
        return (False, f'Unknown language: {language}')
    with _lock:
        if key in _cache[lang]:
            return (False, f"Key '{key}' already exists for {language}. Use Edit to modify it.")
        _cache[lang][key] = output
    save_mappings()
    return (True, '')

def update_mapping(language: str, old_key: str, new_key: str, output: str):
    """Edit an existing mapping."""
    lang = language.lower()
    new_key = new_key.strip()
    output = output.strip()
    if not new_key:
        return (False, 'Input key cannot be empty.')
    if not output:
        return (False, 'Output text cannot be empty.')
    if lang not in _cache:
        return (False, f'Unknown language: {language}')
    with _lock:
        if old_key not in _cache[lang]:
            return (False, f"Key '{old_key}' not found.")
        if new_key != old_key and new_key in _cache[lang]:
            return (False, f"Key '{new_key}' already exists.")
        
        # Delete old key and store under new key
        if old_key in _cache[lang]:
            del _cache[lang][old_key]
        _cache[lang][new_key] = output
    save_mappings()
    return (True, '')

def delete_mapping(language: str, key: str) -> bool:
    lang = language.lower()
    with _lock:
        if key in _cache.get(lang, {}):
            del _cache[lang][key]
            save_mappings()
            return True
    return False

def get_all_mappings():
    """Return all mappings as a flat list of dicts for UI display."""
    rows = []
    with _lock:
        for lang, entries in _cache.items():
            for key, output in entries.items():
                rows.append({
                    "language": lang.capitalize(),
                    "key": key,
                    "output": output
                })
    return rows

def get_mappings_for_language(language: str) -> dict[str, str]:
    """Return a copy of the mappings dict for a given language."""
    lang = language.lower()
    with _lock:
        return dict(_cache.get(lang, {}))

def export_to_file(filepath: str):
    """Export all mappings to a JSON file chosen by the user."""
    try:
        with _lock:
            data = {
                "tamil": dict(_cache["tamil"]),
                "hindi": dict(_cache["hindi"])
            }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        total = len(data["tamil"]) + len(data["hindi"])
        return (True, f"Exported {total} mappings.")
    except Exception as e:
        return (False, f"Export failed: {e}")

def import_from_file(filepath: str, overwrite: bool = False):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        return (False, f"Invalid JSON file: {e}", 0)
    
    if not isinstance(data, dict):
        return (False, 'Invalid format: root must be a JSON object.', 0)
    
    imported = 0
    skipped = 0
    with _lock:
        for lang in ('tamil', 'hindi'):
            section = data.get(lang, {})
            if not isinstance(section, dict):
                continue
            for k, v in section.items():
                k = str(k).strip()
                v = str(v).strip()
                if not k or not v:
                    continue
                if k in _cache[lang] and not overwrite:
                    skipped += 1
                    continue
                _cache[lang][k] = v
                imported += 1
    save_mappings()
    msg = f"Imported {imported} mappings."
    if skipped:
        msg += f" Skipped {skipped} existing keys (overwrite=False)."
    return (True, msg, imported)