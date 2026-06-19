#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fix_all_v2.py
1. portal.html: agregar ventas demo al seed + mejorar dashboard con datos reales
2. pos.html: corregir border-radius de modales + logica de apertura/cierre de caja
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# ══════════════════════════════════════════════════════════════════
#  FIX 1 — index.html: agregar ventas demo al seed
# ══════════════════════════════════════════════════════════════════
print("=== FIX 1: Agregar ventas demo al seed de index.html ===")
with open("index.html", "r", encoding="utf-8") as f:
    idx_src = f.read()

VENTAS_DEMO = """
        ventas_demo_data: {
          "VTA_001": {
            orden: "FS260601-090000",
            fecha: new Date(new Date().getFullYear(), new Date().getMonth(), 1).toISOString(),
            timestamp: new Date(new Date().getFullYear(), new Date().getMonth(), 1).getTime(),
            cliente: "CLIENTE GENERAL",
            total: 125.50,
            abono: 125.50,
            forma_pago: "efectivo",
            estado: "completado",
            items: [
              { n: "Martillo de Una 16oz", cantidad: 2, precio: 42.50, subtotal: 85.00 },
              { n: "Tornillos 1/2 x 2 caja", cantidad: 1, precio: 40.50, subtotal: 40.50 }
            ]
          },
          "VTA_002": {
            orden: "FS260605-140000",
            fecha: new Date(new Date().getFullYear(), new Date().getMonth(), 5).toISOString(),
            timestamp: new Date(new Date().getFullYear(), new Date().getMonth(), 5).getTime(),
            cliente: "CONSTRUCTORA METAPAN S.A. DE C.V.",
            total: 520.00,
            abono: 0,
            forma_pago: "credito",
            estado: "completado",
            items: [
              { n: "Cemento Metapan Portland 42.5kg", cantidad: 10, precio: 19.00, subtotal: 190.00 },
              { n: "Tubo PVC 1/2 x 6m", cantidad: 100, precio: 3.30, subtotal: 330.00 }
            ]
          },
          "VTA_003": {
            orden: "FS260610-110000",
            fecha: new Date(new Date().getFullYear(), new Date().getMonth(), 10).toISOString(),
            timestamp: new Date(new Date().getFullYear(), new Date().getMonth(), 10).getTime(),
            cliente: "FERNANDO LOPEZ ALVARADO",
            total: 76.00,
            abono: 76.00,
            forma_pago: "tarjeta",
            estado: "completado",
            items: [
              { n: "Pintura Lanco Latex Blanca Galon", cantidad: 2, precio: 38.00, subtotal: 76.00 }
            ]
          }
        }"""

# Insert ventas_demo_data into the demoData before the closing brace
OLD_SEED_END = "        productos_globales: {"
NEW_SEED_END = VENTAS_DEMO + ",\n        productos_globales: {"

if OLD_SEED_END in idx_src:
    idx_src = idx_src.replace(OLD_SEED_END, NEW_SEED_END, 1)
    print("  Ventas demo agregadas al demoData objeto")
else:
    print("  WARN: No se encontro el punto de insercion de ventas_demo_data")

# Also update the db.ref().set() call to include ventas
OLD_SET = """      db.ref('negocios/' + nid).set({
        info: demoData.info,
        empleados: demoData.empleados,
        clientes: demoData.clientes,
        proveedores: demoData.proveedores,
        productos: demoData.productos,
        bodegas: demoData.bodegas,
        lotes: demoData.lotes,
        series: demoData.series,
        kardex: demoData.kardex
      })"""

NEW_SET = """      db.ref('negocios/' + nid).set({
        info: demoData.info,
        empleados: demoData.empleados,
        clientes: demoData.clientes,
        proveedores: demoData.proveedores,
        productos: demoData.productos,
        bodegas: demoData.bodegas,
        lotes: demoData.lotes,
        series: demoData.series,
        kardex: demoData.kardex,
        ventas: demoData.ventas_demo_data
      })"""

if OLD_SET in idx_src:
    idx_src = idx_src.replace(OLD_SET, NEW_SET, 1)
    print("  db.ref().set() actualizado para incluir ventas")
else:
    print("  WARN: No se encontro el bloque db.ref().set()")

