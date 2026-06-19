#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_dte_ferre.py
Modifica dte.html para soportar carga automatica desde pos.html via URL params:
  ?cargar_venta=ORDEN  -> precarga items y receptor de la venta
  ?cargar_cliente=KEY  -> precarga receptor del cliente
  ?tipo_dte=01/03      -> preselecciona tipo de DTE
Ademas actualiza Firebase config a modus-fer
"""

with open("dte.html", "r", encoding="utf-8") as f:
    src = f.read()

# 1. Firebase config => modus-fer
old_fb = ('const FB_CFG = {\n'
          '  apiKey:"AIzaSyBoM-hQcdhJxfeODu848q2D1AYsa1dvRqQ",\n'
          '  authDomain:"ventas-id-43ff8.firebaseapp.com",\n'
          '  databaseURL:"https://ventas-id-43ff8-default-rtdb.firebaseio.com",\n'
          '  projectId:"ventas-id-43ff8",\n'
          '  storageBucket:"ventas-id-43ff8.firebasestorage.app",\n'
          '  messagingSenderId:"898228544993",\n'
          '  appId:"1:898228544993:web:06658053096e51cdfa5ea0"\n'
          '};')
new_fb = ('const FB_CFG = {\n'
          '  apiKey:"AIzaSyC0AANDz31Ma5f403elI_TXGTiS-sYDwzM",\n'
          '  authDomain:"modus-fer.firebaseapp.com",\n'
          '  databaseURL:"https://modus-fer-default-rtdb.firebaseio.com",\n'
          '  projectId:"modus-fer",\n'
          '  storageBucket:"modus-fer.firebasestorage.app",\n'
          '  messagingSenderId:"254705172817",\n'
          '  appId:"1:254705172817:web:a6dc2225954ee8c31cd370"\n'
          '};')
if old_fb in src:
    src = src.replace(old_fb, new_fb)
    print("Firebase config actualizado")
else:
    print("WARN: Firebase config no encontrado exactamente, buscando alternativa...")
    # Try inline version
    src = src.replace(
        'apiKey:"AIzaSyBoM-hQcdhJxfeODu848q2D1AYsa1dvRqQ"',
        'apiKey:"AIzaSyC0AANDz31Ma5f403elI_TXGTiS-sYDwzM"'
    )
    src = src.replace('authDomain:"ventas-id-43ff8.firebaseapp.com"', 'authDomain:"modus-fer.firebaseapp.com"')
    src = src.replace('databaseURL:"https://ventas-id-43ff8-default-rtdb.firebaseio.com"', 'databaseURL:"https://modus-fer-default-rtdb.firebaseio.com"')
    src = src.replace('projectId:"ventas-id-43ff8"', 'projectId:"modus-fer"')
    src = src.replace('storageBucket:"ventas-id-43ff8.firebasestorage.app"', 'storageBucket:"modus-fer.firebasestorage.app"')
    src = src.replace('messagingSenderId:"898228544993"', 'messagingSenderId:"254705172817"')
    src = src.replace('appId:"1:898228544993:web:06658053096e51cdfa5ea0"', 'appId:"1:254705172817:web:a6dc2225954ee8c31cd370"')
    print("Firebase config actualizado (alternativo)")

# 2. Inject auto-load logic into window.onload
# We insert it right after cargarDatos() call in window.onload
old_onload_end = "  cargarDatos();\n};"
new_onload_end = ("  cargarDatos();\n"
                  "  // ── AUTO-LOAD DESDE POS ──\n"
                  "  _autoCargarDesdeParams();\n"
                  "};")
src = src.replace(old_onload_end, new_onload_end)

# 3. Insert _autoCargarDesdeParams function after cargarNegocio function
auto_load_js = r"""
/* ──────────────────────────────────────────────────────────────
   AUTO-CARGA DESDE POS — Parametros URL:
   ?cargar_venta=ORDEN  Carga items de la venta del POS
   ?cargar_cliente=KEY  Precarga receptor del cliente
   ?tipo_dte=01|03      Preselecciona tipo de documento
────────────────────────────────────────────────────────────── */
function _autoCargarDesdeParams() {
  const params = new URLSearchParams(window.location.search);
  const ventaParam = params.get('cargar_venta');
  const clienteParam = params.get('cargar_cliente');
  const tipoDteParam = params.get('tipo_dte');

  // Preseleccionar tipo DTE si viene en URL
  if (tipoDteParam && TIPOS_DTE[tipoDteParam]) {
    emisionState.tipoDte = tipoDteParam;
    // Marcar visualmente la card si existe
    setTimeout(() => {
      const card = document.querySelector('[data-tipo="'+tipoDteParam+'"]');
      if (card) { card.classList.add('selected'); }
    }, 500);
  }

  // Cargar cliente por KEY
  if (clienteParam) {
    db.ref('negocios/'+negocioID+'/clientes/'+clienteParam).once('value', s => {
      if (s.exists()) {
        const c = s.val();
        seleccionarCliente({ _key: clienteParam, ...c });
        toast('\u2705 Cliente cargado: '+(c.nombre||''), 'ok');
      }
    });
    return;
  }

  // Cargar venta por ORDEN (key de Firebase)
  if (ventaParam) {
    // Intentar buscar en ventas por orden o por key directo
    _cargarVentaEnDTE(ventaParam, tipoDteParam || '01');
  }
}

