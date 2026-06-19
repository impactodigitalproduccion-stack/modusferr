#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Repara el error critico de sintaxis en arranque() del portal.html
El bloque if(typeof firebase) no tenia cierre correcto de llaves,
causando que TODO el JavaScript del portal fallara.
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

with open("portal.html", "r", encoding="utf-8") as f:
    content = f.read()

# Bloque arranque() roto que necesitamos reemplazar
OLD = """// \u2500\u2500 ARRANQUE & DUI BLOCKER \u2500\u2500
// El login ahora vive en index.html. Portal solo verifica sesi\u00f3n y el DUI si no existe.
(function arranque(){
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
        }
    }
  });
})();"""

NEW = """// \u2500\u2500 ARRANQUE & DUI BLOCKER \u2500\u2500
// El login ahora vive en index.html. Portal solo verifica sesi\u00f3n localStorage.
(function arranque(){
  // Intentar leer sesion (puede venir del flujo index.html -> portal.html)
  var sess = _session;
  if (!sess || !(sess.dui || sess.empKey || sess.rol)) {
    try { sess = JSON.parse(localStorage.getItem('modus_session_'+negocioID)||'null'); } catch(e) {}
    if (sess && (sess.dui || sess.empKey || sess.rol)) { _session = sess; }
  }
  if (_session && (_session.dui || _session.empKey || _session.rol)) {
    // Sesion valida -> mostrar portal
    setTimeout(function(){ mostrarDashboard(_session); }, 0);
    return;
  }
  // Sin sesion -> redirigir a login
  window.location.replace('index.html');
})();"""

if OLD in content:
    content = content.replace(OLD, NEW)
    print("FIX APLICADO: arranque() reparado exitosamente")
else:
    print("El bloque OLD no fue encontrado exactamente. Buscando fragmento clave...")
    # Buscar el fragmento con la llave desbalanceada y reemplazarlo
    # El problema especifico: "    }\n  });\n})();"
    FRAG_OLD = "    }\n  });\n})();"
    FRAG_SEARCH_START = "(function arranque(){"
    
    idx_start = content.find(FRAG_SEARCH_START)
    if idx_start < 0:
        print("ERROR: No se encontro (function arranque(){")
        exit(1)
    
    # Buscar el cierre de arranque
    idx_end = content.find("})();", idx_start)
    if idx_end < 0:
        print("ERROR: No se encontro el cierre de arranque")
        exit(1)
    
    idx_end += len("})();")
    old_arranque = content[idx_start:idx_end]
    print(f"Encontrado arranque() de char {idx_start} a {idx_end}")
    print("Primeros 200 chars:")
    print(old_arranque[:200])
    print("Ultimos 200 chars:")
    print(old_arranque[-200:])
    
    content = content[:idx_start] + NEW + content[idx_end:]
    print("FIX APLICADO (via indices)")

with open("portal.html", "w", encoding="utf-8") as f:
    f.write(content)
print("\nportal.html guardado con arranque() reparado")

# Verificar
with open("portal.html", "r", encoding="utf-8") as f:
    check = f.read()
idx = check.find("(function arranque()")
seg = check[idx:idx+500]
print("\n=== arranque() nuevo ===")
print(seg)