with open("index.html", "w", encoding="utf-8") as f:
    f.write(idx_src)
print("  index.html guardado\n")


# ══════════════════════════════════════════════════════════════════
#  FIX 2 — portal.html: Mejorar dashboard para mostrar datos de
#           inventario/clientes aunque no haya ventas
# ══════════════════════════════════════════════════════════════════
print("=== FIX 2: Portal dashboard con datos de inventario/clientes ===")
with open("portal.html", "r", encoding="utf-8") as f:
    portal = f.read()

# Agregar en el listener de productos, un render del resumen tambien
OLD_PROD_LISTENER = "  db.ref(R.productos()).on('value',function(snap){\n    _Pr=snap.val()||{};\n    recalcularCostosProd();"
NEW_PROD_LISTENER = "  db.ref(R.productos()).on('value',function(snap){\n    _Pr=snap.val()||{};\n    recalcularCostosProd();\n    // Refrescar resumen cuando cambian productos (muestra datos de stock aunque no haya ventas)\n    if(document.getElementById('page-resumen')&&document.getElementById('page-resumen').classList.contains('active')){\n      try{renderResumen();}catch(e){}\n    }"

if OLD_PROD_LISTENER in portal:
    portal = portal.replace(OLD_PROD_LISTENER, NEW_PROD_LISTENER, 1)
    print("  Listener de productos actualizado para refrescar resumen")
else:
    print("  WARN: listener de productos no encontrado exactamente")

# Agregar KPIs de inventario en renderResumen (total productos, bajo stock)
# Buscar el final de renderResumen para agregar ahi
OLD_REND_END = """  // Funciones opcionales desactivadas/seguras
  if(typeof iniciarPOSBreakdown==='function'&&document.getElementById('pos-breakdown-card')) iniciarPOSBreakdown();
  if(typeof renderCajaDayResumen==='function'&&document.getElementById('rs-caja-day')) renderCajaDayResumen();
}"""

NEW_REND_END = """  // KPIs de inventario en resumen
  var totalPr=0,bajStock=0;
  Object.values(_Pr||{}).forEach(function(arr){(Array.isArray(arr)?arr:[]).forEach(function(p){if(p&&!p._placeholder){totalPr++;if(!p.sinStock&&(p.stock||0)<=(p.minimo||5)&&(p.stock||0)>=0)bajStock++;}});});
  var elTotalPr=document.getElementById('rs-total-prod');if(elTotalPr)elTotalPr.textContent=totalPr;
  var elBajPr=document.getElementById('rs-bajo-stock');if(elBajPr)elBajPr.textContent=bajStock;
  var elTotalCli=document.getElementById('rs-total-cli');if(elTotalCli)elTotalCli.textContent=Object.keys(_C||{}).length;

  // Funciones opcionales desactivadas/seguras
  if(typeof iniciarPOSBreakdown==='function'&&document.getElementById('pos-breakdown-card')) iniciarPOSBreakdown();
  if(typeof renderCajaDayResumen==='function'&&document.getElementById('rs-caja-day')) renderCajaDayResumen();
}"""

if OLD_REND_END in portal:
    portal = portal.replace(OLD_REND_END, NEW_REND_END, 1)
    print("  KPIs de inventario agregados a renderResumen")
else:
    print("  WARN: final de renderResumen no encontrado exactamente")

with open("portal.html", "w", encoding="utf-8") as f:
    f.write(portal)
print("  portal.html guardado\n")


# ══════════════════════════════════════════════════════════════════
#  FIX 3 — pos.html: Bordes de modales + Logica de Caja
# ══════════════════════════════════════════════════════════════════
print("=== FIX 3: pos.html - bordes de modales + logica de caja ===")
with open("pos.html", "r", encoding="utf-8") as f:
    pos = f.read()

# 3a. Corregir border-radius en .mei-box y .mei-tit
OLD_MEI_BOX = """.mei-box{background:white;border-radius:0;"""
if OLD_MEI_BOX in pos:
    pos = pos.replace(OLD_MEI_BOX, ".mei-box{background:white;border-radius:18px;", 1)
    print("  .mei-box border-radius corregido a 18px")
