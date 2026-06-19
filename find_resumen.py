#!/usr/bin/env python3
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
with open("portal.html", "r", encoding="utf-8") as f:
    content = f.read()

# Find the page-resumen div
target = 'id="page-resumen"'
idx = content.find(target)
if idx >= 0:
    print(f"Found page-resumen at char {idx}")
    print("Context:", content[max(0,idx-30):idx+80])
else:
    print("page-resumen NOT found")
    # Try alternate
    alt = "page-resumen"
    idx2 = content.find(alt)
    print(f"'page-resumen' string at: {idx2}")
    if idx2 >= 0:
        print("Context:", content[max(0,idx2-30):idx2+80])
