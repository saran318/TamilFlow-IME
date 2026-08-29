"""
generate_dictionary.py — Downloads and curates a Tamil word dictionary.
Run once to create assets/tamil_dictionary.txt.
"""

import os
import sys
import urllib.request

# Source: vigneshwaran-chandrasekaran/tamil-language-words-list (MIT License)
RAW_URL = "https://raw.githubusercontent.com/vigneshwaran-chandrasekaran/tamil-language-words-list/master/tamilwords.txt"
OUTPUT_PATH = os.path.join("assets", "tamil_dictionary.txt")
TARGET_WORDS = 80000  # We want ~80K most common words — good coverage, small file


def is_pure_tamil(word: str) -> bool:
    """Check if a word contains only Tamil Unicode characters (U+0B80–U+0BFF)."""
    for ch in word:
        if not ('\u0B80' <= ch <= '\u0BFF'):
            return False
    return len(word) >= 2  # Skip single-character 'words'


def download_and_curate():
    os.makedirs("assets", exist_ok=True)
    print(f"[Dict] Downloading Tamil word list from GitHub...", flush=True)
    print(f"[Dict] Target: {TARGET_WORDS} words", flush=True)

    words = set()
    try:
        req = urllib.request.Request(RAW_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            buffer = b""
            chunk_size = 1024 * 64  # 64KB chunks
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                buffer += chunk
                # Process complete lines
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    word = line.decode("utf-8", errors="ignore").strip()
                    if word and is_pure_tamil(word):
                        words.add(word)

                if len(words) >= TARGET_WORDS:
                    print(f"[Dict] Reached {len(words)} words, stopping download.", flush=True)
                    break

                if len(words) % 10000 == 0 and len(words) > 0:
                    print(f"[Dict] Progress: {len(words)} words collected...", flush=True)

    except Exception as e:
        print(f"[Dict] Download error: {e}", flush=True)
        if not words:
            print("[Dict] Falling back to built-in word list.", flush=True)
            _write_builtin_fallback()
            return

    # Also add built-in common words
    words.update(_get_builtin_words())

    # Sort and write
    sorted_words = sorted(words)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for w in sorted_words:
            f.write(w + "\n")

    size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    print(f"[Dict] Dictionary created: {OUTPUT_PATH}", flush=True)
    print(f"[Dict] Total words: {len(sorted_words)}, Size: {size_kb:.1f} KB", flush=True)


def _get_builtin_words():
    """Core Tamil words that must always be in the dictionary."""
    return {
        # Greetings
        'வணக்கம்', 'நன்றி', 'வாங்க',
        # Pronouns
        'நான்', 'நீ', 'நீங்க', 'நாங்க', 'அவன்', 'அவள்', 'அவங்க',
        'அது', 'இது', 'என்ன', 'எந்த', 'எங்கள்', 'உங்கள்', 'நாம்', 'நமது',
        # Family
        'அம்மா', 'அப்பா', 'அண்ணா', 'அக்கா', 'தம்பி', 'தங்கை', 'தங்கச்சி',
        'மாமா', 'மாமி', 'அத்தை', 'சித்தப்பா', 'சித்தி', 'பெரியப்பா', 'பெரியம்மா',
        # Common words
        'தங்கம்', 'அன்பு', 'காதல்', 'தமிழ்', 'பணம்', 'மனம்', 'பயம்',
        'வீடு', 'பள்ளி', 'கல்லூரி', 'வேலை', 'தொழில்', 'மனிதன்', 'உலகம்',
        'வாழ்க்கை', 'இன்பம்', 'துன்பம்', 'நல்லது', 'கெட்டது', 'பெரிய',
        'சிறிய', 'புதிய', 'பழைய',
        # Phrases
        'எப்படி', 'இருக்கீங்க', 'இருக்கேன்', 'இருக்கு', 'தெரியும்',
        'தெரியாது', 'வேண்டாம்', 'வேண்டும்', 'முடியும்', 'முடியாது',
        'சொல்லுங்கள்', 'வாருங்கள்', 'பாருங்கள்',
        # Verbs
        'வா', 'போ', 'சொல்லு', 'பாரு', 'படிக்க', 'சாப்பிடு',
        'சாப்பிடுங்கள்', 'எழுது',
        # Places / Cultural
        'கோவில்', 'பூஜா', 'தீபம்', 'பண்டிகை', 'திருவிழா',
        # Time
        'காலை', 'மாலை', 'இரவு', 'பகல்', 'இன்று', 'நாளை', 'நேற்று',
        # Numbers
        'ஒன்று', 'இரண்டு', 'மூன்று', 'நான்கு', 'ஐந்து',
        'ஆறு', 'ஏழு', 'எட்டு', 'ஒன்பது', 'பத்து',
        'நூறு', 'ஆயிரம்', 'லட்சம்', 'கோடி',
        # Body
        'கண்', 'காது', 'மூக்கு', 'வாய்', 'கை', 'கால்', 'தலை',
        # Nature
        'மலை', 'ஆறு', 'கடல்', 'வானம்', 'நிலம்', 'மழை', 'காற்று',
        'சூரியன்', 'சந்திரன்', 'நட்சத்திரம்',
        # Food
        'சோறு', 'தண்ணீர்', 'பால்', 'கறி', 'மீன்', 'காய்கறி', 'பழம்',
        # Colors
        'சிவப்பு', 'நீலம்', 'பச்சை', 'மஞ்சள்', 'வெள்ளை', 'கருப்பு',
        # Special
        'ஸ்ரீ', 'ஓம்',
        # Common verbs / particles
        'இருக்கிறது', 'செய்கிறேன்', 'போகிறேன்', 'வருகிறேன்',
        'சொல்கிறேன்', 'பார்க்கிறேன்', 'கேட்கிறேன்',
        'செய்தேன்', 'போனேன்', 'வந்தேன்', 'சொன்னேன்',
        'செய்வேன்', 'போவேன்', 'வருவேன்',
        'ஆமா', 'இல்லை', 'ஆம்', 'இல்ல',
        'போதும்', 'சரி', 'நல்ல', 'கெட்ட',
        # Additional everyday words
        'பேருந்து', 'ரயில்', 'நகரம்', 'கிராமம்', 'தெரு',
        'கடை', 'மருத்துவமனை', 'பள்ளிக்கூடம்', 'அலுவலகம்',
        'வேலைக்காரன்', 'ஆசிரியர்', 'மாணவன்', 'மாணவி',
        'நண்பன்', 'நண்பி', 'குடும்பம்', 'சமுதாயம்',
        'அரசு', 'நாடு', 'மாநிலம்', 'மாவட்டம்',
    }


def _write_builtin_fallback():
    """If download fails, write just the built-in words."""
    words = sorted(_get_builtin_words())
    os.makedirs("assets", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for w in words:
            f.write(w + "\n")
    print(f"[Dict] Fallback dictionary written: {len(words)} words", flush=True)


if __name__ == "__main__":
    download_and_curate()