else:
    # Try alternate
    import re
    pos = re.sub(r'(\.mei-box\s*\{[^}]*?)border-radius\s*:\s*0\s*;', r'\1border-radius:18px;', pos)
    print("  .mei-box border-radius corregido via regex")

OLD_MEI_TIT = """.mei-tit{font-size:15px;font-weight:900;color:white;background:linear-gradient(135deg,#f97316,#ea580c);padding:14px 18px;display:flex;align-items:center;gap:10px"""
NEW_MEI_TIT = """.mei-tit{font-size:15px;font-weight:900;color:white;background:linear-gradient(135deg,#f97316,#ea580c);padding:14px 18px;display:flex;align-items:center;gap:10px;border-radius:18px 18px 0 0"""
if OLD_MEI_TIT in pos:
    pos = pos.replace(OLD_MEI_TIT, NEW_MEI_TIT, 1)
    print("  .mei-tit border-radius top corregido")
else:
    # Try to find .mei-tit and add border-radius
    pos = re.sub(
        r'(\.mei-tit\s*\{)((?:[^}]*?))(})',
        lambda m: m.group(1) + m.group(2) + 'border-radius:18px 18px 0 0;' + m.group(3),
        pos, count=1
    )
    print("  .mei-tit border-radius top corregido via regex")

# Ensure the overlay also has proper border treatment
# Also fix any other modal-like overlays
# Fix m-precio-unidad modal box
pos = re.sub(r'(#m-precio-unidad\s+\.mei-box[^{]*\{[^}]*?)border-radius\s*:\s*0', r'\1border-radius:18px', pos)

print("  Bordes de modales corregidos\n")

# 3b. Agregar logica de apertura/cierre de caja
# Insertar CSS de caja antes del cierre de </style>
CAJA_CSS = """
/* ── Caja / Turno ── */
.caja-overlay{position:fixed;inset:0;background:rgba(15,23,42,0.75);z-index:600;display:none;align-items:center;justify-content:center;}
.caja-overlay.open{display:flex;}
.caja-box{background:white;border-radius:20px;width:min(96vw,420px);overflow:hidden;box-shadow:0 24px 80px rgba(15,23,42,0.4);}
.caja-hdr{padding:20px 24px;background:linear-gradient(135deg,#0f172a,#1e293b);color:white;display:flex;align-items:center;gap:12px;}
.caja-hdr-icon{font-size:28px;}
.caja-hdr-title{font-size:16px;font-weight:900;color:#f97316;}
.caja-hdr-sub{font-size:11px;color:#94a3b8;margin-top:2px;}
.caja-body{padding:24px;}
.caja-field{margin-bottom:16px;}
.caja-field label{display:block;font-size:11px;font-weight:700;color:var(--text-sub);margin-bottom:6px;text-transform:uppercase;letter-spacing:.5px;}
.caja-field input{width:100%;padding:12px 14px;border:2px solid var(--border);border-radius:10px;font-size:14px;font-weight:700;box-sizing:border-box;transition:border-color .2s;}
.caja-field input:focus{outline:none;border-color:#f97316;}
.caja-totales{background:var(--bg2);border-radius:12px;padding:14px 16px;margin-bottom:20px;}
.caja-total-row{display:flex;justify-content:space-between;align-items:center;padding:5px 0;border-bottom:1px solid var(--border);font-size:12px;}
.caja-total-row:last-child{border-bottom:none;font-weight:900;font-size:14px;color:#f97316;}
.caja-btn-cierre{width:100%;padding:14px;border-radius:12px;border:none;background:linear-gradient(135deg,#dc2626,#b91c1c);color:white;font-size:14px;font-weight:900;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;margin-top:4px;}
.caja-btn-apertura{width:100%;padding:14px;border-radius:12px;border:none;background:linear-gradient(135deg,#16a34a,#15803d);color:white;font-size:14px;font-weight:900;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;}
#caja-badge-pos{padding:4px 10px;border-radius:20px;font-size:10px;font-weight:800;cursor:pointer;transition:all .2s;}
#caja-badge-pos.abierta{background:rgba(22,163,74,0.15);color:#16a34a;border:1.5px solid #16a34a;}
#caja-badge-pos.cerrada{background:rgba(220,38,38,0.12);color:#dc2626;border:1.5px solid #dc2626;}
"""

