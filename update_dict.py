import re
import json

file_path = 'languages/tamil/mapping.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

user_dict = {
  "vanakkam": "வணக்கம்",
  "naan": "நான்",
  "nee": "நீ",
  "neenga": "நீங்கள்",
  "enna": "என்ன",
  "epdi": "எப்படி",
  "yen": "ஏன்",
  "enga": "எங்கே",
  "eppo": "எப்போது",
  "evlo": "எவ்வளவு",
  "seri": "சரி",
  "aama": "ஆமா",
  "illa": "இல்லை",
  "nandri": "நன்றி",
  "bro": "ப்ரோ",
  "machi": "மச்சி",
  "nanba": "நண்பா",
  "saptiya": "சாப்பிட்டியா",
  "saapadu": "சாப்பாடு",
  "varen": "வரேன்",
  "poren": "போறேன்",
  "vanduten": "வந்துட்டேன்",
  "poiten": "போயிட்டேன்",
  "paakuren": "பாக்குறேன்",
  "solren": "சொல்றேன்",
  "kekuren": "கேக்குறேன்",
  "nalla": "நல்ல",
  "super": "சூப்பர்",
  "semma": "செம்ம",
  "romba": "ரொம்ப",
  "help": "ஹெல்ப்",
  "project": "ப்ராஜெக்ட்",
  "software": "சாப்ட்வேர்",
  "app": "ஆப்",
  "website": "வெப்சைட்",
  "database": "டேட்டாபேஸ்",
  "python": "பைதான்",
  "sql": "எஸ்.க்யூ.எல்",
  "dashboard": "டாஷ்போர்டு",
  "meeting": "மீட்டிங்",
  "office": "ஆபீஸ்",
  "vela": "வேலை",
  "kashtam": "கஷ்டம்",
  "santhosham": "சந்தோஷம்",
  "amma": "அம்மா",
  "appa": "அப்பா",
  "anna": "அண்ணா",
  "akka": "அக்கா",
  "thambi": "தம்பி",
  "thangachi": "தங்கச்சி"
}

# Add user_dict to WORD_OVERRIDES
# Replace existing keys if they exist, else append
for k, v in user_dict.items():
    pattern = r"'" + k + r"':\s*'.*?',"
    if re.search(pattern, content):
        content = re.sub(pattern, f"'{k}': '{v}',", content)
    else:
        # Insert before the closing brace of WORD_OVERRIDES
        # find the end of WORD_OVERRIDES
        # It ends with \n} followed by \n\n# ───
        insert_str = f"    '{k}': '{v}',\n"
        content = content.replace("    'OM':          'ௐ',\n}", f"    'OM':          'ௐ',\n{insert_str}" + "}")

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)
print("done")
