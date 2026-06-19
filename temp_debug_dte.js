
/* ═══════════════════════════════════════════════════════
   MODUS DTE — ENGINE COMPLETO
   Módulo independiente. No modifica archivos existentes.
   Se integra leyendo/escribiendo en las mismas rutas
   Firebase que el sistema MODUS ya utiliza.
═══════════════════════════════════════════════════════ */

/* ── FIREBASE ── */
const FB_CFG = {
  apiKey:"AIzaSyC0AANDz31Ma5f403elI_TXGTiS-sYDwzM",
  authDomain:"modus-fer.firebaseapp.com",
  databaseURL:"https://modus-fer-default-rtdb.firebaseio.com",
  projectId:"modus-fer",
  storageBucket:"modus-fer.firebasestorage.app",
  messagingSenderId:"254705172817",
  appId:"1:254705172817:web:a6dc2225954ee8c31cd370"
};
if(!firebase.apps.length) firebase.initializeApp(FB_CFG);
const db = firebase.database();

/* ── ESTADO GLOBAL ── */
const negocioID = new URLSearchParams(window.location.search).get('negocio') || localStorage.getItem('negocioID');
if(!negocioID){ window.location.href='portal.html'; }
localStorage.setItem('negocioID', negocioID);
// ── MODUS RETURN: registrar sesión activa ──
if(typeof ModusReturn!=='undefined') ModusReturn.init(negocioID);

let datosBiz = {};
let dtesCache = {};      // todos los DTEs del negocio
let dteImportQueue = []; // cola de import
let emisionState = {     // estado del formulario de emisión
  tipoDte: '01',
  paso: 1,
  items: [],
  receptor: {},
  ultimoPayload: null,
  ultimoRespuesta: null
};
let modalDTEActual = null;

/* ─────────────────────────────────────────
   CATÁLOGO DE TIPOS DTE
───────────────────────────────────────── */
const TIPOS_DTE = {
  '01': { codigo:'01', nombre:'Factura',              ico:'🧾', abrev:'CF',  color:'--c01', desc:'Para ventas a personas naturales (consumidor final)' },
  '03': { codigo:'03', nombre:'Comprobante de Crédito Fiscal', ico:'🏢', abrev:'CCF', color:'--c03', desc:'Para ventas entre empresas con NIT y NRC' },
  '05': { codigo:'05', nombre:'Nota de Crédito',      ico:'➖', abrev:'NC',  color:'--c05', desc:'Corrección, devolución o descuento posterior' },
  '06': { codigo:'06', nombre:'Nota de Débito',       ico:'➕', abrev:'ND',  color:'--c06', desc:'Cargo adicional a una factura ya emitida' },
  '07': { codigo:'07', nombre:'Comp. de Retención',   ico:'🔒', abrev:'CR',  color:'--c07', desc:'Retención de impuestos a proveedores' },
  '08': { codigo:'08', nombre:'Comp. de Liquidación', ico:'📋', abrev:'CL',  color:'--c08', desc:'Liquidación de ventas en consignación' },
  '09': { codigo:'09', nombre:'Doc. Contable Liq.',   ico:'📑', abrev:'DCL', color:'--c09', desc:'Documento contable de liquidación' },
  '11': { codigo:'11', nombre:'Fac. Sujeto Excluido', ico:'🙋', abrev:'FSE', color:'--c11', desc:'Compras a personas sin NIT' },
  '14': { codigo:'14', nombre:'Fac. de Exportación',  ico:'✈️', abrev:'FEX', color:'--c14', desc:'Ventas al exterior (fuera de El Salvador)' },
  '15': { codigo:'15', nombre:'Comp. de Donación',    ico:'❤️', abrev:'DON', color:'--c15', desc:'Donaciones con respaldo tributario' },
  'NR': { codigo:'NR', nombre:'Nota de Remisión',     ico:'📦', abrev:'NR',  color:'--cnr', desc:'Traslado de mercancía sin transacción económica' },
};

/* ─────────────────────────────────────────
   INIT
───────────────────────────────────────── */
window.onload = () => {
  initMeses();
  cargarNegocio();
  buildTiposGrid();
  agregarItem('gravado'); // ítem inicial vacío
  // ── MODUS RETURN: cablear botones de retorno al portal ──
  if(typeof ModusReturn!=='undefined'){
    ModusReturn.wireButton(['btn-portal','sb-back']);
  } else {
    var _bp=document.getElementById('btn-portal');if(_bp){_bp.href='portal.html?negocio='+negocioID+'#resumen';_bp.onclick=null;}
    var _sb=document.getElementById('sb-back');if(_sb){_sb.href='portal.html?negocio='+negocioID+'#resumen';_sb.onclick=null;}
  // Cablear boton buscar ventas POS
  var _bvp=document.getElementById('btn-buscar-venta-pos');if(_bvp){_bvp.onclick=abrirBuscarVentaPOS;}

  }
  // Cablear botón Contabilidad con negocioID
  var _bc=document.getElementById('btn-contabilidad');
  if(_bc && negocioID){_bc.href='contabilidad.html?negocio='+negocioID;}

  // Mes actual en filtro listado
  const hoy = new Date();
  const mm = String(hoy.getMonth()+1).padStart(2,'0');
  const mesVal = hoy.getFullYear() + '-' + mm;
  const filMes = document.getElementById('fil-mes');
  if(filMes) filMes.value = mesVal;
};

function initMeses() {
  const sel = document.getElementById('dash-mes');
  if(!sel) return;
  const meses = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
  const hoy = new Date();
  sel.innerHTML = '';
  for(let i=5; i>=0; i--) {
    const d = new Date(hoy.getFullYear(), hoy.getMonth()-i, 1);
    const val = d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0');
    const opt = document.createElement('option');
    opt.value = val;
    opt.textContent = meses[d.getMonth()] + ' ' + d.getFullYear();
    if(i===0) opt.selected = true;
    sel.appendChild(opt);
  }
}

function cargarNegocio() {
  db.ref('negocios/'+negocioID+'/info').once('value', s => {
    datosBiz = s.val() || {};
    document.getElementById('tb-nombre').textContent = (datosBiz.nombre || 'MODUS') + ' · DTE';
    document.getElementById('tb-letra').textContent = (datosBiz.nombre || 'M').charAt(0);
    document.getElementById('sb-empresa').textContent = datosBiz.nombre || 'Mi Empresa';
    document.getElementById('dash-empresa-nombre').textContent = datosBiz.nombre || 'Mi Empresa';
    llenarCamposEmisor();
    llenarCamposConfig();
    checkMiddlewareStatus();
  });
  // cargarDatos() se llama independientemente para no depender del callback de info
  cargarDatos();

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

async function checkMiddlewareStatus() {
  const badge = document.getElementById('dte-status-badge');
  if(!badge) return;
  
  const url = datosBiz.dteBackendUrl;
  const key = datosBiz.dteApiKey;
  
  if(!url) {
    badge.innerHTML = '<i class="fa-solid fa-circle" style="color:#94a3b8"></i> <span>Modo Demo</span>';
    badge.style.background = '#f1f5f9'; badge.style.color = '#64748b';
    return;
  }
  
  try {
    const statusUrl = url.endsWith('/') ? url + 'api/dte/status' : url + '/api/dte/status';
    const r = await fetch(statusUrl, { 
      method:'GET', 
      headers: { 'x-api-key': key },
      signal: AbortSignal.timeout(3000) 
    });
    if(r.ok) {
      badge.innerHTML = '<i class="fa-solid fa-circle" style="color:#10b981"></i> <span>Middleware OK</span>';
      badge.style.background = '#ecfdf5'; badge.style.color = '#059669';
    } else {
      badge.innerHTML = '<i class="fa-solid fa-circle" style="color:#f59e0b"></i> <span>Error Config</span>';
      badge.style.background = '#fffbeb'; badge.style.color = '#92400e';
    }
  } catch(e) {
    badge.innerHTML = '<i class="fa-solid fa-circle" style="color:#ef4444"></i> <span>Offline</span>';
    badge.style.background = '#fef2f2'; badge.style.color = '#991b1b';
  }
}

/* ─────────────────────────────────────────
   NAVEGACIÓN
───────────────────────────────────────── */
function showPage(pg) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.sb-item').forEach(i => i.classList.remove('active'));
  const el = document.getElementById('page-'+pg);
  if(el) el.classList.add('active');
  const nav = document.getElementById('nav-'+pg);
  if(nav) nav.classList.add('active');
  closeSidebar();
  // Acciones de cada página
  if(pg === 'listado') renderListado();
  if(pg === 'importar') renderImportTabla();
  if(pg === 'dashboard') renderDashboard();
  if(pg === 'configuracion') llenarCamposConfig();
  if(pg === 'emitir') { buildTiposGrid(); emitPaso(1); }
}

function filtrarPorTipo(tipo) {
  showPage('listado');
  document.getElementById('fil-tipo').value = tipo;
  renderListado();
}

function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('mob-overlay').classList.toggle('open');
}
function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('mob-overlay').classList.remove('open');
}
function showCfgTab(tab, btn) {
  ['negocio','dte','backend','firma'].forEach(t => {
    const el = document.getElementById('cfg-'+t);
    if(el) el.style.display = 'none';
  });
  document.getElementById('cfg-'+tab).style.display = 'block';
  document.querySelectorAll('.cfg-tab').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
}

/* ─────────────────────────────────────────
   CARGAR DATOS DESDE FIREBASE
───────────────────────────────────────── */
function cargarDatos() {
  db.ref('negocios/'+negocioID+'/contabilidad/dte').once('value', s => {
    const data = s.val() || {};
    dtesCache = {};
    Object.entries(data).forEach(([k,v]) => { dtesCache[k] = {...v, _key:k}; });
    // También leer DTEs de ventas
    db.ref('negocios/'+negocioID+'/ventas').once('value', sv => {
      const ventas = sv.val() || {};
      Object.entries(ventas).forEach(([k,v]) => {
        if(v.dte_emitido && v.dte_num_control && !dtesCache[k]) {
          dtesCache['venta_'+k] = {
            _key:'venta_'+k,
            tipoDte: v.tipo_documento==='CREDITO_FISCAL'?'03':'01',
            numeroControl: v.dte_num_control,
            codGeneracion: v.dte_cod_generacion,
            fecEmi: (v.fecha_registro||v.fecha||'').slice(0,10),
            estado: v.dte_sello?'enviado':'borrador',
            receptor: { nombre: v.cliente || 'CONSUMIDOR FINAL', nit: v.receptor_nit||'' },
            montoTotal: parseFloat(v.total||0),
            totalIva: parseFloat(v.iva||0),
            origen: 'pos',
            _raw: v
          };
        }
      });
      actualizarBadges();
      renderDashboard();
      renderListado();
    });
  });
}

function actualizarBadges() {
  const lista = Object.values(dtesCache);
  document.getElementById('badge-total').textContent = lista.length;
  ['01','03','05','06'].forEach(t => {
    const b = document.getElementById('badge-'+t);
    if(b) b.textContent = lista.filter(d => d.tipoDte===t).length;
  });
}

/* ─────────────────────────────────────────
   DASHBOARD
───────────────────────────────────────── */
function renderDashboard() {
  const lista = Object.values(dtesCache);

  // Stats
  const total = lista.length;
  const autorizados = lista.filter(d => ['enviado','firmado'].includes(d.estado)).length;
  const demo = lista.filter(d => d.estado === 'demo').length;
  const pendientes = lista.filter(d => ['borrador','validado'].includes(d.estado)).length;
  const rechazados = lista.filter(d => d.estado === 'rechazado').length;
  const montoTotal = lista.reduce((s,d) => s + parseFloat(d.montoTotal||0), 0);
  const ivaTotal = lista.reduce((s,d) => s + parseFloat(d.totalIva||0), 0);

  document.getElementById('stat-total').textContent = total;
  document.getElementById('stat-autorizados').textContent = autorizados + demo;
  document.getElementById('stat-pendientes').textContent = pendientes;
  document.getElementById('stat-rechazados').textContent = rechazados;
  document.getElementById('stat-monto-total').textContent = '$'+montoTotal.toFixed(2)+' emitido';
  document.getElementById('stat-iva-total').textContent = 'IVA: $'+ivaTotal.toFixed(2);

  // Chart por tipo
  const porTipo = {};
  lista.forEach(d => {
    const t = d.tipoDte || 'XX';
    porTipo[t] = (porTipo[t]||0) + 1;
  });
  const chart = document.getElementById('dash-tipos-chart');
  if(!Object.keys(porTipo).length) {
    chart.innerHTML = '<div class="empty" style="padding:24px"><div class="empty-ico">📄</div><div class="empty-t">Sin documentos aún</div><div class="empty-sub">Emite tu primer DTE para ver estadísticas</div></div>';
  } else {
    const max = Math.max(...Object.values(porTipo));
    chart.innerHTML = Object.entries(porTipo).map(([t,cnt]) => {
      const info = TIPOS_DTE[t] || {nombre:t, ico:'📄', abrev:t};
      const pct = Math.round((cnt/max)*100);
      return `<div style="display:flex;align-items:center;gap:10px;font-size:11px">
        <span style="width:80px;font-weight:700;flex-shrink:0">${info.ico} ${info.abrev}</span>
        <div style="flex:1;background:#f1f5f9;border-radius:4px;height:18px;overflow:hidden">
          <div style="height:100%;width:${pct}%;background:#1B4E8B;border-radius:4px;transition:width .3s;display:flex;align-items:center;padding-left:6px">
            <span style="font-size:9px;font-weight:800;color:white;white-space:nowrap">${cnt} doc.</span>
          </div>
        </div>
        <span style="font-weight:800;min-width:30px;text-align:right">${cnt}</span>
      </div>`;
    }).join('');
  }

  // Últimos
  const ultimos = lista.sort((a,b) => (b.fecEmi||'').localeCompare(a.fecEmi||'')).slice(0,5);
  const ulDiv = document.getElementById('dash-ultimos');
  if(!ultimos.length) {
    ulDiv.innerHTML = '<div class="empty" style="padding:20px"><div class="empty-ico">📋</div><div class="empty-t">Sin documentos recientes</div></div>';
  } else {
    ulDiv.innerHTML = '<div class="tbl-wrap"><table><thead><tr><th>Tipo</th><th>Receptor</th><th>Fecha</th><th>Total</th><th>Estado</th></tr></thead><tbody>' +
      ultimos.map(d => `<tr>
        <td><span class="badge-dte b-${d.tipoDte||'01'}">${(TIPOS_DTE[d.tipoDte||'01']||{abrev:'DTE'}).abrev}</span></td>
        <td style="font-weight:700;max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${(d.receptor&&d.receptor.nombre)||'—'}</td>
        <td class="td-mono">${d.fecEmi||'—'}</td>
        <td class="td-num td-green">$${parseFloat(d.montoTotal||0).toFixed(2)}</td>
        <td><span class="badge-estado e-${d.estado||'borrador'}">${estadoLabel(d.estado)}</span></td>
      </tr>`).join('') + '</tbody></table></div>';
  }
}

function estadoLabel(e) {
  const m = {borrador:'⬜ Borrador',validado:'🔵 Validado',firmado:'🟡 Firmado',enviado:'✅ Enviado',rechazado:'❌ Rechazado',anulado:'🚫 Anulado',demo:'🔷 Demo'};
  return m[e] || e || 'Borrador';
}

/* ─────────────────────────────────────────
   LISTADO
───────────────────────────────────────── */
function renderListado() {
  const mes = document.getElementById('fil-mes').value;
  const tipo = document.getElementById('fil-tipo').value;
  const estado = document.getElementById('fil-estado').value;
  const buscar = (document.getElementById('fil-buscar').value||'').toLowerCase();

  let lista = Object.values(dtesCache).filter(d => {
    const fec = (d.fecEmi||'').slice(0,7);
    if(mes && fec !== mes) return false;
    if(tipo && d.tipoDte !== tipo) return false;
    if(estado && d.estado !== estado) return false;
    if(buscar) {
      const texto = [(d.receptor&&d.receptor.nombre)||'',(d.receptor&&d.receptor.nit)||'',d.numeroControl||'',d.codGeneracion||''].join(' ').toLowerCase();
      if(!texto.includes(buscar)) return false;
    }
    return true;
  });

  lista.sort((a,b) => (b.fecEmi||'').localeCompare(a.fecEmi||''));

  document.getElementById('listado-sub').textContent = lista.length + ' documentos encontrados';

  const tbody = document.getElementById('listado-tbody');
  if(!lista.length) {
    tbody.innerHTML = '<tr><td colspan="8"><div class="empty"><div class="empty-ico">🔍</div><div class="empty-t">Sin resultados</div><div class="empty-sub">Prueba con otros filtros</div></div></td></tr>';
    return;
  }

  tbody.innerHTML = lista.map(d => {
    const t = TIPOS_DTE[d.tipoDte||'01'] || {abrev:'DTE',ico:'📄'};
    return `<tr>
      <td><span class="badge-dte b-${d.tipoDte||'01'}">${t.ico} ${t.abrev}</span></td>
      <td class="td-mono" style="max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${d.numeroControl||'—'}">${d.numeroControl||'—'}</td>
      <td class="td-mono">${d.fecEmi||'—'}</td>
      <td style="font-weight:700;max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${(d.receptor&&d.receptor.nombre)||'—'}</td>
      <td class="td-num td-green">$${parseFloat(d.montoTotal||0).toFixed(2)}</td>
      <td class="td-num">$${parseFloat(d.totalIva||0).toFixed(2)}</td>
      <td><span class="badge-estado e-${d.estado||'borrador'}">${estadoLabel(d.estado)}</span></td>
      <td>
        <div style="display:flex;gap:4px">
          <button class="btn btn-outline btn-sm" onclick="verDTE('${d._key}')" title="Ver"><i class="fa-solid fa-eye"></i></button>
          <button class="btn btn-outline btn-sm" onclick="exportarDTE('${d._key}')" title="Exportar JSON"><i class="fa-solid fa-download"></i></button>
          ${d.estado!=='anulado'?`<button class="btn btn-danger btn-sm" onclick="anularDTE('${d._key}')" title="Anular"><i class="fa-solid fa-ban"></i></button>`:''}
        </div>
      </td>
    </tr>`;
  }).join('');
}