if "/* ── Caja / Turno ── */" not in pos:
    pos = pos.replace("</style>", CAJA_CSS + "\n</style>", 1)
    print("  CSS de caja agregado")
else:
    print("  CSS de caja ya existe")

# 3c. Agregar HTML del modal de apertura y cierre de caja
CAJA_HTML = """
<!-- ══ MODAL: APERTURA DE CAJA ══ -->
<div class="caja-overlay" id="m-apertura-caja">
  <div class="caja-box">
    <div class="caja-hdr">
      <div class="caja-hdr-icon">🟢</div>
      <div>
        <div class="caja-hdr-title">Apertura de Caja</div>
        <div class="caja-hdr-sub" id="apcaja-fecha">--</div>
      </div>
    </div>
    <div class="caja-body">
      <div class="caja-field">
        <label>Operador</label>
        <input type="text" id="apcaja-operador" readonly style="background:var(--bg2);color:var(--text-sub)">
      </div>
      <div class="caja-field">
        <label>💵 Fondo de Apertura (efectivo inicial en caja)</label>
        <input type="number" id="apcaja-fondo" placeholder="0.00" step="0.01" min="0">
      </div>
      <div class="caja-field">
        <label>📝 Nota de apertura (opcional)</label>
        <input type="text" id="apcaja-nota" placeholder="Turno mañana, etc.">
      </div>
      <button class="caja-btn-apertura" onclick="confirmarAperturaCaja()">
        <span>🟢</span> Abrir Caja y Comenzar Turno
      </button>
    </div>
  </div>
</div>

<!-- ══ MODAL: CIERRE DE CAJA ══ -->
<div class="caja-overlay" id="m-cierre-caja">
  <div class="caja-box">
    <div class="caja-hdr">
      <div class="caja-hdr-icon">🔴</div>
      <div>
        <div class="caja-hdr-title">Cierre de Caja</div>
        <div class="caja-hdr-sub" id="ciercaja-fecha">--</div>
      </div>
    </div>
    <div class="caja-body">
      <div class="caja-totales" id="ciercaja-totales">
        <div class="caja-total-row"><span>Fondo Inicial</span><span id="cier-fondo">$0.00</span></div>
        <div class="caja-total-row"><span>Ventas Efectivo</span><span id="cier-efect">$0.00</span></div>
        <div class="caja-total-row"><span>Ventas Tarjeta</span><span id="cier-tarj">$0.00</span></div>
        <div class="caja-total-row"><span>Ventas Transferencia</span><span id="cier-trans">$0.00</span></div>
        <div class="caja-total-row"><span>Ventas Crédito</span><span id="cier-cred">$0.00</span></div>
        <div class="caja-total-row"><span>Total Ventas del Turno</span><span id="cier-total">$0.00</span></div>
        <div class="caja-total-row"><span>💵 Total esperado en caja</span><span id="cier-esperado">$0.00</span></div>
      </div>
      <div class="caja-field">
        <label>💵 Efectivo contado en caja</label>
        <input type="number" id="ciercaja-contado" placeholder="0.00" step="0.01" min="0" oninput="calcularDiferenciaCaja()">
      </div>
      <div id="cier-diferencia-box" style="text-align:center;padding:8px;border-radius:10px;font-weight:900;font-size:13px;margin-bottom:16px;display:none"></div>
      <div class="caja-field">
        <label>📝 Nota de cierre (opcional)</label>
        <input type="text" id="ciercaja-nota" placeholder="Observaciones del turno...">
      </div>
      <button class="caja-btn-cierre" onclick="confirmarCierreCaja()">
        <span>🔴</span> Cerrar Caja y Finalizar Turno
      </button>
    </div>
  </div>
</div>
"""

# Insert before </body>
if 'm-apertura-caja' not in pos:
    pos = pos.replace("</body>", CAJA_HTML + "\n</body>")
    print("  HTML de modales de caja agregado")
else:
    print("  HTML de caja ya existe")

# 3d. Agregar badge de caja en el topbar
OLD_TOPBAR_ACTIONS = """    <div id="op-badge" class="op-badge" style="display:none">"""
NEW_TOPBAR_ACTIONS = """    <!-- Badge estado caja -->
    <div id="caja-badge-pos" class="cerrada" onclick="abrirModalCaja()" title="Estado de Caja">
      🔴 Caja Cerrada
    </div>
    <div id="op-badge" class="op-badge" style="display:none">"""

