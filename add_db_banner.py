#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agrega un banner de aviso en el portal cuando la DB del negocio no tiene datos.
Se inyecta en la funcion init() despues de db.ref(R.info()).on() para que cuando
el info venga vacio, muestre un boton de "Inicializar Base de Datos Demo".
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Inyectar el banner HTML en el dashboard (resumen) justo antes del primer <div class="page" id="page-resumen">
# Buscar donde esta la pagina de resumen
OLD_RESUMEN_START = '<div class="page" id="page-resumen">'
BANNER_HTML = '''
<!-- Banner: DB no inicializada -->
<div id="db-init-banner" style="display:none;position:fixed;bottom:20px;left:50%;transform:translateX(-50%);z-index:9999;background:linear-gradient(135deg,#1e293b,#0f172a);color:white;border-radius:16px;padding:16px 24px;box-shadow:0 20px 60px rgba(0,0,0,0.4);border:1px solid rgba(249,115,22,0.4);max-width:480px;width:95%;animation:fadeInUp 0.4s ease">
  <div style="display:flex;align-items:center;gap:12px">
    <div style="font-size:28px">&#x1f6e0;</div>
    <div style="flex:1">
      <div style="font-size:13px;font-weight:900;color:#f97316;margin-bottom:4px">Base de Datos no inicializada</div>
      <div style="font-size:11px;color:#94a3b8;line-height:1.5">El negocio <b style="color:white">ferre-demo</b> no tiene datos en Firebase. Haz clic en Inicializar para cargar el cat&#xe1;logo y datos demo.</div>
    </div>
    <div style="display:flex;flex-direction:column;gap:6px">
      <button onclick="window.open('index.html','_blank')" style="padding:8px 14px;border-radius:10px;border:none;background:linear-gradient(135deg,#f97316,#ea580c);color:white;font-weight:800;font-size:11px;cursor:pointer;white-space:nowrap">&#x1f680; Inicializar DB</button>
      <button onclick="document.getElementById('db-init-banner').style.display='none'" style="padding:6px 14px;border-radius:10px;border:1px solid rgba(255,255,255,0.1);background:transparent;color:#64748b;font-size:10px;cursor:pointer">Cerrar</button>
    </div>
  </div>
</div>

<div class="page" id="page-resumen">'''

if OLD_RESUMEN_START in content:
    content = content.replace(OLD_RESUMEN_START, BANNER_HTML, 1)
    print("Banner HTML inyectado")
else:
    print("WARN: page-resumen no encontrado")

# 2. Inyectar logica JS para mostrar el banner cuando la info viene vacia
# Buscar el listener de R.info() en init()
OLD_INFO_LISTENER = "  db.ref(R.info()).on('value',function(snap){\n    var inf=snap.val()||{};\n    datosBiz=inf; // store globally for reports"
NEW_INFO_LISTENER = "  db.ref(R.info()).on('value',function(snap){\n    var inf=snap.val()||{};\n    datosBiz=inf; // store globally for reports\n    // Mostrar banner si la DB no tiene datos del negocio\n    var banner=document.getElementById('db-init-banner');\n    if(banner){if(!inf||!inf.nombre){banner.style.display='block';}else{banner.style.display='none';}}"

if OLD_INFO_LISTENER in content:
    content = content.replace(OLD_INFO_LISTENER, NEW_INFO_LISTENER)
    print("Banner JS inyectado en listener de info")
else:
    print("WARN: listener de info no encontrado exactamente")

with open("portal.html", "w", encoding="utf-8") as f:
    f.write(content)

print("portal.html guardado")