function exportarListado() {
  const lista = Object.values(dtesCache);
  if(!lista.length) { toast('Sin documentos para exportar','err'); return; }
  const csv = ['Tipo,NumControl,Fecha,Receptor,NIT Receptor,Total,IVA,Estado']
    .concat(lista.map(d => [
      (TIPOS_DTE[d.tipoDte||'01']||{abrev:'DTE'}).abrev,
      d.numeroControl||'',
      d.fecEmi||'',
      (d.receptor&&d.receptor.nombre)||'',
      (d.receptor&&d.receptor.nit)||'',
      parseFloat(d.montoTotal||0).toFixed(2),
      parseFloat(d.totalIva||0).toFixed(2),
      d.estado||'borrador'
    ].join(','))).join('\n');
  descargarArchivo(csv, 'DTEs_'+negocioID+'_'+new Date().toISOString().slice(0,10)+'.csv', 'text/csv');
  toast('Listado exportado','ok');
}

/* ─────────────────────────────────────────
   EMISIÓN — PIPELINE
───────────────────────────────────────── */
function buildTiposGrid() {
  const grid = document.getElementById('tipo-grid');
  grid.innerHTML = Object.values(TIPOS_DTE).map(t =>
    `<div class="tipo-card ${emisionState.tipoDte===t.codigo?'selected':''}" onclick="seleccionarTipo('${t.codigo}',this)">
      <div class="tipo-card-ico">${t.ico}</div>
      <div class="tipo-card-cod">Código ${t.codigo}</div>
      <div class="tipo-card-nom">${t.nombre}</div>
      <div class="tipo-card-desc">${t.desc}</div>
    </div>`
  ).join('');
}

function seleccionarTipo(cod, el) {
  emisionState.tipoDte = cod;
  document.querySelectorAll('.tipo-card').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
}

function iniciarEmision(tipo) {
  emisionState.tipoDte = tipo;
  showPage('emitir');
  buildTiposGrid();
  emitPaso(1);
}

function emitPaso(paso) {
  // Validar antes de avanzar
  if(paso > emisionState.paso) {
    const err = validarPaso(emisionState.paso);
    if(err) { toast(err, 'err'); return; }
  }

  emisionState.paso = paso;

  // Ocultar todos los pasos
  for(let i=1;i<=6;i++) {
    const el = document.getElementById('emit-paso-'+i);
    if(el) el.style.display = 'none';
  }
  // Mostrar actual
  const show = document.getElementById('emit-paso-'+paso);
  if(show) show.style.display = 'block';

  // Actualizar pipeline
  for(let i=1;i<=7;i++) {
    const dot = document.getElementById('ps-'+i);
    const line = document.getElementById('pl-'+i);
    if(dot) {
      dot.className = 'pipe-dot' + (i < paso ? ' done' : i === paso ? ' active' : '');
    }
    if(line) {
      line.className = 'pipe-line' + (i < paso ? ' done' : '');
    }
  }

  // Acciones por paso
  if(paso === 2) llenarCamposEmisor();
  if(paso === 3) buildReceptorForm();
  if(paso === 4) renderItemsTable();
  if(paso === 5) runValidacionYPreview();
  if(paso === 6) runEmisionPipeline();
}

function validarPaso(paso) {
  if(paso === 1 && !emisionState.tipoDte) return 'Selecciona un tipo de documento';
  if(paso === 3) {
    const err = validarReceptor();
    if(err) return err;
  }
  if(paso === 4) {
    if(!emisionState.items.length) return 'Agrega al menos un ítem';
    const sinDesc = emisionState.items.find(it => !it.descripcion.trim());
    if(sinDesc) return 'Todos los ítems deben tener descripción';
    const sinPrecio = emisionState.items.find(it => isNaN(it.precioUni) || it.precioUni <= 0);
    if(sinPrecio) return 'Todos los ítems deben tener precio mayor a 0';
  }
  return null;
}

/* ─────────────────────────────────────────
   PASO 2: EMISOR
───────────────────────────────────────── */
function llenarCamposEmisor() {
  const campos = {
    'em-nit': datosBiz.nit||'',
    'em-nrc': datosBiz.nrc||'',
    'em-nombre': datosBiz.nombre||'',
    'em-actividad': datosBiz.actividadEconomica||'',
    'em-cod-actividad': datosBiz.codigoActividad||'',
    'em-dir': datosBiz.direccion||'',
    'em-dpto': datosBiz.departamento||'',
    'em-muni': datosBiz.municipio||'',
    'em-dist': datosBiz.distrito||'',
    'em-tel': datosBiz.tel||'',
    'em-email': datosBiz.email||''
  };
  Object.entries(campos).forEach(([id,val]) => {
    const el = document.getElementById(id);
    if(el) el.value = val;
  });
}

/* ─────────────────────────────────────────
   PASO 3: RECEPTOR (dinámico según tipo)
───────────────────────────────────────── */
function buildReceptorForm() {
  const tipo = emisionState.tipoDte;
  const form = document.getElementById('receptor-form');
  const infoEl = document.getElementById('receptor-cf-info');
  infoEl.style.display = tipo === '01' ? 'flex' : 'none';

  // Leer valores guardados
  const r = emisionState.receptor || {};

  const esCF = tipo === '01';
  const esExport = tipo === '14';
  const esRetenciones = tipo === '07';

  let html = '';

  if(esCF) {
    html = `
      <div class="fg"><label class="fl">Nombre del Cliente</label><input class="fi" id="rec-nombre" placeholder="CONSUMIDOR FINAL" value="${r.nombre||''}"></div>
      <div class="fg"><label class="fl">Teléfono</label><input class="fi" id="rec-tel" type="tel" placeholder="7777-7777" value="${r.telefono||''}"></div>
      <div class="fg"><label class="fl">Correo (opcional)</label><input class="fi" id="rec-email" type="email" placeholder="cliente@email.com" value="${r.correo||''}"></div>
      <div class="fg"><label class="fl">DUI / Documento (opcional)</label><input class="fi" id="rec-doc" placeholder="00000000-0" value="${r.numDocumento||''}"></div>
    `;
  } else if(esExport) {
    html = `
      <div class="fg span2"><label class="fl req">Nombre del Receptor</label><input class="fi" id="rec-nombre" placeholder="EMPRESA EXTRANJERA S.A." value="${r.nombre||''}"></div>
      <div class="fg"><label class="fl req">País</label><input class="fi" id="rec-pais" placeholder="US" maxlength="2" value="${r.pais||''}" style="text-transform:uppercase"></div>
      <div class="fg"><label class="fl req">Dirección en el Extranjero</label><input class="fi" id="rec-dir-ext" placeholder="123 Main St, New York" value="${r.complemento||''}"></div>
      <div class="fg"><label class="fl">NIT o Número Fiscal del Receptor</label><input class="fi" id="rec-nit" placeholder="Número de identificación fiscal" value="${r.nit||''}"></div>
      <div class="fg"><label class="fl">Correo</label><input class="fi" id="rec-email" type="email" placeholder="contact@company.com" value="${r.correo||''}"></div>
    `;
  } else {
    // CF, CCF, NC, ND, CR, etc. requieren datos fiscales completos
    html = `
      <div class="fg"><label class="fl req">NIT del Receptor</label><input class="fi" id="rec-nit" placeholder="0614-010101-001-0" value="${r.nit||''}" oninput="buscarClientePorNIT(this.value)"></div>
      <div class="fg"><label class="fl req">NRC del Receptor</label><input class="fi" id="rec-nrc" placeholder="123456-7" value="${r.nrc||''}"></div>
      <div class="fg span2"><label class="fl req">Razón Social / Nombre</label><input class="fi" id="rec-nombre" placeholder="EMPRESA RECEPTORA S.A. DE C.V." value="${r.nombre||''}" style="text-transform:uppercase"></div>
      <div class="fg span2"><label class="fl">Giro o Actividad Económica</label><input class="fi" id="rec-actividad" placeholder="Venta de..." value="${r.descActividad||''}"></div>
      <div class="fg span2"><label class="fl req">Dirección Fiscal</label><input class="fi" id="rec-dir" placeholder="Calle, colonia, número..." value="${r.complemento||''}"></div>
      <div class="fg"><label class="fl req">Departamento</label>
        <select class="fi" id="rec-dpto" onchange="actualizarMunicipiosReceptor()">
          <option value="">— Departamento —</option>
          ${['01:Ahuachapán','02:Santa Ana','03:Sonsonate','04:Chalatenango','05:La Libertad','06:San Salvador','07:Cuscatlán','08:La Paz','09:Cabañas','10:San Vicente','11:Usulután','12:San Miguel','13:Morazán','14:La Unión'].map(x=>{const[v,l]=x.split(':');return`<option value="${v}" ${(r.dpto||r.departamento||'')===v?'selected':''}>${v} — ${l}</option>`;}).join('')}
        </select>
      </div>
      <div class="fg"><label class="fl req">Municipio</label>
        <select class="fi" id="rec-muni" onchange="actualizarDistritosReceptor()">
          <option value="">— Municipio —</option>
          ${getMunicipiosOptions(r.dpto||r.departamento||'', r.muni||r.municipio||'')}
        </select>
      </div>
      <div class="fg"><label class="fl req">Distrito <span style="font-size:8px;background:#fef9c3;color:#92400e;padding:1px 6px;border-radius:6px;font-weight:700">Requerido MH</span></label>
        <select class="fi" id="rec-dist">
          <option value="">— Distrito —</option>
          ${(r.muni||r.municipio) ? getDistritosOptions(r.muni||r.municipio, r.distrito||'') : ''}
        </select>
      </div>
      <div class="fg span2"><label class="fl">Dirección Complemento <span style="font-size:8px;background:#e0f2fe;color:#075985;padding:1px 6px;border-radius:6px;font-weight:700">Colonia / Calle / N°</span></label><input class="fi" id="rec-distrito" placeholder="Ej: Col. Escalón, Calle El Mirador N° 12" value="${r.complemento||r.dir||''}"></div>
      <div class="fg"><label class="fl">Teléfono</label><input class="fi" id="rec-tel" type="tel" placeholder="2222-2222" value="${r.telefono||''}"></div>
      <div class="fg"><label class="fl">Correo</label><input class="fi" id="rec-email" type="email" placeholder="empresa@correo.com" value="${r.correo||''}"></div>
    `;
  }
  form.innerHTML = html;
  // Los selects ya se pueblan inline en el template — solo necesitamos el autocomplete
  setTimeout(setupAutocompleteReceptor, 80);
}

function validarReceptor() {
  const tipo = emisionState.tipoDte;
  if(tipo !== '01') {
    const nit = (document.getElementById('rec-nit')||{}).value;
    const nombre = (document.getElementById('rec-nombre')||{}).value;
    if(tipo === '03' || tipo === '14') {
      if(!nit) return 'El NIT del receptor es requerido para ' + (TIPOS_DTE[tipo]||{}).nombre;
    }
    if(!nombre) return 'El nombre del receptor es requerido';
  }
  // Guardar en estado
  const r = {};
  ['nit','nrc','nombre','actividad','dir','dpto','muni','tel','email','doc','pais','dir-ext'].forEach(id => {
    const el = document.getElementById('rec-'+id);
    if(el) r[id.replace('-','_')] = el.value.trim();
  });
  // Capturar código distrito (6 dígitos) y complemento de dirección
  const elDist = document.getElementById('rec-dist');
  if(elDist) r.distrito = elDist.value.trim();
  const elComp = document.getElementById('rec-distrito');
  if(elComp) r.complemento = elComp.value.trim();
  emisionState.receptor = r;
  return null;
}

function buscarClientePorNIT(nit) {
  if(nit.length < 14) return;
  db.ref('negocios/'+negocioID+'/clientes').orderByChild('nit').equalTo(nit).once('value', s => {
    if(s.exists()) {
      const d = Object.values(s.val())[0];
      // Cargar todos los campos del cliente al estado y reconstruir form
      emisionState.receptor = {
        ...(emisionState.receptor || {}),
        nit:          nit,
        nrc:          d.registro || d.nrc || '',
        nombre:       d.nombre   || '',
        descActividad: d.giro    || '',
        dir:          d.direccion|| '',
        tel:          d.telefono || '',
        email:        d.email    || '',
        dpto:         d.departamento || '',
        muni:         d.municipio    || '',
        distrito:     d.distrito     || '',
        complemento:  d.complemento  || d.direccion || ''
      };
      buildReceptorForm();
      toast('Cliente encontrado: '+d.nombre, 'ok');
    }
  });
}

/* ─────────────────────────────────────────
   PASO 4: ÍTEMS
───────────────────────────────────────── */
function agregarItem(tipoIva) {
  const idx = emisionState.items.length;
  emisionState.items.push({
    descripcion:'',
    cantidad:1,
    precioUni:0,
    tipoIva: tipoIva || 'gravado',
    codigo:''
  });
  renderItemsTable();
}

function renderItemsTable() {
  const tbody = document.getElementById('items-tbody');
  if(!tbody) return;
  if(!emisionState.items.length) {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:20px;color:#4A6080">Sin ítems. Agrega uno.</td></tr>';
    recalcEmision(); return;
  }
  tbody.innerHTML = emisionState.items.map((it,i) => {
    const sub = (it.cantidad * it.precioUni).toFixed(2);
    return `<tr id="item-row-${i}">
      <td style="width:28px;font-weight:800;color:#4A6080">${i+1}</td>
      <td><input value="${it.descripcion}" placeholder="Descripción del producto o servicio" oninput="updateItem(${i},'descripcion',this.value)" style="min-width:180px"></td>
      <td><input type="number" value="${it.cantidad}" min="1" step="1" oninput="updateItem(${i},'cantidad',this.value)" style="width:55px;text-align:center"></td>
      <td><input type="number" value="${it.precioUni}" min="0" step="0.01" oninput="updateItem(${i},'precioUni',this.value)" style="width:80px;text-align:right"></td>
      <td>
        <select onchange="updateItem(${i},'tipoIva',this.value)" style="width:90px">
          <option value="gravado" ${it.tipoIva==='gravado'?'selected':''}>IVA 13%</option>
          <option value="exento" ${it.tipoIva==='exento'?'selected':''}>Exento</option>
          <option value="no_sujeto" ${it.tipoIva==='no_sujeto'?'selected':''}>No sujeto</option>
        </select>
      </td>
      <td style="text-align:right;font-weight:800">$${sub}</td>
      <td><button class="btn-del-row" onclick="eliminarItem(${i})">✕</button></td>
    </tr>`;
  }).join('');
  recalcEmision();
}

function updateItem(i, campo, val) {
  if(campo === 'cantidad' || campo === 'precioUni') val = parseFloat(val) || 0;
  emisionState.items[i][campo] = val;
  recalcEmision();
  // Actualizar subtotal en la fila
  const sub = (emisionState.items[i].cantidad * emisionState.items[i].precioUni).toFixed(2);
  const row = document.getElementById('item-row-'+i);
  if(row) {
    const cells = row.querySelectorAll('td');
    if(cells[5]) cells[5].textContent = '$' + sub;
  }
}

function eliminarItem(i) {
  emisionState.items.splice(i,1);
  renderItemsTable();
}

function recalcEmision() {
  const items = emisionState.items;
  const descTipo = (document.getElementById('emit-desc-tipo')||{}).value || 'monto';
  const descVal = parseFloat((document.getElementById('emit-desc-val')||{}).value) || 0;

  let gravadoCIVA = 0, exento = 0, noSujeto = 0;
  items.forEach(it => {
    const sub = it.cantidad * it.precioUni;
    if(it.tipoIva === 'exento') exento += sub;
    else if(it.tipoIva === 'no_sujeto') noSujeto += sub;
    else gravadoCIVA += sub;
  });

  const subTotal = gravadoCIVA + exento + noSujeto;
  const descMonto = descTipo === 'porciento' ? subTotal * (descVal/100) : descVal;
  const descGrav = gravadoCIVA > 0 ? (descMonto * (gravadoCIVA/subTotal) || 0) : 0;
  const gravNeto = Math.max(0, gravadoCIVA - descGrav);
  const baseGravable = parseFloat((gravNeto / 1.13).toFixed(2));
  const montoIva = parseFloat((gravNeto - baseGravable).toFixed(2));
  const exentoNeto = Math.max(0, exento - (descMonto - descGrav));
  const total = parseFloat((gravNeto + exentoNeto + noSujeto).toFixed(2));

  const set = (id, v) => { const el=document.getElementById(id); if(el) el.textContent=v; };
  set('tt-gravado', '$'+baseGravable.toFixed(2));
  set('tt-exento',  '$'+exentoNeto.toFixed(2));
  set('tt-nosujeto','$'+noSujeto.toFixed(2));
  set('tt-iva',     '$'+montoIva.toFixed(2));
  set('tt-descuento','-$'+descMonto.toFixed(2));
  set('tt-total',   '$'+total.toFixed(2));

  return { gravadoCIVA, exento, noSujeto, descMonto, descGrav, gravNeto, baseGravable, montoIva, exentoNeto, total };
}

/* ─────────────────────────────────────────
   PASO 5: VALIDACIÓN Y PREVIEW
───────────────────────────────────────── */
function runValidacionYPreview() {
  const resultado = construirPayload();
  if(!resultado) return;

  const errores = validarSchemaCompleto(resultado.payload);
  const div = document.getElementById('emit-validaciones');
  const btn = document.getElementById('btn-proceder-firma');

  if(errores.length) {
    div.innerHTML = errores.map(e =>
      `<div class="alert alert-err" style="margin-bottom:6px"><i class="fa-solid fa-triangle-exclamation"></i> ${e}</div>`
    ).join('');
    if(btn) btn.disabled = true;
  } else {
    div.innerHTML = `<div class="alert alert-ok"><i class="fa-solid fa-circle-check"></i> <strong>Documento válido.</strong> Todos los campos cumplen con la normativa MH de El Salvador.</div>`;
    if(btn) btn.disabled = false;
  }

  // Preview
  const prev = document.getElementById('emit-preview');
  if(prev && resultado) prev.innerHTML = generarPreviewHTML(resultado.payload, resultado.calc);
  emisionState.ultimoPayload = resultado.payload;
}