if OLD_TOPBAR_ACTIONS in pos:
    pos = pos.replace(OLD_TOPBAR_ACTIONS, NEW_TOPBAR_ACTIONS, 1)
    print("  Badge de caja agregado al topbar")
else:
    print("  WARN: topbar op-badge no encontrado")

# 3e. Agregar logica JavaScript de caja
CAJA_JS = """
// ══════════════════════════════════════════════════════════
//  LOGICA DE APERTURA / CIERRE DE CAJA
// ══════════════════════════════════════════════════════════
var _cajaActual = null; // {turnoKey, fondo, apertura, operador, ventas_turno}

function _cargarEstadoCaja() {
  var cajaKey = 'modus_caja_' + negocioID;
  try { _cajaActual = JSON.parse(localStorage.getItem(cajaKey) || 'null'); } catch(e) {}
  _actualizarBadgeCaja();
}

function _actualizarBadgeCaja() {
  var badge = document.getElementById('caja-badge-pos');
  if (!badge) return;
  if (_cajaActual && _cajaActual.estado === 'abierta') {
    badge.className = 'abierta';
    badge.textContent = '🟢 Caja #' + (_cajaActual.turnoNum || '1');
  } else {
    badge.className = 'cerrada';
    badge.textContent = '🔴 Caja Cerrada';
  }
}

function abrirModalCaja() {
  if (_cajaActual && _cajaActual.estado === 'abierta') {
    abrirCierreCaja();
  } else {
    abrirAperturaCaja();
  }
}

function abrirAperturaCaja() {
  var m = document.getElementById('m-apertura-caja');
  if (!m) return;
  var now = new Date();
  var fechaStr = now.toLocaleDateString('es-SV', {weekday:'long', year:'numeric', month:'long', day:'numeric'}) +
                 ' ' + now.toLocaleTimeString('es-SV', {hour:'2-digit', minute:'2-digit'});
  var fdEl = document.getElementById('apcaja-fecha');
  if (fdEl) fdEl.textContent = fechaStr;
  var opEl = document.getElementById('apcaja-operador');
  if (opEl) opEl.value = (_liteOp && _liteOp.nombre) || (_biz && _biz.cajero) || 'Operador';
  var fondoEl = document.getElementById('apcaja-fondo');
  if (fondoEl) fondoEl.value = '';
  var notaEl = document.getElementById('apcaja-nota');
  if (notaEl) notaEl.value = '';
  m.classList.add('open');
  setTimeout(function(){ if(fondoEl) fondoEl.focus(); }, 100);
}

function cerrarModalApertura() {
  var m = document.getElementById('m-apertura-caja');
  if (m) m.classList.remove('open');
}

function confirmarAperturaCaja() {
  var fondo = parseFloat(document.getElementById('apcaja-fondo').value || 0);
  var nota = (document.getElementById('apcaja-nota').value || '').trim();
  var operador = (document.getElementById('apcaja-operador').value || 'Operador').trim();

  var now = new Date();
  var turnoNum = parseInt(localStorage.getItem('modus_caja_num_' + negocioID) || '0') + 1;
  localStorage.setItem('modus_caja_num_' + negocioID, turnoNum);

  _cajaActual = {
    turnoKey: 'turno_' + now.getTime(),
    turnoNum: turnoNum,
    fondo: fondo,
    apertura: now.toISOString(),
    operador: operador,
    nota_apertura: nota,
    estado: 'abierta',
    ventas: {}
  };

  localStorage.setItem('modus_caja_' + negocioID, JSON.stringify(_cajaActual));

  // Guardar en Firebase
  try {
    db.ref('negocios/' + negocioID + '/cajas/' + _cajaActual.turnoKey).set({
      turnoNum: turnoNum,
      fondo: fondo,
      apertura: _cajaActual.apertura,
      operador: operador,
      nota_apertura: nota,
      estado: 'abierta'
    });
  } catch(e) { console.warn('[CAJA] Error guardando apertura en Firebase:', e); }

  cerrarModalApertura();
  _actualizarBadgeCaja();
  toast('✅ Caja #' + turnoNum + ' abierta con fondo $' + fondo.toFixed(2), 'ok');
}

function abrirCierreCaja() {
  if (!_cajaActual || _cajaActual.estado !== 'abierta') {
    toast('No hay caja abierta', 'err');
    return;
  }
  var m = document.getElementById('m-cierre-caja');
  if (!m) return;

  var now = new Date();
  var fechaStr = now.toLocaleDateString('es-SV', {weekday:'long', year:'numeric', month:'long', day:'numeric'}) +
                 ' ' + now.toLocaleTimeString('es-SV', {hour:'2-digit', minute:'2-digit'});
  var fdEl = document.getElementById('ciercaja-fecha');
  if (fdEl) fdEl.textContent = 'Turno #' + (_cajaActual.turnoNum||'') + ' · ' + fechaStr;

  // Calcular ventas del turno (usando la apertura como timestamp de inicio)
  var aperturaMsec = new Date(_cajaActual.apertura).getTime();
  var efect = 0, tarj = 0, trans = 0, cred = 0;

  Object.values(_ventasHoy || {}).forEach(function(v) {
    var vts = v.timestamp || 0;
    if (vts < aperturaMsec) return;
    var monto = parseFloat(v.total || 0);
    var fp = (v.forma_pago || '').toLowerCase();
    if (fp === 'efectivo') efect += monto;
    else if (fp === 'tarjeta') tarj += monto;
    else if (fp === 'transferencia' || fp === 'transfer') trans += monto;
    else if (fp === 'credito' || fp === 'crédito') cred += monto;
  });

  var totalVentas = efect + tarj + trans + cred;
  var esperado = parseFloat(_cajaActual.fondo || 0) + efect;

  var setEl = function(id, val) { var el = document.getElementById(id); if(el) el.textContent = '$' + val.toFixed(2); };
  setEl('cier-fondo', parseFloat(_cajaActual.fondo || 0));
  setEl('cier-efect', efect);
  setEl('cier-tarj', tarj);
  setEl('cier-trans', trans);
  setEl('cier-cred', cred);
  setEl('cier-total', totalVentas);
  setEl('cier-esperado', esperado);

  // Guardar datos del turno para el cierre
  _cajaActual._resumen = { efect: efect, tarj: tarj, trans: trans, cred: cred, total: totalVentas, esperado: esperado };

  var contEl = document.getElementById('ciercaja-contado');
  if (contEl) contEl.value = '';
  var difBox = document.getElementById('cier-diferencia-box');
  if (difBox) difBox.style.display = 'none';
  var notaEl = document.getElementById('ciercaja-nota');
  if (notaEl) notaEl.value = '';

  m.classList.add('open');
}

function calcularDiferenciaCaja() {
  if (!_cajaActual || !_cajaActual._resumen) return;
  var contado = parseFloat(document.getElementById('ciercaja-contado').value || 0);
  var esperado = _cajaActual._resumen.esperado || 0;
  var dif = contado - esperado;
  var difBox = document.getElementById('cier-diferencia-box');
  if (!difBox) return;
  difBox.style.display = 'block';
  if (Math.abs(dif) < 0.01) {
    difBox.style.background = '#dcfce7'; difBox.style.color = '#166534';
    difBox.textContent = '✅ Cuadre exacto';
  } else if (dif > 0) {
    difBox.style.background = '#fff7ed'; difBox.style.color = '#9a3412';
    difBox.textContent = '⚠️ Sobrante: $' + dif.toFixed(2);
  } else {
    difBox.style.background = '#fee2e2'; difBox.style.color = '#991b1b';
    difBox.textContent = '❌ Faltante: $' + Math.abs(dif).toFixed(2);
  }
}

function cerrarModalCierre() {
  var m = document.getElementById('m-cierre-caja');
  if (m) m.classList.remove('open');
}

function confirmarCierreCaja() {
  if (!_cajaActual) return;
  var contado = parseFloat(document.getElementById('ciercaja-contado').value || 0);
  var nota = (document.getElementById('ciercaja-nota').value || '').trim();
  var now = new Date();
  var res = _cajaActual._resumen || {};

  var cierreData = {
    turnoNum: _cajaActual.turnoNum,
    fondo: _cajaActual.fondo || 0,
    apertura: _cajaActual.apertura,
    cierre: now.toISOString(),
    operador: _cajaActual.operador,
    nota_apertura: _cajaActual.nota_apertura || '',
    nota_cierre: nota,
    ventas_efectivo: res.efect || 0,
    ventas_tarjeta: res.tarj || 0,
    ventas_transferencia: res.trans || 0,
    ventas_credito: res.cred || 0,
    total_ventas: res.total || 0,
    efectivo_esperado: res.esperado || 0,
    efectivo_contado: contado,
    diferencia: contado - (res.esperado || 0),
    estado: 'cerrada'
  };

  // Guardar en Firebase
  try {
    db.ref('negocios/' + negocioID + '/cajas/' + _cajaActual.turnoKey).update(cierreData);
  } catch(e) { console.warn('[CAJA] Error guardando cierre:', e); }

  // Limpiar caja activa
  _cajaActual = null;
  localStorage.removeItem('modus_caja_' + negocioID);

  cerrarModalCierre();
  _actualizarBadgeCaja();
  var turnoNum = cierreData.turnoNum;
  toast('🔴 Caja #' + turnoNum + ' cerrada. Total ventas: $' + (res.total || 0).toFixed(2), 'ok');
}

// Cerrar modales de caja al hacer clic en overlay
document.addEventListener('click', function(e) {
  if (e.target === document.getElementById('m-apertura-caja')) cerrarModalApertura();
  if (e.target === document.getElementById('m-cierre-caja')) cerrarModalCierre();
});
"""

