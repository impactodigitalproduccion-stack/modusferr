import re

with open('portal.html', 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')
output = []
for idx, line in enumerate(lines, 1):
    if 'showpage(' in line.lower() and 'function ' not in line.lower() and idx > 1960:
        cleaned = line.strip().encode('ascii', 'replace').decode('ascii')
        output.append(f"L{idx}: {cleaned}")

with open('inspect_showpage_calls.txt', 'w', encoding='utf-8') as f_out:
    f_out.write('\n'.join(output))

print(f"Done. Wrote {len(output)} calls to inspect_showpage_calls.txt")
