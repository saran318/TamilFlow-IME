import sys
sys.stdout.reconfigure(encoding='utf-8')

from languages.hindi import validator
from languages.hindi import rules

validator.initialize()

sentences = [
    "namaste dost kaise ho",
    "mera naam rahul hai",
    "aaj mausam bahut accha hai",
    "mujhe paani chahiye",
    "tum kahan rehte ho"
]

print("--- Hindi Transliteration Test ---")
for sentence in sentences:
    words = sentence.split()
    hindi_words = []
    for w in words:
        phon = rules.transliterate_word(w)
        cands = validator.get_candidates(w)
        # Use the first candidate if available (dictionary matched), otherwise phonetic
        best = cands[0] if cands else phon
        hindi_words.append(best)
    
    print(f"English: {sentence}")
    print(f"Hindi:   {' '.join(hindi_words)}")
    print("-" * 30)
