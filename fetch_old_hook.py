import json
import sys

log_file = r"C:\Users\saran\.gemini\antigravity-ide\brain\73df3156-0904-496a-9d09-3d37b26b68ec\.system_generated\logs\transcript.jsonl"

found_content = None

with open(log_file, 'r', encoding='utf-8') as f:
    for line in f:
        try:
            data = json.loads(line)
            if data.get('type') == 'TOOL_RESPONSE' and data.get('source') == 'SYSTEM':
                content = data.get('content', '')
                if 'def _worker_loop' in content and 'keyboard_hook.py' in content:
                    found_content = content
                    break
        except:
            pass

if found_content:
    with open('keyboard_hook_old.txt', 'w', encoding='utf-8') as out:
        out.write(found_content)
    print("Found old content!")
else:
    print("Not found.")
