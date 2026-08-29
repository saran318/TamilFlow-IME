import sys, os
sys.path.insert(0, r'c:\Users\saran\OneDrive\Desktop\azhagi')
from languages.hindi.rules import transliterate_word as t

unit = [
    ('tra','त्र'), ('traa','त्रा'), ('tri','त्रि'), ('tree','त्री'),
    ('ksha','क्ष'), ('kshaa','क्षा'), ('kshi','क्षि'), ('kshee','क्षी'),
    ('gya','ज्ञ'), ('gyaa','ज्ञा'), ('gyi','ज्ञि'), ('gyee','ज्ञी'),
    ('shra','श्र'), ('shraa','श्रा'), ('shri','श्रि'), ('shree','श्री'),
]

integration = [
    ('gyaan','ज्ञान'), ('vigyaan','विज्ञान'),
    ('kshama','क्षमा'), ('kshatriya','क्षत्रिय'),
    ('shraddha','श्रद्धा'), ('vidyalaya','विद्यालय'),
    ('prarthana','प्रार्थना'),
    ('kavita','कविता'), ('paani','पानी'), ('namaste','नमस्ते'),
    ('dost','दोस्त'), ('gyaani','ज्ञानी'), ('shiksha','शिक्षा'),
    ('mitra','मित्र'), ('ashram','आश्रम'),
]

pass_count = 0
total = len(unit) + len(integration)

print('=== UNIT TESTS (Conjunct + Matra) ===')
for inp, expected in unit:
    result = t(inp)
    ok = result == expected
    if ok:
        pass_count += 1
    mark = 'PASS' if ok else 'FAIL'
    print(f'  [{mark}] {inp:10} -> {result:12}  (expected: {expected})')

print()
print('=== INTEGRATION TESTS ===')
for inp, expected in integration:
    result = t(inp)
    ok = result == expected
    if ok:
        pass_count += 1
    mark = 'PASS' if ok else 'FAIL'
    print(f'  [{mark}] {inp:14} -> {result:20}  (expected: {expected})')

print()
print(f'Results: {pass_count}/{total} passed')
