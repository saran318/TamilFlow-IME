import re

filepath = 'languages/tamil/mapping.py'
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('",,', '",')

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed commas.")
