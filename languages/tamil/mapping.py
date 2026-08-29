"""
tamil_mapping.py — Tanglish-to-Tamil Unicode mapping tables.

Based on the pasted key mapping table (two-letter combinations only).
Source document: user-provided reference table.

Key conventions from this mapping:
  - aa → ஆ,  ii → ஈ,  uu → ஊ,  ae → ஏ,  oa → ஓ,  ow → ஔ,  ai → ஐ
  - ok → க்  (pulli for க)
  - nG → ங்,  s → ச்,  Gn → ஞ்,  t → ட்,  N → ண்
  - th → த்,  nh → ந்,  p → ப்,  m → ம்,  y → ய்
  - r → ர்,  l → ல்,  v → வ்,  z → ழ்,  L → ள்,  R → ற்,  n → ன்
  - ksh → க்ஷ்,  sh → ஷ்,  S → ஸ்,  h → ஹ்,  j → ஜ்,  f → ஃப்
  - Z → ஃஜ்,  x → ஃஸ்
  - Numerals: Ma=1→௧  Mb=2→௨  Mc=3→௩  Md=4→௪  Me=5→௫
               Mf=6→௬  Mg=7→௭  Mh=8→௮  Mi=9→௯  My=10→௰  Mz=1000→௲
"""

# ──────────────────────────────────────────────
# Pulli (virama / halant)
# ──────────────────────────────────────────────
PULLI = '\u0BCD'  # ்

# ──────────────────────────────────────────────
# Independent vowels (start of word / after another vowel)
#
# Two-letter key mapping table:
#   a→அ   aa→ஆ   i→இ   ii→ஈ   u→உ   uu→ஊ
#   e→எ   ae→ஏ   ai→ஐ   o→ஒ   oa→ஓ   ow→ஔ
#   q→ஃ  (Aaidham)
# ──────────────────────────────────────────────
VOWELS = {
    "a": "அ",
    "aa": "ஆ",
    "i": "இ",
    "ii": "ஈ",
    "u": "உ",
    "uu": "ஊ",
    "e": "எ",
    "ee": "ஏ",
    "ai": "ஐ",
    "o": "ஒ",
    "oo": "ஓ",
    "au": "ஔ",
}
AYTHAM = {
    "H": "ஃ"
}

CONSONANTS = {
    "k": "க",
    "g": "க",
    "NG": "ங",
    "c": "ச",
    "ch": "ச",
    "nj": "ஞ",
    "T": "ட",
    "t": "ட",
    "d": "ட",
    "N": "ண",
    "th": "த",
    "dh": "த",
    "n": "ந",
    "p": "ப",
    "b": "ப",
    "m": "ம",
    "y": "ய",
    "r": "ர",
    "l": "ல",
    "v": "வ",
    "zh": "ழ",
    "L": "ள",
    "R": "ற",
    "n2": "ன",
}
GRANTHA = {
    "j": "ஜ",
    "sh": "ஷ",
    "Sh": "ஷ",
    "s": "ஸ",
    "h": "ஹ",
    "ksh": "க்ஷ",
}
VOWEL_SIGNS = {
    "a": "",
    "aa": "ா",
    "i": "ி",
    "ii": "ீ",
    "u": "ு",
    "uu": "ூ",
    "e": "ெ",
    "ee": "ே",
    "ai": "ை",
    "o": "ொ",
    "oo": "ோ",
    "au": "ௌ",
}
ka   = "க"
kaa  = "கா"
ki   = "கி"
kii  = "கீ"
ku   = "கு"
kuu  = "கூ"
ke   = "கெ"
kee  = "கே"
kai  = "கை"
ko   = "கொ"
koo  = "கோ"
kau  = "கௌ"

NGa   = "ங"
NGaa  = "ஙா"
NGi   = "ஙி"
NGii  = "ஙீ"
NGu   = "ஙு"
NGuu  = "ஙூ"
NGe   = "ஙெ"
NGee  = "ஙே"
NGai  = "ஙை"
NGo   = "ஙொ"
NGoo  = "ஙோ"
NGau  = "ஙௌ"

cha   = "ச"
chaa  = "சா"
chi   = "சி"
chii  = "சீ"
chu   = "சு"
chuu  = "சூ"
che   = "செ"
chee  = "சே"
chai  = "சை"
cho   = "சொ"
choo  = "சோ"
chau  = "சௌ"

nja   = "ஞ"
njaa  = "ஞா"
nji   = "ஞி"
njii  = "ஞீ"
nju   = "ஞு"
njuu  = "ஞூ"
nje   = "ஞெ"
njee  = "ஞே"
njai  = "ஞை"
njo   = "ஞொ"
njoo  = "ஞோ"
njau  = "ஞௌ"

Ta   = "ட"
Taa  = "டா"
Ti   = "டி"
Tii  = "டீ"
Tu   = "டு"
Tuu  = "டூ"
Te   = "டெ"
Tee  = "டே"
Tai  = "டை"
To   = "டொ"
Too  = "டோ"
Tau  = "டௌ"

Na   = "ண"
Naa  = "ணா"
Ni   = "ணி"
Nii  = "ணீ"
Nu   = "ணு"
Nuu  = "ணூ"
Ne   = "ணெ"
Nee  = "ணே"
Nai  = "ணை"
No   = "ணொ"
Noo  = "ணோ"
Nau  = "ணௌ"

tha   = "த"
thaa  = "தா"
thi   = "தி"
thii  = "தீ"
thu   = "து"
thuu  = "தூ"
the   = "தெ"
thee  = "தே"
thai  = "தை"
tho   = "தொ"
thoo  = "தோ"
thau  = "தௌ"

na   = "ந"
naa  = "நா"
ni   = "நி"
nii  = "நீ"
nu   = "நு"
nuu  = "நூ"
ne   = "நெ"
nee  = "நே"
nai  = "நை"
no   = "நொ"
noo  = "நோ"
nau  = "நௌ"