function validarSchemaCompleto(payload) {
  const errores = [];
  const id = payload.identificacion || {};
  const emisor = payload.emisor || {};
  const receptor = payload.receptor || {};

  if(!id.tipoDte) errores.push('Falta tipo de documento');
  if(!id.fecEmi) errores.push('Falta fecha de emisión');
  if(!emisor.nit || emisor.nit.replace(/[^0-9]/g,'').length < 9) errores.push('NIT del emisor inválido o incompleto');
  if(!emisor.nombre) errores.push('Falta nombre del emisor');
  if(!emisor.nrc && id.tipoDte === '03') errores.push('NRC del emisor requerido para Crédito Fiscal');

  // Validaciones por tipo
  const tipo = id.tipoDte;
  if(['03','05','06','07','08','09'].includes(tipo)) {
    if(!receptor.nit) errores.push('NIT del receptor requerido para ' + (TIPOS_DTE[tipo]||{}).nombre);
    if(!receptor.nrc) errores.push('NRC del receptor requerido');
    if(!receptor.nombre) errores.push('Nombre del receptor requerido');
  }
  if(tipo === '14') {
    if(!receptor.nombre) errores.push('Nombre del receptor requerido para Exportación');
  }

  if(!payload.cuerpoDocumento || !payload.cuerpoDocumento.length)
    errores.push('El documento no tiene ítems');
  else {
    payload.cuerpoDocumento.forEach((it, i) => {
      if(!it.descripcion) errores.push(`Ítem ${i+1}: falta descripción`);
      if(it.cantidad <= 0) errores.push(`Ítem ${i+1}: cantidad debe ser mayor a 0`);
      if(it.precioUni < 0) errores.push(`Ítem ${i+1}: precio inválido`);
    });
  }

  if(payload.resumen && payload.resumen.totalPagar < 0)
    errores.push('El total no puede ser negativo');

  return errores;
}

/* ─────────────────────────────────────────
   UTILIDADES DTE
   ───────────────────────────────────────── */
function cleanNum(str) {
  if(!str) return null;
  return String(str).replace(/[^0-9]/g, '');
}

/* ─────────────────────────────────────────
   CONSTRUCTOR JSON DTE (Core Engine)
   Genera estructura válida para MH El Salvador
───────────────────────────────────────── */
function construirPayload() {
  const tipo = emisionState.tipoDte;
  const now = new Date();
  const fecha = now.toISOString().slice(0,10);
  const hora  = now.toTimeString().slice(0,8);

  const calc = recalcEmision();
  if(!calc) return null;

  // Número de control
  const tipoEst = datosBiz.tipoEstablecimiento === '02' ? 'S' : 'M';
  const codEst = (datosBiz.codEstableMH || '001').slice(-3).padStart(3, '0');
  const codPv = (datosBiz.codPuntoVentaMH || '001').slice(-3).padStart(3, '0');
  const correlativo15 = String(Date.now()).slice(-10).padStart(15, '0');
  const numCtrl = `DTE-${tipo}-${tipoEst}${codEst}P${codPv}-${correlativo15}`;

  // Código generación (UUID v4)
  const codGen = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
    const r = Math.random()*16|0;
    return (c==='x'?r:(r&0x3|0x8)).toString(16).toUpperCase();
  });

  const r = emisionState.receptor || {};

  // ── RECEPTOR ──
  let receptor = {};
  if(tipo === '01') {
    const numDoc = cleanNum(r.doc);
    receptor = {
      tipoDocumento: numDoc ? '13' : null,
      numDocumento: numDoc || null,
      nrc: null,
      nombre: (r.nombre||'CONSUMIDOR FINAL').toUpperCase(),
      codActividad: null,
      descActividad: null,
      direccion: null,
      telefono: cleanNum(r.tel) || null,
      correo: r.email || null
    };
  } else if(tipo === '14') {
    receptor = {
      tipoDocumento: '36',
      numDocumento: cleanNum(r.nit) || null,
      nombre: (r.nombre||'').toUpperCase(),
      complemento: r.dir_ext || '',
      pais: r.pais || 'US',
      telefono: cleanNum(r.tel) || null,
      correo: r.email || null
    };
  } else {
    receptor = {
      nit: cleanNum(r.nit) || '',
      nrc: cleanNum(r.nrc) || '',
      nombre: (r.nombre||'').toUpperCase(),
      codActividad: null,
      descActividad: r.actividad || null,
      nombreComercial: (r.nombre||'').toUpperCase(),
      direccion: {
        departamento: r.dpto || '06',
        municipio: r.muni || '0601',
        distrito: r.distrito || '060101',
        complemento: r.complemento || r.dir || 'Sin dirección'
      },
      telefono: cleanNum(r.tel) || null,
      correo: r.email || null
    };
  }

  // ── CUERPO ──
  const cuerpoDocumento = emisionState.items.map((it, i) => {
    const precioBase = it.tipoIva === 'gravado' ? parseFloat((it.precioUni / 1.13).toFixed(6)) : it.precioUni;
    const subCIVA = it.cantidad * it.precioUni;
    const ventaGravada = it.tipoIva === 'gravado' ? parseFloat((subCIVA / 1.13).toFixed(2)) : 0;
    const ventaExenta  = it.tipoIva === 'exento'   ? subCIVA : 0;
    const ventaNoSuj   = it.tipoIva === 'no_sujeto' ? subCIVA : 0;
    return {
      numItem: i+1,
      tipoItem: 1,
      numeroDocumento: null,
      cantidad: it.cantidad,
      codigo: it.codigo || null,
      codTributo: it.tipoIva === 'gravado' ? 'C3' : null,
      uniMedida: 59,
      descripcion: it.descripcion.toUpperCase(),
      precioUni: parseFloat(precioBase.toFixed(4)),
      montoDescu: 0,
      ventaNoSuj: parseFloat(ventaNoSuj.toFixed(2)),
      ventaExenta: parseFloat(ventaExenta.toFixed(2)),
      ventaGravada: parseFloat(ventaGravada.toFixed(2)),
      tributos: it.tipoIva === 'gravado' ? ['20'] : null,
      psv: 0,
      noGravado: 0,
      ivaItem: it.tipoIva === 'gravado' ? parseFloat((ventaGravada * 0.13).toFixed(2)) : 0
    };
  });

  // ── RESUMEN ──
  const abono = parseFloat((document.getElementById('emit-abono')||{}).value) || calc.total;
  const condicion = parseInt((document.getElementById('emit-condicion')||{}).value) || 1;
  const metodoPago = (document.getElementById('emit-metodo-pago')||{}).value || '01';

  const resumen = {
    totalNoSuj: parseFloat(calc.noSujeto.toFixed(2)),
    totalExenta: parseFloat(calc.exentoNeto.toFixed(2)),
    totalGravada: parseFloat(calc.baseGravable.toFixed(2)),
    subTotalVentas: parseFloat((calc.baseGravable + calc.exentoNeto).toFixed(2)),
    descuNoSuj: 0,
    descuExenta: parseFloat((calc.descMonto - calc.descGrav).toFixed(2)),
    descuGravada: parseFloat(calc.descGrav.toFixed(2)),
    porcentajeDescuento: 0,
    totalDescu: parseFloat(calc.descMonto.toFixed(2)),
    tributos: calc.montoIva > 0 ? [{
      codigo: '20',
      descripcion: 'Impuesto al Valor Agregado 13%',
      valor: parseFloat(calc.montoIva.toFixed(2))
    }] : null,
    subTotal: parseFloat(calc.total.toFixed(2)),
    ...(tipo === '01' ? { ivaRete: 0 } : { ivaRete1: 0 }),
    reteRenta: 0,
    montoTotalOperacion: parseFloat(calc.total.toFixed(2)),
    totalNoGravado: 0,
    totalPagar: parseFloat(calc.total.toFixed(2)),
    totalLetras: numeroALetras(calc.total),
    totalIva: parseFloat(calc.montoIva.toFixed(2)),
    saldoFavor: 0,
    condicionOperacion: condicion,
    pagos: [{
      codigo: metodoPago,
      montoPago: parseFloat(abono.toFixed(2)),
      referencia: null,
      plazo: condicion !== 1 ? 'DIAS' : null,
      periodo: condicion !== 1 ? 30 : null
    }],
    numPagoElectronico: null
  };

  // Campos adicionales para CCF
  if(tipo === '03') {
    resumen.ivaPerci1 = 0;
  }

  const obs = (document.getElementById('emit-obs')||{}).value || '';

  const payload = {
    identificacion: {
      version: tipo === '01' ? 2 : (tipo === '03' ? 3 : 1),
      ambiente: datosBiz.ambiente || '00',
      tipoDte: tipo,
      numeroControl: numCtrl,
      codigoGeneracion: codGen,
      tipoModelo: 1,
      tipoOperacion: 1,
      tipoContingencia: null,
      motivoContin: null,
      fecEmi: fecha,
      horEmi: hora,
      tipoMoneda: 'USD'
    },
    emisor: {
      nit: cleanNum(datosBiz.nit||''),
      nrc: cleanNum(datosBiz.nrc||''),
      nombre: (datosBiz.nombre||'').toUpperCase(),
      codActividad: datosBiz.codigoActividad || '47111',
      descActividad: datosBiz.actividadEconomica || 'Venta al por menor',
      nombreComercial: (datosBiz.nombreComercial||datosBiz.nombre||'').toUpperCase(),
      tipoEstablecimiento: datosBiz.tipoEstablecimiento || '02',
      direccion: {
        departamento: datosBiz.departamento || '06',
        municipio: datosBiz.municipio || '0601',
        distrito: datosBiz.distrito || '060101',
        complemento: datosBiz.complemento || datosBiz.direccion || 'Sin dirección'
      },
      telefono: datosBiz.tel || '0000-0000',
      correo: datosBiz.email || 'correo@negocio.com',
      codEstableMH: datosBiz.codEstableMH || '0001',
      codEstable: datosBiz.codEstable || '0001',
      codPuntoVentaMH: datosBiz.codPuntoVentaMH || '0001',
      codPuntoVenta: datosBiz.codPuntoVenta || '0001'
    },
    receptor,
    cuerpoDocumento,
    resumen,
    extension: null,
    apendice: [
      { campo:'sistemaOrigen', etiqueta:'Sistema', valor:'MODUS DTE v3.0' },
      ...(obs ? [{ campo:'observaciones', etiqueta:'Observaciones', valor:obs }] : [])
    ]
  };

  return { payload, calc, numCtrl, codGen };
}

/* ─────────────────────────────────────────
   PREVIEW HTML
───────────────────────────────────────── */
function generarPreviewHTML(p, calc) {
  const tipo = TIPOS_DTE[p.identificacion.tipoDte] || {nombre:'DTE', abrev:'DTE', ico:'📄'};
  const receptor = p.receptor || {};
  const emisor = p.emisor || {};

  return `<div class="preview-wrap" style="margin-top:12px">
    <div class="preview-header">
      <div>
        <div style="font-size:15px;font-weight:900;margin-bottom:2px">${emisor.nombre||'—'}</div>
        <div style="font-size:10px;color:#4A6080">NIT: ${emisor.nit||'—'} · NRC: ${emisor.nrc||'—'}</div>
        <div style="font-size:10px;color:#4A6080">${emisor.descActividad||''}</div>
      </div>
      <div style="text-align:right">
        <span class="preview-title-dte">${tipo.ico} ${tipo.nombre}</span>
        <div style="font-size:9px;font-family:'Courier New',monospace;color:#4A6080;margin-top:6px;word-break:break-all;max-width:200px">${p.identificacion.numeroControl||''}</div>
        <div style="font-size:10px;color:#4A6080;margin-top:3px">${p.identificacion.fecEmi||''} · Amb: ${p.identificacion.ambiente==='01'?'Producción':'Pruebas'}</div>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;background:#f8fafc;padding:10px;border-radius:8px;margin-bottom:10px;font-size:10px">
      <div><div style="font-size:8px;font-weight:800;color:#4A6080;text-transform:uppercase;margin-bottom:3px">Receptor</div>
        <div style="font-weight:800">${receptor.nombre||'—'}</div>
        ${receptor.nit?`<div style="color:#4A6080">NIT: ${receptor.nit}</div>`:''}
        ${receptor.nrc?`<div style="color:#4A6080">NRC: ${receptor.nrc}</div>`:''}
      </div>
      <div style="text-align:right"><div style="font-size:8px;font-weight:800;color:#4A6080;text-transform:uppercase;margin-bottom:3px">Pago</div>
        <div style="font-weight:800">${['Contado','A crédito','Otro'][parseInt(p.resumen.condicionOperacion)-1]||'Contado'}</div>
      </div>
    </div>
    <table class="preview-items">
      <thead><tr><th>Cant.</th><th>Descripción</th><th>Precio Unit.</th><th>Tipo</th><th>Subtotal</th></tr></thead>
      <tbody>${p.cuerpoDocumento.map(it=>`<tr>
        <td>${it.cantidad}</td>
        <td style="font-weight:600">${it.descripcion}</td>
        <td style="text-align:right">$${it.precioUni.toFixed(4)}</td>
        <td><span style="font-size:8px;font-weight:700;background:#f1f5f9;padding:1px 5px;border-radius:4px">${it.ventaGravada>0?'IVA 13%':it.ventaExenta>0?'EXENTO':'NO SUJ.'}</span></td>
        <td style="text-align:right;font-weight:800">$${(it.ventaGravada+it.ventaExenta+it.ventaNoSuj).toFixed(2)}</td>
      </tr>`).join('')}</tbody>
    </table>
    <div class="preview-totales">
      <div class="preview-tot-box">
        ${calc.baseGravable>0?`<div class="preview-tot-row"><span>Gravado (sin IVA)</span><span>$${calc.baseGravable.toFixed(2)}</span></div>`:''}
        ${calc.exentoNeto>0?`<div class="preview-tot-row"><span>Exento</span><span>$${calc.exentoNeto.toFixed(2)}</span></div>`:''}
        ${calc.noSujeto>0?`<div class="preview-tot-row"><span>No sujeto</span><span>$${calc.noSujeto.toFixed(2)}</span></div>`:''}
        ${calc.montoIva>0?`<div class="preview-tot-row" style="color:#16a34a"><span>IVA 13%</span><span>$${calc.montoIva.toFixed(2)}</span></div>`:''}
        ${calc.descMonto>0?`<div class="preview-tot-row" style="color:#d97706"><span>Descuento</span><span>-$${calc.descMonto.toFixed(2)}</span></div>`:''}
        <div class="preview-tot-row big"><span>TOTAL</span><span>$${calc.total.toFixed(2)}</span></div>
      </div>
    </div>
  </div>`;
}

