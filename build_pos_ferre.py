#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_pos_ferre.py  - Genera pos.html para ferreteria
"""

with open("pos-estandar.html", "r", encoding="utf-8") as f:
    src = f.read()

# 1. Firebase config => modus-fer
src = src.replace(
    'const FB={apiKey:"AIzaSyBoM-hQcdhJxfeODu848q2D1AYsa1dvRqQ",authDomain:"ventas-id-43ff8.firebaseapp.com",databaseURL:"https://ventas-id-43ff8-default-rtdb.firebaseio.com",projectId:"ventas-id-43ff8",storageBucket:"ventas-id-43ff8.firebasestorage.app",messagingSenderId:"898228544993",appId:"1:898228544993:web:06658053096e51cdfa5ea0"};',
    'const FB={apiKey:"AIzaSyC0AANDz31Ma5f403elI_TXGTiS-sYDwzM",authDomain:"modus-fer.firebaseapp.com",databaseURL:"https://modus-fer-default-rtdb.firebaseio.com",projectId:"modus-fer",storageBucket:"modus-fer.firebasestorage.app",messagingSenderId:"254705172817",appId:"1:254705172817:web:a6dc2225954ee8c31cd370"};'
)

# 2. Title
src = src.replace('<title>MODUS \xb7 POS Est\xe1ndar</title>', '<title>MODUS Ferreter\xeda \xb7 POS</title>')

# 3. CSS Colors => amber/slate
src = src.replace('  --accent: #3B82F6;', '  --accent: #F97316;')
src = src.replace('  --accent-light: rgba(59, 130, 246, 0.12);', '  --accent-light: rgba(249, 115, 22, 0.12);')
src = src.replace('  --bg: #CBD5E1;', '  --bg: #1E293B;')
src = src.replace('  --grad-accent: linear-gradient(135deg, #3B82F6, #1D4ED8);', '  --grad-accent: linear-gradient(135deg, #F97316, #EA580C);')
src = src.replace(
    'radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.1) 0px, transparent 50%), \n    radial-gradient(at 100% 100%, rgba(15, 185, 129, 0.08) 0px, transparent 50%);',
    'radial-gradient(at 0% 0%, rgba(249, 115, 22, 0.15) 0px, transparent 50%), \n    radial-gradient(at 100% 100%, rgba(15, 23, 42, 0.9) 0px, transparent 50%);'
)

# 4. Brand
src = src.replace('<div class="tb-neg" id="tb-neg">MODUS POS</div>', '<div class="tb-neg" id="tb-neg">MODUS FERRE</div>')
src = src.replace('<div class="tb-sub">Est\xe1ndar \xb7 v3.0</div>', '<div class="tb-sub">Ferreter\xeda \xb7 v1.0</div>')
src = src.replace('<div class="tb-ord" id="tb-ord">POS-001</div>', '<div class="tb-ord" id="tb-ord">FER-001</div>')

# 5. POS nav
src = src.replace('<span class="pos-nav-btn active">\u26a1 POS Est\xe1ndar</span>', '<span class="pos-nav-btn active">\U0001f527 POS Ferreter\xeda</span>')
src = src.replace('<a class="pos-nav-btn" id="lnk-dte" href="pos-dte.html">\U0001f9fe POS + DTE</a>', '<a class="pos-nav-btn" id="lnk-dte" href="dte.html">\U0001f9fe DTE / Fiscal</a>')
src = src.replace('<a class="pos-nav-btn" id="lnk-movil" href="postdemoalt.html">\U0001f4f1 POS M\xf3vil</a>', '<a class="pos-nav-btn" id="lnk-portal" href="portal.html">\U0001f3e0 Portal Admin</a>')

# 6. Operator badge
src = src.replace(
    '<a class="tbb" id="btn-portal-back" href="portal.html" onclick="ModusReturn.goPortal();return false">',
    '<span id="tb-operador" style="font-size:11px;font-weight:800;color:var(--text-sub);padding:6px 12px;background:rgba(249,115,22,0.1);border-radius:10px;border:1px solid rgba(249,115,22,0.2)"></span>\n    <a class="tbb" id="btn-portal-back" href="portal.html" onclick="if(typeof ModusReturn!==\'undefined\')ModusReturn.goPortal();else window.location.href=\'portal.html?negocio=\'+negocioID;return false;">'
)

# 7. Variables
src = src.replace(
    "let pedido=[],ORDEN='FER-001',_prods={},_biz={};",
    "let pedido=[],ORDEN='FER-001',_prods={},_biz={},_lotes={},_series={},_bodegas={};"
)

# 8. Enhanced init: lotes, series, bodegas, operador
old_cli = "  db.ref('negocios/'+negocioID+'/clientes').on('value',s=>{_clientes={};s.forEach(x=>{_clientes[x.key]=x.val();});});"
new_cli = ("  db.ref('negocios/'+negocioID+'/clientes').on('value',s=>{_clientes={};s.forEach(x=>{_clientes[x.key]={_key:x.key,...x.val()};});});\n"
           "  db.ref('negocios/'+negocioID+'/lotes').once('value',s=>{_lotes=s.val()||{};});\n"
           "  db.ref('negocios/'+negocioID+'/series').once('value',s=>{_series=s.val()||{};});\n"
           "  db.ref('negocios/'+negocioID+'/bodegas').once('value',s=>{_bodegas=s.val()||{};});\n"
           "  (function(){try{const sess=JSON.parse(localStorage.getItem('modus_session_'+negocioID)||'{}');const opEl=document.getElementById('tb-operador');if(opEl&&sess.nombre)opEl.textContent='\U0001f464 '+sess.nombre;}catch(e){}})();")
src = src.replace(old_cli, new_cli)

# 9. selProd enhanced
old_sp = "function selProd(n,p,cat,idx){document.getElementById('prod-desc').value=n;document.getElementById('precio').value=p;document.getElementById('prod-desc').dataset.cat=cat;document.getElementById('prod-desc').dataset.idx=idx;document.getElementById('prod-dd').classList.remove('open');document.getElementById('cant').focus();}"
new_sp = ("function selProd(n,p,cat,idx){\n"
          "  const key=cat+'_'+idx;const prod=_prods[key];\n"
          "  if(prod&&(prod.precio_credito||prod.precio_mayorista||prod.precio_distribuidor||prod.unidad_sec)){\n"
          "    abrirModalPrecioUnidad(prod,cat,idx);document.getElementById('prod-dd').classList.remove('open');\n"
          "  } else {\n"
          "    document.getElementById('prod-desc').value=n;document.getElementById('precio').value=p;\n"
          "    document.getElementById('prod-desc').dataset.cat=cat;document.getElementById('prod-desc').dataset.idx=idx;\n"
          "    document.getElementById('prod-dd').classList.remove('open');document.getElementById('cant').focus();\n"
          "  }\n"
          "}")
src = src.replace(old_sp, new_sp)

# 10. quickAdd enhanced
old_qa = "function quickAdd(nombre,precio,cat,idx){if(!nombre){return;}precio=parseFloat(precio)||0;const existing=pedido.find(it=>it.desc===nombre);if(existing){existing.cant++;existing.sub=existing.precio*existing.cant;}else{pedido.push({desc:nombre,precio,cant:1,nota:'',sub:precio,cat:cat||'GENERAL',idx:idx||'MANUAL'});}_ventaRegistradaActual=false;renderOrden();calcTotales();toast('\u2705 '+nombre,'ok');}"
new_qa = ("function quickAdd(nombre,precio,cat,idx){\n"
          "  if(!nombre){return;}const key=cat+'_'+idx;const prod=_prods[key];\n"
          "  if(prod&&(prod.precio_credito||prod.precio_mayorista||prod.unidad_sec)){abrirModalPrecioUnidad(prod,cat,idx);return;}\n"
          "  precio=parseFloat(precio)||0;\n"
          "  const existing=pedido.find(it=>it.desc===nombre&&it.cat===cat&&it.idx===idx);\n"
          "  if(existing){existing.cant++;existing.sub=existing.precio*existing.cant;}\n"
          "  else{pedido.push({desc:nombre,precio,cant:1,nota:'',sub:precio,cat:cat||'GENERAL',idx:idx||'MANUAL'});}\n"
          "  _ventaRegistradaActual=false;renderOrden();calcTotales();toast('\u2705 '+nombre,'ok');\n"
          "}")
src = src.replace(old_qa, new_qa)

# 11. registrarVenta: credit check before saving
old_rcheck = ("  if(!_cajaActual){toast('Debes seleccionar una Caja (1-4) primero','err');return false;}\n"
              "  if(!pedido.length){toast('Agrega productos','err');return false;}")
new_rcheck = ("  if(!_cajaActual){toast('Debes seleccionar una Caja (1-4) primero','err');return false;}\n"
              "  if(!pedido.length){toast('Agrega productos','err');return false;}\n"
              "  const formaPago=document.getElementById('forma-pago').value;\n"
              "  if(formaPago==='Cr\xe9dito'){\n"
              "    if(!_clienteKey||!_clienteActual){toast('Selecciona un cliente con cr\xe9dito habilitado','err');return false;}\n"
              "    const lim=parseFloat(_clienteActual.limite_credito||0),sal=parseFloat(_clienteActual.saldo_pendiente||0);\n"
              "    if(lim<=0){toast('Este cliente no tiene l\xednea de cr\xe9dito','err');return false;}\n"
              "    const {total:t2}=getTot();\n"
              "    if(sal+t2>lim){if(!confirm('\u26a0 Excede l\xedmite de cr\xe9dito ($'+lim.toFixed(2)+'). Saldo actual: $'+sal.toFixed(2)+'. \xbfContinuar?'))return false;}\n"
              "  }")
src = src.replace(old_rcheck, new_rcheck)

# 12. Venta record: include extended fiscal fields
old_vd = ("  const cli=(document.getElementById('cli').value.trim()||'Cliente General');\n"
           "  const tel=document.getElementById('tel').value.trim();\n"
           "  const fechaEnt=document.getElementById('fecha-ent').value;\n"
           "  const {sub,total}=getTot();\n"
           "  const abono=parseFloat(document.getElementById('abono').value)||0;")
new_vd = ("  const cli=(document.getElementById('cli').value.trim()||'Cliente General');\n"
           "  const tel=document.getElementById('tel').value.trim();\n"
           "  const fechaEnt=document.getElementById('fecha-ent').value;\n"
           "  const {sub,dm,total}=getTot();\n"
           "  const abono=parseFloat(document.getElementById('abono').value)||0;")
src = src.replace(old_vd, new_vd)

old_vobj = ("  const v={\n"
            "    orden:ORDEN,\n"
            "    caja:_cajaActual,\n"
            "    cliente:cli.toUpperCase(),\n"
            "    telefono:tel,\n"
            "    items:pedido,\n"
            "    total:total.toFixed(2),\n"
            "    abono:abono.toFixed(2),\n"
            "    fecha_entrega:fechaEnt,\n"
            "    fecha:new Date().toLocaleDateString(),\n"
            "    timestamp:Date.now(),\n"
            "    estado: 'Pendiente'\n"
            "  };")
new_vobj = ("  const v={\n"
            "    orden:ORDEN,caja:_cajaActual,cliente:cli.toUpperCase(),telefono:tel,items:pedido,\n"
            "    subtotal:sub.toFixed(2),descuento:(dm||0).toFixed(2),total:total.toFixed(2),\n"
            "    abono:abono.toFixed(2),fecha_entrega:fechaEnt,fecha:new Date().toLocaleDateString(),\n"
            "    timestamp:Date.now(),estado:'Pendiente',\n"
            "    forma_pago:formaPago,tipo_precio:_pedidoTipo,\n"
            "    cliente_key:_clienteKey||'',\n"
            "    receptor_nit:(_clienteActual&&_clienteActual.nit)||'',\n"
            "    receptor_nrc:(_clienteActual&&(_clienteActual.nrc||_clienteActual.registro))||'',\n"
            "    tipo_documento:formaPago==='Cr\xe9dito'?'CREDITO_FISCAL':'CONSUMIDOR_FINAL'\n"
            "  };")
src = src.replace(old_vobj, new_vobj)

# 13. After save: credit saldo + kardex
old_prod = "    // 2. Guardar en Producci\xf3n\n    const prodRef = db.ref('negocios/'+negocioID+'/produccion/'+ORDEN);"
new_prod = ("    // 1b. Saldo cr\xe9dito\n"
            "    if(v.forma_pago==='Cr\xe9dito'&&_clienteKey&&_clienteActual){\n"
            "      const ns=parseFloat(_clienteActual.saldo_pendiente||0)+parseFloat(v.total);\n"
            "      await db.ref('negocios/'+negocioID+'/clientes/'+_clienteKey+'/saldo_pendiente').set(ns);\n"
            "      _clienteActual.saldo_pendiente=ns;\n"
            "    }\n"
            "    // 1c. Kardex\n"
            "    db.ref('negocios/'+negocioID+'/kardex/kv_'+ORDEN).set({fecha:new Date().toISOString(),producto:'VENTA '+ORDEN,tipo:'Salida',cantidad:pedido.reduce((s,it)=>s+it.cant,0),bodega:'Principal',origen_destino:'Venta: '+cli,usuario:(function(){try{return JSON.parse(localStorage.getItem('modus_session_'+negocioID)||'{}').nombre||'Operador';}catch(e){return 'Operador';}}())});\n"
            "    // 2. Guardar en Producci\xf3n\n"
            "    const prodRef = db.ref('negocios/'+negocioID+'/produccion/'+ORDEN);")
src = src.replace(old_prod, new_prod)

# 14. DTE panel after toast
old_toast = '<div id="toast"></div>'
dte_modals = '''<div id="toast"></div>

<!-- DTE QUICK PANEL -->
<div id="dte-quick-panel" style="display:none;position:fixed;bottom:20px;right:20px;z-index:9000;background:linear-gradient(135deg,#1e293b,#0f172a);color:white;border-radius:20px;padding:20px 24px;box-shadow:0 20px 60px rgba(0,0,0,0.4);border:1px solid rgba(249,115,22,0.3);min-width:280px;transition:all 0.4s;transform:translateY(20px);opacity:0">
  <div style="font-size:12px;font-weight:900;color:#f97316;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center">
    <span>&#x1f9fe; EMITIR DOCUMENTO FISCAL</span>
    <button onclick="cerrarDtePanel()" style="background:none;border:none;color:#94a3b8;cursor:pointer;font-size:18px">&times;</button>
  </div>
  <div style="font-size:11px;color:#94a3b8;margin-bottom:14px">&#xbf;Deseas emitir un DTE para esta venta?</div>
  <div style="display:flex;gap:8px">
    <button onclick="irDTE('01')" style="flex:1;padding:10px;border-radius:10px;border:none;background:rgba(249,115,22,0.2);color:#f97316;font-weight:800;font-size:11px;cursor:pointer">&#x1f9fe; Factura CF</button>
    <button onclick="irDTE('03')" style="flex:1;padding:10px;border-radius:10px;border:none;background:rgba(249,115,22,0.2);color:#f97316;font-weight:800;font-size:11px;cursor:pointer">&#x1f3e2; Cr&#xe9;d. Fiscal</button>
    <button onclick="cerrarDtePanel()" style="flex:1;padding:10px;border-radius:10px;border:none;background:rgba(100,116,139,0.2);color:#94a3b8;font-weight:800;font-size:11px;cursor:pointer">Omitir</button>
  </div>
</div>

<!-- MODAL PRECIO/UNIDAD -->
<div id="m-precio-unidad" class="mei-overlay">
  <div class="mei-box" style="max-width:480px;width:95%">
    <div class="mei-tit">&#x1f4b0; Precio y Unidad de Medida</div>
    <div id="pru-nombre" style="font-size:13px;font-weight:800;color:var(--accent);margin-bottom:14px"></div>
    <div style="margin-bottom:14px"><label class="fl">Tipo de Precio</label><div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px" id="pru-precio-grid"></div></div>
    <div id="pru-unidad-wrap" style="margin-bottom:14px;display:none"><label class="fl">Unidad de Venta</label><div style="display:flex;gap:8px" id="pru-unidad-btns"></div></div>
    <div style="margin-bottom:14px"><label class="fl">Cantidad</label>
      <div class="cant-ctrl">
        <button class="cant-btn" onclick="chPRUCant(-1)">&#x2212;</button>
        <input class="cant-input" id="pru-cant" type="number" value="1" min="0.01" step="0.01" oninput="actualizarPRUDisplay()">
        <button class="cant-btn" onclick="chPRUCant(1)">+</button>
      </div>
    </div>
    <div id="pru-serie-wrap" style="margin-bottom:14px;display:none"><label class="fl">N&#xb0; de Serie</label><select class="fi" id="pru-serie-select"><option value="">Sin n&#xfa;mero de serie</option></select></div>
    <div id="pru-lote-wrap" style="margin-bottom:14px;display:none"><label class="fl">Lote</label><select class="fi" id="pru-lote-select"><option value="">Sin lote espec&#xed;fico</option></select></div>
    <div style="background:rgba(249,115,22,0.08);border:1px solid rgba(249,115,22,0.25);border-radius:12px;padding:14px;margin-bottom:14px;text-align:center">
      <div style="font-size:10px;font-weight:800;color:#f97316;text-transform:uppercase;letter-spacing:.1em">Precio Unitario</div>
      <div style="font-size:28px;font-weight:950;color:var(--primary)" id="pru-precio-display">$0.00</div>
      <div style="font-size:11px;color:#64748b" id="pru-subtotal-display">Subtotal: $0.00</div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
      <button class="tbb" style="justify-content:center" onclick="cerrarPRU()">Cancelar</button>
      <button class="btn-add" onclick="confirmarPRU()"><i class="fa-solid fa-plus"></i> Agregar al Pedido</button>
    </div>
  </div>
</div>

<!-- MODAL APARTADO -->
<div id="m-apartado" class="mei-overlay">
  <div class="mei-box" style="max-width:440px;width:95%">
    <div class="mei-tit">&#x1f4e6; Registrar Apartado</div>
    <p style="font-size:12px;color:#64748b;margin-bottom:14px">Reserva el pedido con un anticipo. El saldo queda pendiente hasta la entrega.</p>
    <div style="margin-bottom:10px"><label class="fl">Anticipo ($)</label><input class="fi" id="apt-anticipo" type="number" step="0.01" placeholder="0.00"></div>
    <div style="margin-bottom:10px"><label class="fl">Fecha de Entrega</label><input class="fi" id="apt-fecha" type="date"></div>
    <div style="margin-bottom:14px"><label class="fl">Nota</label><input class="fi" id="apt-nota" placeholder="Observaciones..."></div>
    <div id="apt-total-info" style="background:#f1f5f9;border-radius:10px;padding:10px;margin-bottom:14px;font-size:12px"></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
      <button class="tbb" style="justify-content:center" onclick="cerrarApartado()">Cancelar</button>
      <button class="btn-add" onclick="guardarApartado()"><i class="fa-solid fa-box-archive"></i> Guardar Apartado</button>
    </div>
  </div>
</div>'''
src = src.replace(old_toast, dte_modals, 1)

# 15. Tipo-precio tabs before totals
src = src.replace(
    '      <div class="tot-card">',
    ('      <div style="margin-bottom:8px"><label class="fl">Tipo de Precio</label>'
     '<div style="display:flex;gap:4px;flex-wrap:wrap" id="tipo-precio-btns">'
     '<button class="fp-btn active" style="font-size:10px;padding:8px 4px" onclick="setTipoPrecio(\'Contado\',this)">&#x1f4b0; Contado</button>'
     '<button class="fp-btn" style="font-size:10px;padding:8px 4px" onclick="setTipoPrecio(\'Cr\xe9dito\',this)">&#x1f4cb; Cr&#xe9;dito</button>'
     '<button class="fp-btn" style="font-size:10px;padding:8px 4px" onclick="setTipoPrecio(\'Mayorista\',this)">&#x1f4e6; Mayor.</button>'
     '<button class="fp-btn" style="font-size:10px;padding:8px 4px" onclick="setTipoPrecio(\'Distribuidor\',this)">&#x1f69a; Dist.</button>'
     '<button class="fp-btn" style="font-size:10px;padding:8px 4px" onclick="setTipoPrecio(\'Especial\',this)">&#x2b50; Esp.</button>'
     '</div></div>\n      <div class="tot-card">'),
    1
)

# 16. Add Credito/Cheque payment options
src = src.replace(
    "          <button class=\"fp-btn\" id=\"fp-transfer\" onclick=\"selFormaPago('Transferencia',this)\">\n            <i class=\"fa-solid fa-building-columns\"></i> Transf.\n          </button>",
    ("          <button class=\"fp-btn\" id=\"fp-transfer\" onclick=\"selFormaPago('Transferencia',this)\">\n"
     "            <i class=\"fa-solid fa-building-columns\"></i> Transf.\n          </button>\n"
     "          <button class=\"fp-btn\" id=\"fp-credito\" onclick=\"selFormaPago('Cr\xe9dito',this)\">\n"
     "            <i class=\"fa-solid fa-file-invoice-dollar\"></i> Cr\xe9dito\n          </button>\n"
     "          <button class=\"fp-btn\" id=\"fp-cheque\" onclick=\"selFormaPago('Cheque',this)\">\n"
     "            <i class=\"fa-solid fa-money-check\"></i> Cheque\n          </button>")
)

# 17. Credit info div
src = src.replace(
    '        <div class="g2" style="margin-top:10px">',
    '        <div id="cli-credito-info" style="display:none;margin:4px 0"></div>\n        <div class="g2" style="margin-top:10px">',
    1
)

# 18. seleccionarClienteCompleto
old_sc = ("function seleccionarCliente(nom,tel){\n"
          "  document.getElementById('cli').value=nom;\n"
          "  if(tel)document.getElementById('tel').value=tel;\n"
          "  cerrarCliDrop();\n"
          "}")
new_sc = ("function seleccionarCliente(nom,tel){\n"
          "  document.getElementById('cli').value=nom;\n"
          "  if(tel)document.getElementById('tel').value=tel;\n"
          "  cerrarCliDrop();\n"
          "}\n"
          "function seleccionarClienteCompleto(key,nom,tel){\n"
          "  _clienteKey=key;_clienteActual=_clientes[key]||null;\n"
          "  document.getElementById('cli').value=nom;\n"
          "  if(tel)document.getElementById('tel').value=tel;\n"
          "  cerrarCliDrop();\n"
          "  const ci=document.getElementById('cli-credito-info');\n"
          "  if(ci&&_clienteActual&&parseFloat(_clienteActual.limite_credito||0)>0){\n"
          "    const s=parseFloat(_clienteActual.saldo_pendiente||0),l=parseFloat(_clienteActual.limite_credito||0),d=Math.max(0,l-s);\n"
          "    ci.innerHTML='<span style=\"font-size:10px;color:#92400e;background:#fff7ed;padding:3px 8px;border-radius:8px;display:inline-block\">\U0001f4b3 L\xedmite: $'+l.toFixed(2)+' \xb7 Saldo: $'+s.toFixed(2)+' \xb7 Dispon: $'+d.toFixed(2)+'</span>';\n"
          "    ci.style.display='block';\n"
          "  } else if(ci){ci.style.display='none';}\n"
          "}")
src = src.replace(old_sc, new_sc)

# 19. buscarCliente: show credit badge & call seleccionarClienteCompleto
old_drop = ("  drop.innerHTML=res.map(function(x){\n"
            "    return '<div class=\"cli-item\" onclick=\"seleccionarCliente(\\''+( x.nombre||'').replace(/'/g,\"\\\\'\")+'\\',\\''+( x.telefono||'')+'\\')\">'+\n")
new_drop = ("  drop.innerHTML=res.map(function(x){\n"
            "    var s2=parseFloat(x.saldo_pendiente||0),l2=parseFloat(x.limite_credito||0);\n"
            "    var cb=l2>0?'<span style=\"font-size:9px;padding:1px 5px;border-radius:6px;background:'+(s2>=l2?'#fee2e2':'#dcfce7')+';color:'+(s2>=l2?'#991b1b':'#166534')+'\">\U0001f4b3 $'+s2.toFixed(0)+'/'+l2.toFixed(0)+'</span>':'';\n"
            "    return '<div class=\"cli-item\" onclick=\"seleccionarClienteCompleto(\\''+x._key+'\\',\\''+( x.nombre||'').replace(/'/g,\"\\\\'\")+'\\',\\''+( x.telefono||'')+'\\')\">'+cb+\n")
src = src.replace(old_drop, new_drop)

# 20. Add Cotizacion + Apartado + DTE buttons
src = src.replace(
    '        <button class="acc-btn acc-lmp" onclick="limpiar()"><i class="fa-solid fa-trash"></i> Limpiar</button>',
    ('        <button class="acc-btn acc-lmp" onclick="limpiar()"><i class="fa-solid fa-trash"></i> Limpiar</button>\n'
     '        <button class="acc-btn" onclick="generarCotizacion()" style="color:#7c3aed;border-color:#c4b5fd;font-size:10px"><i class="fa-solid fa-file-contract"></i> Cotizaci\xf3n</button>\n'
     '        <button class="acc-btn" onclick="abrirApartado()" style="color:#0891b2;border-color:#a5f3fc;font-size:10px"><i class="fa-solid fa-box-archive"></i> Apartado</button>\n'
     '        <button class="acc-btn" onclick="emitirDTE()" style="color:#f97316;border-color:#fed7aa;background:#fff7ed;font-size:10px"><i class="fa-solid fa-file-invoice"></i> DTE</button>')
)

# 21. Inject ferre JS before last </script>
ferre_js = r"""
/* ================================================================
   MODULO FERRETERIA - Precios, Unidades, DTE, Apartados
================================================================ */
const PRECIO_KEYS={'Contado':'precio_contado','Credito':'precio_credito','Mayorista':'precio_mayorista','Distribuidor':'precio_distribuidor','Especial':'precio_especial'};

