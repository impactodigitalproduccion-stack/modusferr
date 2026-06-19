import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open('portal.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

output = []
for idx, line in enumerate(lines, 1):
    if 'negocioid' in line.lower() or 'negocio_id' in line.lower() or 'params.get(\'negocio\')' in line.lower():
        cleaned = line.strip().encode('ascii', 'replace').decode('ascii')
        output.append(f"L{idx}: {cleaned}")

with open('inspect_portal_negocio.txt', 'w', encoding='utf-8') as f_out:
    f_out.write('\n'.join(output))

print(f"Done. Found {len(output)} matching lines and wrote to inspect_portal_negocio.txt")
