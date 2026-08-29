import os
import sqlite3
import time
import threading
import queue
import config_manager
import json
from languages.tamil import rules as tamil_rules
from languages.hindi import rules as hindi_rules
from languages.tamil.mapping import WORD_OVERRIDES as tamil_overrides

def _get_hindi_overrides():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    overrides_path = os.path.join(base_dir, "languages", "hindi", "overrides.json")
    try:
        with open(overrides_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

DB_FILE_NAME = "typing_memory.db"

# In-memory cache for ultra-fast, non-blocking suggestions querying.
# Format: { tanglish_word: { tamil_word: { "frequency": count, "last_used": timestamp } } }
_memory_cache = {}

# Persistent thread-safe queue for database writes
_db_queue = queue.Queue()

def _db_worker_loop():
    """Single persistent background thread for writing to SQLite without creating thread overhead."""
    while True:
        item = _db_queue.get()
        if item is None:
            break
        tanglish, tamil, timestamp = item
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO typing_memory (tanglish, tamil, frequency, last_used)
                VALUES (?, ?, 1, ?)
                ON CONFLICT(tanglish, tamil) 
                DO UPDATE SET frequency = frequency + 1, last_used = ?
            """, (tanglish, tamil, timestamp, timestamp))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[TypingMemory] Error persisting learned word: {e}", flush=True)

# Start persistent worker thread on module load
_db_worker = threading.Thread(target=_db_worker_loop, daemon=True, name="TypingMemoryDBWorker")
_db_worker.start()

def get_db_connection():
    db_path = config_manager.get_file_path(DB_FILE_NAME)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def load_cache():
    """Load all typing memory records from SQLite into the in-memory cache."""
    global _memory_cache
    new_cache = {}
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT tanglish, tamil, frequency, last_used FROM typing_memory")
        rows = cursor.fetchall()
        conn.close()
        
        for row in rows:
            tang = row["tanglish"].lower()
            tam = row["tamil"]
            freq = row["frequency"]
            lu = row["last_used"]
            
            if tang not in new_cache:
                new_cache[tang] = {}
            new_cache[tang][tam] = {"frequency": freq, "last_used": lu}
            
        _memory_cache = new_cache
        print(f"[TypingMemory] Loaded {len(_memory_cache)} cached word patterns from database.", flush=True)
    except Exception as e:
        print(f"[TypingMemory] Error loading cache: {e}", flush=True)

def init_database():
    """Create typing memory tables and pre-populate with default overrides if empty."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create main table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS typing_memory (
            tanglish TEXT NOT NULL,
            tamil TEXT NOT NULL,
            frequency INTEGER DEFAULT 1,
            last_used REAL,
            PRIMARY KEY (tanglish, tamil)
        )
    """)
    
    # Schema migration: add prev_word column if it doesn't exist
    try:
        cursor.execute("ALTER TABLE typing_memory ADD COLUMN prev_word TEXT DEFAULT ''")
        print("[TypingMemory] Schema migration: added prev_word column.", flush=True)
    except Exception:
        pass  # Column already exists
    
    # Create indexes for fast lookups
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tanglish ON typing_memory(tanglish)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_frequency ON typing_memory(tanglish, frequency DESC)")
    
    # Check if empty
    cursor.execute("SELECT COUNT(*) as cnt FROM typing_memory")
    row = cursor.fetchone()
    
    if row["cnt"] == 0:
        print("[TypingMemory] Database is empty. Bootstrapping with default word overrides...", flush=True)
        now = time.time()
        # Bootstrap using Tamil WORD_OVERRIDES
        bootstrap_data = []
        for eng, tam in tamil_overrides.items():
            bootstrap_data.append((eng.lower(), tam, 2, now))
            
        # Bootstrap using Hindi overrides
        for eng, hin in _get_hindi_overrides().items():
            bootstrap_data.append((eng.lower(), hin, 2, now))
            
        cursor.executemany("""
            INSERT OR IGNORE INTO typing_memory (tanglish, tamil, frequency, last_used)
            VALUES (?, ?, ?, ?)
        """, bootstrap_data)
        conn.commit()
        
    conn.close()
    
    # Load into memory cache
    load_cache()

def learn_word(tanglish: str, tamil: str):
    """Record that the user selected/committed a specific Tamil word for a Tanglish input (async).
    Also learns partial prefixes so suggestions work during mid-typing."""
    if not tanglish or not tamil:
        return
        
    tanglish = tanglish.strip().lower()
    tamil = tamil.strip()
    now = time.time()
    
    # 1. Update in-memory cache instantly (zero thread-blocking)
    if tanglish not in _memory_cache:
        _memory_cache[tanglish] = {}
        
    if tamil not in _memory_cache[tanglish]:
        _memory_cache[tanglish][tamil] = {"frequency": 1, "last_used": now}
    else:
        _memory_cache[tanglish][tamil]["frequency"] += 1
        _memory_cache[tanglish][tamil]["last_used"] = now
        
    # 2. Queue for database persist asynchronously without creating new threads
    _db_queue.put((tanglish, tamil, now))


def get_candidates_for(tanglish: str) -> list:
    """
    Get all Tamil words the user has ever selected for this exact Tanglish input,
    sorted by frequency (most used first).
    
    Returns list of (tamil_word, frequency) tuples.
    Uses in-memory cache for zero-latency lookups.
    """
    if not tanglish:
        return []
    
    tanglish = tanglish.strip().lower()
    
    if tanglish not in _memory_cache:
        return []
    
    tamil_dict = _memory_cache[tanglish]
    # Sort by frequency descending, then by last_used descending
    items = [
        (tamil, stats["frequency"])
        for tamil, stats in tamil_dict.items()
    ]
    items.sort(key=lambda x: x[1], reverse=True)
    return items

def get_word_suggestions(buffer: str, language: str = 'Tamil', limit: int = 4) -> list[str]:
    """
    Get word suggestions for the current Tanglish buffer from the in-memory cache.
    Extremely fast, prevents system unhooking due to I/O latency.
    """
    if not buffer:
        return []
        
    buffer = buffer.strip().lower()
    if language.lower() == 'hindi':
        default_trans = hindi_rules.transliterate_word(buffer)
    else:
        default_trans = tamil_rules.transliterate_word(buffer)
    
    suggestions = []
    
    # 1. Scan memory cache for prefix matches (startswith buffer)
    prefix_matches = []
    for tang, tamil_dict in _memory_cache.items():
        if tang.startswith(buffer):
            for tamil, stats in tamil_dict.items():
                prefix_matches.append({
                    "tamil": tamil,
                    "tanglish": tang,
                    "frequency": stats["frequency"],
                    "last_used": stats["last_used"]
                })
                
    # Sort matches by frequency DESC, then last_used DESC
    prefix_matches.sort(key=lambda x: (x["frequency"], x["last_used"]), reverse=True)
    
    # Check if there is an exact match in the cache
    exact_match = None
    for match in prefix_matches:
        if match["tanglish"] == buffer:
            exact_match = match["tamil"]
            break
            
    # 2. Arrange suggestions:
    # Exact match from memory goes first.
    if exact_match:
        suggestions.append(exact_match)
        
    if default_trans not in suggestions:
        suggestions.append(default_trans)
        
    # Append the rest of the matching prefix options
    for match in prefix_matches:
        tam = match["tamil"]
        if tam not in suggestions:
            suggestions.append(tam)
            
    # Return limited unique suggestions
    return suggestions[:limit]

def clear_history():
    """Clear all typing memory history, empty cache, and re-initialize with defaults."""
    global _memory_cache
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS typing_memory")
        conn.commit()
        conn.close()
        
        # Reset cache
        _memory_cache = {}
        
        # Re-initialize database (which boots cache)
        init_database()
        print("[TypingMemory] Typing memory and in-memory cache cleared successfully.", flush=True)
        return True
    except Exception as e:
        print(f"[TypingMemory] Error clearing history: {e}", flush=True)
        return False