pa   = "ப"
paa  = "பா"
pi   = "பி"
pii  = "பீ"
pu   = "பு"
puu  = "பூ"
pe   = "பெ"
pee  = "பே"
pai  = "பை"
po   = "பொ"
poo  = "போ"
pau  = "பௌ"

ma   = "ம"
maa  = "மா"
mi   = "மி"
mii  = "மீ"
mu   = "மு"
muu  = "மூ"
me   = "மெ"
mee  = "மே"
mai  = "மை"
mo   = "மொ"
moo  = "மோ"
mau  = "மௌ"

ya   = "ய"
yaa  = "யா"
yi   = "யி"
yii  = "யீ"
yu   = "யு"
yuu  = "யூ"
ye   = "யெ"
yee  = "யே"
yai  = "யை"
yo   = "யொ"
yoo  = "யோ"
yau  = "யௌ"

ra   = "ர"
raa  = "ரா"
ri   = "ரி"
rii  = "ரீ"
ru   = "ரு"
ruu  = "ரூ"
re   = "ரெ"
ree  = "ரே"
rai  = "ரை"
ro   = "ரொ"
roo  = "ரோ"
rau  = "ரௌ"

la   = "ல"
laa  = "லா"
li   = "லி"
lii  = "லீ"
lu   = "லு"
luu  = "லூ"
le   = "லெ"
lee  = "லே"
lai  = "லை"
lo   = "லொ"
loo  = "லோ"
lau  = "லௌ"

va   = "வ"
vaa  = "வா"
vi   = "வி"
vii  = "வீ"
vu   = "வு"
vuu  = "வூ"
ve   = "வெ"
vee  = "வே"
vai  = "வை"
vo   = "வொ"
voo  = "வோ"
vau  = "வௌ"

zha   = "ழ"
zhaa  = "ழா"
zhi   = "ழி"
zhii  = "ழீ"
zhu   = "ழு"
zhuu  = "ழூ"
zhe   = "ழெ"
zhee  = "ழே"
zhai  = "ழை"
zho   = "ழொ"
zhoo  = "ழோ"
zhau  = "ழௌ"

La   = "ள"
Laa  = "ளா"
Li   = "ளி"
Lii  = "ளீ"
Lu   = "ளு"
Luu  = "ளூ"
Le   = "ளெ"
Lee  = "ளே"
Lai  = "ளை"
Lo   = "ளொ"
Loo  = "ளோ"
Lau  = "ளௌ"

Ra   = "ற"
Raa  = "றா"
Ri   = "றி"
Rii  = "றீ"
Ru   = "று"
Ruu  = "றூ"
Re   = "றெ"
Ree  = "றே"
Rai  = "றை"
Ro   = "றொ"
Roo  = "றோ"
Rau  = "றௌ"

n2a   = "ன"
n2aa  = "னா"
n2i   = "னி"
n2ii  = "னீ"
n2u   = "னு"
n2uu  = "னூ"
n2e   = "னெ"
n2ee  = "னே"
n2ai  = "னை"
n2o   = "னொ"
n2oo  = "னோ"
n2au  = "னௌ"

# ──────────────────────────────────────────────
# Mei Ezhuthukal (மெய்யெழுத்துகள்) — Pure Consonants
#
# The 18 pure consonant sounds (consonant + pulli/virama).
# Vallinam (வல்லினம் - Hard):   க் ச் ட் த் ப் ற்
# Mellinam (மெல்லினம் - Soft):  ங் ஞ் ண் ந் ம் ன்
# Idaiyinam (இடையினம் - Medium): ய் ர் ல் வ் ழ் ள்
# ──────────────────────────────────────────────

# Vallinam (வல்லினம் - Hard consonants)
kx   = "க்"
chx  = "ச்"
Tx   = "ட்"
thx  = "த்"
px   = "ப்"
Rx   = "ற்"

# Mellinam (மெல்லினம் - Soft/Nasal consonants)
NGx  = "ங்"
njx  = "ஞ்"
Nx   = "ண்"
nx   = "ந்"
mx   = "ம்"
n2x  = "ன்"

# Idaiyinam (இடையினம் - Medium consonants)
yx   = "ய்"
rx   = "ர்"
lx   = "ல்"
vx   = "வ்"
zhx  = "ழ்"
Lx   = "ள்"

# Grantha Mei (கிரந்த மெய்)
jx   = "ஜ்"
shx  = "ஷ்"
sx   = "ஸ்"
hx   = "ஹ்"
kshx = "க்ஷ்"

