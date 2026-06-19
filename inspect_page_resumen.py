with open('portal.html', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f, 1):
        if 'page-resumen' in line:
            print(f"L{i}: {line.strip()}")
