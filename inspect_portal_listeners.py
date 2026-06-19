with open('portal.html', 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')
output = []
for idx, line in enumerate(lines, 1):
    if ('.on(' in line or '.once(' in line) and ('negocios/' in line or 'db.ref' in line):
        cleaned = line.strip().encode('ascii', 'replace').decode('ascii')
        output.append(f"L{idx}: {cleaned}")

with open('inspect_portal_listeners.txt', 'w', encoding='utf-8') as f_out:
    f_out.write('\n'.join(output))

print(f"Done. Wrote {len(output)} lines to inspect_portal_listeners.txt")
