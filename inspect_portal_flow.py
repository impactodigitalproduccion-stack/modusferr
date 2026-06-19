#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inspecciona el flujo completo de carga del portal:
mostrarDashboard -> init -> cargas de datos
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

total = len(lines)
print(f"Total lineas: {total}")

# 1. Find mostrarDashboard function
for i, line in enumerate(lines, 1):
    if 'function mostrarDashboard' in line:
        print(f"\n=== mostrarDashboard @ L{i} ===")
        for j in range(i-1, min(i+50, total)):
            print(f"L{j+1}: {lines[j].rstrip()[:115]}")
        break

# 2. Find init() call inside mostrarDashboard or elsewhere
print("\n=== Calls to init() ===")
for i, line in enumerate(lines, 1):
    if 'init()' in line or 'init();' in line:
        print(f"L{i}: {line.rstrip()[:115]}")

# 3. Find the showPage / renderPage functions
print("\n=== showPage / renderPage ===")
for i, line in enumerate(lines, 1):
    if 'function showPage' in line or 'function renderPage' in line or 'function mostrarPagina' in line:
        print(f"L{i}: {line.rstrip()[:115]}")
        for j in range(i, min(i+8, total)):
            print(f"  L{j+1}: {lines[j].rstrip()[:115]}")
