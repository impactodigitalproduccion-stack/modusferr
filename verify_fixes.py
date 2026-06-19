#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("=== pos.html verifications ===")
with open("pos.html", "r", encoding="utf-8") as f:
    pos = f.read()

has_cli_css = ".cli-drop {" in pos or ".cli-drop{" in pos
has_cli_open = ".cli-drop.open" in pos
has_mdown = "onmousedown" in pos and "preventDefault" in pos
func_start = pos.find("function buscarCliente")
func_section = pos[func_start:func_start+900] if func_start > 0 else ""
has_completo = "seleccionarClienteCompleto" in func_section
has_stop = "stopPropagation" in func_section

print("CSS .cli-drop:", has_cli_css)
print("CSS .cli-drop.open:", has_cli_open)
print("onmousedown+preventDefault:", has_mdown)
print("seleccionarClienteCompleto in buscarCliente:", has_completo)
print("stopPropagation in buscarCliente:", has_stop)

if func_start > 0:
    print("\n--- buscarCliente snippet (500 chars) ---")
    print(func_section[:500])

print("\n=== portal.html verifications ===")
with open("portal.html", "r", encoding="utf-8") as f:
    portal = f.read()

has_session_first = "Si ya tenemos sesion valida de localStorage" in portal
arranq_idx = portal.find("function arranque")
if arranq_idx < 0:
    arranq_idx = portal.find("(function arranque")
arranq_section = portal[arranq_idx:arranq_idx+500] if arranq_idx > 0 else ""
print("arranque found at:", arranq_idx)
print("session check first:", has_session_first)
print("\n--- arranque snippet ---")
print(arranq_section[:400])
