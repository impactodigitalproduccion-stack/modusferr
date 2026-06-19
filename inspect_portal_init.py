#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inspecciona init() y renderResumen en portal.html"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

total = len(lines)

# 1. Full init() function - lines 4824 onwards
print("=== init() function (primeras 80 lineas) ===")
in_init = False
count = 0
for i, line in enumerate(lines, 1):
    if 'function init(){' in line or (i == 4824):
        in_init = True
    if in_init:
        print(f"L{i}: {line.rstrip()[:115]}")
        count += 1
        if count > 80:
            break

# 2. Find renderResumen
print("\n=== renderResumen (primeras 60 lineas) ===")
in_rend = False
count2 = 0
for i, line in enumerate(lines, 1):
    if 'function renderResumen' in line:
        in_rend = True
    if in_rend:
        print(f"L{i}: {line.rstrip()[:115]}")
        count2 += 1
        if count2 > 60:
            break

# 3. Find what data listeners are set up
print("\n=== Firebase .on() / .once() listeners in init ===")
in_init2 = False
count3 = 0
for i, line in enumerate(lines, 1):
    if i == 4824:
        in_init2 = True
    if in_init2 and (".on(" in line or ".once(" in line):
        print(f"L{i}: {line.rstrip()[:115]}")
    if in_init2 and i > 4980:
        break
