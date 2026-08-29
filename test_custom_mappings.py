"""
Isolated test for custom_key_mapping_manager.
Avoids importing any module that touches keyboard hooks.
"""
import sys, json, os, tempfile
sys.path.insert(0, r'c:\Users\saran\OneDrive\Desktop\azhagi')

# Patch out keyboard_hook before it's imported elsewhere
import types
sys.modules['keyboard_hook'] = types.ModuleType('keyboard_hook')

import custom_key_mapping_manager as mgr

# Use a temp file for storage during tests
import custom_key_mapping_manager
_orig = custom_key_mapping_manager._get_storage_path

tmpfile = tempfile.mktemp(suffix='.json')
custom_key_mapping_manager._get_storage_path = lambda: tmpfile

PASS = 0
FAIL = 0

def check(label, condition, extra=''):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f'  [PASS] {label}')
    else:
        FAIL += 1
        print(f'  [FAIL] {label}  {extra}')

# ── 1. Load (creates empty file) ─────────────────────
mgr.load_mappings()
check('Load creates empty file', os.path.exists(tmpfile))

# ── 2. Add Tamil ──────────────────────────────────────
ok, err = mgr.add_mapping('Tamil', 'ko', 'கோ')
check('Add Tamil ko->கோ', ok and not err, err)

ok, err = mgr.add_mapping('Tamil', 'zz', 'ழ்')
check('Add Tamil zz->ழ்', ok, err)

ok, err = mgr.add_mapping('Tamil', 'nnn', 'ன்')
check('Add Tamil nnn->ன்', ok, err)

# ── 3. Add Hindi ──────────────────────────────────────
ok, err = mgr.add_mapping('Hindi', 'ri', 'ऋ')
check('Add Hindi ri->ऋ', ok, err)

ok, err = mgr.add_mapping('Hindi', 'shh', 'ष')
check('Add Hindi shh->ष', ok, err)

ok, err = mgr.add_mapping('Hindi', 'za', 'ज़')
check('Add Hindi za->ज़', ok, err)

# ── 4. O(1) lookup ────────────────────────────────────
check('Lookup Tamil ko', mgr.lookup('Tamil', 'ko') == 'கோ')
check('Lookup Tamil zz', mgr.lookup('Tamil', 'zz') == 'ழ்')
check('Lookup Hindi ri', mgr.lookup('Hindi', 'ri') == 'ऋ')
check('Lookup Hindi shh', mgr.lookup('Hindi', 'shh') == 'ष')
check('Lookup Tamil ka (no match)', mgr.lookup('Tamil', 'ka') is None)
check('Lookup unknown lang returns None', mgr.lookup('Telugu', 'ka') is None)

# ── 5. Duplicate detection ────────────────────────────
ok, err = mgr.add_mapping('Tamil', 'ko', 'different')
check('Duplicate key rejected', not ok and 'already exists' in err.lower())

# ── 6. Edit ───────────────────────────────────────────
ok, err = mgr.update_mapping('Tamil', 'ko', 'koo', 'கூ')
check('Update ko->koo', ok, err)
check('Lookup Tamil koo after update', mgr.lookup('Tamil', 'koo') == 'கூ')
check('Old key ko gone after update', mgr.lookup('Tamil', 'ko') is None)

# ── 7. Delete ─────────────────────────────────────────
ok = mgr.delete_mapping('Tamil', 'koo')
check('Delete koo', ok)
check('Lookup koo after delete returns None', mgr.lookup('Tamil', 'koo') is None)

# ── 8. Persistence (reload from disk) ─────────────────
# Re-initialise cache and reload from the JSON written to disk
mgr._cache = {'tamil': {}, 'hindi': {}}
mgr.load_mappings()
check('Persistence: Tamil zz survives reload', mgr.lookup('Tamil', 'zz') == 'ழ்')
check('Persistence: Hindi ri survives reload', mgr.lookup('Hindi', 'ri') == 'ऋ')
check('Persistence: deleted koo absent after reload', mgr.lookup('Tamil', 'koo') is None)

# ── 9. Export ─────────────────────────────────────────
export_path = tempfile.mktemp(suffix='_export.json')
ok, msg = mgr.export_to_file(export_path)
check('Export succeeds', ok, msg)
with open(export_path, encoding='utf-8') as f:
    exported = json.load(f)
check('Export contains Tamil section', 'tamil' in exported)
check('Export contains Hindi section', 'hindi' in exported)
check('Export Tamil zz correct', exported['tamil'].get('zz') == 'ழ்')

# ── 10. Import ────────────────────────────────────────
import_data = {'tamil': {'xyz': 'ஓ'}, 'hindi': {'abc': 'ऐ'}, 'bad': 'ignored'}
import_path = tempfile.mktemp(suffix='_import.json')
with open(import_path, 'w', encoding='utf-8') as f:
    json.dump(import_data, f, ensure_ascii=False)

ok, msg, count = mgr.import_from_file(import_path, overwrite=False)
check('Import succeeds', ok, msg)
check('Import count=2', count == 2, f'got {count}')
check('Imported Tamil xyz', mgr.lookup('Tamil', 'xyz') == 'ஓ')
check('Imported Hindi abc', mgr.lookup('Hindi', 'abc') == 'ऐ')

# overwrite=False skips existing
ok, msg2, count2 = mgr.import_from_file(import_path, overwrite=False)
check('Import skip existing (count=0)', count2 == 0, f'got {count2}')

# overwrite=True replaces
import_data['tamil']['xyz'] = 'ஐ'
with open(import_path, 'w', encoding='utf-8') as f:
    json.dump(import_data, f, ensure_ascii=False)
ok, msg3, count3 = mgr.import_from_file(import_path, overwrite=True)
check('Import overwrite=True works', mgr.lookup('Tamil', 'xyz') == 'ஐ')

# Invalid JSON
bad_path = tempfile.mktemp(suffix='_bad.json')
with open(bad_path, 'w') as f:
    f.write('not json {{{{')
ok, msg4, cnt = mgr.import_from_file(bad_path, overwrite=False)
check('Invalid JSON import rejected', not ok)

# Empty key rejected
ok2, err2 = mgr.add_mapping('Tamil', '', 'ஒ')
check('Empty key rejected', not ok2)

# Empty output rejected
ok3, err3 = mgr.add_mapping('Tamil', 'aaa', '')
check('Empty output rejected', not ok3)

# Cleanup
os.unlink(tmpfile)
os.unlink(export_path)
os.unlink(import_path)
os.unlink(bad_path)

print()
print(f'Results: {PASS} passed, {FAIL} failed out of {PASS+FAIL} tests')
if FAIL == 0:
    print('All tests passed!')
