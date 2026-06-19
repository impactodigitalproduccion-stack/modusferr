#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verifica que no hay errores de llaves desbalanceadas en los scripts del portal.html
y agrega una advertencia en el dashboard si la DB no ha sido inicializada.
"""
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Extraer todos los bloques <script>
script_blocks = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', content, re.DOTALL)
print(f"Bloques <script> encontrados: {len(script_blocks)}")

errors_found = 0
for idx, block in enumerate(script_blocks):
    # Contar llaves
    opens = block.count('{')
    closes = block.count('}')
    if opens != closes:
        print(f"\nBLOCK {idx}: DESBALANCEADO! opens={opens} closes={closes} diff={opens-closes}")
        # Show first 300 chars
        print("Preview:", block[:300])
        errors_found += 1
    else:
        print(f"Block {idx}: OK ({opens} llaves, {len(block)} chars)")

print(f"\nTotal errores de llaves: {errors_found}")

# 2. Also check arranque specifically
idx_arr = content.find("(function arranque()")
arr_end = content.find("})();", idx_arr) + 5
arr_block = content[idx_arr:arr_end]
opens_arr = arr_block.count('{')
closes_arr = arr_block.count('}')
print(f"\narranque() llaves: opens={opens_arr} closes={closes_arr} balanced={opens_arr==closes_arr}")
print(arr_block)