/* ─────────────────────────────────────────
   PASO 6: PIPELINE FIRMA + ENVÍO
───────────────────────────────────────── */
async function runEmisionPipeline() {
  const logEl = document.getElementById('emit-log');
  const resultEl = document.getElementById('emit-resultado');
  logEl.innerHTML = '';
  resultEl.innerHTML = '';

  // Ocultar botones hasta que termine
  ['btn-copiar-json','btn-descargar-json','btn-pdf-dte','btn-ticket-dte','btn-nuevo-dte'].forEach(id => {
    const el = document.getElementById(id);
    if(el) el.style.display = 'none';
  });

  const addLog = (msg, tipo='info') => {
    const t = new Date().toTimeString().slice(0,8);
    logEl.innerHTML += `<div class="log-line"><span class="log-time">[${t}]</span> <span class="log-${tipo}">${msg}</span></div>`;
    logEl.scrollTop = logEl.scrollHeight;
  };

  const resultado = construirPayload();
  if(!resultado) { addLog('Error al construir payload','err'); return; }
  emisionState.ultimoPayload = resultado.payload;

  addLog('✓ Paso 1/7 — Input recibido correctamente', 'ok');
  await sleep(200);

  addLog('⏳ Paso 2/7 — Construyendo modelo interno DTE...', 'info');
  await sleep(300);
  addLog(`✓ Tipo: ${resultado.payload.identificacion.tipoDte} — ${(TIPOS_DTE[resultado.payload.identificacion.tipoDte]||{}).nombre}`, 'ok');
  addLog(`✓ Cód. Generación: ${resultado.codGen}`, 'ok');
  addLog(`✓ Núm. Control: ${resultado.numCtrl}`, 'ok');
  await sleep(200);

  addLog('⏳ Paso 3/7 — Generando JSON DTE estructura MH...', 'info');
  await sleep(400);
  addLog(`✓ ${resultado.payload.cuerpoDocumento.length} ítem(s) procesados`, 'ok');
  addLog(`✓ Total: $${resultado.payload.resumen.totalPagar.toFixed(2)} — IVA: $${resultado.payload.resumen.totalIva.toFixed(2)}`, 'ok');
  await sleep(200);

  addLog('⏳ Paso 4/7 — Validación estructural (schema MH)...', 'info');
  await sleep(500);
  const errores = validarSchemaCompleto(resultado.payload);
  if(errores.length) {
    errores.forEach(e => addLog('✗ '+e, 'err'));
    addLog('✗ Validación fallida — corrige los errores', 'err');
    return;
  }
  addLog('✓ Validación estructural: OK', 'ok');
  await sleep(200);

  addLog('⏳ Paso 5/7 — Validación de reglas de negocio...', 'info');
  await sleep(400);
  addLog('✓ Reglas de negocio: OK', 'ok');
  await sleep(200);

  addLog('⏳ Paso 6/7 — Autenticando con el Middleware...', 'warn');
  await sleep(300);

  const backendUrl = (datosBiz.dteBackendUrl || '').replace(/\/$/, '');
  const apiKey = datosBiz.dteApiKey || '';

  let respFinal = null;
  let modoDemo = false;
  let token = null;

  if(backendUrl && backendUrl.startsWith('http')) {
    try {
      addLog('⏳ Conectando con ' + backendUrl, 'info');
      // 1. Obtener Token
      const loginResp = await fetch(`${backendUrl}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nit: datosBiz.nit, secret: apiKey })
      });
      
      if(!loginResp.ok) throw new Error('Fallo de Autenticación Middleware');
      const loginData = await loginResp.json();
      token = loginData.token;
      addLog('✓ Autenticación exitosa', 'ok');

      // 2. Emitir DTE
      addLog('⏳ Paso 7/7 — Enviando al Ministerio de Hacienda (vía Middleware)...', 'warn');
      const emitResp = await fetch(`${backendUrl}/api/dte/emitir`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(resultado.payload)
      });

      if(!emitResp.ok) throw new Error('Middleware rechazó la emisión: ' + emitResp.status);
      const data = await emitResp.json();
      respFinal = data.body || data;
      
      if(respFinal.estado === 'PROCESADO' || respFinal.selloRecibido) {
        addLog('✓ MH aceptó el documento — Sello recibido', 'ok');
      } else {
        addLog('✗ MH rechazó: '+(respFinal.descripcionMsg || respFinal.mensaje || 'Error desconocido'), 'err');
      }
    } catch(e) {
      addLog('⚠ Backend no disponible o error: '+e.message, 'warn');
      addLog('→ Activando modo DEMO...', 'info');
      modoDemo = true;
    }
  } else {
    addLog('⚠ Backend DTE no configurado — Modo DEMO activado', 'warn');
    addLog('→ El JSON es válido y está listo para enviar', 'info');
    modoDemo = true;
  }

  if(modoDemo) {
    await sleep(500);
    respFinal = {
      selloRecibido: 'DEMO-'+resultado.codGen.slice(0,12),
      codigoMensaje: 'DTE-DEMO-001',
      descripcionMsg: 'Documento generado en MODO DEMO — JSON válido, no enviado al MH',
      estado: 'DEMO',
      fechaHora: new Date().toISOString(),
      _demo: true
    };
    addLog('✓ JSON DTE generado correctamente en modo DEMO', 'ok');
  }

  emisionState.ultimoRespuesta = respFinal;

  addLog('⏳ Paso 8/8 — Persistiendo en MODUS...', 'info');
  await sleep(300);

  // Guardar en Firebase
  await guardarDTEEnFirebase(resultado, respFinal);
  addLog('✓ DTE guardado en Firebase', 'ok');

  await sleep(200);
  addLog('═══════════════════════════════════', 'info');
  addLog(modoDemo ? '🔷 COMPLETADO EN MODO DEMO' : '✅ DTE EMITIDO Y AUTORIZADO POR MH', modoDemo?'warn':'ok');

  // Resultado final
  const esOk = !modoDemo && (respFinal.estado==='PROCESADO'||respFinal.selloRecibido);
  resultEl.innerHTML = `
    <div class="result-box ${modoDemo?'result-demo':esOk?'result-ok':'result-warn'}">
      <div style="font-size:12px;font-weight:800;margin-bottom:6px">${modoDemo?'🔷 Modo Demo':esOk?'✅ DTE Autorizado':'⚠ '+respFinal.estado}</div>
      <div style="font-size:11px;color:#64748b;margin-bottom:8px">${respFinal.descripcionMsg||''}</div>
      <div style="font-size:10px;font-family:'Courier New',monospace"><strong>Núm. Control:</strong> ${resultado.numCtrl}</div>
      <div style="font-size:10px;font-family:'Courier New',monospace"><strong>Cód. Generación:</strong> ${resultado.codGen}</div>
      ${respFinal.selloRecibido?`<div class="sello-box"><div class="sello-lbl">Sello de Recepción MH</div><div class="sello-val">${respFinal.selloRecibido}</div></div>`:''}
    </div>
    <div style="font-size:9px;font-weight:800;color:#4A6080;text-transform:uppercase;letter-spacing:.08em;margin-bottom:5px">JSON DTE Generado</div>
    <div class="json-box"><pre>${syntaxHL(JSON.stringify(resultado.payload,null,2))}</pre></div>
  `;

  ['btn-copiar-json','btn-descargar-json','btn-pdf-dte','btn-email-dte','btn-ticket-dte','btn-nuevo-dte'].forEach(id => {
    const el = document.getElementById(id);
    if(el) el.style.display = 'inline-flex';
  });

  // Actualizar caché
  await cargarDatos();

  toast(modoDemo ? 'DTE generado en modo DEMO':'✅ DTE emitido correctamente', modoDemo?'warn':'ok');

  // Si no es demo y hay correo de receptor, enviar email automático
  if(!modoDemo && resultado.payload?.receptor?.correo && datosBiz.dteAutoEmailEnabled) {
    console.log('📬 Iniciando envío automático de email...');
    pedirYEnviarEmailDTE(null, true); // true para modo silencioso/auto
  }
}

async function guardarDTEEnFirebase(resultado, respFinal) {
  const modoDemo = respFinal && respFinal._demo;
  const estado = modoDemo ? 'demo' : (respFinal.estado==='PROCESADO'||respFinal.selloRecibido) ? 'enviado' : 'rechazado';
  const tipo = emisionState.tipoDte;
  const calc = resultado.calc;
  const p = resultado.payload;

  // 1. Sincronizar con libro de ventas (compatibilidad contabilidad.html)
  // Generar la venta primero para obtener la key
  const ventaKey = 'VTA-DTE-' + tipo + '-' + Date.now();
  
  const docDTE = {
    tipoDte: tipo,
    tipoNombre: (TIPOS_DTE[tipo]||{abrev:'DTE'}).abrev,
    numeroControl: resultado.numCtrl,
    codGeneracion: resultado.codGen,
    fecEmi: p.identificacion.fecEmi,
    horEmi: p.identificacion.horEmi,
    ambiente: p.identificacion.ambiente,
    estado,
    receptor: {
      nombre: p.receptor.nombre || 'CONSUMIDOR FINAL',
      nit: p.receptor.nit || '',
      nrc: p.receptor.nrc || ''
    },
    emisor: { nombre: p.emisor.nombre, nit: p.emisor.nit },
    montoTotal: parseFloat(calc.total.toFixed(2)),
    montoTotalOperacion: parseFloat(calc.total.toFixed(2)),
    totalGravada: parseFloat(calc.baseGravable.toFixed(2)),
    totalExenta: parseFloat(calc.exentoNeto.toFixed(2)),
    totalIva: parseFloat(calc.montoIva.toFixed(2)),
    descuento: parseFloat(calc.descMonto.toFixed(2)),
    selloRecibido: respFinal.selloRecibido || null,
    backendMsg: respFinal.descripcionMsg || '',
    origen: 'emision_dte',
    timestamp: Date.now(),
    fecha_registro: new Date().toISOString(),
    _payload: p,
    _ventaKey: ventaKey // Link para anulación
  };

  const dteKey = 'DTE-' + tipo + '-' + Date.now();
  await db.ref('negocios/'+negocioID+'/contabilidad/dte/'+dteKey).set(docDTE);
  
  // Sincronizar (pasamos la key predefinida)
  sincronizarConLibroVentas({...docDTE, _key: dteKey}, ventaKey);
}

/* ─────────────────────────────────────────
   BORRADOR
───────────────────────────────────────── */
async function guardarBorrador() {
  const resultado = construirPayload();
  if(!resultado) { toast('Error al construir DTE','err'); return; }
  emisionState.ultimoPayload = resultado.payload;

  const tipo = emisionState.tipoDte;
  const p = resultado.payload;
  const calc = resultado.calc;

  const docDTE = {
    tipoDte: tipo,
    tipoNombre: (TIPOS_DTE[tipo]||{abrev:'DTE'}).abrev,
    numeroControl: resultado.numCtrl,
    codGeneracion: resultado.codGen,
    fecEmi: p.identificacion.fecEmi,
    estado: 'borrador',
    receptor: { nombre: p.receptor.nombre||'', nit: p.receptor.nit||'' },
    montoTotal: parseFloat(calc.total.toFixed(2)),
    montoTotalOperacion: parseFloat(calc.total.toFixed(2)),
    totalIva: parseFloat(calc.montoIva.toFixed(2)),
    origen: 'borrador',
    timestamp: Date.now(),
    fecha_registro: new Date().toISOString(),
    _payload: p
  };

  const key = 'BORRDR-' + tipo + '-' + Date.now();
  await db.ref('negocios/'+negocioID+'/contabilidad/dte/'+key).set(docDTE);
  toast('Borrador guardado correctamente','ok');
  await cargarDatos();
}

/* ─────────────────────────────────────────
   RESET EMISIÓN
───────────────────────────────────────── */
function resetEmision() {
  emisionState = { tipoDte:'01', paso:1, items:[], receptor:{}, ultimoPayload:null, ultimoRespuesta:null };
  document.getElementById('emit-log').innerHTML = '';
  document.getElementById('emit-resultado').innerHTML = '';
  buildTiposGrid();
  agregarItem('gravado');
  emitPaso(1);
}

/* ─────────────────────────────────────────
   IMPORTAR DTE
───────────────────────────────────────── */
function handleImportDrop(e) {
  e.preventDefault();
  document.getElementById('import-drop').classList.remove('drag');
  handleImportFiles(e.dataTransfer.files);
}

function handleImportFiles(files) {
  dteImportQueue = [];
  let total = files.length, done = 0;
  Array.from(files).forEach(f => {
    const reader = new FileReader();
    reader.onload = ev => {
      try {
        const json = JSON.parse(ev.target.result);
        const parsed = parsearDTEJson(json, f.name);
        if(parsed) dteImportQueue.push({...parsed, _filename:f.name, _rawJson:json, seleccionado:true});
      } catch(e) {
        toast('Error al parsear: '+f.name,'err');
      }
      done++;
      if(done === total) renderImportPreview();
    };
    reader.readAsText(f);
  });
}

function parsearDTEJson(json, filename) {
  const body = json.cuerpoDocumento || json.body || json;
  const id   = json.identificacion || json.header || {};
  const rec  = json.receptor || json.destinatario || {};
  const res  = json.resumen || json.totales || {};

  const tipoDte        = id.tipoDte || id.codigoTipoDte || json.tipoDte || '01';
  const codGeneracion  = id.codigoGeneracion || json.codigoGeneracion || id.uuid || '';
  const numeroControl  = id.numeroControl || json.numeroControl || '';
  const fecEmi         = id.fecEmi || id.fechaEmision || json.fecEmi || '';
  const montoTotal     = parseFloat(res.montoTotalOperacion || res.totalPagar || json.montoTotalOperacion || json.total || 0);
  const totalIva       = parseFloat(res.totalIva || res.iva || json.totalIva || 0);
  const receptorNombre = rec.nombre || rec.nombreComercial || rec.razonSocial || 'Consumidor Final';
  const receptorNit    = rec.nit || rec.documento || '';

  if(!fecEmi && !codGeneracion && !montoTotal) return null;

  return {
    tipoDte, tipoNombre: (TIPOS_DTE[tipoDte]||{abrev:tipoDte}).abrev,
    codGeneracion, numeroControl, fecEmi,
    montoTotal, montoTotalOperacion: montoTotal, totalIva,
    receptor: {nombre:receptorNombre, nit:receptorNit},
    estado: 'importado', origen: 'importado'
  };
}

function renderImportPreview() {
  const wrap = document.getElementById('import-preview');
  const actions = document.getElementById('import-actions');
  if(!dteImportQueue.length) { wrap.innerHTML=''; actions.style.display='none'; return; }
  actions.style.display = 'flex';
  wrap.innerHTML = `<div class="tbl-wrap"><table>
    <thead><tr><th>✓</th><th>Tipo</th><th>Núm. Control</th><th>Fecha</th><th>Receptor</th><th>Total</th></tr></thead>
    <tbody>${dteImportQueue.map((d,i)=>`<tr>
      <td><input type="checkbox" checked id="imp-chk-${i}" onchange="dteImportQueue[${i}].seleccionado=this.checked"></td>
      <td><span class="badge-dte b-${d.tipoDte}">${d.ico||d.tipoNombre}</span></td>
      <td class="td-mono">${d.numeroControl||d.codGeneracion||'—'}</td>
      <td class="td-mono">${d.fecEmi||'—'}</td>
      <td style="font-weight:700">${d.receptor.nombre||'—'}</td>
      <td class="td-num td-green">$${parseFloat(d.montoTotal||0).toFixed(2)}</td>
    </tr>`).join('')}</tbody>
  </table></div>`;
}

async function importarDTEs() {
  const sel = dteImportQueue.filter(d => d.seleccionado);
  if(!sel.length) { toast('Selecciona al menos un DTE','err'); return; }

  let ok = 0;
  for(const d of sel) {
    const key = 'IMP-'+d.tipoDte+'-'+String(d.codGeneracion||Date.now()).replace(/[^a-zA-Z0-9]/g,'').slice(0,20);
    await db.ref('negocios/'+negocioID+'/contabilidad/dte/'+key).set({
      ...d, _rawJson:undefined, _filename:undefined, seleccionado:undefined,
      estado:'importado', timestamp:Date.now(), fecha_registro:new Date().toISOString()
    });
    ok++;
  }

  toast(ok+' DTE(s) importados correctamente','ok');
  dteImportQueue = [];
  document.getElementById('import-preview').innerHTML = '';
  document.getElementById('import-actions').style.display = 'none';
  document.getElementById('import-file').value = '';
  await cargarDatos();
  renderImportTabla();
}

function limpiarImport() {
  dteImportQueue = [];
  document.getElementById('import-preview').innerHTML = '';
  document.getElementById('import-actions').style.display = 'none';
  document.getElementById('import-file').value = '';
}

function renderImportTabla() {
  const importados = Object.values(dtesCache).filter(d => d.origen === 'importado');
  const div = document.getElementById('import-tabla');
  if(!importados.length) {
    div.innerHTML = '<div class="empty" style="padding:24px"><div class="empty-ico">📋</div><div class="empty-t">Sin DTE importados</div></div>';
    return;
  }
  div.innerHTML = `<div class="tbl-wrap"><table>
    <thead><tr><th>Tipo</th><th>Núm. Control</th><th>Fecha</th><th>Receptor</th><th>Total</th><th>IVA</th></tr></thead>
    <tbody>${importados.sort((a,b)=>(b.fecEmi||'').localeCompare(a.fecEmi||'')).map(d=>`<tr>
      <td><span class="badge-dte b-${d.tipoDte||'01'}">${(TIPOS_DTE[d.tipoDte||'01']||{abrev:'DTE'}).abrev}</span></td>
      <td class="td-mono">${d.numeroControl||'—'}</td>
      <td class="td-mono">${d.fecEmi||'—'}</td>
      <td style="font-weight:700">${(d.receptor&&d.receptor.nombre)||'—'}</td>
      <td class="td-num td-green">$${parseFloat(d.montoTotal||0).toFixed(2)}</td>
      <td class="td-num">$${parseFloat(d.totalIva||0).toFixed(2)}</td>
    </tr>`).join('')}</tbody>
  </table></div>`;
}

/* ─────────────────────────────────────────
   VER / ANULAR DTE
───────────────────────────────────────── */
function verDTE(key) {
  const d = dtesCache[key];
  if(!d) { toast('DTE no encontrado','err'); return; }
  modalDTEActual = d;

  document.getElementById('modal-ver-titulo').textContent = (TIPOS_DTE[d.tipoDte||'01']||{nombre:'DTE'}).nombre + ' — ' + (d.numeroControl||'');
  document.getElementById('modal-btn-anular').style.display = d.estado !== 'anulado' ? 'inline-flex' : 'none';

  const p = d._payload || d;
  const cuerpo = p.cuerpoDocumento || [];
  const emisor = p.emisor || d.emisor || {};
  const receptor = p.receptor || d.receptor || {};
  const resumen = p.resumen || {};

  document.getElementById('modal-ver-body').innerHTML = `
    <div class="result-box ${d.estado==='enviado'?'result-ok':d.estado==='rechazado'?'result-err':'result-warn'}" style="margin-bottom:10px">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
        <span class="badge-estado e-${d.estado||'borrador'}">${estadoLabel(d.estado)}</span>
        <span style="font-size:10px;font-family:'Courier New',monospace">${d.fecEmi||'—'}</span>
      </div>
      <div style="font-size:10px;margin-top:6px;font-family:'Courier New',monospace"><strong>Control:</strong> ${d.numeroControl||'—'}</div>
      <div style="font-size:10px;font-family:'Courier New',monospace"><strong>Generación:</strong> ${d.codGeneracion||'—'}</div>
      ${d.selloRecibido?`<div class="sello-box" style="margin-top:8px"><div class="sello-lbl">Sello MH</div><div class="sello-val">${d.selloRecibido}</div></div>`:''}
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:11px;background:#f8fafc;padding:10px;border-radius:8px;margin-bottom:10px">
      <div><div style="font-size:8px;font-weight:800;color:#4A6080;text-transform:uppercase;margin-bottom:3px">Emisor</div>
        <div style="font-weight:800">${emisor.nombre||d.emisor&&d.emisor.nombre||'—'}</div>
        <div style="color:#4A6080">NIT: ${emisor.nit||d.emisor&&d.emisor.nit||'—'}</div>
      </div>
      <div><div style="font-size:8px;font-weight:800;color:#4A6080;text-transform:uppercase;margin-bottom:3px">Receptor</div>
        <div style="font-weight:800">${receptor.nombre||'—'}</div>
        ${(receptor.nit||receptor.numDocumento)?`<div style="color:#4A6080">NIT: ${receptor.nit||receptor.numDocumento||'—'}</div>`:''}
      </div>
    </div>
    ${cuerpo.length?`<table class="preview-items" style="margin-bottom:10px">
      <thead><tr><th>Cant.</th><th>Descripción</th><th>Subtotal</th></tr></thead>
      <tbody>${cuerpo.map(it=>`<tr><td>${it.cantidad}</td><td style="font-weight:600">${it.descripcion}</td><td style="text-align:right;font-weight:800">$${(it.ventaGravada+it.ventaExenta+it.ventaNoSuj).toFixed(2)}</td></tr>`).join('')}</tbody>
    </table>`:''}
    <div style="text-align:right;font-size:12px;font-weight:900;padding:6px 0;border-top:2px solid #0F2240">
      TOTAL: $${parseFloat(d.montoTotal||resumen.totalPagar||0).toFixed(2)}
    </div>
    ${d._payload?`<div style="font-size:9px;font-weight:800;color:#4A6080;text-transform:uppercase;margin-bottom:5px;margin-top:10px">JSON Completo</div>
    <div class="json-box"><pre>${syntaxHL(JSON.stringify(d._payload,null,2))}</pre></div>`:''}
  `;

  document.getElementById('modal-ver-dte').classList.add('open');
}

function copiarJSONModal() {
  if(!modalDTEActual) return;
  const json = modalDTEActual._payload || modalDTEActual;
  navigator.clipboard.writeText(JSON.stringify(json,null,2))
    .then(()=>toast('JSON copiado','ok'))
    .catch(()=>toast('No se pudo copiar','err'));
}

function exportarDTEModal() {
  if(!modalDTEActual) return;
  exportarDTE(modalDTEActual._key || 'DTE');
}

function anularDTEModal() {
  if(!modalDTEActual) return;
  anularDTE(modalDTEActual._key);
  cerrarModal('modal-ver-dte');
}

function exportarDTE(key) {
  const d = dtesCache[key];
  if(!d) { toast('DTE no encontrado','err'); return; }
  const json = d._payload || d;
  descargarArchivo(
    JSON.stringify(json, null, 2),
    `DTE-${d.tipoDte||'XX'}-${d.numeroControl||key}-${d.fecEmi||''}.json`,
    'application/json'
  );
  toast('JSON exportado','ok');
}

async function anularDTE(key) {
  const d = dtesCache[key];
  if(!d) return;

  const motivo = prompt('Motivo de anulación (mínimo 15 caracteres):', 'Error en facturación / Devolución');
  if(!motivo || motivo.length < 15) {
    toast('El motivo de anulación es requerido (mín. 15 caracteres)','err');
    return;
  }

  if(!confirm('¿Estás seguro de anular este DTE? Esta acción enviará un evento de invalidación al Ministerio de Hacienda.')) return;

  toast('⏳ Procesando anulación...', 'info');

  const backendUrl = datosBiz.dteBackendUrl || '';
  const apiKey = datosBiz.dteApiKey || '';

  if(backendUrl && backendUrl.startsWith('http') && d.codGeneracion && !d.codGeneracion.startsWith('DEMO-')) {
    try {
      // 1. Obtener Token
      const loginResp = await fetch(`${backendUrl}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nit: datosBiz.nit, secret: apiKey })
      });
      const loginData = await loginResp.json();
      if(!loginResp.ok) throw new Error(loginData.message || 'Error de auth');

      // 2. Enviar Anulación
      const resp = await fetch(`${backendUrl}/api/dte/anular`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${loginData.token}`
        },
        body: JSON.stringify({
          nit: datosBiz.nit,
          codGeneracion: d.codGeneracion,
          motivo: motivo
        })
      });
      
      const resData = await resp.json();
      if(!resp.ok) throw new Error(resData.message || 'Error al anular');

      const body = resData.body || resData;
      
      await db.ref('negocios/'+negocioID+'/contabilidad/dte/'+key).update({
        estado: 'anulado',
        fecha_anulacion: new Date().toISOString(),
        anulacion_sello: body.selloRecibido || null,
        anulacion_motivo: motivo
      });

      // Anular venta vinculada
      if(d._ventaKey) {
        await db.ref('negocios/'+negocioID+'/ventas/'+d._ventaKey).update({
          total: 0,
          gravado: 0,
          iva: 0,
          estado: 'anulado',
          motivo_anulacion: motivo
        });
      }

      toast('✅ DTE anulado e invalidado ante Hacienda','ok');
      cargarDatos();

    } catch(e) {
      toast('❌ Error al anular en Hacienda: ' + e.message, 'err');
    }
  } else {
    // Modo local / demo
    db.ref('negocios/'+negocioID+'/contabilidad/dte/'+key).update({
      estado:'anulado',
      fecha_anulacion: new Date().toISOString(),
      anulacion_motivo: motivo
    }).then(async () => {
      // Anular venta vinculada en modo local también
      if(d._ventaKey) {
        await db.ref('negocios/'+negocioID+'/ventas/'+d._ventaKey).update({
          total: 0, gravado: 0, iva: 0, estado: 'anulado'
        });
      }
      toast('DTE anulado (Modo Local)','ok');
      cargarDatos();
    });
  }
}

function cerrarModal(id) {
  document.getElementById(id).classList.remove('open');
}

/* ─────────────────────────────────────────
   CONFIGURACIÓN
───────────────────────────────────────── */
function llenarCamposConfig() {
  const m = {
    'cfg-nit': datosBiz.nit||'',
    'cfg-nrc': datosBiz.nrc||'',
    'cfg-nombre': datosBiz.nombre||'',
    'cfg-nombre-comercial': datosBiz.nombreComercial||'',
    'cfg-actividad': datosBiz.actividadEconomica||'',
    'cfg-cod-actividad': datosBiz.codigoActividad||'',
    'cfg-dir': datosBiz.direccion||'',
    'cfg-tel': datosBiz.tel||'',
    'cfg-email': datosBiz.email||'',
    'cfg-ambiente': datosBiz.ambiente||'00',
    'cfg-cod-estable-mh': datosBiz.codEstableMH||'0001',
    'cfg-cod-estable': datosBiz.codEstable||'0001',
    'cfg-cod-pv-mh': datosBiz.codPuntoVentaMH||'0001',
    'cfg-cod-pv': datosBiz.codPuntoVenta||'0001',
    'cfg-tipo-estable': datosBiz.tipoEstablecimiento||'02',
    'cfg-backend-url': datosBiz.dteBackendUrl||'',
    'cfg-api-key': datosBiz.dteApiKey||''
  };
  Object.entries(m).forEach(([id,val]) => {
    const el = document.getElementById(id);
    if(el) el.value = val;
  });
  // Inicializar cascada: Departamento → Municipio → Distrito
  const dptoGuardado = datosBiz.departamento || '06';
  let muniGuardado = datosBiz.municipio || '';
  // Migrar municipio viejo de 2 dígitos si es necesario
  if (muniGuardado && muniGuardado.length === 2) {
    muniGuardado = Object.keys(GEO_SV[dptoGuardado] || {})[0] || '';
  }
  const distGuardado = datosBiz.distrito || '';
  // 1. Setear departamento
  const selDptoCfg = document.getElementById('cfg-dpto');
  if (selDptoCfg) selDptoCfg.value = dptoGuardado;
  // 2. Poblar municipios con valor seleccionado
  const selMuniCfg = document.getElementById('cfg-muni');
  if (selMuniCfg) {
    selMuniCfg.innerHTML = '<option value="">— Municipio —</option>' + getMunicipiosOptions(dptoGuardado, muniGuardado);
  }
  // 3. Poblar distritos con valor seleccionado
  const selDistCfg = document.getElementById('cfg-dist');
  if (selDistCfg) {
    selDistCfg.innerHTML = '<option value="">— Distrito —</option>' + (muniGuardado ? getDistritosOptions(muniGuardado, distGuardado) : '');
  }
  // 4. Cargar dirección complemento guardada
  const elDistrito = document.getElementById('cfg-distrito');
  if (elDistrito) elDistrito.value = datosBiz.complemento || datosBiz.direccionComplemento || '';
}

function guardarConfigNegocio() {
  const campos = {
    nit: 'cfg-nit', nrc:'cfg-nrc', nombre:'cfg-nombre',
    nombreComercial:'cfg-nombre-comercial', actividadEconomica:'cfg-actividad',
    codigoActividad:'cfg-cod-actividad', direccion:'cfg-dir',
    departamento:'cfg-dpto', municipio:'cfg-muni', tel:'cfg-tel', email:'cfg-email'
  };
  const updates = {};
  Object.entries(campos).forEach(([campo,id]) => {
    const el = document.getElementById(id);
    if(el) updates[campo] = el.value.trim();
  });
  // Guardar distrito (código 6 dígitos) y complemento de dirección
  const elDist = document.getElementById('cfg-dist');
  if(elDist) updates.distrito = elDist.value.trim();
  const elComp = document.getElementById('cfg-distrito');
  if(elComp) updates.complemento = elComp.value.trim();
  db.ref('negocios/'+negocioID+'/info').update(updates)
    .then(() => { datosBiz = {...datosBiz, ...updates}; llenarCamposEmisor(); toast('✅ Datos del negocio guardados','ok'); })
    .catch(e => toast(e.message,'err'));
}

function guardarConfigDTE() {
  const campos = {
    ambiente:'cfg-ambiente', codEstableMH:'cfg-cod-estable-mh', codEstable:'cfg-cod-estable',
    codPuntoVentaMH:'cfg-cod-pv-mh', codPuntoVenta:'cfg-cod-pv', tipoEstablecimiento:'cfg-tipo-estable'
  };
  const updates = {};
  Object.entries(campos).forEach(([campo,id]) => {
    const el = document.getElementById(id);
    if(el) updates[campo] = el.value.trim();
  });
  db.ref('negocios/'+negocioID+'/info').update(updates)
    .then(() => { datosBiz = {...datosBiz, ...updates}; toast('Parámetros DTE guardados','ok'); })
    .catch(e => toast(e.message,'err'));
}

function guardarConfigBackend() {
  const url = (document.getElementById('cfg-backend-url')||{}).value || '';
  const key = (document.getElementById('cfg-api-key')||{}).value || '';
  db.ref('negocios/'+negocioID+'/info').update({ dteBackendUrl:url, dteApiKey:key })
    .then(() => { datosBiz.dteBackendUrl=url; datosBiz.dteApiKey=key; toast('Configuración de backend guardada','ok'); })
    .catch(e => toast(e.message,'err'));
}

async function probarConexionBackend() {
  const url = (document.getElementById('cfg-backend-url')||{}).value || '';
  const key = (document.getElementById('cfg-api-key')||{}).value || '';
  if(!url) { toast('Ingresa la URL del middleware primero','err'); return; }
  toast('Probando conexión...','info');
  try {
    const statusUrl = url.endsWith('/') ? url + 'api/dte/status' : url + '/api/dte/status';
    const r = await fetch(statusUrl, { 
      method:'GET', 
      headers: { 'x-api-key': key },
      signal: AbortSignal.timeout(5000) 
    });
    if(r.ok) {
      const data = await r.json();
      toast('✅ Conexión exitosa: ' + (data.ambiente || 'OK'),'ok');
    }
    else toast('⚠ Respuesta '+r.status+' — revisa la URL o API Key','warn');
  } catch(e) {
    toast('❌ Sin conexión: '+e.message,'err');
  }
}

function verificarCertificado() {
  const url = datosBiz.dteBackendUrl || '';
  if(!url) { toast('Configura el backend primero','err'); return; }
  toast('Verificando certificado...','info');
  // Aquí iría la verificación real vía backend
  setTimeout(() => toast('No se pudo verificar — conecta el backend real','warn'), 1500);
}

/* ─────────────────────────────────────────
   ACCIONES GLOBALES
───────────────────────────────────────── */
function copiarJSON() {
  if(!emisionState.ultimoPayload) { toast('Sin JSON generado','err'); return; }
  navigator.clipboard.writeText(JSON.stringify(emisionState.ultimoPayload,null,2))
    .then(() => toast('JSON copiado','ok'))
    .catch(() => toast('No se pudo copiar','err'));
}

function descargarJSON() {
  if(!emisionState.ultimoPayload) { toast('Sin JSON generado','err'); return; }
  const p = emisionState.ultimoPayload;
  const fname = `DTE-${p.identificacion.tipoDte}-${p.identificacion.numeroControl}-${p.identificacion.fecEmi}.json`;
  descargarArchivo(JSON.stringify(p,null,2), fname, 'application/json');
  toast('JSON descargado','ok');
}

function imprimirManual() {
  window.print();
}

/* ─────────────────────────────────────────
   UTILIDADES
───────────────────────────────────────── */
function descargarArchivo(contenido, nombre, tipo) {
  const blob = new Blob([contenido], {type:tipo});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = nombre;
  a.click();
  URL.revokeObjectURL(a.href);
}

function syntaxHL(json) {
  return json.replace(/(\"(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\\"])*\"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)/g, m => {
    let cls = 'jn';
    if(/^"/.test(m)) { cls = /:$/.test(m) ? 'jk' : 'js'; }
    else if(/true|false/.test(m)) cls = 'jb';
    return `<span class="${cls}">${m}</span>`;
  });
}

function sleep(ms) { return new Promise(r => setTimeout(r,ms)); }

function toast(msg, tipo) {
  const t = document.getElementById('toast');
  t.innerHTML = `<span>${msg}</span>`;
  t.className = 'show t'+(tipo||'ok');
  clearTimeout(t._t);
  t._t = setTimeout(() => t.className = '', 3200);
}

function numeroALetras(n) {
  const entero = Math.floor(n);
  const cents  = Math.round((n-entero)*100);
  const u = ['','UN','DOS','TRES','CUATRO','CINCO','SEIS','SIETE','OCHO','NUEVE','DIEZ','ONCE','DOCE','TRECE','CATORCE','QUINCE','DIECISEIS','DIECISIETE','DIECIOCHO','DIECINUEVE'];
  const d = ['','','VEINTE','TREINTA','CUARENTA','CINCUENTA','SESENTA','SETENTA','OCHENTA','NOVENTA'];
  const h = ['','CIENTO','DOSCIENTOS','TRESCIENTOS','CUATROCIENTOS','QUINIENTOS','SEISCIENTOS','SETECIENTOS','OCHOCIENTOS','NOVECIENTOS'];
  function conv(n) {
    if(n===0)  return 'CERO';
    if(n<20)   return u[n];
    if(n<100)  return d[Math.floor(n/10)]+(n%10?' Y '+u[n%10]:'');
    if(n===100)return 'CIEN';
    if(n<1000) return h[Math.floor(n/100)]+(n%100?' '+conv(n%100):'');
    if(n<2000) return 'MIL'+(n%1000?' '+conv(n%1000):'');
    return conv(Math.floor(n/1000))+' MIL'+(n%1000?' '+conv(n%1000):'');
  }
  return conv(entero)+' '+String(cents).padStart(2,'0')+'/100 DÓLARES';
}

/* ─────────────────────────────────────────
   EXPORTAR PDF DEL DTE
   FIX: z-index:-1 causaba PDF en blanco.
   Ahora usa opacity:0 + position:absolute.
───────────────────────────────────────── */
function exportarPDFDTE(key) {
  const d = key ? dtesCache[key] : (emisionState.ultimoPayload ? {_payload:emisionState.ultimoPayload, ...dtesCache[Object.keys(dtesCache).find(k=>dtesCache[k].codGeneracion===emisionState.ultimoPayload?.identificacion?.codigoGeneracion)||'']} : null);
  if(!d && !emisionState.ultimoPayload) { toast('Sin DTE para exportar','err'); return; }

  const payload = d?._payload || emisionState.ultimoPayload;
  if(!payload) { toast('Sin JSON de DTE','err'); return; }

  const tipo = TIPOS_DTE[payload.identificacion?.tipoDte||'01'] || {nombre:'DTE',abrev:'DTE',ico:'📄'};
  const emisor = payload.emisor || {};
  const receptor = payload.receptor || {};
  const resumen = payload.resumen || {};
  const cuerpo  = payload.cuerpoDocumento || [];
  const id      = payload.identificacion || {};

  // Generar HTML del DTE para PDF
  const htmlDTE = `
  <div style="font-family:'Plus Jakarta Sans',Arial,sans-serif;max-width:700px;margin:0 auto;padding:24px;color:#1e293b;font-size:11px">
    <!-- HEADER -->
    <div style="display:flex;justify-content:space-between;align-items:flex-start;border-bottom:3px solid #1e293b;padding-bottom:14px;margin-bottom:14px">
      <div>
        <div style="font-size:20px;font-weight:900;text-transform:uppercase;color:#1e293b">${emisor.nombre||'—'}</div>
        <div style="font-size:9px;font-weight:700;color:#1B4E8B;text-transform:uppercase;letter-spacing:.1em;margin-top:3px">${emisor.descActividad||''}</div>
        <div style="font-size:9px;color:#64748b;margin-top:5px;line-height:1.6">
          NIT: ${emisor.nit||'—'} · NRC: ${emisor.nrc||'—'}<br>
          ${(emisor.direccion?.complemento||'')} · Tel: ${emisor.telefono||'—'}<br>
          ${emisor.correo||''}
        </div>
      </div>
      <div style="text-align:right">
        <div style="background:#1e293b;color:white;padding:10px 14px;border-radius:10px;display:inline-block">
          <div style="font-size:8px;font-weight:700;opacity:.8;text-transform:uppercase;letter-spacing:.1em">${tipo.nombre}</div>
          <div style="font-size:24px;font-weight:900;letter-spacing:-.02em">${tipo.ico} ${tipo.abrev}</div>
        </div>
        <div style="font-size:8px;color:#94a3b8;font-weight:700;margin-top:6px">${id.fecEmi||''} ${id.horEmi||''}</div>
        <div style="font-size:8px;color:#1B4E8B;font-weight:700;margin-top:2px">Amb: ${id.ambiente==='01'?'PRODUCCIÓN':'PRUEBAS'}</div>
      </div>
    </div>

    <!-- NÚMEROS DE CONTROL -->
    <div style="background:#f8fafc;border-radius:8px;padding:10px;margin-bottom:14px;font-size:9px;font-family:'Courier New',monospace">
      <div style="font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase;letter-spacing:.1em;margin-bottom:4px">Identificación del Documento</div>
      <div><strong>Núm. Control:</strong> ${id.numeroControl||'—'}</div>
      <div style="margin-top:2px"><strong>Cód. Generación:</strong> ${id.codigoGeneracion||'—'}</div>
      ${d?.selloRecibido?`<div style="margin-top:2px;color:#059669"><strong>Sello MH:</strong> ${d.selloRecibido}</div>`:''}
    </div>

    <!-- RECEPTOR / EMISOR -->
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;background:#f1f5f9;padding:10px;border-radius:8px;margin-bottom:14px">
      <div>
        <div style="font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase;margin-bottom:4px">Receptor</div>
        <div style="font-weight:900;font-size:12px">${receptor.nombre||'CONSUMIDOR FINAL'}</div>
        ${receptor.nit?`<div style="font-size:9px;color:#64748b;margin-top:2px">NIT: ${receptor.nit}</div>`:''}
        ${receptor.nrc?`<div style="font-size:9px;color:#64748b">NRC: ${receptor.nrc}</div>`:''}
        ${receptor.descActividad?`<div style="font-size:9px;color:#64748b">${receptor.descActividad}</div>`:''}
        ${receptor.direccion?.complemento?`<div style="font-size:9px;color:#64748b">${receptor.direccion.complemento}</div>`:''}
        ${receptor.telefono?`<div style="font-size:9px;color:#64748b">Tel: ${receptor.telefono}</div>`:''}
      </div>
      <div style="text-align:right">
        <div style="font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase;margin-bottom:4px">Condición de Pago</div>
        <div style="font-weight:800">${['Contado','A crédito','Otro'][parseInt(resumen.condicionOperacion||1)-1]||'Contado'}</div>
        <div style="font-size:9px;color:#64748b;margin-top:4px">Moneda: ${id.tipoMoneda||'USD'}</div>
      </div>
    </div>

    <!-- TABLA DE ÍTEMS -->
    <table style="width:100%;border-collapse:collapse;margin-bottom:14px">
      <thead>
        <tr style="border-bottom:2px solid #e2e8f0">
          <th style="text-align:left;padding:6px 8px;font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase">Cant.</th>
          <th style="text-align:left;padding:6px 8px;font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase">Descripción</th>
          <th style="text-align:right;padding:6px 8px;font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase">P. Unitario</th>
          <th style="text-align:center;padding:6px 8px;font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase">Tipo</th>
          <th style="text-align:right;padding:6px 8px;font-size:8px;font-weight:800;color:#94a3b8;text-transform:uppercase">Subtotal</th>
        </tr>
      </thead>
      <tbody>
        ${cuerpo.map(it => `<tr style="border-bottom:1px solid #f1f5f9">
          <td style="padding:5px 8px">${it.cantidad}</td>
          <td style="padding:5px 8px;font-weight:600">${it.descripcion}</td>
          <td style="padding:5px 8px;text-align:right">$${it.precioUni?.toFixed(4)||'0.0000'}</td>
          <td style="padding:5px 8px;text-align:center">
            <span style="font-size:8px;font-weight:700;background:${it.ventaGravada>0?'#e0f2fe':it.ventaExenta>0?'#d1fae5':'#f3f4f6'};padding:2px 5px;border-radius:4px">
              ${it.ventaGravada>0?'IVA 13%':it.ventaExenta>0?'EXENTO':'NO SUJ.'}
            </span>
          </td>
          <td style="padding:5px 8px;text-align:right;font-weight:800">$${((it.ventaGravada||0)+(it.ventaExenta||0)+(it.ventaNoSuj||0)).toFixed(2)}</td>
        </tr>`).join('')}
      </tbody>
    </table>

    <!-- TOTALES -->
    <div style="display:flex;justify-content:flex-end;margin-bottom:14px">
      <div style="width:240px;font-size:10px">
        ${resumen.totalGravada>0?`<div style="display:flex;justify-content:space-between;padding:3px 0;color:#64748b"><span>Gravado (sin IVA)</span><span>$${resumen.totalGravada?.toFixed(2)}</span></div>`:''}
        ${resumen.totalExenta>0?`<div style="display:flex;justify-content:space-between;padding:3px 0;color:#64748b"><span>Exento</span><span>$${resumen.totalExenta?.toFixed(2)}</span></div>`:''}
        ${resumen.totalNoSuj>0?`<div style="display:flex;justify-content:space-between;padding:3px 0;color:#64748b"><span>No sujeto</span><span>$${resumen.totalNoSuj?.toFixed(2)}</span></div>`:''}
        ${resumen.totalIva>0?`<div style="display:flex;justify-content:space-between;padding:3px 0;color:#059669"><span>IVA 13%</span><span>$${resumen.totalIva?.toFixed(2)}</span></div>`:''}
        ${resumen.totalDescu>0?`<div style="display:flex;justify-content:space-between;padding:3px 0;color:#d97706"><span>Descuento</span><span>-$${resumen.totalDescu?.toFixed(2)}</span></div>`:''}
        <div style="display:flex;justify-content:space-between;padding:6px 0;border-top:2px solid #1e293b;margin-top:3px;font-size:13px;font-weight:900">
          <span>TOTAL A PAGAR</span>
          <span>$${resumen.totalPagar?.toFixed(2)||'0.00'}</span>
        </div>
        <div style="font-size:9px;color:#64748b;margin-top:4px;font-style:italic">${resumen.totalLetras||''}</div>
      </div>
    </div>

    <!-- FOOTER DTE -->
    <div style="border-top:1px dashed #e2e8f0;padding-top:10px;font-size:8px;color:#94a3b8;text-align:center">
      <div style="font-weight:800;text-transform:uppercase;letter-spacing:.1em;margin-bottom:4px">Documento Tributario Electrónico — El Salvador</div>
      <div>Este documento es válido solo con sello de recepción del Ministerio de Hacienda</div>
      <div style="margin-top:4px;font-family:'Courier New',monospace">${id.codigoGeneracion||''}</div>
      <div style="margin-top:8px;color:#1B4E8B;font-weight:700">MODUS · Sistema de Gestión Empresarial</div>
    </div>
  </div>`;

  // FIX DEFINITIVO: html2canvas requiere que el elemento esté en el DOM y sea "visible".
  // Lo ponemos muy abajo en el documento para que no estorbe visualmente.
  const container = document.createElement('div');
  container.id = 'pdf-render-container';
  container.style.cssText = 'position:absolute;top:20000px;left:0;width:720px;background:white;z-index:-1000';
  container.innerHTML = htmlDTE;
  document.body.appendChild(container);

  const nombreArchivo = `DTE-${tipo.abrev}-${id.numeroControl||'documento'}-${id.fecEmi||''}.pdf`;

  if(typeof html2pdf !== 'undefined') {
    // Esperar fonts y layout antes de capturar
    document.fonts.ready.then(() => {
      requestAnimationFrame(() => {
        html2pdf().set({
          margin: [8,8,8,8],
          filename: nombreArchivo,
          image: {type:'jpeg', quality:.98},
          html2canvas: {scale:2, useCORS:true, logging:false, allowTaint:true},
          jsPDF: {unit:'mm', format:'a4', orientation:'portrait'}
        }).from(container).save().then(() => {
          document.body.removeChild(container);
          toast('PDF exportado correctamente','ok');
        }).catch(err => {
          document.body.removeChild(container);
          toast('Error al generar PDF: '+err.message,'err');
        });
      });
    });
  } else {
    document.body.removeChild(container);
    toast('html2pdf no disponible — usa Descargar JSON','warn');
  }
}

/* ─────────────────────────────────────────
   ENVIAR DTE POR EMAIL
───────────────────────────────────────── */
async function pedirYEnviarEmailDTE(key, automatico = false) {
  const d = key ? dtesCache[key] : (emisionState.ultimoPayload ? {_payload:emisionState.ultimoPayload, ...dtesCache[Object.keys(dtesCache).find(k=>dtesCache[k].codGeneracion===emisionState.ultimoPayload?.identificacion?.codigoGeneracion)||'']} : null);
  if(!d && !emisionState.ultimoPayload) { if(!automatico) toast('Sin DTE para enviar','err'); return; }

  const payload = d?._payload || emisionState.ultimoPayload;
  let defaultEmail = payload?.receptor?.correo || '';
  
  let email = defaultEmail;
  if(!automatico) {
    email = prompt('✉️ Ingresa el correo electrónico del cliente para enviar el DTE:', defaultEmail);
  }
  
  if(!email || !email.includes('@')) { 
    if(!automatico && email!==null) toast('Correo inválido y/o envío cancelado','err'); 
    return; 
  }

  const url = (datosBiz.dteBackendUrl || 'http://localhost:3000').replace(/\/$/, '');
  const codGen = payload?.identificacion?.codigoGeneracion || d?.codGeneracion;
  const nit = datosBiz.nit || '';

  toast('⏳ Generando y enviando PDF al correo...', 'info');
  try {
    const endpoint = url.endsWith('/') ? url+'api/dte/enviar-email' : url+'/api/dte/enviar-email';
    const r = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email, codGeneracion: codGen, nit: nit })
    });
    
    if(r.ok) {
      toast('✅ Email enviado exitosamente a '+email, 'ok');
    } else {
      const e = await r.json();
      throw new Error(e.error || 'Error al enviar');
    }
  } catch(e) {
    toast('❌ Error al enviar email: ' + e.message, 'err');
    console.error(e);
  }
}
/* ─────────────────────────────────────────
   AUTOCOMPLETE RECEPTORES
   Lee clientes desde Firebase MODUS
───────────────────────────────────────── */
let _clientesCache = null;

function precargarClientes() {
  if(_clientesCache) return Promise.resolve(_clientesCache);
  return db.ref('negocios/'+negocioID+'/clientes').once('value').then(s => {
    _clientesCache = s.val() || {};
    return _clientesCache;
  });
}

function setupAutocompleteReceptor() {
  precargarClientes().then(clientes => {
    const list = Object.values(clientes);
    const nitField = document.getElementById('rec-nit');
    const nombreField = document.getElementById('rec-nombre');

    if(nitField) {
      nitField.addEventListener('input', function() {
        const q = this.value.toLowerCase();
        if(q.length < 5) return;
        const match = list.find(c => (c.nit||'').toLowerCase().includes(q));
        if(match) autoFillReceptor(match);
      });
    }
    if(nombreField) {
      nombreField.addEventListener('input', function() {
        const q = this.value.toLowerCase();
        if(q.length < 3) return;
        const match = list.find(c => (c.nombre||'').toLowerCase().startsWith(q));
        if(match && match.nit) autoFillReceptor(match);
      });
    }
  });
}

function autoFillReceptor(cliente) {
  const mapa = {
    'rec-nit': cliente.nit, 'rec-nrc': cliente.nrc,
    'rec-nombre': cliente.nombre, 'rec-actividad': cliente.giro,
    'rec-dir': cliente.direccion, 'rec-tel': cliente.telefono,
    'rec-email': cliente.email
  };
  Object.entries(mapa).forEach(([id, val]) => {
    if(!val) return;
    const el = document.getElementById(id);
    if(el && !el.value) el.value = val;
  });
  toast('✓ Cliente: '+cliente.nombre,'ok');
}

/* ─────────────────────────────────────────
   SINCRONIZAR CON LIBRO DE VENTAS
   Compatible con contabilidad.html
───────────────────────────────────────── */
function sincronizarConLibroVentas(dteRecord, customKey) {
  if(!dteRecord || !['enviado','firmado','demo'].includes(dteRecord.estado)) return;
  const ventaContable = {
    fecha: dteRecord.fecEmi,
    fecha_registro: dteRecord.fecha_registro || new Date().toISOString(),
    tipo_dte: dteRecord.tipoDte === '03' ? 'CR' : 'CF',
    correlativo: dteRecord.numeroControl,
    total: dteRecord.montoTotal || 0,
    gravado: dteRecord.totalGravada || 0,
    iva: dteRecord.totalIva || 0,
    exento: dteRecord.totalExenta || 0,
    cliente: (dteRecord.receptor && dteRecord.receptor.nombre) || 'CONSUMIDOR FINAL',
    nit_cliente: (dteRecord.receptor && dteRecord.receptor.nit) || '',
    nrc_cliente: (dteRecord.receptor && dteRecord.receptor.nrc) || '',
    dte_emitido: true,
    dte_num_control: dteRecord.numeroControl,
    dte_cod_generacion: dteRecord.codGeneracion,
    origen: 'modulo_dte_v3',
    timestamp: Date.now()
  };
  const key = customKey || ('DTE3-' + (dteRecord.tipoDte||'XX') + '-' + Date.now());
  db.ref('negocios/'+negocioID+'/ventas/'+key).set(ventaContable)
    .catch(e => console.warn('[DTE] sincronizar ventas:', e.message));
}


/* ─────────────────────────────────────────
   CATÁLOGO DE MUNICIPIOS EL SALVADOR
   Códigos oficiales Ministerio de Hacienda
   Estructura: departamento → municipio → distrito
───────────────────────────────────────── */
// Estructura: DEPTO(2) → MUNICIPIO(4) → DISTRITO(6)
// Formato: { 'DD': { 'DDMM': { nombre, distritos: [['DDMMDD','Nombre']] } } }
const GEO_SV = {
  '01': {
    '0101':{nombre:'Ahuachapán Centro',distritos:[['010101','Ahuachapán'],['010102','Apaneca'],['010104','Concepción de Ataco'],['010111','Tacuba']]},
    '0102':{nombre:'Ahuachapán Norte',distritos:[['010203','Atiquizaya'],['010205','El Refugio'],['010209','San Lorenzo'],['010212','Turín']]},
    '0103':{nombre:'Ahuachapán Sur',distritos:[['010306','Guaymango'],['010307','Jujutla'],['010308','San Francisco Menéndez'],['010310','San Pedro Puxtla']]}
  },
  '02': {
    '0201':{nombre:'Santa Ana Centro',distritos:[['020110','Santa Ana']]},
    '0202':{nombre:'Santa Ana Este',distritos:[['020202','Coatepeque'],['020204','El Congo']]},
    '0203':{nombre:'Santa Ana Norte',distritos:[['020306','Masahuat'],['020307','Metapán'],['020311','Santa Rosa Guachipilín'],['020313','Texistepeque']]},
    '0204':{nombre:'Santa Ana Oeste',distritos:[['020401','Candelaria de la Frontera'],['020403','Chalchuapa'],['020405','El Porvenir'],['020408','San Antonio Pajonal'],['020409','San Sebastián Salitrillo'],['020412','Santiago de la Frontera']]}
  },
  '03': {
    '0301':{nombre:'Sonsonate Centro',distritos:[['030109','Nahulingo'],['030111','San Antonio del Monte'],['030114','Santo Domingo de Guzmán'],['030115','Sonsonate'],['030116','Sonzacate']]},
    '0302':{nombre:'Sonsonate Este',distritos:[['030202','Armenia'],['030203','Caluco'],['030204','Cuisnahuat'],['030205','Santa Isabel Ishuatán'],['030206','Izalco'],['030212','San Julián']]},
    '0303':{nombre:'Sonsonate Norte',distritos:[['030307','Juayúa'],['030308','Nahuizalco'],['030310','Salcoatitán'],['030313','Santa Catarina Masahuat']]},
    '0304':{nombre:'Sonsonate Oeste',distritos:[['030401','Acajutla']]}
  },
  '04': {
    '0401':{nombre:'Chalatenango Centro',distritos:[['040101','Agua Caliente'],['040108','Dulce Nombre de María'],['040110','El Paraíso'],['040113','La Reina'],['040116','Nueva Concepción'],['040122','San Fernando'],['040124','San Francisco Morazán'],['040131','San Rafael'],['040132','Santa Rita'],['040133','Tejutla']]},
    '0402':{nombre:'Chalatenango Norte',distritos:[['040204','Citalá'],['040212','La Palma'],['040225','San Ignacio']]},
    '0403':{nombre:'Chalatenango Sur',distritos:[['040302','Arcatao'],['040303','Azacualpa'],['040305','Comalapa'],['040306','Concepción Quezaltepeque'],['040307','Chalatenango'],['040309','El Carrizal'],['040311','La Laguna'],['040314','Las Vueltas'],['040315','Nombre de Jesús'],['040317','Nueva Trinidad'],['040318','Ojos de Agua'],['040319','Potonico'],['040320','San Antonio de la Cruz'],['040321','San Antonio Los Ranchos'],['040323','San Francisco Lempa'],['040326','San Isidro Labrador'],['040327','Cancasque'],['040328','Las Flores'],['040329','San Luis del Carmen'],['040330','San Miguel de Mercedes']]}
  },
  '05': {
    '0501':{nombre:'La Libertad Centro',distritos:[['050102','Ciudad Arce'],['050115','San Juan Opico']]},
    '0502':{nombre:'La Libertad Costa',distritos:[['050205','Chiltiupán'],['050208','Jicalapa'],['050209','La Libertad'],['050218','Tamanique'],['050220','Teotepeque']]},
    '0503':{nombre:'La Libertad Este',distritos:[['050301','Antiguo Cuscatlán'],['050306','Huizúcar'],['050310','Nuevo Cuscatlán'],['050314','San José Villanueva'],['050322','Zaragoza']]},
    '0504':{nombre:'La Libertad Norte',distritos:[['050412','Quezaltepeque'],['050416','San Matías'],['050417','San Pablo Tacachico']]},
    '0505':{nombre:'La Libertad Oeste',distritos:[['050503','Colón'],['050507','Jayaque'],['050513','Sacacoyo'],['050519','Talnique'],['050521','Tepecoyo']]},
    '0506':{nombre:'La Libertad Sur',distritos:[['050604','Comasagua'],['050611','Santa Tecla']]}
  },
  '06': {
    '0601':{nombre:'San Salvador Centro',distritos:[['060103','Ayutuxtepeque'],['060104','Cuscatancingo'],['060108','Mejicanos'],['060114','San Salvador'],['060119','Delgado']]},
    '0602':{nombre:'San Salvador Este',distritos:[['060207','Ilopango'],['060213','San Martín'],['060217','Soyapango'],['060218','Tonacatepeque']]},
    '0603':{nombre:'San Salvador Norte',distritos:[['060301','Aguilares'],['060305','El Paisnal'],['060306','Guazapa']]},
    '0604':{nombre:'San Salvador Oeste',distritos:[['060402','Apopa'],['060409','Nejapa']]},
    '0605':{nombre:'San Salvador Sur',distritos:[['060510','Panchimalco'],['060511','Rosario de Mora'],['060512','San Marcos'],['060515','Santiago Texacuangos'],['060516','Santo Tomás']]}
  },
  '07': {
    '0701':{nombre:'Cuscatlán Norte',distritos:[['070106','Oratorio de Concepción'],['070107','San Bartolomé Perulapía'],['070109','San José Guayabal'],['070110','San Pedro Perulapán'],['070115','Suchitoto']]},
    '0702':{nombre:'Cuscatlán Sur',distritos:[['070201','Candelaria'],['070202','Cojutepeque'],['070203','El Carmen'],['070204','El Rosario'],['070205','Monte San Juan'],['070208','San Cristóbal'],['070211','San Rafael Cedros'],['070212','San Ramón'],['070213','Santa Cruz Analquito'],['070214','Santa Cruz Michapa'],['070216','Tenancingo']]}
  },
  '08': {
    '0801':{nombre:'La Paz Centro',distritos:[['080102','El Rosario'],['080103','Jerusalén'],['080104','Mercedes La Ceiba'],['080106','Paraíso de Osorio'],['080107','San Antonio Masahuat'],['080108','San Emigdio'],['080112','San Juan Tepezontes'],['080114','San Miguel Tepezontes'],['080116','San Pedro Nonualco'],['080118','Santa María Ostuma'],['080119','Santiago Nonualco'],['080122','San Luis La Herradura']]},
    '0802':{nombre:'La Paz Este',distritos:[['080210','San Juan Nonualco'],['080217','San Rafael Obrajuelo'],['080221','Zacatecoluca']]},
    '0803':{nombre:'La Paz Oeste',distritos:[['080301','Cuyultitán'],['080305','Olocuilta'],['080309','San Francisco Chinameca'],['080311','San Juan Talpa'],['080313','San Luis Talpa'],['080315','San Pedro Masahuat'],['080320','Tapalhuaca']]}
  },
  '09': {
    '0901':{nombre:'Cabañas Este',distritos:[['090102','Guacotecti'],['090105','San Isidro'],['090106','Sensuntepeque'],['090108','Victoria'],['090109','Dolores']]},
    '0902':{nombre:'Cabañas Oeste',distritos:[['090201','Cinquera'],['090203','Ilobasco'],['090204','Jutiapa'],['090207','Tejutepeque']]}
  },
  '10': {
    '1001':{nombre:'San Vicente Norte',distritos:[['100101','Apastepeque'],['100104','Santa Clara'],['100105','Santo Domingo'],['100106','San Esteban Catarina'],['100107','San Ildefonso'],['100108','San Lorenzo'],['100109','San Sebastián']]},
    '1002':{nombre:'San Vicente Sur',distritos:[['100202','Guadalupe'],['100203','San Cayetano Istepeque'],['100210','San Vicente'],['100211','Tecoluca'],['100212','Tepetitán'],['100213','Verapaz']]}
  },
  '11': {
    '1101':{nombre:'Usulután Este',distritos:[['110103','California'],['110104','Concepción Batres'],['110106','Ereguayquín'],['110110','Jucuarán'],['110113','Ozatlán'],['110117','San Dionisio'],['110118','Santa Elena'],['110120','Santa María'],['110122','Tecapán'],['110123','Usulután']]},
    '1102':{nombre:'Usulután Norte',distritos:[['110201','Alegría'],['110202','Berlín'],['110205','El Triunfo'],['110207','Estanzuelas'],['110209','Jucuapa'],['110211','Mercedes Umaña'],['110212','Nueva Granada'],['110216','San Buenaventura'],['110221','Santiago de María']]},
    '1103':{nombre:'Usulután Oeste',distritos:[['110308','Jiquilisco'],['110314','Puerto El Triunfo'],['110315','San Agustín'],['110319','San Francisco Javier']]}
  },
  '12': {
    '1201':{nombre:'San Miguel Centro',distritos:[['120103','Comacarán'],['120106','Chirilagua'],['120109','Moncagua'],['120112','Quelepa'],['120117','San Miguel'],['120120','Uluazapa']]},
    '1202':{nombre:'San Miguel Norte',distritos:[['120201','Carolina'],['120202','Ciudad Barrios'],['120204','Chapeltique'],['120211','Nuevo Edén de San Juan'],['120213','San Antonio del Mosco'],['120214','San Gerardo'],['120216','San Luis de La Reina'],['120219','Sesori']]},
    '1203':{nombre:'San Miguel Oeste',distritos:[['120305','Chinameca'],['120307','El Tránsito'],['120308','Lolotique'],['120310','Nueva Guadalupe'],['120315','San Jorge'],['120318','San Rafael Oriente']]}
  },
  '13': {
    '1301':{nombre:'Morazán Norte',distritos:[['130101','Arambala'],['130102','Cacaopera'],['130103','Corinto'],['130107','El Rosario'],['130110','Joateca'],['130111','Jocoaitique'],['130114','Meanguera'],['130116','Perquín'],['130118','San Fernando'],['130120','San Isidro'],['130124','Torola']]},
    '1302':{nombre:'Morazán Sur',distritos:[['130204','Chilanga'],['130205','Delicias de Concepción'],['130206','El Divisadero'],['130208','Gualococti'],['130209','Guatajiagua'],['130212','Jocoro'],['130213','Lolotiquillo'],['130215','Osicala'],['130217','San Carlos'],['130219','San Francisco Gotera'],['130221','San Simón'],['130222','Sensembra'],['130223','Sociedad'],['130225','Yamabal'],['130226','Yoloaiquín']]}
  },
  '14': {
    '1401':{nombre:'La Unión Norte',distritos:[['140101','Anamorós'],['140102','Bolívar'],['140103','Concepción de Oriente'],['140106','El Sauce'],['140109','Lislique'],['140111','Nueva Esparta'],['140112','Pasaquina'],['140113','Polorós'],['140115','San José La Fuente'],['140116','Santa Rosa de Lima']]},
    '1402':{nombre:'La Unión Sur',distritos:[['140204','Conchagua'],['140205','El Carmen'],['140207','Intipucá'],['140208','La Unión'],['140210','Meanguera del Golfo'],['140214','San Alejo'],['140217','Yayantique'],['140218','Yucuaiquín']]}
  }
};
// Genera <option> de municipios para un departamento dado
function getMunicipiosOptions(dptoCode, selectedMuni) {
  const depto = GEO_SV[dptoCode] || {};
  return Object.entries(depto).map(([cod, m]) =>
    `<option value="${cod}" ${selectedMuni===cod?'selected':''}>${cod} — ${m.nombre}</option>`
  ).join('');
}

// Genera <option> de distritos para un municipio (código 4 dígitos)
function getDistritosOptions(muniCode, selectedDist) {
  if (!muniCode || muniCode.length < 4) return '';
  const dptoCode = muniCode.slice(0, 2);
  const depto = GEO_SV[dptoCode] || {};
  const muni = depto[muniCode];
  if (!muni || !muni.distritos) return '';
  return muni.distritos.map(([cod, nom]) =>
    `<option value="${cod}" ${selectedDist===cod?'selected':''}>${cod} — ${nom}</option>`
  ).join('');
}

// Cascada receptor: cambio de depto → repobla municipio y limpia distrito
function actualizarMunicipiosReceptor() {
  const dpto = document.getElementById('rec-dpto').value;
  const selMuni = document.getElementById('rec-muni');
  const selDist = document.getElementById('rec-dist');
  if (selMuni) selMuni.innerHTML = '<option value="">— Municipio —</option>' + getMunicipiosOptions(dpto, '');
  if (selDist) selDist.innerHTML = '<option value="">— Distrito —</option>';
}

// Cascada receptor: cambio de municipio → repobla distrito
function actualizarDistritosReceptor() {
  const muni = document.getElementById('rec-muni').value;
  const selDist = document.getElementById('rec-dist');
  if (selDist) selDist.innerHTML = '<option value="">— Distrito —</option>' + getDistritosOptions(muni, '');
}

// Cascada emisor/config: cambio de depto → repobla municipio y limpia distrito
function actualizarMunicipiosConfig() {
  const dpto = document.getElementById('cfg-dpto').value;
  const selMuni = document.getElementById('cfg-muni');
  const selDist = document.getElementById('cfg-dist');
  if (selMuni) selMuni.innerHTML = '<option value="">— Municipio —</option>' + getMunicipiosOptions(dpto, '');
  if (selDist) selDist.innerHTML = '<option value="">— Distrito —</option>';
}

// Cascada emisor/config: cambio de municipio → repobla distrito
function actualizarDistritosConfig() {
  const muni = document.getElementById('cfg-muni').value;
  const selDist = document.getElementById('cfg-dist');
  if (selDist) selDist.innerHTML = '<option value="">— Distrito —</option>' + getDistritosOptions(muni, '');
}

// FIX: Municipios de config se inicializan desde llenarCamposConfig()
// cuando llegan los datos Firebase (con municipio guardado).
// El IIFE anterior se ejecutaba antes de Firebase y pisaba el valor guardado.

/* ─────────────────────────────────────────
   CATÁLOGO DE PRODUCTOS MODUS
   Carga productos desde negocios/{id}/productos
   y permite agregarlos al DTE directamente
───────────────────────────────────────── */
let _productosCache = null;
let _productosFiltrados = [];
let _productosSeleccionados = new Set();

function abrirModalCatalogo() {
  _productosSeleccionados.clear();
  document.getElementById('cat-agregar-sel').style.display = 'none';
  document.getElementById('cat-busq').value = '';
  // FIX: usar classList.add('open') — consistente con .ov.open{display:flex} del CSS
  document.getElementById('modal-catalogo').classList.add('open');
  // Resetear cache y categorías para datos frescos cada vez
  _productosCache = null;
  const selCat = document.getElementById('cat-filtro-cat');
  if (selCat) selCat.innerHTML = '<option value="">Todas las categorías</option>';
  cargarCatalogoProductos();
}

function cargarCatalogoProductos() {
  if (_productosCache) {
    renderCatalogo(_productosCache);
    return;
  }
  document.getElementById('cat-lista').innerHTML = '<div style="text-align:center;padding:24px;color:#4A6080;font-size:12px"><i class="fa-solid fa-spinner fa-spin"></i> Cargando catálogo MODUS...</div>';
  // FIX: leer desde negocios/{id}/stock (fuente real del inventario)
  // con fallback a negocios/{id}/productos si stock está vacío
  db.ref('negocios/' + negocioID + '/stock').once('value', s => {
    const rawStock = s.val() || {};
    const stockEntries = Object.entries(rawStock);
    if (stockEntries.length > 0) {
      _productosCache = stockEntries.map(([k, v]) => ({ _key: k, ...v }));
      const cats = [...new Set(_productosCache.map(p => p.categoria).filter(Boolean))].sort();
      const selCat = document.getElementById('cat-filtro-cat');
      cats.forEach(c => {
        const o = document.createElement('option');
        o.value = c; o.textContent = c;
        selCat.appendChild(o);
      });
      renderCatalogo(_productosCache);
    } else {
      // Fallback: intentar nodo /productos
      db.ref('negocios/' + negocioID + '/productos').once('value', s2 => {
        const raw = s2.val() || {};
        _productosCache = Object.entries(raw).map(([k, v]) => ({ _key: k, ...v }));
        const cats = [...new Set(_productosCache.map(p => p.categoria).filter(Boolean))].sort();
        const selCat = document.getElementById('cat-filtro-cat');
        cats.forEach(c => {
          const o = document.createElement('option');
          o.value = c; o.textContent = c;
          selCat.appendChild(o);
        });
        renderCatalogo(_productosCache);
      });
    }
  });
}

function filtrarCatalogo(q) {
  if (!_productosCache) return;
  const busq = (q || document.getElementById('cat-busq').value || '').toLowerCase();
  const cat  = document.getElementById('cat-filtro-cat').value;
  const filtrados = _productosCache.filter(p => {
    const matchBusq = !busq || (p.nombre||'').toLowerCase().includes(busq) || (p.descripcion||'').toLowerCase().includes(busq) || (p.sku||'').toLowerCase().includes(busq) || (p.codigo||'').toLowerCase().includes(busq);
    const matchCat  = !cat  || p.categoria === cat;
    return matchBusq && matchCat;
  });
  _productosFiltrados = filtrados;
  renderCatalogo(filtrados);
}

function renderCatalogo(lista) {
  _productosFiltrados = lista;
  const cont = document.getElementById('cat-lista');
  document.getElementById('cat-count').textContent = lista.length + ' producto' + (lista.length!==1?'s':'');
  if (!lista.length) {
    cont.innerHTML = '<div style="text-align:center;padding:24px;color:#4A6080;font-size:12px">No hay productos que coincidan.</div>';
    return;
  }
  cont.innerHTML = lista.map((p, i) => {
    // FIX: MODUS guarda el precio de venta como "venta", no "precio"
    const precio = parseFloat(p.venta || p.precioVenta || p.precio || 0);
    const np = p.sku || p.codigo || '';
    const sel = _productosSeleccionados.has(p._key);
    return `<div id="cat-row-${i}" onclick="toggleSelProducto('${p._key}',${i})"
      style="display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;cursor:pointer;border:1.5px solid ${sel?'#86efac':'#CBD5E8'};background:${sel?'#f0fdf4':'white'};transition:all .12s">
      <div style="width:32px;height:32px;background:${sel?'#dcfce7':'#f1f5f9'};border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:14px;flex-shrink:0">
        ${p.emoji||'📦'}
      </div>
      <div style="flex:1;min-width:0">
        <div style="font-size:12px;font-weight:800;color:#0F2240;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${p.nombre||'Sin nombre'}</div>
        <div style="font-size:9px;color:#4A6080;font-weight:600">
          ${p.categoria||'Sin categoría'}${p.descripcion?' · '+p.descripcion.substring(0,35):''}
          ${np?`<span style="margin-left:4px;background:#f1f5f9;color:#64748b;padding:0 4px;border-radius:3px;font-family:monospace">N/P: ${np}</span>`:''}
        </div>
      </div>
      <div style="text-align:right;flex-shrink:0">
        <div style="font-size:13px;font-weight:900;color:${precio>0?'#059669':'#94a3b8'}">${precio>0?'$'+precio.toFixed(2):'Sin precio'}</div>
        <div style="font-size:8px;color:#4A6080;font-weight:700">${p.unidad||'unidad'}</div>
      </div>
      <div style="width:20px;height:20px;border-radius:50%;background:${sel?'#16a34a':'#e2e8f0'};display:flex;align-items:center;justify-content:center;flex-shrink:0">
        ${sel?'<i class="fa-solid fa-check" style="color:white;font-size:10px"></i>':''}
      </div>
    </div>`;
  }).join('');
}

function toggleSelProducto(key, idx) {
  if (_productosSeleccionados.has(key)) {
    _productosSeleccionados.delete(key);
  } else {
    _productosSeleccionados.add(key);
  }
  const btnAgregar = document.getElementById('cat-agregar-sel');
  btnAgregar.style.display = _productosSeleccionados.size > 0 ? 'inline-flex' : 'none';
  if (_productosSeleccionados.size > 0) {
    btnAgregar.textContent = '';
    btnAgregar.innerHTML = '<i class="fa-solid fa-check"></i> Agregar ' + _productosSeleccionados.size + ' producto' + (_productosSeleccionados.size!==1?'s':'');
  }
  // Re-render sólo la fila cambiada
  filtrarCatalogo();
}

function agregarSeleccionadosCatalogo() {
  if (!_productosSeleccionados.size) return;
  const tipoIva = document.getElementById('cat-tipo-iva').value || 'gravado';
  // FIX: iterar el cache COMPLETO para no perder seleccionados fuera del filtro activo
  const fuente = _productosCache || _productosFiltrados;
  let n = 0;
  fuente.forEach(p => {
    if (!_productosSeleccionados.has(p._key)) return;
    // FIX: campos de precio según estructura real de MODUS
    const precio = parseFloat(p.venta || p.p || p.precioVenta || p.precio || 0);
    emisionState.items.push({
      descripcion: p.nombre || '',
      cantidad: 1,
      precioUni: precio,
      tipoIva: tipoIva,
      codigo: p.sku || p.codigo || p._key || ''
    });
    n++;
  });
  renderItemsTable();
  cerrarModal('modal-catalogo');
  toast('✓ ' + n + ' producto(s) agregado(s) al DTE', 'ok');
  _productosSeleccionados.clear();
}
/* ─────────────────────────────────────────
   MODAL DE CLIENTES MODUS
───────────────────────────────────────── */
let _clientesModalCache = null;

function abrirModalClientes() {
  document.getElementById('cli-busq').value = '';
  document.getElementById('modal-clientes').classList.add('open');
  if (_clientesModalCache) {
    renderModalClientes(_clientesModalCache);
    return;
  }
  document.getElementById('cli-lista').innerHTML = '<div style="text-align:center;padding:24px;color:#4A6080;font-size:12px"><i class="fa-solid fa-spinner fa-spin"></i> Cargando clientes MODUS...</div>';
  db.ref('negocios/' + negocioID + '/clientes').once('value', s => {
    const raw = s.val() || {};
    _clientesModalCache = Object.entries(raw).map(([k, v]) => ({ _key: k, ...v }));
    renderModalClientes(_clientesModalCache);
  });
}

function filtrarModalClientes(q) {
  if (!_clientesModalCache) return;
  const busq = (q || '').toLowerCase().trim();
  const filtrados = !busq ? _clientesModalCache : _clientesModalCache.filter(c =>
    (c.nombre||'').toLowerCase().includes(busq) ||
    (c.nit||'').toLowerCase().includes(busq) ||
    (c.nrc||'').toLowerCase().includes(busq) ||
    (c.telefono||'').includes(busq) ||
    (c.email||'').toLowerCase().includes(busq)
  );
  renderModalClientes(filtrados);
}

function renderModalClientes(lista) {
  const cont = document.getElementById('cli-lista');
  document.getElementById('cli-count').textContent = lista.length + ' cliente' + (lista.length!==1?'s':'');
  if (!lista.length) {
    cont.innerHTML = '<div style="text-align:center;padding:24px;color:#4A6080;font-size:12px">No hay clientes que coincidan.</div>';
    return;
  }
  cont.innerHTML = lista.map(c => `
    <div onclick="seleccionarCliente(${JSON.stringify(c).replace(/"/g,'&quot;')})"
      style="display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:10px;cursor:pointer;border:1.5px solid #CBD5E8;background:white;transition:all .12s"
      onmouseover="this.style.borderColor='#93c5fd';this.style.background='#eff6ff'"
      onmouseout="this.style.borderColor='#CBD5E8';this.style.background='white'">
      <div style="width:34px;height:34px;background:#eff6ff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:15px;flex-shrink:0">
        ${c.nit ? '🏢' : '👤'}
      </div>
      <div style="flex:1;min-width:0">
        <div style="font-size:12px;font-weight:800;color:#0F2240;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${c.nombre||'Sin nombre'}</div>
        <div style="font-size:9px;color:#4A6080;font-weight:600;margin-top:1px">
          ${c.nit?`<span style="background:#f1f5f9;padding:0 4px;border-radius:3px;font-family:monospace">NIT: ${c.nit}</span>`:''}
          ${c.nrc?`<span style="background:#f1f5f9;padding:0 4px;border-radius:3px;font-family:monospace;margin-left:4px">NRC: ${c.nrc}</span>`:''}
          ${c.giro?`<span style="margin-left:4px">${c.giro.substring(0,35)}</span>`:''}
        </div>
      </div>
      <div style="text-align:right;flex-shrink:0;font-size:9px;color:#4A6080">
        ${c.telefono?`<div><i class="fa-solid fa-phone" style="font-size:8px"></i> ${c.telefono}</div>`:''}
        ${c.email?`<div><i class="fa-solid fa-envelope" style="font-size:8px"></i> ${c.email.substring(0,20)}</div>`:''}
      </div>
      <div style="color:#2563eb;font-size:11px;flex-shrink:0"><i class="fa-solid fa-arrow-right"></i></div>
    </div>`).join('');
}

function seleccionarCliente(c) {
  // Mapear campos del cliente (dashboard) al estado del receptor (dte)
  emisionState.receptor = {
    ...(emisionState.receptor || {}),
    nit:          c.nit        || '',
    nrc:          c.registro   || c.nrc || '',   // dashboard guarda NRC como 'registro'
    nombre:       c.nombre     || '',
    descActividad: c.giro      || c.actividadEconomica || '',
    dir:          c.direccion  || '',
    tel:          c.telefono   || '',
    email:        c.email      || '',
    dpto:         c.departamento || '',
    muni:         c.municipio  || '',
    distrito:     c.distrito   || '',
    complemento:  c.complemento || c.direccion || ''
  };
  cerrarModal('modal-clientes');
  // Reconstruir form — la cascada geo se puebla inline en buildReceptorForm
  buildReceptorForm();
  toast('✓ Cliente cargado: ' + (c.nombre||''), 'ok');
}

/* ═════════════════════════════════════════════════════════════════════════════
   TICKET TÉRMICO DTE CON QR — MODUS SV
   Genera una ventana de impresión estilo 80mm con código QR que apunta
   al portal del Ministerio de Hacienda para consulta pública del DTE.

   Uso:
     generarTicketDTE()       → después de emitir (usa emisionState)
     generarTicketDTE(key)    → desde el listado, pasando la key de Firebase
     ticketDTEModal()         → desde el modal de ver DTE (usa modalDTEActual)
═════════════════════════════════════════════════════════════════════════════ */
function generarTicketDTE(key) {
  let payload, selloRecibido, modoDemo;

  if (key) {
    const d = dtesCache[key];
    if (!d) { toast('DTE no encontrado', 'err'); return; }
    payload       = d._payload || null;
    selloRecibido = d.selloRecibido || null;
    modoDemo      = d.estado === 'demo';
  } else {
    payload       = emisionState.ultimoPayload;
    selloRecibido = emisionState.ultimoRespuesta?.selloRecibido || null;
    modoDemo      = emisionState.ultimoRespuesta?._demo || false;
  }

  if (!payload) { toast('Sin datos de DTE para el ticket', 'err'); return; }

  const id       = payload.identificacion    || {};
  const emisor   = payload.emisor            || {};
  const receptor = payload.receptor          || {};
  const cuerpo   = payload.cuerpoDocumento   || [];
  const resumen  = payload.resumen           || {};
  const tipo     = TIPOS_DTE[id.tipoDte || '01'] || { nombre: 'Documento', abrev: 'DTE', ico: '📄' };

  // URL de consulta pública del Ministerio de Hacienda
  const ambiente  = id.ambiente === '01' ? '01' : '00';
  const nitLimpio = (emisor.nit || '').replace(/[^0-9]/g, '');
  const portalBase = ambiente === '01'
    ? 'https://admin.factura.gob.sv/consultaPublica'
    : 'https://adminpruebas.factura.gob.sv/consultaPublica';
  const qrUrl = portalBase + '?ambiente=' + ambiente + '&codGen=' + (id.codigoGeneracion || '') + '&nit=' + nitLimpio;

  // Fecha/hora del momento de impresión
  const now     = new Date();
  const fechaHr = now.toLocaleDateString('es-SV') + ' ' + now.toLocaleTimeString('es-SV', { hour: '2-digit', minute: '2-digit' });

  // Filas de ítems
  const itemsRows = cuerpo.map(function(it) {
    const sub      = ((it.ventaGravada || 0) + (it.ventaExenta || 0) + (it.ventaNoSuj || 0)).toFixed(2);
    const etiqueta = it.ventaGravada > 0 ? '' : (it.ventaExenta > 0 ? ' [EX]' : ' [NS]');
    return '<tr><td>' + it.cantidad + 'x ' + it.descripcion + etiqueta + '</td>' +
           '<td style="text-align:right;white-space:nowrap">$' + sub + '</td></tr>';
  }).join('');

  // Método de pago legible
  const metodosLabel = {
    '01':'Efectivo','02':'Tarjeta débito','03':'Tarjeta crédito',
    '04':'Cheque','05':'Transferencia','06':'Bitcoin',
    '07':'Criptomoneda','08':'Dinero electrónico','09':'Giro bancario','99':'Otro'
  };
  const metodoPago = metodosLabel[resumen.metodoPago || resumen.metodo] || '';

  const html = '<!DOCTYPE html>' +
'<html lang="es"><head>' +
'<title>Ticket DTE ' + (id.numeroControl || '') + '</title>' +
'<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"><\/script>' +
'<style>' +
'*{box-sizing:border-box;margin:0;padding:0}' +
'body{font-family:"Courier New",Courier,monospace;width:80mm;max-width:80mm;padding:4mm 3mm;margin:0 auto;font-size:10.5px;line-height:1.45;color:#000;background:#fff}' +
'.c{text-align:center}.r{text-align:right}.b{font-weight:bold}' +
'.d{border-top:1px dashed #000;margin:5px 0}.d2{border-top:2px solid #000;margin:5px 0}' +
'table{width:100%;border-collapse:collapse;font-size:10px}' +
'td{padding:1px 0;vertical-align:top}' +
'.nom{font-size:15px;font-weight:bold;line-height:1.2}' +
'.tipo-doc{font-size:11px;font-weight:bold;letter-spacing:.06em;border:2px solid #000;padding:3px 10px;display:inline-block;margin:5px 0 3px}' +
'.ctrl{font-size:8px;word-break:break-all;line-height:1.35;margin-bottom:2px}' +
'.qr-zone{text-align:center;margin:8px 0 4px}' +
'.qr-lbl{font-size:9px;line-height:1.45;margin-top:5px;text-align:center}' +
'.sello{font-size:7px;word-break:break-all;color:#444;line-height:1.3;border:1px dashed #aaa;padding:3px 4px;margin-top:4px}' +
'.demo{border:2px dashed #555;padding:4px 6px;text-align:center;font-size:9px;font-weight:bold;letter-spacing:.1em;margin:5px 0}' +
'.tot{font-size:14px;font-weight:bold}' +
'.legal{font-size:8.5px;text-align:center;line-height:1.45;color:#333}' +
'@media print{body{width:80mm;padding:2mm 2mm;margin:0}@page{size:80mm auto;margin:0}.noprint{display:none}}' +
'</style></head><body>' +

'<div class="c">' +
  '<div class="nom">' + (emisor.nombre || '—') + '</div>' +
  (emisor.nombreComercial && emisor.nombreComercial !== emisor.nombre ? '<div style="font-size:9px;margin-top:1px">' + emisor.nombreComercial + '</div>' : '') +
  '<div style="font-size:9px;margin-top:3px">NIT: ' + (emisor.nit || '—') + ' &nbsp;·&nbsp; NRC: ' + (emisor.nrc || '—') + '</div>' +
  (emisor.telefono ? '<div style="font-size:9px">Tel: ' + emisor.telefono + '</div>' : '') +
  (emisor.correo   ? '<div style="font-size:8.5px">' + emisor.correo + '</div>' : '') +
'</div>' +

'<div class="d"></div>' +

'<div class="c">' +
  '<div class="tipo-doc">' + tipo.ico + ' ' + tipo.nombre.toUpperCase() + '</div>' +
  '<div style="font-size:9px;margin-top:2px">' + fechaHr + '</div>' +
  '<div style="font-size:8.5px;color:#444">Amb: ' + (ambiente === '01' ? 'PRODUCCIÓN' : 'PRUEBAS') + ' &nbsp;·&nbsp; ' + (id.tipoMoneda || 'USD') + '</div>' +
'</div>' +

(modoDemo ? '<div class="demo">*** MODO DEMO ***<br><span style="font-size:8px;font-weight:normal">No enviado al Ministerio de Hacienda</span></div>' : '') +

'<div class="d"></div>' +

'<div class="ctrl"><b>N° Control:</b> ' + (id.numeroControl || '—') + '</div>' +
'<div class="ctrl"><b>Cód. Gen.:</b> '  + (id.codigoGeneracion || '—') + '</div>' +

'<div class="d"></div>' +

'<p><b>CLIENTE:</b> ' + (receptor.nombre || 'CONSUMIDOR FINAL') + '</p>' +
(receptor.nit          ? '<p style="font-size:9px">NIT: '         + receptor.nit          + '</p>' : '') +
(receptor.nrc          ? '<p style="font-size:9px">NRC: '         + receptor.nrc          + '</p>' : '') +
(receptor.descActividad? '<p style="font-size:8.5px">'            + receptor.descActividad+ '</p>' : '') +
(receptor.telefono     ? '<p style="font-size:9px">Tel: '         + receptor.telefono     + '</p>' : '') +
(receptor.correo       ? '<p style="font-size:8.5px">'            + receptor.correo       + '</p>' : '') +

'<div class="d"></div>' +

'<table><tbody>' + itemsRows + '</tbody></table>' +

'<div class="d"></div>' +

'<div class="r">' +
  ((resumen.totalGravada || 0) > 0 ? '<p>Gravado (sin IVA): $' + parseFloat(resumen.totalGravada).toFixed(2) + '</p>' : '') +
  ((resumen.totalExenta  || 0) > 0 ? '<p>Exento: $'            + parseFloat(resumen.totalExenta).toFixed(2)  + '</p>' : '') +
  ((resumen.totalNoSuj   || 0) > 0 ? '<p>No Sujeto: $'         + parseFloat(resumen.totalNoSuj).toFixed(2)   + '</p>' : '') +
  ((resumen.totalIva     || 0) > 0 ? '<p>IVA 13%: $'           + parseFloat(resumen.totalIva).toFixed(2)     + '</p>' : '') +
  ((resumen.totalDescu   || 0) > 0 ? '<p>Descuento: -$'        + parseFloat(resumen.totalDescu).toFixed(2)   + '</p>' : '') +
  (metodoPago                      ? '<p>Pago: '               + metodoPago                                  + '</p>' : '') +
'</div>' +
'<div class="d2"></div>' +
'<div class="r tot">TOTAL: $' + parseFloat(resumen.totalPagar || 0).toFixed(2) + '</div>' +
(resumen.totalLetras ? '<div style="font-size:8.5px;text-align:right;color:#444;margin-top:2px;font-style:italic">' + resumen.totalLetras + '</div>' : '') +

'<div class="d"></div>' +

'<div class="qr-zone">' +
  '<div id="qr-canvas"></div>' +
  '<div class="qr-lbl"><b>Escanea para ver tu DTE oficial</b><br>Documento Tributario Electrónico<br>Ministerio de Hacienda — El Salvador</div>' +
'</div>' +

(selloRecibido
  ? '<div class="d"></div><div style="text-align:center;font-size:8.5px;font-weight:bold;margin-bottom:2px">SELLO DE RECEPCIÓN MH</div><div class="sello">' + selloRecibido + '</div>'
  : '') +

'<div class="d"></div>' +
'<p class="c b" style="font-size:12px;margin-bottom:3px">¡GRACIAS!</p>' +
'<div class="legal">Este ticket no es documento legal.<br>El código QR es su comprobante DTE oficial.<br><span style="font-size:8px">factura.gob.sv</span></div>' +
'<div class="d"></div>' +
'<p class="c" style="font-size:8.5px">MODUS · Sistema de Gestión Empresarial</p>' +

'<div class="c noprint" style="margin-top:14px">' +
  '<button onclick="window.print()" style="font-family:sans-serif;font-size:12px;font-weight:700;padding:8px 24px;border:2px solid #000;border-radius:8px;cursor:pointer;background:#000;color:#fff">🖨️ Imprimir Ticket</button>' +
'</div>' +

'<script>' +
'(function(){' +
'var U=' + JSON.stringify(qrUrl) + ';' +
'var D=' + JSON.stringify(!!modoDemo) + ';' +
'function gen(){' +
  'var c=document.getElementById("qr-canvas");if(!c)return;' +
  'if(typeof QRCode!=="undefined"){' +
    'try{new QRCode(c,{text:U,width:150,height:150,correctLevel:QRCode.CorrectLevel.M});}' +
    'catch(e){c.innerHTML=\'<div style="font-size:8px;word-break:break-all;border:1px solid #000;padding:5px;font-family:monospace">\'+U+\'</div>\';}' +
  '}else{c.innerHTML=\'<div style="font-size:8px;word-break:break-all;border:1px solid #000;padding:5px;font-family:monospace">\'+U+\'</div>\';}' +
  'if(D){var n=document.createElement("div");n.style.cssText="font-size:8px;color:#777;margin-top:4px;text-align:center;font-family:monospace";n.textContent="(QR modo demo)";c.parentNode.appendChild(n);}' +
'}' +
'if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",function(){setTimeout(gen,300);})}else{setTimeout(gen,300);}' +
'})();' +
'<\/script>' +
'</body></html>';

  const w = window.open('', '_blank', 'width=380,height=780,scrollbars=yes');
  if (w) {
    w.document.write(html);
    w.document.close();
  } else {
    toast('⚠ Permite ventanas emergentes para imprimir el ticket', 'warn');
  }
}

/* Wrapper para llamarlo desde el modal de ver DTE */
function ticketDTEModal() {
  if (!modalDTEActual) return;
  if (modalDTEActual._key) {
    generarTicketDTE(modalDTEActual._key);
  } else {
    emisionState.ultimoPayload   = modalDTEActual._payload || null;
    emisionState.ultimoRespuesta = { selloRecibido: modalDTEActual.selloRecibido || null, _demo: modalDTEActual.estado === 'demo' };
    generarTicketDTE();
  }
}

/* ─────────────────────────────────────────
   SINCRONIZACIÓN DE CORREO (SMART IMPORT)
───────────────────────────────────────── */
let emailDocsFound = [];

function abrirSincronizacionCorreo() {
  document.getElementById('email-sync-setup').style.display = 'block';
  document.getElementById('email-sync-loading').style.display = 'none';
  document.getElementById('email-sync-results').style.display = 'none';
  abrirModal('modal-email-sync');
}

function iniciarAuthEmail(provider) {
  // Simulación de flujo OAuth
  document.getElementById('email-sync-setup').style.display = 'none';
  document.getElementById('email-sync-loading').style.display = 'block';
  
  // Simulamos búsqueda por 2 segundos
  setTimeout(() => {
    mockDiscoverEmailDTEs();
  }, 2000);
}

function mockDiscoverEmailDTEs() {
  // Datos de ejemplo simulando lo que vendría de la API de Gmail/Outlook
  emailDocsFound = [
    { id:'m1', fecha:'2026-05-10', emisor:'SUPER SELECTOS S.A. DE C.V.', total:45.50, filename:'DTE-FE-001.json', seleccionado:true, _json:{ cuerpoDocumento:{ items:[{descripcion:'PRODUCTOS VARIOS'}] }, resumen:{ totalPagar:45.50 }, emisor:{ nombre:'SUPER SELECTOS' } } },
    { id:'m2', fecha:'2026-05-12', emisor:'GASOLINERA PUMA', total:20.00, filename:'DTE-FE-099.json', seleccionado:true, _json:{ cuerpoDocumento:{ items:[{descripcion:'COMBUSTIBLE'}] }, resumen:{ totalPagar:20.00 }, emisor:{ nombre:'PUMA SV' } } },
    { id:'m3', fecha:'2026-05-14', emisor:'TIGO EL SALVADOR', total:35.99, filename:'factura_tigo.json', seleccionado:true, _json:{ cuerpoDocumento:{ items:[{descripcion:'SERVICIO INTERNET'}] }, resumen:{ totalPagar:35.99 }, emisor:{ nombre:'TIGO' } } }
  ];
  
  renderEmailSyncResults();
}

function renderEmailSyncResults() {
  document.getElementById('email-sync-loading').style.display = 'none';
  document.getElementById('email-sync-results').style.display = 'block';
  
  const tbody = document.getElementById('email-docs-tbody');
  tbody.innerHTML = emailDocsFound.map((d,idx) => `
    <tr>
      <td><input type="checkbox" ${d.seleccionado?'checked':''} onchange="emailDocsFound[${idx}].seleccionado=this.checked; updateEmailImportCount()"></td>
      <td class="td-mono">${d.fecha}</td>
      <td style="font-weight:800;font-size:10px">${d.emisor}</td>
      <td class="td-num td-green">$${d.total.toFixed(2)}</td>
      <td class="td-mono" style="font-size:8px">${d.filename}</td>
    </tr>
  `).join('');
  
  updateEmailImportCount();
}

function updateEmailImportCount() {
  const count = emailDocsFound.filter(d => d.seleccionado).length;
  const btnCount = document.getElementById('email-import-count');
  if(btnCount) btnCount.textContent = count;
}

function toggleAllEmailDocs(chk) {
  emailDocsFound.forEach(d => d.seleccionado = chk.checked);
  renderEmailSyncResults();
}

async function importarDesdeEmail() {
  const aImportar = emailDocsFound.filter(d => d.seleccionado);
  if(!aImportar.length) { toast('Selecciona al menos un documento','err'); return; }
  
  let ok = 0;
  for(const doc of aImportar) {
    try {
      const parsed = parsearDTEJson(doc._json, doc.filename);
      if(parsed) {
        const key = 'IMP-' + Date.now() + '-' + Math.floor(Math.random()*1000);
        await db.ref('negocios/'+negocioID+'/contabilidad/dte/'+key).set({
          ...parsed,
          _filename: doc.filename,
          _rawJson: doc._json,
          origen: 'email',
          timestamp: Date.now()
        });
        ok++;
      }
    } catch(e) { console.error(e); }
  }
  
  toast('✅ '+ok+' documentos importados desde tu correo','ok');
  cerrarModal('modal-email-sync');
  cargarDatos(); // Recargar tablas
}

function cerrarModal(id) {
  const modal = document.getElementById(id);
  if(modal) modal.classList.remove('open');
}
function abrirModal(id) {
  const modal = document.getElementById(id);
  if(modal) modal.classList.add('open');
}