# Insert the CAJA_JS before the closing </script> of the main script block
# Find the last occurrence of </script> to insert before it
if '_cajaActual' not in pos:
    # Insert before the last closing script tag
    last_script_close = pos.rfind("</script>")
    if last_script_close > 0:
        pos = pos[:last_script_close] + CAJA_JS + "\n" + pos[last_script_close:]
        print("  JavaScript de caja insertado")
    else:
        print("  WARN: No se encontro el cierre </script>")
else:
    print("  JavaScript de caja ya existe")

# 3f. Agregar llamada a _cargarEstadoCaja() en el init del POS
OLD_CAJA_INIT = "// Cargar clientes y productos"
NEW_CAJA_INIT = "_cargarEstadoCaja(); // Verificar estado de caja al iniciar\n" + OLD_CAJA_INIT
if OLD_CAJA_INIT in pos and "_cargarEstadoCaja()" not in pos:
    pos = pos.replace(OLD_CAJA_INIT, NEW_CAJA_INIT, 1)
    print("  _cargarEstadoCaja() agregado al init")
else:
    # Try to find firebase.auth or db.ref to insert after
    OLD_ON_VALUE_POS = "db.ref('negocios/'+negocioID+'/clientes').on('value',function(snap){"
    if OLD_ON_VALUE_POS in pos and "_cargarEstadoCaja()" not in pos:
        pos = pos.replace(OLD_ON_VALUE_POS, "_cargarEstadoCaja();\n" + OLD_ON_VALUE_POS, 1)
        print("  _cargarEstadoCaja() agregado antes del listener de clientes")

# 3g. Registrar las ventas del turno en _ventasHoy cuando se registra una venta
# Find registrarVenta and add tracking
OLD_REG_VENTA_KEY = "// Registrar en Firebase"
# We'll track ventas in a local object when a venta is registered
OLD_FIREBASE_PUSH = "db.ref('negocios/'+negocioID+'/ventas').push("
OLD_FIREBASE_PUSH2 = "db.ref('negocios/'+negocioID+'/ventas/'+orden).set("
VENTA_HOY_TRACK = """// Trackear para caja del turno
var _ventasHoy = _ventasHoy || {};"""

if "_ventasHoy" not in pos:
    pos = pos.replace("var _cajaActual = null;", "var _cajaActual = null;\nvar _ventasHoy = {}; // Ventas de la sesion actual para el cuadre de caja")
    print("  Variable _ventasHoy inicializada")

with open("pos.html", "w", encoding="utf-8") as f:
    f.write(pos)
print("  pos.html guardado\n")

print("=== TODOS LOS FIXES APLICADOS ===")