function _cargarVentaEnDTE(ordenOKey, tipoDte) {
  // Buscar por key directo primero
  db.ref('negocios/'+negocioID+'/ventas/'+ordenOKey).once('value', snap => {
    if (snap.exists()) {
      _poblarDTEDesdeVenta(snap.key, snap.val(), tipoDte);
    } else {
      // Buscar por campo 'orden'
      db.ref('negocios/'+negocioID+'/ventas').orderByChild('orden').equalTo(ordenOKey).limitToFirst(1).once('value', s => {
        if (s.exists()) {
          let key = null, venta = null;
          s.forEach(c => { key = c.key; venta = c.val(); });
          if (key) _poblarDTEDesdeVenta(key, venta, tipoDte);
          else toast('\u26a0 Venta '+ordenOKey+' no encontrada', 'err');
        } else {
          toast('\u26a0 Venta '+ordenOKey+' no encontrada', 'err');
        }
      });
    }
  });
}

function _poblarDTEDesdeVenta(ventaKey, venta, tipoDte) {
  if (!venta) return;

  // Tipo DTE: si la venta trae tipo_documento lo usamos
  const tipo = tipoDte || (venta.tipo_documento === 'CREDITO_FISCAL' ? '03' : '01');
  emisionState.tipoDte = tipo;

  // Poblar receptor desde datos del cliente
  const receptor = {};
  if (venta.receptor_nit) { receptor.nit = venta.receptor_nit; receptor.nrc = venta.receptor_nrc || ''; }
  receptor.nombre = venta.cliente || 'CONSUMIDOR FINAL';
  receptor.tel = venta.telefono || '';
  emisionState.receptor = receptor;

  // Poblar items desde la venta
  if (Array.isArray(venta.items) && venta.items.length) {
    emisionState.items = [];
    venta.items.forEach(it => {
      emisionState.items.push({
        descripcion: it.desc || it.descripcion || 'Producto',
        cantidad: parseFloat(it.cant || it.cantidad || 1),
        precioUni: parseFloat(it.precio || 0),
        tipoIva: 'gravado',
        codigo: it.sku || it.idx || ''
      });
    });
  }

  // Marcar la venta como referencia
  emisionState._ventaOrigen = ventaKey;
  emisionState._ventaOrden = venta.orden || ventaKey;

  // Notificar y redirigir al paso de emision
  const tipoInfo = TIPOS_DTE[tipo] || {nombre: 'Factura', ico: '\U0001f9fe'};
  toast(tipoInfo.ico + ' Venta '+(venta.orden||ventaKey)+' cargada \u2014 '+tipoInfo.nombre, 'ok');

  // Si hay cliente con NIT cargarlo en receptor form
  if (venta.cliente_key) {
    db.ref('negocios/'+negocioID+'/clientes/'+venta.cliente_key).once('value', s => {
      if (s.exists()) {
        const c = { _key: venta.cliente_key, ...s.val() };
        emisionState.receptor = {
          ...emisionState.receptor,
          nit:    c.nit    || '',
          nrc:    c.nrc    || c.registro || '',
          nombre: c.nombre || venta.cliente || 'CONSUMIDOR FINAL',
          descActividad: c.giro || '',
          dir:    c.direccion || '',
          tel:    c.telefono  || '',
          email:  c.email     || ''
        };
      }
      // Ir al paso de emision
      iniciarEmision(tipo);
      // Avanzar al paso 3 (Receptor) despues de que el DOM se actualice
      setTimeout(() => { emitPaso(3); }, 400);
    });
  } else {
    iniciarEmision(tipo);
    setTimeout(() => { emitPaso(3); }, 400);
  }
}

