import os
from languages.tamil import mapping as tamil_mapping
import subprocess

html_content = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body { font-family: "Nirmala UI", Latha, sans-serif; padding: 20px; }
        h1 { color: #333; text-align: center; }
        h2 { color: #555; border-bottom: 1px solid #ccc; padding-bottom: 5px; }
        table { border-collapse: collapse; width: 100%; margin-bottom: 20px; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>Tamil Transliterator Mappings</h1>
    
    <h2>Vowels (Independent)</h2>
    <table><tr><th>English Key</th><th>Tamil Letter</th></tr>
"""
for k, v in tamil_mapping.VOWELS.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
    
    <h2>Aytham</h2>
    <table><tr><th>English Key</th><th>Tamil Letter</th></tr>
"""
for k, v in tamil_mapping.AYTHAM.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
    
    <h2>Consonants</h2>
    <table><tr><th>English Key</th><th>Tamil Letter (Base)</th></tr>
"""
for k, v in tamil_mapping.CONSONANTS.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
    
    <h2>Grantha Consonants</h2>
    <table><tr><th>English Key</th><th>Tamil Letter</th></tr>
"""
for k, v in tamil_mapping.GRANTHA.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
    
    <h2>Special Symbols</h2>
    <table><tr><th>English Key</th><th>Symbol</th></tr>
"""
for k, v in tamil_mapping.SPECIAL_SYMBOLS.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
    
    <h2>Tamil Numerals</h2>
    <table><tr><th>English Key</th><th>Tamil Numeral</th></tr>
"""
for k, v in tamil_mapping.TAMIL_NUMERALS.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
    
    <h2>Word Overrides</h2>
    <table><tr><th>Tanglish Word</th><th>Tamil Word</th></tr>
"""
for k, v in tamil_mapping.WORD_OVERRIDES.items():
    html_content += f"<tr><td>{k}</td><td>{v}</td></tr>\n"

html_content += """
    </table>
</body>
</html>
"""

html_path = os.path.abspath("mappings.html")
pdf_path = os.path.abspath("tamil_mappings.pdf")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"HTML generated at {html_path}")

# Try to use Edge to convert HTML to PDF
try:
    edge_paths = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    ]
    browser_exe = None
    for p in edge_paths:
        if os.path.exists(p):
            browser_exe = p
            break
            
    if browser_exe:
        print(f"Using browser {browser_exe} to print to PDF...")
        subprocess.run([
            browser_exe,
            "--headless",
            "--disable-gpu",
            f"--print-to-pdf={pdf_path}",
            f"file:///{html_path.replace(chr(92), '/')}"
        ], check=True)
        print(f"PDF successfully generated at {pdf_path}")
    else:
        print("Could not find Edge or Chrome to generate PDF.")
except Exception as e:
    print(f"Failed to generate PDF: {e}")
