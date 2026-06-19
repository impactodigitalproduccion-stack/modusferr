#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inyecta el banner de DB no inicializada en portal.html"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    content = f.read()

BANNER_HTML = '''
<!-- Banner: DB no inicializada -->
<div id="db-init-banner" style="display:none;position:fixed;bottom:20px;left:50%;transform:translateX(-50%);z-index:9999;background:linear-gradient(135deg,#1e293b,#0f172a);color:white;border-radius:16px;padding:16px 24px;box-shadow:0 20px 60px rgba(0,0,0,0.4);border:1px solid rgba(249,115,22,0.4);max-width:480px;width:90%">
  <div style="display:flex;align-items:flex-start;gap:12px">
    <div style="font-size:28px">&#x1f6e0;</div>
    <div style="flex:1">
      <div style="font-size:13px;font-weight:900;color:#f97316;margin-bottom:4px">Base de Datos no inicializada</div>
      <div style="font-size:11px;color:#94a3b8;line-height:1.5">El negocio <b style="color:white">ferre-demo</b> no tiene datos en Firebase. Abre <b style="color:#f97316">index.html</b> y haz clic en "Inicializar Base de Datos Demo".</div>
    </div>
    <div style="display:flex;flex-direction:column;gap:6px;min-width:100px">
      <button onclick="window.open('index.html','_blank')" style="padding:8px 10px;border-radius:10px;border:none;background:linear-gradient(135deg,#f97316,#ea580c);color:white;font-weight:800;font-size:10px;cursor:pointer">&#x1f680; Inicializar</button>
      <button onclick="document.getElementById('db-init-banner').style.display='none'" style="padding:6px 10px;border-radius:10px;border:1px solid rgba(255,255,255,0.1);background:transparent;color:#64748b;font-size:10px;cursor:pointer">Cerrar</button>
    </div>
  </div>
</div>
'''

# Inject right before the page-resumen element (after its opening but before Greeting)
TARGET = 'id="page-resumen">'
idx = content.find(TARGET)
if idx >= 0:
    insert_pos = idx + len(TARGET)
    content = content[:insert_pos] + BANNER_HTML + content[insert_pos:]
    print(f"Banner HTML insertado en pos {insert_pos}")
else:
    print("ERROR: id=page-resumen no encontrado")

with open("portal.html", "w", encoding="utf-8") as f:
    f.write(content)

print("portal.html guardado")
