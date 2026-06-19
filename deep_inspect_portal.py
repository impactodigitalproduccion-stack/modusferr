#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Busca todos los posibles puntos de fallo en portal.html:
1. Errores de JS que puedan romper la ejecucion
2. Referencias a funciones/variables inexistentes criticas
3. El DUI-blocker: si sigue bloqueando aunque haya sesion
4. Cualquier redirect inesperado
"""
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    content = f.read()
    lines = content.split('\n')

print("=== 1. DUI-blocker overlay ===")
for i, line in enumerate(lines, 1):
    if 'dui-blocker' in line.lower():
        print(f"L{i}: {line.rstrip()[:115]}")

print("\n=== 2. mostrarDashboard calls and returns ===")
in_func = False
brace_count = 0
for i, line in enumerate(lines, 1):
    if 'function mostrarDashboard' in line:
        in_func = True
    if in_func:
        brace_count += line.count('{') - line.count('}')
        print(f"L{i}: {line.rstrip()[:115]}")
        if brace_count <= 0 and i > 4355:
            break
    if i > 4470:
        break

print("\n=== 3. location.replace / location.href calls in script ===")
for i, line in enumerate(lines, 1):
    if ('location.replace' in line or 'location.href' in line) and i > 4200:
        print(f"L{i}: {line.rstrip()[:115]}")
    if i > 5500:
        break

print("\n=== 4. produccion vs ventas - what _P is pointing to ===")
for i, line in enumerate(lines, 1):
    if "_P=" in line or "_P =" in line:
        print(f"L{i}: {line.rstrip()[:115]}")
    if i > 5500:
        break

print("\n=== 5. Check if 'productos' path in R object ===")
for i, line in enumerate(lines, 1):
    if "var R=" in line or "const R=" in line:
        for j in range(i-1, min(i+15, len(lines))):
            print(f"L{j+1}: {lines[j].rstrip()[:115]}")
        break

print("\n=== 6. arranque() full new code ===")
for i, line in enumerate(lines, 1):
    if 'function arranque' in line or '(function arranque' in line:
        for j in range(i-1, min(i+35, len(lines))):
            print(f"L{j+1}: {lines[j].rstrip()[:115]}")
        break

print("\n=== 7. Check for broken JS syntax around session check ===")
# Find the new session check we added
idx = content.find("Si ya tenemos sesion valida de localStorage")
if idx >= 0:
    segment = content[max(0,idx-50):idx+600]
    print(segment)
else:
    print("WARNING: 'Si ya tenemos sesion valida' NOT FOUND in portal.html!")
    print("Checking if old arranque is still there...")
    idx2 = content.find("firebase.auth().onAuthStateChanged")
    if idx2 >= 0:
        print(f"firebase.auth().onAuthStateChanged found at char {idx2}")
        print(content[max(0,idx2-200):idx2+400])