# ──────────────────────────────────────────────
# Word-level overrides for common Tamil words
#
# These bypass the phonetic engine entirely. Essential for casual
# Tanglish (e.g. vanakkam → வணக்கம்) where the phonetic rules
# alone can't produce the right output.
# ──────────────────────────────────────────────
WORD_OVERRIDES = {
    # --- Greetings & Casual ---
    'vanakkam': 'வணக்கம்',
    'nanri':       'நன்றி',
    'nandri': 'நன்றி',
    'vaanga':      'வாங்க',
    'irukeengala': 'இருக்கீங்களா',
    'irukingala':  'இருக்கீங்களா',
    'irukkeengalaa': 'இருக்கீங்களா',

    # --- Pronouns ---
    'naan': 'நான்',
    'nee': 'நீ',
    'neenga':      'நீங்கள்',
    'naanga':      'நாங்க',
    'avan':        'அவன்',
    'aval':        'அவள்',
    'avanga':      'அவங்க',
    'adhu':        'அது',
    'idhu':        'இது',
    'enna': 'என்ன',
    'yenna':       'என்ன',
    'enda':        'எந்த',
    'engal':       'எங்கள்',
    'ungal':       'உங்கள்',
    'evan':        'எவன்',
    'evar':        'எவர்',
    'naam':        'நாம்',
    'namadhu':     'நமது',

    # --- Family ---
    'amma': 'அம்மா',
    'appa': 'அப்பா',
    'anna': 'அண்ணா',
    'annaa':       'அண்ணா',
    'akka': 'அக்கா',
    'thambi': 'தம்பி',
    'thangai':     'தங்கை',
    'thangachi': 'தங்கச்சி',
    'maama':       'மாமா',
    'maami':       'மாமி',
    'aththai':     'அத்தை',
    'chithappa':   'சித்தப்பா',
    'chithhi':     'சித்தி',
    'periyappa':   'பெரியப்பா',
    'periyamma':   'பெரியம்மா',

    # --- Common words ---
    'thangam':     'தங்கம்',
    'anbu':        'அன்பு',
    'kaathal':     'காதல்',
    'tamil':       'தமிழ்',
    'tamizh':      'தமிழ்',
    'panam':       'பணம்',
    'manam':       'மனம்',
    'payam':       'பயம்',
    'veedu':       'வீடு',
    'palli':       'பள்ளி',
    'kalloori':    'கல்லூரி',
    'velai':       'வேலை',
    'tholil':      'தொழில்',
    'manidhan':    'மனிதன்',
    'ulagam':      'உலகம்',
    'vazhkai':     'வாழ்க்கை',
    'inbam':       'இன்பம்',
    'thunbam':     'துன்பம்',
    'nalladhu':    'நல்லது',
    'kettadhu':    'கெட்டது',
    'periya':      'பெரிய',
    'siriya':      'சிரிய',
    'puthiya':     'புதிய',
    'pazhiya':     'பழைய',

    # --- Phrases & common expressions ---
    'eppadi':      'எப்படி',
    'irukeenga':   'இருக்கீங்க',
    'irukkeenga':  'இருக்கீங்க',
    'irukken':     'இருக்கேன்',
    'irukku':      'இருக்கு',
    'theriyum':    'தெரியும்',
    'theriyaadhu': 'தெரியாது',
    'vendaam':     'வேண்டாம்',
    'vendum':      'வேண்டும்',
    'mudiyum':     'முடியும்',
    'mudiyaadhu':  'முடியாது',
    'sollungal':   'சொல்லுங்கள்',
    'varungal':    'வாருங்கள்',
    'paarungal':   'பாருங்கள்',

    # --- Verbs ---
    'vaa':         'வா',
    'poo':         'போ',
    'sollu':       'சொல்லு',
    'paaru':       'பாரு',
    'padikka':     'படிக்க',
    'saapdu':      'சாப்டு',
    'saapidungal': 'சாப்பிடுங்கள்',
    'ezhudhu':     'எழுது',
    'kellu':       'கேள்ளு',

    # --- Places / Cultural ---
    'kovil':       'கோவில்',
    'pooja':       'பூஜை',
    'deepam':      'தீபம்',
    'pandigai':    'பண்டிகை',
    'thiruvizha':  'திருவிழா',

    # --- Time ---
    'kaalai':      'காலை',
    'maalai':      'மாலை',
    'iravu':       'இரவு',
    'pagal':       'பகல்',
    'inru':        'இன்று',
    'naalai':      'நாளை', # wait, 'naalai': 'நாளை' is standard, user supplied code below has netru and others. Wait, in user code 'naalai': 'naalai' is what was typed. Let's make sure it is exactly as the user wrote.
    'netru':       'நேற்று',

    # --- Grantha / Special ---
    'sri':         'ஸ்ரீ',
    'sree':        'ஸ்ரீ',
    'srii':        'ஸ்ரீ',
    'Sree':        'ஸ்ரீ',
    'shri':        'ஸ்ரீ',
    'om':          'ஓம்',
    'aum':         'ௐ',
    'OM':          'ௐ',
    'epdi':        'எப்படி',
    'yen':         'ஏன்',
    'enga':        'எங்கே',
    'eppo':        'எப்போது',
    'evlo':        'எவ்வளவு',
    'seri':        'சரி',
    'aama':        'ஆமா',
    'illa':        'இல்லை',
    'bro':         'ப்ரோ',
    'machi':       'மச்சி',
    'nanba':       'நண்பா',
    'saptiya':     'சாப்பிட்டியா',
    'saapadu':     'சாப்பாடு',
    'varen':       'வரேன்',
    'poren':       'போறேன்',
    'vanduten':    'வந்துட்டேன்',
    'poiten':      'போயிட்டேன்',
    'paakuren':    'பாக்குறேன்',
    'solren':      'சொல்றேன்',
    'kekuren':     'கேக்குறேன்',
    'nalla':       'நல்ல',
    'super':       'சூப்பர்',
    'semma':       'செம்ம',
    'romba':       'ரொம்ப',
    'help':        'ஹெல்ப்',
    'project':     'ப்ராஜெக்ட்',
    'software':    'சாப்ட்வேர்',
    'app':         'ஆப்',
    'website':     'வெப்சைட்',
    'database':    'டேட்டாபேஸ்',
    'python':      'பைதான்',
    'sql':         'எஸ்.க்யூ.எல்',
    'dashboard':   'டாஷ்போர்டு',
    'meeting':     'மீட்டிங்',
    'office':      'ஆபீஸ்',
    'velai':        'வேலை',
    'kashtam':     'கஷ்டம்',
    'santhosham':  'சந்தோஷம்',

    # --- Daily Chat ---
    'dei': 'டேய்',
    'di': 'டி',
    'da': 'டா',
    'ma': 'மா',
    'pa': 'பா',
    'thala': 'தல',
    'boss': 'பாஸ்',
    'dosth': 'தோஸ்த்',

    # --- Questions ---
    'enaku': 'எனக்கு',
    'enakku': 'எனக்கு',
    'unaku': 'உனக்கு',
    'unakku': 'உனக்கு',
    'yar': 'யார்',
    'yaru': 'யாரு',
    'ethu': 'எது',
    'ethuvum': 'எதுவும்',
    'engaachu': 'எங்காச்சு',
    'epavum': 'எப்பவும்',
    'epovum': 'எப்பவும்',

    # --- Responses ---
    'ok': 'ஓகே',
    'okay': 'ஓகே',
    'correct': 'கரெக்ட்',
    'right': 'ரைட்',
    'sari': 'சரி',
    'paravailla': 'பரவாயில்லை',
    'paravala': 'பரவால',
    'problem': 'பிரச்சனை',
    'problemeh': 'பிரச்சனை',

    # --- Emotions ---
    'bayam': 'பயம்',
    'kovam': 'கோபம்',
    'sogam': 'சோகம்',
    'santhosam': 'சந்தோஷம்',
    'magizhchi': 'மகிழ்ச்சி',
    'sirippu': 'சிரிப்பு',

    # --- Common Verbs ---
    'vandha': 'வந்த',
    'pona': 'போன',
    'paatha': 'பாத்த',
    'ketta': 'கேட்ட',
    'sonna': 'சொன்ன',
    'kudutha': 'கொடுத்த',
    'edutha': 'எடுத்த',
    'vachu': 'வச்சு',
    'panni': 'பண்ணி',
    'panra': 'பண்ற',
    'pandra': 'பண்ற',
    'panren': 'பண்றேன்',
    'pandren': 'பண்றேன்',
    'panrom': 'பண்றோம்',
    'pandrom': 'பண்றோம்',

    # --- Common Chat ---
    'iruka': 'இருக்க',
    'irukka': 'இருக்க',
    'irukiya': 'இருக்கியா',
    'irukingala': 'இருக்கீங்களா',
    'theriyala': 'தெரியல',
    'puriyala': 'புரியல',
    'venuma': 'வேணுமா',
    'venum': 'வேணும்',
    'vendama': 'வேண்டாமா',

    # --- Food ---
    'saapten': 'சாப்பிட்டேன்',
    'saaptiya': 'சாப்பிட்டியா',
    'saptingala': 'சாப்பிட்டீங்களா',
    'tiffin': 'டிபன்',
    'coffee': 'காபி',
    'tea': 'டீ',

    # --- Time ---
    'innikki': 'இன்னிக்கு',
    'inniku': 'இன்னிக்கு',
    'innikuum': 'இன்னிக்கும்',
    'naalaiku': 'நாளைக்கு',
    'ippo': 'இப்போ',
    'appo': 'அப்போ',

    # --- Work ---
    'velaiku': 'வேலைக்கு',
    'leave': 'லீவு',
    'salary': 'சம்பளம்',
    'manager': 'மேனேஜர்',
    'client': 'கிளையன்ட்',
    'ticket': 'டிக்கெட்',

    # --- Tech ---
    'login': 'லாகின்',
    'logout': 'லாக்அவுட்',
    'server': 'சர்வர்',
    'api': 'ஏபிஐ',
    'bug': 'பக்',
    'fix': 'பிக்ஸ்',
    'deploy': 'டிப்ளாய்',
    'build': 'பில்ட்',
    'commit': 'கமிட்',
    'github': 'கிட்ஹப்',

    # --- Social ---
    'whatsapp': 'வாட்ஸ்அப்',
    'instagram': 'இன்ஸ்டாகிராம்',
    'youtube': 'யூடியூப்',
    'facebook': 'பேஸ்புக்',
    'telegram': 'டெலிகிராம்',

    # --- Common Tamil Words ---
    'ooru': 'ஊர்',
    'pasanga': 'பசங்க',
    'ponnu': 'பொண்ணு',
    'paiyan': 'பையன்',
    'kudumbam': 'குடும்பம்',
    'natpu': 'நட்பு',
    'uravu': 'உறவு',
    'kadhai': 'கதை',
    'padam': 'படம்',
    'paatu': 'பாட்டு',
    'mozhi': 'மொழி',
    'ezhuthu': 'எழுத்து',
    'makkal': 'மக்கள்',
    'arasu': 'அரசு',
    'nadu': 'நாடு',
    'tamizhnadu': 'தமிழ்நாடு',

    # --- New User Additions ---
    'ennaachu': 'என்னாச்சு',
    'ennachu': 'என்னாச்சு',
    'epavume': 'எப்பவுமே',
    'epovume': 'எப்பவுமே',
    'nanban': 'நண்பன்',
    'nanbi': 'நண்பி',
    'azhugai': 'அழுகை',
    'veetla': 'வீட்டுல',
    'veetuku': 'வீட்டுக்கு',
    'room': 'ரூம்',
    'kadhavu': 'கதவு',
    'jannal': 'ஜன்னல்',
    'soru': 'சோறு',
    'thanni': 'தண்ணி',
    'thanneer': 'தண்ணீர்',
    'pal': 'பால்',
    'pazham': 'பழம்',
    'bus': 'பஸ்',
    'train': 'ட்ரெயின்',
    'car': 'கார்',
    'bike': 'பைக்',
    'auto': 'ஆட்டோ',
    'flight': 'ஃப்ளைட்',
    'mobile': 'மொபைல்',
    'laptop': 'லேப்டாப்',
    'computer': 'கம்ப்யூட்டர்',
    'internet': 'இணையம்',
    'wifi': 'வைஃபை',
    'email': 'ஈமெயில்',
    'password': 'பாஸ்வேர்டு',
    'username': 'யூசர்நேம்',
    'issue': 'இஷ்யூ',
    'task': 'டாஸ்க்',
    'report': 'ரிப்போர்ட்',
    'tamizhan': 'தமிழன்',
    'tamizhar': 'தமிழர்',
    'poitan': 'போயிட்டான்',
    'vandhanga': 'வந்தாங்க',
    'annanum': 'அண்ணனும்',
    'thambiyum': 'தம்பியும்',
    'iruku': 'இருக்கு',
    'azhagana': 'அழகான',
    'payanam': 'பயணம்',
    
    # --- New User Requested Overrides ---
    'serndhu': 'சேர்ந்து',
    'pesina': 'பேசின',
    'pesittu': 'பேசிட்டு',
    'chennai': 'சென்னை',
    'pogha': 'போக',
    'poga': 'போக',
    'late': 'லேட்',
    'pathi': 'பத்தி',
    
    # --- Very Common Daily Words ---
    'ipdi': 'இப்படி',
    'appdi': 'அப்படி',
    'innum': 'இன்னும்',
    'konjam': 'கொஞ்சம்',
    'niraya': 'நிறைய',
    'nijama': 'நிஜமா',
    'poi': 'பொய்',
    'unmai': 'உண்மை',
    'avasaram': 'அவசரம்',
    'mukkiyam': 'முக்கியம்',
    'mukkiyama': 'முக்கியமா',
    
    # --- Chat Words ---
    'mudinjiducha': 'முடிஞ்சிடுச்சா',
    'mudinjiduchu': 'முடிஞ்சிடுச்சு',
    'aagiduchu': 'ஆகிடுச்சு',
    'aayiduchu': 'ஆயிடுச்சு',
    'vandhuruchu': 'வந்துருச்சு',
    'poiduchu': 'போயிடுச்சு',
    'poiruchu': 'போயிருச்சு',
    'kedaikala': 'கிடைக்கல',
    'pidikala': 'பிடிக்கல',
    
    # --- Important Verbs ---
    'pesu': 'பேசு',
    'pesuna': 'பேசுன',
    'vandhu': 'வந்து',
    'paathu': 'பாத்து',
    'kettu': 'கேட்டு',
    'seru': 'சேர்',
    
    # --- Common Expressions ---
    'kandipa': 'கண்டிப்பா',
    'kandippa': 'கண்டிப்பா',
    'correcta': 'கரெக்டா',
    'correctah': 'கரெக்டா',
    'semmaya': 'செம்மையா',
    'rombave': 'ரொம்பவே',
    
    # --- Places ---
    'kovai': 'கோவை',
    'madurai': 'மதுரை',
    'trichy': 'திருச்சி',
    'erode': 'ஈரோடு',
    
    # --- Family & People ---
    'ponnunga': 'பொண்ணுங்க',
    'annan': 'அண்ணன்',
    'akkaa': 'அக்கா',
    'kannan': 'கண்ணன்',
    
    # --- Work / Office ---
    'leaveu': 'லீவு',
    'online': 'ஆன்லைன்',
    'offline': 'ஆஃப்லைன்',
    'training': 'டிரெயினிங்',
    'interview': 'இண்டர்வியூ',
    
    # --- Tamil Words Often Typed ---
    'azhagu': 'அழகு',
    'vazhga': 'வாழ்க',
    'varalaru': 'வரலாறு',
    'ilakkanam': 'இலக்கணம்',
    'kalacharam': 'கலாச்சாரம்',
    'panpaadu': 'பண்பாடு',
    
    # --- Frequently Mistyped ---
    'tamill': 'தமிழ்',
    'tamizhh': 'தமிழ்',
    'vanakam': 'வணக்கம்',
    'nanrii': 'நன்றி',
    'epdii': 'எப்படி',
    'rombha': 'ரொம்ப',
    'sema': 'செம்ம',
    # ── Thuya Tamil Words ──
    "ezhuthu": "எழுத்து",
    "sol": "சொல்",
    "thogai": "தொகை",
    "vaakku": "வாக்கு",
    "thoguthi": "தொகுதி",
    "ilakkanam": "இலக்கணம்",
    "ilakkiyam": "இலக்கியம்",
    "urai": "உரை",
    "viLakkam": "விளக்கம்",
    "padam": "படம்",
    "padal": "பாடல்",
    "kavithai": "கவிதை",
    "siRukadhai": "சிறுகதை",
    "natakam": "நாடகம்",
    "agathinai": "அகத்திணை",
    "puRathinai": "புறத்திணை",
    "thinai": "திணை",
    "turavu": "துறவு",
    "porul": "பொருள்",
    "yaappu": "யாப்பு",
    "asai": "அசை",
    "seer": "சீர்",
    "thaLai": "தளை",
    "adi": "அடி",
    "thozhi": "தோழி",
    "thozan": "தோழன்",
    "naayagan": "நாயகன்",
    "naayagi": "நாயகி",
    "ullurai": "உள்ளுரை",
    "iRaicci": "இறைச்சி",
    "parisadham": "பரிசாதம்",
    "kurinji": "குறிஞ்சி",
    "mullai": "முல்லை",
    "marudham": "மருதம்",
    "neithal": "நெய்தல்",
    "paalai": "பாலை",
    "kuravam": "குறவம்",
    "malarntha": "மலர்ந்த",
    "mazhaiyil": "மழையில்",
    "kadalmaNal": "கடல்மணல்",
    "vEynilam": "வேய்நிலம்",
    "then": "தேன்",
    "netrhi": "நெற்றி",
    "kaadhu": "காது",
    "thaadi": "தாடி",
    "meesai": "மீசை",
    "maarbhu": "மார்பு",
    "thOL": "தோள்",
    "muzhankaal": "முழங்கால்",
    "muzhang kai": "முழங்கை",
    "nenjam": "நெஞ்சம்",
    "siRuneeru": "சிறுநீர்",
    "narambu": "நரம்பு",
    "thaneer": "தண்ணீர்",
    "uzhal": "உழல்",
    "uyir": "உயிர்",
    "uyirpu": "உயிர்ப்பு",
    "maaNpu": "மாண்பு",
    "pozhil": "பொழில்",
    "kaar": "கார்",
    "koode": "கூடை",
    "thenral": "தென்றல்",
    "vaadai": "வாடை",
    "konRai": "கொன்றை",
    "mullam": "முல்லம்",
    "aravam": "அரவம்",
    "kaLiRu": "களிறு",
    "yaanai": "யானை",
    "maan": "மான்",
    "anil": "அணில்",
    "uzavan": "உழவன்",
    "thazhaiththu": "தழைத்து",
    "maNam": "மணம்",
    "kuyil": "குயில்",
    "kokku": "கொக்கு",
    "narai": "நாரை",
    "kondal": "கொண்டல்",
    "murasu": "முரசு",
    "vaanam": "வானம்",
    "iRpazham": "இற்பழம்",
    "thEnkulal": "தேன்குழல்",
    "veRphu": "வெற்பு",
    "thuRai": "துறை",
    "kadal amudhu": "கடல் அமுது",
    "amudham": "அமுதம்",
    "amudhu": "அமுது",
    "kalaacharam": "கலாச்சாரம்",
    "marabu": "மரபு",
    "vazhakkam": "வழக்கம்",
    "paNbu": "பண்பு",
    "neethi": "நீதி",
    "dharma": "தர்மம்",
    "aram": "அறம்",
    "pavam": "பாவம்",
    "thavam": "தவம்",
    "vEdam": "வேதம்",
    "aagamam": "ஆகமம்",
    "poorthi": "பூர்த்தி",
    "muthal": "முதல்",
    "iRuthi": "இறுதி",
    "thudakam": "தொடக்கம்",
    "mudivhu": "முடிவு",
    "ninaivhu": "நினைவு",
    "ninaivu": "நினைவு",
    "kaNdupidippu": "கண்டுபிடிப்பு",
    "thaaththaa": "தாத்தா",
    "paatti": "பாட்டி",
    "peran": "பேரன்",
    "pEththi": "பேத்தி",
    "maaman": "மாமன்",
    "maami": "மாமி",
    "athai": "அத்தை",
    "chitthappa": "சித்தப்பா",
    "chithi": "சித்தி",
    "periyappa": "பெரியப்பா",
    "periyamma": "பெரியம்மா",
    "kuzhanthai": "குழந்தை",
    "pillai": "பிள்ளை",
    "magan": "மகன்",
    "magaL": "மகள்",
    "thanthai": "தந்தை",
    "thaaai": "தாய்",
    "thaay": "தாய்",
    "manavaan": "மணவாளன்",
    "maNavaatti": "மணவாட்டி",
    "uravinam": "உறவினம்",
    "uravar": "உறவினர்",
    "pirapphu": "பிறப்பு",
    "iRapphu": "இறப்பு",
    "vaazhhvu": "வாழ்வு",
    "vazhvu": "வாழ்வு",
    "maNam": "மணம்",
    "thirumaNam": "திருமணம்",
    "anbhu": "அன்பு",
    "kaadhal": "காதல்",
    "pirivu": "பிரிவு",
    "iNaivu": "இணைவு",
    "kaadhaliththal": "காதலித்தல்",
    "thunaivar": "துணைவர்",
    "thunai": "துணை",
    "theendum": "தீண்டும்",
    "iNai": "இணை",
    "uyirthunai": "உயிர்த்துணை",
    "amaidhi": "அமைதி",
    "ninaivhugal": "நினைவுகள்",
    "oosal": "ஊஞ்சல்",
    "oonchal": "ஊஞ்சல்",
    "arivu": "அறிவு",
    "kelvhi": "கேள்வி",
    "vidai": "விடை",
    "thEdu": "தேடு",
    "thedu": "தேடு",
    "kaRRal": "கற்றல்",
    "kaRpittal": "கற்பித்தல்",
    "puthanmai": "புதுமை",
    "padaippu": "படைப்பு",
    "naadagam": "நாடகம்",
    "siRappu": "சிறப்பு",
    "thiramai": "திறமை",
    "vallmai": "வல்லமை",
    "pallithal": "பள்ளிதல்",
    "maEthal": "மேதல்",
    "maedhai": "மேதை",
    "koRRavan": "கொற்றவன்",
    "mannar": "மன்னர்",
    "aaNdar": "ஆண்டார்",
    "naadu": "நாடு",
    "ooru": "ஊர்",
    "maavidam": "மாவிடம்",
    "maanilam": "மாநிலம்",
    "nagar": "நகர்",
    "kurrisam": "குறிசம்",
    "kudiyarasu": "குடியரசு",
    "sattam": "சட்டம்",
    "aatchi": "ஆட்சி",
    "aaNmai": "ஆண்மை",
    "penmai": "பெண்மை",
    "samudhaayam": "சமுதாயம்",
    "samathuuvam": "சமத்துவம்",
    "vidudhali": "விடுதலை",
    "suthanthiram": "சுதந்திரம்",
    "poraattam": "போராட்டம்",
    "veRRi": "வெற்றி",
    "tholvi": "தோல்வி",
    "thuNivu": "துணிவு",
    "veera": "வீர",
    "veeran": "வீரன்",
    "veerangal": "வீரங்கள்",
    "nilam": "நிலம்",
    "vayal": "வயல்",
    "uzhavu": "உழவு",
    "uzhaipphu": "உழைப்பு",
    "viLaippu": "விளைப்பு",
    "viLaivu": "விளைவு",
    "kalan": "கலன்",
    "kodam": "கோடம்",
    "kulam": "குளம்",
    "keni": "கேணி",
    "kanal": "கானல்",
    "punam": "புனம்",
    "thoottam": "தோட்டம்",
    "thotam": "தோட்டம்",
    "chetti": "செட்டி",
    "panai": "பனை",
    "thaazhampoo": "தாழம்பூ",
    "illam": "இல்லம்",
    "veettu": "வீட்டு",
    "yaaRRangkarai": "யாற்றங்கரை",
    "yaatral": "யாத்திரை",
    "porul": "பொருள்",
    "iyal": "இயல்",
    "isai": "இசை",
    "naatakam": "நாடகம்",
    "mudhumozhi": "முதுமொழி",
    "aruLmozhi": "அருள்மொழி",
    "theLindha": "தெளிந்த",
    "aandavan": "ஆண்டவன்",
    "sEvagan": "சேவகன்",
    "thoNdar": "தொண்டர்",
    "adimai": "அடிமை",
    "vizhiththal": "விழித்தல்",
    "sindhanai": "சிந்தனை",
    "ullaththil": "உள்ளத்தில்",
    "uLLam": "உள்ளம்",
    "ullam": "உள்ளம்",
    "moochu": "மூச்சு",
    "uyarvu": "உயர்வு",
    "thaazhhvu": "தாழ்வு",
    "thaazvu": "தாழ்வு",
    "nillai": "நிலை",
    "nilai": "நிலை",
    "paN": "பண்",
    "raagam": "ராகம்",
    "thaalam": "தாளம்",
    "kural": "குரல்",
    "paatu": "பாட்டு",
    "paadal": "பாடல்",
    "isai": "இசை",
    "iLam": "இளம்",
    "murasu": "முரசு",
    "yaazh": "யாழ்",
    "veeNai": "வீணை",
    "mridangam": "மிருதங்கம்",
    "thavil": "தவில்",
    "nadhassaram": "நாதஸ்வரம்",
    "kollattam": "கொல்லாட்டம்",
    "kummi": "கும்மி",
    "thirupugazh": "திருப்புகழ்",
    "thevaram": "தேவாரம்",
    "thiruvaasakam": "திருவாசகம்",
    "nalayira": "நாலாயிர",
    "akam": "அகம்",
    "puRam": "புறம்",
    "puram": "புறம்",
    "narRiNai": "நற்றிணை",
    "natrinai": "நற்றிணை",
    "kuRunthogai": "குறுந்தொகை",
    "ainguRunooru": "ஐங்குறுநூறு",
    "pathiRRupathu": "பதிற்றுப்பத்து",
    "paripaadhall": "பரிபாடல்",
    "kaliththogai": "கலித்தொகை",
    "agananooru": "அகநானூறு",
    "puRananooru": "புறநானூறு",
    "thirukural": "திருக்குறள்",
    "naaladiyaar": "நாலடியார்",
    "silappathigaaram": "சிலப்பதிகாரம்",
    "manimekalai": "மணிமேகலை",
    "siivagasindhamaNi": "சீவகசிந்தாமணி",
    "kamba ramayanam": "கம்பராமாயணம்",
    "thEmbaaVaNi": "தேம்பாவணி",
    "inbam": "இன்பம்",
    "thunbam": "துன்பம்",
    "magizhchi": "மகிழ்ச்சி",
    "vERkai": "வேர்க்கை",
    "vekkam": "வெக்கம்",
    "naaNum": "நாணும்",
    "naaNam": "நாணம்",
    "kaLippu": "களிப்பு",
    "achcham": "அச்சம்",
    "madam": "மடம்",
    "nakai": "நகை",
    "azhuku": "அழுகு",
    "iRakam": "இரக்கம்",
    "aruL": "அருள்",
    "kaaruNyam": "கருணை",
    "karunai": "கருணை",
    "iNakkam": "இணக்கம்",
    "iniya": "இனிய",
    "piriya": "பிரிய",
    "maravam": "மறவம்",
    "maanam": "மானம்",
    "siRappu": "சிறப்பு",
    "perumai": "பெருமை",
    "adimai": "அடிமை",
    "thaazmai": "தாழ்மை",
    "kaadham": "காதம்",
    "nazhigai": "நாழிகை",
    "kizhamai": "கிழமை",
    "thiNgaL": "திங்கள்",
    "maalayam": "மாலையம்",
    "pozhudhu": "பொழுது",
    "vaigarai": "வைகறை",
    "kaalaiyam": "காலையம்",
    "erpadu": "ஏற்பாடு",
    "yaandhu": "யாண்டு",
    "aandhu": "ஆண்டு",
    "thiNgaL": "திங்கள்",
    "naaL": "நாள்",
    "madam": "மாதம்",
    "punal": "புனல்",
    "neer": "நீர்",
    "aaru": "ஆறு",
    "aRal": "அறல்",
    "kazhi": "கழி",
    "vaaykaal": "வாய்க்கால்",
    "thadam": "தடம்",
    "vaanam": "வானம்",
    "mEgam": "மேகம்",
    "tharai": "தரை",
    "maNNu": "மண்ணு",
    "paari": "பாரி",
    "kol": "கொல்",
    "vEl": "வேல்",
    "vaal": "வாள்",
    "vil": "வில்",
    "ambu": "அம்பு",
    "kEdam": "கேடம்",
    "katai": "கதை",
    "kudhirai": "குதிரை",
    "yaanai": "யானை",
    "sEvagan": "சேவகன்",
    "padaiyaLi": "படையாளி",
    "veerar": "வீரர்",
    "maaveeran": "மாவீரன்",
    "poraattuvan": "போராட்டுவன்",
    "thiRal": "திறல்",
    "valimai": "வலிமை",
    "siRumai": "சிறுமை",
    "aaNmai": "ஆண்மை",
    "neem": "வேம்பு",
    "vEmbu": "வேம்பு",
    "iluppai": "இலுப்பை",
    "vaazhai": "வாழை",
    "thEngai": "தேங்காய்",
    "panneer": "பன்னீர்",
    "maavhu": "மாவு",
    "pitchhai": "பிச்சை",
    "arasa maram": "அரச மரம்",
    "arasamaram": "அரசமரம்",
    "aalamaram": "ஆலமரம்",
    "karumbu": "கரும்பு",
    "koNdai": "கொண்டை",
    "kaLaa": "களா",
    "ilanthai": "இலந்தை",
    "murungai": "முருங்கை",
    "avarai": "அவரை",
    "thaamarai": "தாமரை",
    "kumudam": "குமுதம்",
    "neytal": "நெய்தல்",
    "pirambu": "பிரம்பு",
    "vedam": "வேதம்",
    "kutham": "குதம்",
    "silambam": "சிலம்பம்",
    "kabbadi": "கபடி",
    "jallikattu": "ஜல்லிக்கட்டு",
    "aatam": "ஆட்டம்",
    "paaNdiyam": "பாண்டியம்",
    "paRavai": "பறவை",
    "ooNjal": "ஊஞ்சல்",
    "killi": "கிள்ளி",
    "kaLLu": "கள்ளு",
    "siNdhu": "சிந்து",
    "oli": "ஒலி",
    "aadum": "ஆடும்",
    "padum": "பாடும்",
    "olunga": "ஒழுங்க",
    "vilaindu": "விளையாண்டு",
    "vilaiyaattu": "விளையாட்டு",
    "suzhalsoozhal": "சுழல்சூழல்",
    "soozhali": "சூழலி",
    "idampaRi": "இடம்பறி",
    "uyirinangal": "உயிரினங்கள்",
    "uyirinam": "உயிரினம்",
    "thaaval": "தாவல்",
    "thaavaraNam": "தாவரணம்",
    "thaavarram": "தாவரம்",
    "puRa soozhali": "புற சூழலி",
    "vaanveli": "வான்வெளி",
    "azhivu": "அழிவு",
    "kaapphu": "காப்பு",
    "paadukaapphu": "பாதுகாப்பு",
    "paathukaappu": "பாதுகாப்பு",
    "cheran": "சேரன்",
    "cholan": "சோழன்",
    "pandian": "பாண்டியன்",
    "karikalan": "கரிகாலன்",
    "neydhalam": "நெய்தலம்",
    "pari": "பாரி",
    "kapilar": "கபிலர்",
    "thiruvalluvar": "திருவள்ளுவர்",
    "ilango": "இளங்கோ",
    "kamban": "கம்பன்",
    "auvaiyar": "ஔவையார்",
    "seethalaip pathinaar": "சீத்தலைப் பாட்டினார்",
    "nakkeeran": "நக்கீரன்",
    "tolkappiyar": "தொல்காப்பியர்",
    "tolkappiyam": "தொல்காப்பியம்",
    "bharathanaatiyam": "பரதநாட்டியம்",
    "kooththu": "கூத்து",
    "therukooththu": "தெருக்கூத்து",
    "karakkaattam": "காரக்காட்டம்",
    "oyilattam": "ஒயிலாட்டம்",
    "maNNiyal": "மண்ணியல்",
    "kolam": "கோலம்",
    "meenakkari": "மீனாக்காரி",
    "thaalaattu": "தாலாட்டு",
    "oppaaari": "ஒப்பாரி",
    "kattaikkuuthu": "கட்டைக்கூத்து",
    "ponniyal": "பொன்னியல்",
    "pathinettu": "பதினெட்டு",
    "pathiNensiRukaanakam": "பதினெண்சிறுகாணகம்",
    "iyankurai": "இயன்குரை",
    "muRRam": "முற்றம்",
    "thinnai": "திண்ணை",
    "kallu manavai": "கல் மணவை",
    "manavai": "மணவை",
    "kudisai": "குடிசை",
    "maaNigam": "மாணிகம்",
    "kudam": "குடம்",
    "koNdai": "கொண்டை",
    "vaari": "வாரி",
    "oNgal": "ஓங்கல்",
    "iRaikkam": "இரைக்கம்",
    "anRaanda": "அன்றாண்ட",
    "anROdu": "அன்றோடு",
    "inRaiku": "இன்றைக்கு",
    "naalaikku": "நாளைக்கு",
    "thetrikkaan": "தெற்றிக்கான்",
    "vaikkol": "வைக்கோல்",
    "suttu": "சுட்டு",
    "muttai": "முட்டை",
}

