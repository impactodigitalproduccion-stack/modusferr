#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fix_bugs.py
Corrige dos bugs:
  1. pos.html: dropdown de clientes (CSS faltante + llamada a seleccionarClienteCompleto)
  2. portal.html: no carga datos porque firebase.auth() bloquea sin usuario autenticado
"""

# ══════════════════════════════════════════
#  FIX 1 — pos.html: Dropdown de Clientes
# ══════════════════════════════════════════
with open("pos.html", "r", encoding="utf-8") as f:
    pos = f.read()

# 1a. Agregar CSS faltante para .cli-drop y .cli-item antes de </style>
cli_css = """
/* ── Cliente Dropdown ── */
.cli-wrap { position: relative; }
.cli-drop {
  display: none;
  position: absolute;
  top: calc(100% + 4px);
  left: 0; right: 0;
  background: white;
  border: 1.5px solid var(--border);
  border-radius: var(--radius-md);
  box-shadow: 0 8px 32px rgba(15,23,42,0.14);
  z-index: 500;
  max-height: 280px;
  overflow-y: auto;
}
.cli-drop.open { display: block; }
.cli-item {
  padding: 11px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--border);
  transition: background 0.15s;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.cli-item:last-child { border-bottom: none; }
.cli-item:hover { background: var(--accent-light); }
.cli-nom { font-weight: 800; font-size: 13px; color: var(--primary); }
.cli-tel { font-size: 11px; color: var(--text-sub); margin-top: 2px; }
.cli-empty { padding: 16px; text-align: center; color: var(--text-sub); font-size: 12px; }
"""

if ".cli-drop" not in pos:
    pos = pos.replace("</style>", cli_css + "\n</style>", 1)
    print("FIX 1a: CSS de .cli-drop agregado")
else:
    print("FIX 1a: CSS de .cli-drop ya existe, omitido")

# 1b. Corregir buscarCliente para llamar seleccionarClienteCompleto
# El problema: genera items con onclick="seleccionarCliente(...)" en vez de seleccionarClienteCompleto
# Ademas faltan _key porque los clientes no se almacenaban con _key en el mapa antiguo

# Reemplazar la funcion buscarCliente completa para usar seleccionarClienteCompleto y event.stopPropagation
old_buscar = """function buscarCliente(q){
  var drop=document.getElementById('cli-drop');if(!drop)return;
  var todos=Object.values(_clientes||{});
  var res=[];
  if(q==='_all_'){
    res=todos.slice().sort(function(a,b){return(a.nombre||'').localeCompare(b.nombre||'');}).slice(0,25);
  } else {
    if(!q||q.length<2){drop.classList.remove('open');return;}
    var ql=q.toLowerCase();
    res=todos.filter(function(x){return(x.nombre||'').toLowerCase().includes(ql)||(x.telefono||'').includes(q);}).slice(0,10);
  }
  if(!res.length){drop.innerHTML='<div class="cli-empty">Sin resultados</div>';drop.classList.add('open');return;}
  drop.innerHTML=res.map(function(x){
    var s2=parseFloat(x.saldo_pendiente||0),l2=parseFloat(x.limite_credito||0);
    var cb=l2>0?'<span style="font-size:9px;padding:1px 5px;border-radius:6px;background:'+(s2>=l2?'#fee2e2':'#dcfce7')+';color:'+(s2>=l2?'#991b1b':'#166534')+'\">\U0001f4b3 $'+s2.toFixed(0)+'/'+l2.toFixed(0)+'</span>':'';
    return '<div class="cli-item" onclick="seleccionarClienteCompleto(\''+x._key+'\',\''+(x.nombre||'').replace(/'/g,"\\'")+'\',' +(x.telefono||'')+'\')">' +cb+"""

new_buscar = """function buscarCliente(q){
  var drop=document.getElementById('cli-drop');if(!drop)return;
  var todos=Object.values(_clientes||{});
  var res=[];
  if(q==='_all_'){
    res=todos.slice().sort(function(a,b){return(a.nombre||'').localeCompare(b.nombre||'');}).slice(0,25);
  } else {
    if(!q||q.length<2){drop.classList.remove('open');return;}
    var ql=q.toLowerCase();
    res=todos.filter(function(x){return(x.nombre||'').toLowerCase().includes(ql)||(x.telefono||'').includes(q);}).slice(0,10);
  }
  if(!res.length){drop.innerHTML='<div class="cli-empty">Sin resultados</div>';drop.classList.add('open');return;}
  drop.innerHTML=res.map(function(x){
    var s2=parseFloat(x.saldo_pendiente||0),l2=parseFloat(x.limite_credito||0);
    var cb=l2>0?'<span style="font-size:9px;padding:1px 5px;border-radius:6px;background:'+(s2>=l2?'#fee2e2':'#dcfce7')+';color:'+(s2>=l2?'#991b1b':'#166534')+'\">\U0001f4b3 $'+s2.toFixed(0)+'/'+l2.toFixed(0)+'</span>':'';
    var safeKey=(x._key||'').replace(/'/g,"\\'");
    var safNom=(x.nombre||'').replace(/'/g,"\\'");
    var safTel=(x.telefono||'').replace(/'/g,"\\'");
    return '<div class="cli-item" onmousedown="event.preventDefault()" onclick="seleccionarClienteCompleto(\''+safeKey+'\',\''+safNom+'\',\''+safTel+'\');event.stopPropagation()">'+cb+"""

if old_buscar in pos:
    pos = pos.replace(old_buscar, new_buscar)
    print("FIX 1b: buscarCliente corregida para usar seleccionarClienteCompleto")
else:
    print("WARN: No se encontro el bloque buscarCliente exacto — aplicando fix alternativo")
    # Buscar el patron especifico de la linea del onclick incorrecto
    old_onclick = "    return '<div class=\"cli-item\" onclick=\"seleccionarClienteCompleto('+"
    if old_onclick in pos:
        # Ya fue parcialmente corregido, agregar solo onmousedown y stopPropagation
        pos = pos.replace(
            'return \'<div class="cli-item" onclick="seleccionarClienteCompleto(\\\'\'',
            'return \'<div class="cli-item" onmousedown="event.preventDefault()" onclick="seleccionarClienteCompleto(\\\'\''
        )
        print("FIX 1b(alt): onmousedown agregado")

# 1c. Asegurar que la linea de render llama a seleccionarClienteCompleto no seleccionarCliente
if "onclick=\"seleccionarCliente(\\'" in pos and "seleccionarClienteCompleto" not in pos[pos.find("function buscarCliente"):pos.find("function buscarCliente")+800]:
    pos = pos.replace(
        "onclick=\"seleccionarCliente(\\''+(x.nombre||'').replace(/'/g,\"\\\\'\")+\"\\',\\'\"+(x.telefono||'')+\"\\')\\\"",
        "onmousedown=\"event.preventDefault()\" onclick=\"seleccionarClienteCompleto(\\''+(x._key||'')+'\\',\\'\"+(x.nombre||'').replace(/'/g,\"\\\\'\")+\"\\',\\'\"+(x.telefono||'')+\"\\');event.stopPropagation()\\\""
    )
    print("FIX 1c: seleccionarCliente cambiado a seleccionarClienteCompleto en dropdown")

with open("pos.html", "w", encoding="utf-8") as f:
    f.write(pos)
print("pos.html guardado")

# ══════════════════════════════════════════
#  FIX 2 — portal.html: Auth blocker
# ══════════════════════════════════════════
with open("portal.html", "r", encoding="utf-8") as f:
    portal = f.read()

# El portal usa firebase.auth().onAuthStateChanged() que bloquea si no hay usuario Auth
# Solucion: modificar el arranque() para que si hay _session valida, pase directo sin esperar auth
old_arranque = """(function arranque(){
  firebase.auth().onAuthStateChanged(function(user) {
    if (!user) {
      window.location.replace('index.html');
      return;
    }
    // Si ya tenemos sesión (ya sea de propietario o de operador PIN), mostrar dashboard
    if (_session && (_session.dui || _session.empKey || _session.rol)) {
      mostrarDashboard(_session);
    } else {
      // Fallback: mostrar DUI Blocker (acceso directo sin pasar por el PIN de index)
      var dblock = document.getElementById('dui-blocker-overlay');
      if (dblock) {
        dblock.style.display = 'flex';
        setTimeout(function(){ var inp = document.getElementById('dui-blocker-input'); if(inp) inp.focus(); }, 100);
      }"""

new_arranque = """(function arranque(){
  // Si ya tenemos sesion valida de localStorage (flujo index.html -> portal.html), mostrar directo
  if (_session && (_session.dui || _session.empKey || _session.rol)) {
    setTimeout(function(){ mostrarDashboard(_session); }, 0);
    return;
  }
  // Sin sesion: intentar via firebase.auth (fallback para otros flujos)
  if (typeof firebase !== 'undefined' && firebase.auth) {
    firebase.auth().onAuthStateChanged(function(user) {
      // Re-verificar sesion por si se cargo despues
      var _sess2 = null;
      try { _sess2 = JSON.parse(localStorage.getItem('modus_session_'+negocioID)||'null'); } catch(e) {}
      if (_sess2 && (_sess2.dui || _sess2.empKey || _sess2.rol)) {
        _session = _sess2;
        mostrarDashboard(_session);
        return;
      }
      if (!user) {
        window.location.replace('index.html');
        return;
      }
      // Si ya tenemos sesion (ya sea de propietario o de operador PIN), mostrar dashboard
      if (_session && (_session.dui || _session.empKey || _session.rol)) {
        mostrarDashboard(_session);
      } else {
        // Fallback: mostrar DUI Blocker (acceso directo sin pasar por el PIN de index)
        var dblock = document.getElementById('dui-blocker-overlay');
        if (dblock) {
          dblock.style.display = 'flex';
          setTimeout(function(){ var inp = document.getElementById('dui-blocker-input'); if(inp) inp.focus(); }, 100);
        }"""

if old_arranque in portal:
    portal = portal.replace(old_arranque, new_arranque)
    print("FIX 2: arranque() del portal corregido")
else:
    print("WARN: bloque arranque() no encontrado exactamente")
    # Try a minimal fix: just bypass auth check if session exists
    old_auth = "  firebase.auth().onAuthStateChanged(function(user) {\n    if (!user) {\n      window.location.replace('index.html');\n      return;\n    }"
    new_auth = "  firebase.auth().onAuthStateChanged(function(user) {\n    // Re-check session (may have been set by index.html login flow)\n    try { var s2=JSON.parse(localStorage.getItem('modus_session_'+negocioID)||'null');if(s2&&(s2.empKey||s2.rol)){_session=s2;} } catch(e) {}\n    if (!user && !(_session&&(_session.dui||_session.empKey||_session.rol))) {\n      window.location.replace('index.html');\n      return;\n    }"
    if old_auth in portal:
        portal = portal.replace(old_auth, new_auth)
        print("FIX 2 (alt): onAuthStateChanged mejorado para re-leer session")
    else:
        print("ERROR: No se pudo parchear el arranque del portal")

with open("portal.html", "w", encoding="utf-8") as f:
    f.write(portal)
print("portal.html guardado")
print("\nFixes aplicados!")