function _tipKey(t){return t.normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
function setTipoPrecio(tipo,btn){
  _pedidoTipo=tipo;
  document.querySelectorAll('#tipo-precio-btns .fp-btn').forEach(b=>b.classList.remove('active'));
  if(btn)btn.classList.add('active');
  pedido.forEach(it=>{
    const prod=_prods[it.cat+'_'+it.idx];
    if(prod){const p=parseFloat(prod[PRECIO_KEYS[_tipKey(tipo)]]||prod.p||prod.precio||0);if(p){it.precio=p;it.sub=p*it.cant;}}
  });
  renderOrden();calcTotales();toast('Precio: '+tipo,'ok');
}

let _pruProd=null,_pruCat=null,_pruIdx=null,_pruPrecio=0,_pruUnidadActual=null,_pruFactorConv=1;
function abrirModalPrecioUnidad(prod,cat,idx){
  _pruProd=prod;_pruCat=cat;_pruIdx=idx;
  _pruUnidadActual=prod.unidad_pr||'Unidad';_pruFactorConv=1;
  document.getElementById('pru-nombre').textContent=prod.n||prod.nombre||'Producto';
  document.getElementById('pru-cant').value=1;
  const grid=document.getElementById('pru-precio-grid');
  const tipos=[['Contado','Contado'],['Credito','Cr\u00e9dito'],['Mayorista','Mayorista'],['Distribuidor','Distribuidor'],['Especial','Especial']];
  grid.innerHTML=tipos.map(([k,lbl])=>{
    const p=parseFloat(prod[PRECIO_KEYS[k]]||0);if(!p)return '';
    const sel=_tipKey(_pedidoTipo)===k;
    return '<button onclick="setPRUPrecio('+p+',\''+lbl+'\',this)" style="padding:10px 4px;border-radius:10px;border:1px solid var(--border);cursor:pointer;font-size:10px;font-weight:800;background:'+(sel?'linear-gradient(135deg,#f97316,#ea580c)':'white')+';color:'+(sel?'white':'var(--text-muted)')+'">'
      +'<div>'+lbl+'</div><div style="font-size:14px;font-weight:950;margin-top:2px">$'+p.toFixed(2)+'</div></button>';
  }).join('');
  _pruPrecio=parseFloat(prod[PRECIO_KEYS[_tipKey(_pedidoTipo)]]||prod.p||prod.precio||0)||0;
  const uWrap=document.getElementById('pru-unidad-wrap');
  const uBtns=document.getElementById('pru-unidad-btns');
  if(prod.unidad_sec&&prod.factor_conversion){
    uWrap.style.display='block';
    uBtns.innerHTML='<button onclick="setPRUUnidad(\''+(prod.unidad_pr||'Unidad')+'\',1,this)" style="flex:1;padding:10px;border-radius:10px;border:1px solid var(--accent);background:var(--grad-accent);color:white;font-weight:800;cursor:pointer;font-size:12px">'+(prod.unidad_pr||'Unidad')+'</button>'
      +'<button onclick="setPRUUnidad(\''+prod.unidad_sec+'\','+prod.factor_conversion+',this)" style="flex:1;padding:10px;border-radius:10px;border:1px solid var(--border);background:white;color:var(--text-muted);font-weight:800;cursor:pointer;font-size:12px">'+prod.unidad_sec+' (1/'+prod.factor_conversion+')</button>';
  } else {uWrap.style.display='none';}
  const catIdx=cat+'_'+idx;
  const sWrap=document.getElementById('pru-serie-wrap');
  const sSel=document.getElementById('pru-serie-select');
  const seriesD=Object.values(_series||{}).filter(s=>s.producto_ref===catIdx&&s.estado==='Disponible');
  if(prod.serie_control&&seriesD.length){sWrap.style.display='block';sSel.innerHTML='<option value="">-- N\u00ba Serie --</option>'+seriesD.map(s=>'<option>'+s.numero_serie+'</option>').join('');}else{sWrap.style.display='none';}
  const lWrap=document.getElementById('pru-lote-wrap');
  const lSel=document.getElementById('pru-lote-select');
  const lotesD=Object.entries(_lotes||{}).filter(([k,l])=>l.producto_ref===catIdx&&l.stock>0);
  if(prod.lote_control&&lotesD.length){lWrap.style.display='block';lSel.innerHTML='<option value="">-- Lote --</option>'+lotesD.map(([k,l])=>'<option value="'+k+'">'+l.lote+' ('+l.stock+' uds)</option>').join('');}else{lWrap.style.display='none';}
  actualizarPRUDisplay();
  document.getElementById('m-precio-unidad').classList.add('open');
}
function setPRUPrecio(p,tipo,btn){
  _pruPrecio=p;_pedidoTipo=tipo;
  document.querySelectorAll('#pru-precio-grid button').forEach(b=>{b.style.background='white';b.style.color='var(--text-muted)';b.style.borderColor='var(--border)';});
  if(btn){btn.style.background='linear-gradient(135deg,#f97316,#ea580c)';btn.style.color='white';btn.style.borderColor='transparent';}
  actualizarPRUDisplay();
}
function setPRUUnidad(unidad,factor,btn){
  _pruUnidadActual=unidad;_pruFactorConv=factor;
  document.querySelectorAll('#pru-unidad-btns button').forEach(b=>{b.style.background='white';b.style.color='var(--text-muted)';b.style.borderColor='var(--border)';});
  if(btn){btn.style.background='linear-gradient(135deg,#f97316,#ea580c)';btn.style.color='white';btn.style.borderColor='transparent';}
  actualizarPRUDisplay();
}
function actualizarPRUDisplay(){
  const cant=parseFloat(document.getElementById('pru-cant').value)||1;
  const pu=_pruPrecio/_pruFactorConv;
  document.getElementById('pru-precio-display').textContent='$'+pu.toFixed(2);
  document.getElementById('pru-subtotal-display').textContent='Subtotal: $'+(pu*cant).toFixed(2);
}
function chPRUCant(d){const i=document.getElementById('pru-cant');i.value=Math.max(0.01,(parseFloat(i.value)||0)+d);actualizarPRUDisplay();}
function cerrarPRU(){document.getElementById('m-precio-unidad').classList.remove('open');}
function confirmarPRU(){
  if(!_pruProd)return;
  const cant=parseFloat(document.getElementById('pru-cant').value)||1;
  const pu=_pruPrecio/_pruFactorConv;
  const nombre=(_pruProd.n||_pruProd.nombre||'Producto')+(_pruUnidadActual&&_pruUnidadActual!==(_pruProd.unidad_pr||'Unidad')?' ('+_pruUnidadActual+')':'');
  const serieVal=document.getElementById('pru-serie-select').value;
  const loteVal=document.getElementById('pru-lote-select').value;
  const nota=[serieVal?'S/N: '+serieVal:'',loteVal&&_lotes[loteVal]?'Lote: '+_lotes[loteVal].lote:''].filter(Boolean).join(' | ');
  pedido.push({desc:nombre,precio:pu,cant,nota,sub:pu*cant,cat:_pruCat||'GENERAL',idx:_pruIdx||'MANUAL',tipo_precio:_pedidoTipo,unidad:_pruUnidadActual,serie:serieVal||null,lote:loteVal||null});
  _ventaRegistradaActual=false;renderOrden();calcTotales();cerrarPRU();toast('\u2705 '+nombre,'ok');
}
function emitirDTE(){const p=document.getElementById('dte-quick-panel');if(p){p.style.display='block';setTimeout(()=>{p.style.transform='translateY(0)';p.style.opacity='1';},50);}}
function irDTE(t){const p=document.getElementById('dte-quick-panel');const o=p&&p.dataset.orden?p.dataset.orden:ORDEN;window.open('dte.html?negocio='+negocioID+'&cargar_venta='+o+'&tipo_dte='+t,'_blank');cerrarDtePanel();}
function cerrarDtePanel(){const p=document.getElementById('dte-quick-panel');if(p){p.style.transform='translateY(20px)';p.style.opacity='0';setTimeout(()=>{p.style.display='none';},400);}}

function generarCotizacion(){
  abrirModalCotizacion();
}
function abrirApartado(){
  if(!pedido.length){toast('Agrega productos primero','err');return;}
  const {total}=getTot();const cli=document.getElementById('cli').value.trim()||'Cliente General';
  document.getElementById('apt-total-info').innerHTML='<b>Cliente:</b> '+cli+'<br><b>Total:</b> $'+total.toFixed(2);
  document.getElementById('apt-fecha').value=new Date(Date.now()+7*864e5).toISOString().split('T')[0];
  document.getElementById('m-apartado').classList.add('open');
}
function cerrarApartado(){document.getElementById('m-apartado').classList.remove('open');}
async function guardarApartado(){
  const anticipo=parseFloat(document.getElementById('apt-anticipo').value)||0;
  const fecha=document.getElementById('apt-fecha').value;const nota=document.getElementById('apt-nota').value.trim();
  const {total}=getTot();const cli=document.getElementById('cli').value.trim()||'CLIENTE GENERAL';
  await db.ref('negocios/'+negocioID+'/apartados/APT_'+Date.now()).set({
    orden:ORDEN,cliente:cli.toUpperCase(),items:pedido,total:total.toFixed(2),
    anticipo:anticipo.toFixed(2),saldo:(total-anticipo).toFixed(2),
    fecha_entrega:fecha,nota,timestamp:Date.now(),estado:'Activo'
  });
  cerrarApartado();limpiar();toast('\u2705 Apartado guardado','ok');
}
"""

pos = src.rfind('</script>')
if pos != -1:
    src = src[:pos] + ferre_js + '\n</script>' + src[pos+9:]

with open("pos.html", "w", encoding="utf-8") as f:
    f.write(src)

print("pos.html generado exitosamente!")
print(f"Tamano: {len(src):,} bytes")