# ──────────────────────────────────────────────
# Tamil numerals
# Key mapping from document:
#   Ma=1→௧  Mb=2→௨  Mc=3→௩  Md=4→௪  Me=5→௫
#   Mf=6→௬  Mg=7→௭  Mh=8→௮  Mi=9→௯
#   My=10→௰  Mz=1000→௲
# ──────────────────────────────────────────────
TAMIL_NUMERALS = {
    '1': '௧', '2': '௨', '3': '௩', '4': '௪', '5': '௫',
    '6': '௬', '7': '௭', '8': '௮', '9': '௯', '0': '௦',
}

# ──────────────────────────────────────────────
# Special Azhagi symbols
# (Tamil traditional numerals, currency, Aum)
# ──────────────────────────────────────────────
SPECIAL_SYMBOLS = {
    # Tamil digit symbols (two-key combos from document)
    'Ma': '௧',   # 1
    'Mb': '௨',   # 2
    'Mc': '௩',   # 3
    'Md': '௪',   # 4
    'Me': '௫',   # 5
    'Mf': '௬',   # 6
    'Mg': '௭',   # 7
    'Mh': '௮',   # 8
    'Mi': '௯',   # 9
    'My': '௰',   # 10
    'Mz': '௲',   # 1000
    # Aum
    'aum': 'ௐ',  'OM': 'ௐ',
}

# ──────────────────────────────────────────────
# Punctuation & pass-through characters
# ──────────────────────────────────────────────
PASSTHROUGH_CHARS = set(
    ' \t\n\r'
    '.,;:!?\'\"()[]{}/-_@#$%^&*+=<>~`|\\\n'
)

# Keep a copy of the default overrides to allow dynamic resetting and merging
_DEFAULT_WORD_OVERRIDES = WORD_OVERRIDES.copy()

def initialize_runtime_mappings(custom_mappings: dict):
    """Reset WORD_OVERRIDES to defaults and merge with user custom mappings."""
    WORD_OVERRIDES.clear()
    WORD_OVERRIDES.update(_DEFAULT_WORD_OVERRIDES)
    for k, v in custom_mappings.items():
        # Ensure keys are lowercase for case-insensitive matching
        WORD_OVERRIDES[k.lower()] = v