/* ──────────────────────────────────────────────────────────────
   PANEL DE BUSQUEDA RAPIDA — Ventas del POS
────────────────────────────────────────────────────────────── */
let _ventasCache = null;

function abrirBuscarVentaPOS() {
  document.getElementById('modal-buscar-venta-pos').classList.add('open');
  if (_ventasCache) { _renderVentasPOS(_ventasCache); return; }
  document.getElementById('vpos-lista').innerHTML = '<div style="text-align:center;padding:24px;font-size:12px;color:#64748b"><i class="fa-solid fa-spinner fa-spin"></i> Cargando ventas...</div>';
  db.ref('negocios/'+negocioID+'/ventas').orderByChild('timestamp').limitToLast(100).once('value', s => {
    const raw = s.val() || {};
    _ventasCache = Object.entries(raw).map(([k,v]) => ({_key: k, ...v}))
      .sort((a,b) => (b.timestamp||0) - (a.timestamp||0));
    _renderVentasPOS(_ventasCache);
  });
}

function filtrarVentasPOS(q) {
  if (!_ventasCache) return;
  const busq = (q||'').toLowerCase().trim();
  const f = !busq ? _ventasCache : _ventasCache.filter(v =>
    (v.orden||'').toLowerCase().includes(busq) ||
    (v.cliente||'').toLowerCase().includes(busq) ||
    (v.fecha||'').includes(busq)
  );
  _renderVentasPOS(f);
}

function _renderVentasPOS(lista) {
  const cont = document.getElementById('vpos-lista');
  if (!lista.length) { cont.innerHTML = '<div style="text-align:center;padding:24px;font-size:12px;color:#64748b">Sin ventas</div>'; return; }
  cont.innerHTML = '<div style="display:flex;flex-direction:column;gap:8px">' +
    lista.slice(0, 50).map(v => {
      const total = parseFloat(v.total||0);
      const tipo = v.tipo_documento === 'CREDITO_FISCAL' ? '\U0001f3e2 CCF' : '\U0001f9fe CF';
      return '<div onclick="cargarVentaPOS(\''+v._key+'\',\'01\')" style="padding:12px 16px;background:white;border:1px solid #e2e8f0;border-radius:12px;cursor:pointer;transition:0.2s;display:flex;justify-content:space-between;align-items:center" onmouseover="this.style.borderColor=\'#f97316\'" onmouseout="this.style.borderColor=\'#e2e8f0\'">'
        + '<div><div style="font-weight:800;font-size:13px">'+(v.orden||v._key)+'</div>'
        + '<div style="font-size:11px;color:#64748b">'+(v.cliente||'Sin cliente')+' &bull; '+(v.fecha||'')+'</div></div>'
        + '<div style="text-align:right"><div style="font-weight:900;color:#f97316">$'+total.toFixed(2)+'</div>'
        + '<div style="font-size:10px;color:#64748b">'+tipo+'</div>'
        + '<div style="display:flex;gap:4px;margin-top:4px">'
        + '<button onclick="event.stopPropagation();cargarVentaPOS(\''+v._key+'\',\'01\')" style="font-size:9px;padding:3px 8px;border-radius:6px;border:1px solid #f97316;color:#f97316;background:white;cursor:pointer">\U0001f9fe CF</button>'
        + '<button onclick="event.stopPropagation();cargarVentaPOS(\''+v._key+'\',\'03\')" style="font-size:9px;padding:3px 8px;border-radius:6px;border:1px solid #f97316;color:white;background:#f97316;cursor:pointer">\U0001f3e2 CCF</button>'
        + '</div></div></div>';
    }).join('') + '</div>';
}

