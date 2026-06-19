import os

files = [f for f in os.listdir('.') if f.endswith('.html')]
for filename in files:
    with open(filename, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if 'rs-ventas' in line:
                print(f"{filename} L{i}: {line.strip()[:120]}")
