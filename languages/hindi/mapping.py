# languages/hindi/mapping.py

VOWELS = {
    'a': 'अ',
    'aa': 'आ', 'A': 'आ',
    'i': 'इ',
    'ii': 'ई', 'ee': 'ई', 'I': 'ई',
    'u': 'उ',
    'uu': 'ऊ', 'oo': 'ऊ', 'U': 'ऊ',
    'e': 'ए', 'ae': 'ए', 'E': 'ए',
    'ai': 'ऐ',
    'o': 'ओ', 'oa': 'ओ', 'O': 'ओ',
    'au': 'औ', 'ou': 'औ', 'ow': 'औ'
}

VOWEL_SIGNS = {
    'a': '',      # Inherent vowel, no sign
    'aa': 'ा', 'A': 'ा',
    'i': 'ि',
    'ii': 'ी', 'ee': 'ी', 'I': 'ी',
    'u': 'ु',
    'uu': 'ू', 'oo': 'ू', 'U': 'ू',
    'e': 'े', 'ae': 'े', 'E': 'े',
    'ai': 'ै',
    'o': 'ो', 'oa': 'ो', 'O': 'ो',
    'au': 'ौ', 'ou': 'ौ', 'ow': 'ौ'
}

CONSONANTS = {
    'k': 'क',
    'kh': 'ख', 'K': 'ख',
    'g': 'ग',
    'gh': 'घ', 'G': 'घ',
    'c': 'च', 'ch': 'च',
    'chh': 'छ', 'C': 'छ',
    'j': 'ज',
    'jh': 'झ', 'J': 'झ',
    'T': 'ट',
    'Th': 'ठ',
    'D': 'ड',
    'Dh': 'ढ',
    'N': 'ण',
    't': 'त',
    'th': 'थ',
    'd': 'द',
    'dh': 'ध',
    'n': 'न',
    'p': 'प',
    'ph': 'फ', 'P': 'फ', 'f': 'फ', 'F': 'फ',
    'b': 'ब',
    'bh': 'भ', 'B': 'भ',
    'm': 'म',
    'y': 'य',
    'r': 'र',
    'l': 'ल',
    'v': 'व', 'w': 'व', 'V': 'व', 'W': 'व',
    's': 'स',
    'sh': 'श', 'S': 'श',
    'Sh': 'ष',
    'h': 'ह',
    'z': 'ज़', 'Z': 'ज़'
}

CONJUNCTS = {
    # Pure consonant clusters — no trailing vowel.
    # The vowel pipeline handles whatever follows (matra attachment).
    'ksh': 'क्ष',
    'x':   'क्ष',
    'gy':  'ज्ञ',
    'tr':  'त्र',
    'shr': 'श्र',
}

HALANT = '्'

# ──────────────────────────────────────────────
# Word-level overrides for common Hinglish words
#
# These bypass the phonetic engine entirely.
# ──────────────────────────────────────────────
WORD_OVERRIDES = {
    'main': 'मैं',
    'mein': 'में',
    'hoon': 'हूँ',
    'hain': 'हैं',
    'apne': 'अपने',
    'kuch': 'कुछ',
    'ja': 'जा',
    'raha': 'रहा',
    'rahi': 'रही',
    'rahe': 'रहे',
    'tha': 'था',
    'thi': 'थी',
    'the': 'थे',
    'ka': 'का',
    'ki': 'की',
    'ke': 'के',
    'se': 'से',
    'ko': 'को',
    'hai': 'है',
    'kya': 'क्या',
    'aur': 'और',
    'bhi': 'भी',
    'nahi': 'नहीं',
    'nahin': 'नहीं',
    'haan': 'हाँ',
    'han': 'हाँ',
}