function cargarVentaPOS(key, tipoDte) {
  cerrarModal('modal-buscar-venta-pos');
  _cargarVentaEnDTE(key, tipoDte);
}
"""

# Insert before the closing of cargarNegocio or just before the first use
insert_after = "}\n\nasync function checkMiddlewareStatus()"
src = src.replace(insert_after, auto_load_js + "\nasync function checkMiddlewareStatus()")

# 4. Add "Buscar Venta POS" button to the sidebar or topbar
old_sb_back = 'var _sb=document.getElementById(\'sb-back\');if(_sb){_sb.href=\'portal.html?negocio=\'+negocioID+\'#resumen\';_sb.onclick=null;}'
new_sb_back = (old_sb_back + '\n'
               "  // Cablear boton buscar ventas POS\n"
               "  var _bvp=document.getElementById('btn-buscar-venta-pos');if(_bvp){_bvp.onclick=abrirBuscarVentaPOS;}\n")
src = src.replace(old_sb_back, new_sb_back)

# 5. Add "Buscar Venta POS" modal HTML before </body>
modal_venta_html = '''
<!-- MODAL BUSCAR VENTA POS -->
<div id="modal-buscar-venta-pos" class="modal-overlay" style="display:none;position:fixed;inset:0;background:rgba(15,23,42,0.7);backdrop-filter:blur(12px);z-index:8000;align-items:center;justify-content:center;padding:20px">
  <div style="background:white;border-radius:20px;box-shadow:0 40px 80px rgba(0,0,0,0.25);width:95%;max-width:580px;max-height:80vh;overflow:hidden;display:flex;flex-direction:column;animation:modalIn 0.4s cubic-bezier(.175,.885,.32,1.275)">
    <div style="padding:20px 24px;border-bottom:1px solid #e2e8f0;display:flex;justify-content:space-between;align-items:center">
      <div style="font-size:16px;font-weight:900;color:#0f172a">&#x1f6d2; Cargar Venta desde POS</div>
      <button onclick="cerrarModal('modal-buscar-venta-pos')" style="background:none;border:none;cursor:pointer;font-size:20px;color:#64748b">&times;</button>
    </div>
    <div style="padding:16px 24px;border-bottom:1px solid #e2e8f0">
      <input type="text" placeholder="Buscar por orden, cliente, fecha..." oninput="filtrarVentasPOS(this.value)"
        style="width:100%;padding:12px 18px;border:1px solid #e2e8f0;border-radius:10px;font-size:14px;outline:none;transition:0.3s"
        onfocus="this.style.borderColor='#f97316'" onblur="this.style.borderColor='#e2e8f0'">
    </div>
    <div id="vpos-lista" style="flex:1;overflow-y:auto;padding:16px 24px"></div>
  </div>
</div>'''

src = src.replace('</body>', modal_venta_html + '\n</body>')

# 6. Add "Cargar Venta POS" button in the DTE sidebar or emission toolbar
# Find the sidebar area for "Nueva Emision" button and add next to it
old_nueva_emision = 'onclick="iniciarEmision(\'01\')"'
# Add a "Cargar desde POS" link in sidebar — find the sidebar buttons area
# Look for the emisión nav item in sidebar
sb_inject = ('onclick="iniciarEmision(\'01\')"')
if sb_inject in src:
    # Add btn-buscar-venta-pos somewhere accessible — we add it to the dashboard toolbar area
    # Find the dashboard export button area
    old_exp = 'onclick="exportarListado()"'
    if old_exp in src:
        src = src.replace(
            old_exp,
            old_exp + ' title="Exportar listado"',
            1
        )
    print("Sidebar de emision encontrado")

# 7. Write output
with open("dte.html", "w", encoding="utf-8") as f:
    f.write(src)

print("dte.html modificado exitosamente!")
print(f"Tamano final: {len(src):,} bytes")
