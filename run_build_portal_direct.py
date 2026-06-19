# -*- coding: utf-8 -*-
import os
import re

base_path = r'c:\Users\molin\Videos\MODUS APP COMPLETA\VERSION SV\proy ferre\portal-lite.html'
out_path = r'c:\Users\molin\Videos\MODUS APP COMPLETA\VERSION SV\proy ferre\portal.html'

print("Generating portal.html...")

with open(base_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Firebase Config
fb_orig = 'var FB={apiKey:"AIzaSyC0AANDz31Ma5f403elI_TXGTiS-sYDwzM",authDomain:"modus-fer.firebaseapp.com",databaseURL:"https://modus-fer-default-rtdb.firebaseio.com",projectId:"modus-fer",storageBucket:"modus-fer.firebasestorage.app",messagingSenderId:"254705172817",appId:"1:254705172817:web:a6dc2225954ee8c31cd370"};'
fb_new = """var FB = {
  apiKey: "AIzaSyC0AANDz31Ma5f403elI_TXGTiS-sYDwzM",
  authDomain: "modus-fer.firebaseapp.com",
  databaseURL: "https://modus-fer-default-rtdb.firebaseio.com",
  projectId: "modus-fer",
  storageBucket: "modus-fer.firebasestorage.app",
  messagingSenderId: "254705172817",
  appId: "1:254705172817:web:a6dc2225954ee8c31cd370",
  measurementId: "G-J5HCJKF60Q"
};"""

content = content.replace(fb_orig, fb_new)

# 2. Modify Theme Colors (Change blue to construction orange/amber)
replacements = {
    '--m-blue:       #3b82f6;': '--m-blue:       #F97316; /* Amber 500 */',
    '--m-blue-mid:   #2563eb;': '--m-blue-mid:   #EA580C; /* Amber 600 */',
    '--m-blue-light: #1e3a8a;': '--m-blue-light: #7C2D12; /* Amber 900 */',
    '--m-blue-soft:  rgba(59, 130, 246, 0.1);': '--m-blue-soft:  rgba(249, 115, 22, 0.1);',
    '--m-blue-mid2:  #60a5fa;': '--m-blue-mid2:  #FDBA74; /* Amber 300 */',
    'MODUS · Portal': 'MODUS · Portal Ferreterías',
    'MODUS RETAIL': 'MODUS FERRETERÍAS',
    'pos-dtelite.html': 'pos.html',
    'dte-lite.html': 'dte.html'
}

for orig, new in replacements.items():
    content = content.replace(orig, new)

# 3. Modify Permissions (employee can see inventario)
perms_orig = "empleado:   {resumen:false,intel:false,ventas:true,inventario:false,pos:true,dte:false,crm:false,sistema:false,suscripcion:false,empresa:false,notificaciones:false}"
perms_new = "empleado:   {resumen:false,intel:false,ventas:true,inventario:true,pos:true,dte:false,crm:false,sistema:false,suscripcion:false,empresa:false,notificaciones:false,compras:false,proveedores:false}"
content = content.replace(perms_orig, perms_new)

if perms_orig not in content:
    content = re.sub(r'empleado:\s*\{[^}]*inventario:[^}]*\}', 'empleado: {resumen:false,intel:false,ventas:true,inventario:true,pos:true,dte:false,crm:false,sistema:false,suscripcion:false,empresa:false,notificaciones:false,compras:false,proveedores:false}', content)

# 4. Inject sidebar items
sidebar_orig = '<div class="nav-item" id="nav-finanzas" onclick="showPage(\'finanzas\')"><i class="fa-solid fa-coins"></i><span class="nav-label">Finanzas</span></div>'
sidebar_new = sidebar_orig + """
    <div class="nav-item" id="nav-kardex" onclick="showPage('kardex')"><i class="fa-solid fa-file-invoice-dollar"></i><span class="nav-label">Kardex Movimientos</span></div>
    <div class="nav-item" id="nav-compras" onclick="showPage('compras')"><i class="fa-solid fa-truck-ramp-box"></i><span class="nav-label">Compras y Costos</span></div>
    <div class="nav-item" id="nav-proveedores" onclick="showPage('proveedores')"><i class="fa-solid fa-handshake"></i><span class="nav-label">Proveedores</span></div>"""

content = content.replace(sidebar_orig, sidebar_new)

# 5. Inject CSS for customized modules
style_end = '</style>'
custom_style = """
/* --- STYLES FOR FERRETERIA EXTENSIONS --- */
.tab-btn-sub {
  padding: 6px 14px; border-radius: 8px; border: 1px solid var(--m-border);
  background: white; color: var(--m-muted); font-size: 11px; font-weight: 700;
  cursor: pointer; transition: all 0.2s;
}
.tab-btn-sub.active {
  background: var(--m-blue); color: white; border-color: var(--m-blue);
}
.ferre-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; margin-bottom: 20px;
}
.ferre-card {
  background: white; padding: 18px; border-radius: 16px; border: 1px solid var(--m-border);
  box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); display: flex; flex-direction: column; gap: 8px;
}
.ferre-card h5 { font-size: 14px; font-weight: 800; color: var(--m-text); }
.ferre-card p { font-size: 11px; color: var(--m-muted); }
.kardex-in { color: var(--m-green); font-weight: 700; }
.kardex-out { color: var(--m-red); font-weight: 700; }
.kardex-trans { color: var(--m-blue); font-weight: 700; }
</style>"""
content = content.replace(style_end, custom_style, 1)

# 6. Inject sub-navigation buttons in page-productos
ptab_tabs_orig = """      <div class="ptab-bar">
        <button class="ptab-btn active" id="ptab-btn-catalogo" onclick="switchProdTab('catalogo')"><i class="fa-solid fa-list"></i> Catálogo</button>
        <button class="ptab-btn" id="ptab-btn-stock" onclick="switchProdTab('stock')"><i class="fa-solid fa-boxes-stacked"></i> Stock Rápido</button>
        <button class="ptab-btn" id="ptab-btn-oc" onclick="switchProdTab('oc')"><i class="fa-solid fa-file-invoice"></i> Órdenes de Compra</button>
        <button class="ptab-btn" id="ptab-btn-alertas" onclick="switchProdTab('alertas')"><i class="fa-solid fa-triangle-exclamation"></i> Stock Bajo</button>
      </div>"""

ptab_tabs_new = """      <div class="ptab-bar" style="display:flex; gap:8px; overflow-x:auto; margin-bottom:16px;">
        <button class="ptab-btn active" id="ptab-btn-catalogo" onclick="switchProdTab('catalogo')"><i class="fa-solid fa-list"></i> Catálogo</button>
        <button class="ptab-btn" id="ptab-btn-stock" onclick="switchProdTab('stock')"><i class="fa-solid fa-boxes-stacked"></i> Stock Rápido</button>
        <button class="ptab-btn" id="ptab-btn-bodegas" onclick="switchProdTab('bodegas')"><i class="fa-solid fa-warehouse"></i> Bodegas</button>
        <button class="ptab-btn" id="ptab-btn-series" onclick="switchProdTab('series')"><i class="fa-solid fa-barcode"></i> Series/Equipos</button>
        <button class="ptab-btn" id="ptab-btn-lotes" onclick="switchProdTab('lotes')"><i class="fa-solid fa-tags"></i> Lotes/Químicos</button>
        <button class="ptab-btn" id="ptab-btn-alertas" onclick="switchProdTab('alertas')"><i class="fa-solid fa-triangle-exclamation"></i> Stock Bajo</button>
      </div>"""

content = content.replace(ptab_tabs_orig, ptab_tabs_new)

# 7. Inject sub-tab contents
ptab_body_orig = '<div id="ptab-contenido-stock" style="display:none">'
ptab_body_new = """
    <!-- ── TAB: BODEGAS ── -->
    <div id="ptab-contenido-bodegas" style="display:none">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px">
        <div style="font-size:13px; font-weight:800">📦 Control de Existencias en Bodegas y Sucursales</div>
        <button onclick="abrirModalTraslado()" class="btn btn-primary"><i class="fa-solid fa-arrow-right-arrow-left"></i> Transferencia entre Bodegas</button>
      </div>
      <div style="background:var(--m-surface); border:1px solid #e2e8f0; border-radius:20px; overflow:hidden">
        <table>
          <thead>
            <tr>
              <th>Producto</th>
              <th>Bodega Principal</th>
              <th>Bodega Secundaria</th>
              <th>Sucursal</th>
              <th>Exhibición</th>
              <th>Total Existencia</th>
            </tr>
          </thead>
          <tbody id="bodegas-lista-wrap">
            <tr><td colspan="6" style="text-align:center; padding:20px">Cargando existencias por bodega...</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ── TAB: SERIES ── -->
    <div id="ptab-contenido-series" style="display:none">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px">
        <div style="font-size:13px; font-weight:800">🔍 Registro de Números de Serie y Garantías de Equipos</div>
        <button onclick="abrirModalSerie()" class="btn btn-primary"><i class="fa-solid fa-plus"></i> Registrar Serie</button>
      </div>
      <div style="background:var(--m-surface); border:1px solid #e2e8f0; border-radius:20px; overflow:hidden">
        <table>
          <thead>
            <tr>
              <th>N° Serie</th>
              <th>Producto</th>
              <th>Garantía (Meses)</th>
              <th>Estado</th>
              <th>Fecha Venta</th>
              <th>Cliente / Info</th>
            </tr>
          </thead>
          <tbody id="series-lista-wrap">
            <tr><td colspan="6" style="text-align:center; padding:20px">Cargando números de serie...</td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ── TAB: LOTES ── -->
    <div id="ptab-contenido-lotes" style="display:none">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px">
        <div style="font-size:13px; font-weight:800">🏷️ Control de Lotes y Vencimiento de Químicos/Pinturas</div>
        <button onclick="abrirModalLote()" class="btn btn-primary"><i class="fa-solid fa-plus"></i> Registrar Lote</button>
      </div>
      <div style="background:var(--m-surface); border:1px solid #e2e8f0; border-radius:20px; overflow:hidden">
        <table>
          <thead>
            <tr>
              <th>Lote ID</th>
              <th>Producto</th>
              <th>Fecha Vencimiento</th>
              <th>Stock</th>
              <th>Estado</th>
            </tr>
          </thead>
          <tbody id="lotes-lista-wrap">
            <tr><td colspan="5" style="text-align:center; padding:20px">Cargando lotes...</td></tr>
          </tbody>
        </table>
      </div>
    </div>
""" + ptab_body_orig

content = content.replace(ptab_body_orig, ptab_body_new)

# 8. Inject main pages: Kardex, Compras, Proveedores
page_empresa_orig = '<div class="page" style="padding:28px" id="page-empresa">'
new_pages = """
  <!-- ════ KARDEX MOVIMIENTOS ════ -->
  <div class="page" style="padding:28px" id="page-kardex">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px">
      <div>
        <div class="pg-title">📋 Kardex General de Inventario</div>
        <div class="pg-sub">Historial cronológico de movimientos de mercancía</div>
      </div>
      <div style="display:flex; gap:8px">
        <select id="kardex-filtro-tipo" class="fil-sel" onchange="filtrarKardex(this.value)">
          <option value="">Todos los movimientos</option>
          <option value="Compra">Compras</option>
          <option value="Venta">Ventas</option>
          <option value="Ajuste">Ajustes</option>
          <option value="Traslado">Traslados</option>
        </select>
        <button onclick="exportarKardexXLSX()" class="btn btn-ghost" style="color:#059669; border-color:#a7f3d0"><i class="fa-solid fa-file-excel"></i> Exportar</button>
      </div>
    </div>
    
    <div style="background:var(--m-surface); border:1px solid #e2e8f0; border-radius:20px; overflow:hidden">
      <table>
        <thead>
          <tr>
            <th>Fecha/Hora</th>
            <th>Producto</th>
            <th>Tipo Mov.</th>
            <th>Cantidad</th>
            <th>Bodega</th>
            <th>Origen / Destino</th>
            <th>Operador</th>
          </tr>
        </thead>
        <tbody id="kardex-lista-wrap">
          <tr><td colspan="7" style="text-align:center; padding:20px">Cargando movimientos de inventario...</td></tr>
        </tbody>
      </table>
    </div>
  </div>

  <!-- ════ COMPRAS Y COSTOS ════ -->
  <div class="page" style="padding:28px" id="page-compras">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px">
      <div>
        <div class="pg-title">🛠️ Órdenes de Compra y Recepción</div>
        <div class="pg-sub">Abastecimiento de mercadería y recálculo de costos</div>
      </div>
      <button onclick="abrirModalNuevaOC()" class="btn btn-primary"><i class="fa-solid fa-plus"></i> Nueva Orden de Compra</button>
    </div>

    <div style="background:var(--m-surface); border:1px solid #e2e8f0; border-radius:20px; overflow:hidden">
      <table>
        <thead>
          <tr>
            <th>Orden ID</th>
            <th>Fecha</th>
            <th>Proveedor</th>
            <th>Monto</th>
            <th>Estado</th>
            <th>Acción</th>
          </tr>
        </thead>
        <tbody id="compras-lista-wrap">
          <tr><td colspan="6" style="text-align:center; padding:20px">Cargando órdenes de compra...</td></tr>
        </tbody>
      </table>
    </div>
  </div>

  <!-- ════ PROVEEDORES ════ -->
  <div class="page" style="padding:28px" id="page-proveedores">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px">
      <div>
        <div class="pg-title">🤝 Directorio de Proveedores</div>
        <div class="pg-sub">Gestión de distribuidores de materiales y herramientas</div>
      </div>
      <button onclick="abrirModalProveedor()" class="btn btn-primary"><i class="fa-solid fa-plus"></i> Agregar Proveedor</button>
    </div>

    <div style="background:var(--m-surface); border:1px solid #e2e8f0; border-radius:20px; overflow:hidden">
      <table>
        <thead>
          <tr>
            <th>Nombre / Razón Social</th>
            <th>NIT / NRC</th>
            <th>Contacto</th>
            <th>Teléfono</th>
            <th>Marcas</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody id="proveedores-lista-wrap">
          <tr><td colspan="6" style="text-align:center; padding:20px">Cargando proveedores...</td></tr>
        </tbody>
      </table>
    </div>
  </div>
""" + page_empresa_orig

content = content.replace(page_empresa_orig, new_pages)

# 9. Modify renderPage logic
render_page_orig = """function renderPage(id){
  if(id==='resumen')renderResumen();
  if(id==='pedidos')renderPedidos();"""

render_page_new = """function renderPage(id){
  if(id==='resumen')renderResumen();
  if(id==='pedidos')renderPedidos();
  if(id==='kardex')renderKardex();
  if(id==='compras')renderCompras();"""

content = content.replace(render_page_orig, render_page_new)

# 10. Inject product controls in the product editing form (Minimo, Maximo, Ideal, Lote control, Serie control, marcas, subcat, etc.)
minimo_field_orig = '<input type="number" class="inp" id="mp-minimo" placeholder="5" min="0">'
minimo_field_new = minimo_field_orig + """
          </div>
        </div>
        <div class="g2" style="margin-bottom:12px">
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Stock Ideal</label>
            <input type="number" class="inp" id="mp-ideal" placeholder="20" min="0">
          </div>
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Stock Máximo</label>
            <input type="number" class="inp" id="mp-maximo" placeholder="50" min="0">
          </div>
        </div>
        <div class="g2" style="margin-bottom:12px">
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Marca</label>
            <input type="text" class="inp" id="mp-marca" placeholder="Ej: Truper, Stanley">
          </div>
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Subcategoría</label>
            <input type="text" class="inp" id="mp-subcat" placeholder="Ej: Martillos, Pinturas">
          </div>
        </div>
        <div class="g2" style="margin-bottom:12px">
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Unidad de Medida Principal</label>
            <input type="text" class="inp" id="mp-unidad-pr" placeholder="Ej: Unidad, Caja, Rollo" value="Unidad">
          </div>
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Unidad Secundaria (Opcional)</label>
            <input type="text" class="inp" id="mp-unidad-sec" placeholder="Ej: Metro, Pie">
          </div>
        </div>
        <div class="g2" style="margin-bottom:12px">
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Factor de Conversión</label>
            <input type="number" class="inp" id="mp-factor" placeholder="Ej: 100" value="1">
          </div>
          <div>
            <label style="font-size:9px;font-weight:700;color:#64748b;text-transform:uppercase;display:block;margin-bottom:4px">Control Especial</label>
            <div style="display:flex; gap:10px; margin-top:8px">
              <label style="font-size:10px"><input type="checkbox" id="mp-control-serie"> Control de Series</label>
              <label style="font-size:10px"><input type="checkbox" id="mp-control-lote"> Control de Lotes</label>
            </div>
          </div>
        </div>
        <div style="font-size:10px; font-weight:800; color:var(--m-blue); margin-bottom:8px; text-transform:uppercase">Lista de Precios Múltiples</div>
        <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:6px; margin-bottom:12px">
          <div>
            <label style="font-size:8px;font-weight:700;color:#64748b;display:block;margin-bottom:2px">Contado</label>
            <input type="number" class="inp" id="mp-p-contado" placeholder="0.00" step="0.01">
          </div>
          <div>
            <label style="font-size:8px;font-weight:700;color:#64748b;display:block;margin-bottom:2px">Crédito</label>
            <input type="number" class="inp" id="mp-p-credito" placeholder="0.00" step="0.01">
          </div>
          <div>
            <label style="font-size:8px;font-weight:700;color:#64748b;display:block;margin-bottom:2px">Mayorista</label>
            <input type="number" class="inp" id="mp-p-mayorista" placeholder="0.00" step="0.01">
          </div>
          <div>
            <label style="font-size:8px;font-weight:700;color:#64748b;display:block;margin-bottom:2px">Distribuidor</label>
            <input type="number" class="inp" id="mp-p-distribuidor" placeholder="0.00" step="0.01">
          </div>
          <div>
            <label style="font-size:8px;font-weight:700;color:#64748b;display:block;margin-bottom:2px">Especial</label>
            <input type="number" class="inp" id="mp-p-especial" placeholder="0.00" step="0.01">
          </div>
"""
content = content.replace(minimo_field_orig, minimo_field_new)

# Inject JS loading in abrirModalProducto
modal_prod_js_orig = """    document.getElementById('mp-stock').value = p.stock || 0;
    document.getElementById('mp-minimo').value = p.minimo || 5;"""

modal_prod_js_new = """    document.getElementById('mp-stock').value = p.stock || 0;
    document.getElementById('mp-minimo').value = p.minimo || 5;
    document.getElementById('mp-ideal').value = p.ideal || 20;
    document.getElementById('mp-maximo').value = p.maximo || 50;
    document.getElementById('mp-marca').value = p.marca || '';
    document.getElementById('mp-subcat').value = p.subcat || '';
    document.getElementById('mp-unidad-pr').value = p.unidad_pr || 'Unidad';
    document.getElementById('mp-unidad-sec').value = p.unidad_sec || '';
    document.getElementById('mp-factor').value = p.factor_conversion || 1;
    document.getElementById('mp-control-serie').checked = !!p.serie_control;
    document.getElementById('mp-control-lote').checked = !!p.lote_control;
    document.getElementById('mp-p-contado').value = p.precio_contado || p.p || 0;
    document.getElementById('mp-p-credito').value = p.precio_credito || p.p || 0;
    document.getElementById('mp-p-mayorista').value = p.precio_mayorista || p.p || 0;
    document.getElementById('mp-p-distribuidor').value = p.precio_distribuidor || p.p || 0;
    document.getElementById('mp-p-especial').value = p.precio_especial || p.p || 0;"""

content = content.replace(modal_prod_js_orig, modal_prod_js_new)

# Clear fields
modal_prod_clear_orig = """    document.getElementById('mp-stock').value = 0;
    document.getElementById('mp-minimo').value = 5;"""

modal_prod_clear_new = """    document.getElementById('mp-stock').value = 0;
    document.getElementById('mp-minimo').value = 5;
    document.getElementById('mp-ideal').value = 20;
    document.getElementById('mp-maximo').value = 50;
    document.getElementById('mp-marca').value = '';
    document.getElementById('mp-subcat').value = '';
    document.getElementById('mp-unidad-pr').value = 'Unidad';
    document.getElementById('mp-unidad-sec').value = '';
    document.getElementById('mp-factor').value = 1;
    document.getElementById('mp-control-serie').checked = false;
    document.getElementById('mp-control-lote').checked = false;
    document.getElementById('mp-p-contado').value = '';
    document.getElementById('mp-p-credito').value = '';
    document.getElementById('mp-p-mayorista').value = '';
    document.getElementById('mp-p-distribuidor').value = '';
    document.getElementById('mp-p-especial').value = '';"""

content = content.replace(modal_prod_clear_orig, modal_prod_clear_new)

# Save obj inside _doGuardarProducto
save_prod_orig = """  var obj={n:nom,p:precio,tipo:tipoVal,sku:document.getElementById('mp-sku').value.trim(),d:document.getElementById('mp-desc').value.trim(),costo:parseFloat(document.getElementById('mp-costo').value)||0,stock:stockVal,minimo:minimoVal,sinStock:sinStock||false,incluyeIva:incluyeIva,tallas:document.getElementById('mp-tallas').value.trim(),molduras:document.getElementById('mp-molduras').value.trim(),otros:document.getElementById('mp-otros').value.trim(),imagen:imagenUrl,ubicacion:document.getElementById('mp-ubicacion')?document.getElementById('mp-ubicacion').value.trim():'', tipoItem_MH: tipoItem_MH, tipoIva_MH: tipoIva_MH};"""

save_prod_new = """  var obj={
    n:nom,
    p:precio,
    tipo:tipoVal,
    sku:document.getElementById('mp-sku').value.trim(),
    d:document.getElementById('mp-desc').value.trim(),
    costo:parseFloat(document.getElementById('mp-costo').value)||0,
    stock:stockVal,
    minimo:minimoVal,
    ideal:parseInt(document.getElementById('mp-ideal').value)||20,
    maximo:parseInt(document.getElementById('mp-maximo').value)||50,
    marca:document.getElementById('mp-marca').value.trim(),
    subcat:document.getElementById('mp-subcat').value.trim(),
    unidad_pr:document.getElementById('mp-unidad-pr').value.trim(),
    unidad_sec:document.getElementById('mp-unidad-sec').value.trim(),
    factor_conversion:parseInt(document.getElementById('mp-factor').value)||1,
    serie_control:document.getElementById('mp-control-serie').checked,
    lote_control:document.getElementById('mp-control-lote').checked,
    precio_contado:parseFloat(document.getElementById('mp-p-contado').value)||precio,
    precio_credito:parseFloat(document.getElementById('mp-p-credito').value)||precio,
    precio_mayorista:parseFloat(document.getElementById('mp-p-mayorista').value)||precio,
    precio_distribuidor:parseFloat(document.getElementById('mp-p-distribuidor').value)||precio,
    precio_especial:parseFloat(document.getElementById('mp-p-especial').value)||precio,
    sinStock:sinStock||false,
    incluyeIva:incluyeIva,
    tallas:document.getElementById('mp-tallas').value.trim(),
    molduras:document.getElementById('mp-molduras').value.trim(),
    otros:document.getElementById('mp-otros').value.trim(),
    imagen:imagenUrl,
    ubicacion:document.getElementById('mp-ubicacion')?document.getElementById('mp-ubicacion').value.trim():'', 
    tipoItem_MH: tipoItem_MH, 
    tipoIva_MH: tipoIva_MH
  };"""

content = content.replace(save_prod_orig, save_prod_new)

# Client credit inputs
dui_client_orig = '<input class="inp" id="mc-dui" placeholder="00000000-0">'
dui_client_new = dui_client_orig + """
        </div>
        <div class="g2" style="margin-top:10px">
          <div>
            <label class="fl">Límite Crédito ($)</label>
            <input type="number" class="inp" id="mc-limite" placeholder="0.00" step="0.01">
          </div>
          <div>
            <label class="fl">Días de Crédito</label>
            <input type="number" class="inp" id="mc-dias" placeholder="30" value="30">
          </div>
        </div>
        <div class="input-grp" style="margin-top:10px">
          <label class="fl">Saldo Pendiente ($)</label>
          <input type="number" class="inp" id="mc-saldo" placeholder="0.00" step="0.01">
"""
content = content.replace(dui_client_orig, dui_client_new)

# Client JS loading
client_js_orig = """    document.getElementById('mc-giro').value = c.giro || '';
    document.getElementById('mc-tel').value = c.telefono || '';"""

client_js_new = """    document.getElementById('mc-giro').value = c.giro || '';
    document.getElementById('mc-tel').value = c.telefono || '';
    document.getElementById('mc-limite').value = c.limite_credito || 0;
    document.getElementById('mc-dias').value = c.dias_credito || 30;
    document.getElementById('mc-saldo').value = c.saldo_pendiente || 0;"""

content = content.replace(client_js_orig, client_js_new)

# Client clear
client_clear_orig = """    document.getElementById('mc-giro').value = '';
    document.getElementById('mc-tel').value = '';"""

client_clear_new = """    document.getElementById('mc-giro').value = '';
    document.getElementById('mc-tel').value = '';
    document.getElementById('mc-limite').value = '';
    document.getElementById('mc-dias').value = '30';
    document.getElementById('mc-saldo').value = '0';"""

content = content.replace(client_clear_orig, client_clear_new)

# Save client
client_save_orig = """  var obj={nombre:nombre,dui:dui,nit:nit,nrc:nrc,giro:giro,telefono:tel,direccion:dir,correo:correo};"""
client_save_new = """  var obj={
    nombre:nombre,
    dui:dui,
    nit:nit,
    nrc:nrc,
    giro:giro,
    telefono:tel,
    direccion:dir,
    correo:correo,
    limite_credito: parseFloat(document.getElementById('mc-limite').value) || 0,
    dias_credito: parseInt(document.getElementById('mc-dias').value) || 30,
    saldo_pendiente: parseFloat(document.getElementById('mc-saldo').value) || 0
  };"""
content = content.replace(client_save_orig, client_save_new)

# Custom JS functions to append
custom_js = """
// =============================================================================
// ── FERRETERÍA EXTENSIONS: DATABASE PATHS & UTILITIES ──
// =============================================================================
R.bodegas = function() { return 'negocios/' + negocioID + '/bodegas'; };
R.lotes = function() { return 'negocios/' + negocioID + '/lotes'; };
R.series = function() { return 'negocios/' + negocioID + '/series'; };
R.kardex = function() { return 'negocios/' + negocioID + '/kardex'; };
R.compras = function() { return 'negocios/' + negocioID + '/ordenes_compra'; };

let _Bodegas = {};
let _Lotes = {};
let _Series = {};
let _Kardex = {};
let _Compras = {};

// Register Firebase listeners for the new nodes
db.ref(R.bodegas()).on('value', s => { _Bodegas = s.val() || {}; if (typeof activePage !== 'undefined' && activePage === 'productos') renderBodegas(); });
db.ref(R.lotes()).on('value', s => { _Lotes = s.val() || {}; if (typeof activePage !== 'undefined' && activePage === 'productos') renderLotes(); });
db.ref(R.series()).on('value', s => { _Series = s.val() || {}; if (typeof activePage !== 'undefined' && activePage === 'productos') renderSeries(); });
db.ref(R.kardex()).on('value', s => { _Kardex = s.val() || {}; if (typeof activePage !== 'undefined' && activePage === 'kardex') renderKardex(); });
db.ref(R.compras()).on('value', s => { _Compras = s.val() || {}; if (typeof activePage !== 'undefined' && activePage === 'compras') renderCompras(); });

let activeProdTab = 'catalogo';

function switchProdTab(tabId) {
  activeProdTab = tabId;
  document.querySelectorAll('#page-productos .ptab-btn').forEach(btn => btn.classList.remove('active'));
  const activeBtn = document.getElementById('ptab-btn-' + tabId);
  if (activeBtn) activeBtn.classList.add('active');
  
  // Hide all sub-contents
  ['catalogo', 'stock', 'bodegas', 'series', 'lotes', 'oc', 'alertas'].forEach(id => {
    const el = document.getElementById('ptab-contenido-' + id);
    if (el) el.style.display = 'none';
  });
  
  const activeCont = document.getElementById('ptab-contenido-' + tabId);
  if (activeCont) activeCont.style.display = 'block';
  
  // Render functions
  if (tabId === 'bodegas') renderBodegas();
  if (tabId === 'series') renderSeries();
  if (tabId === 'lotes') renderLotes();
  if (tabId === 'alertas') renderAlertasStock();
  if (tabId === 'oc') renderOrdenes();
}

// =============================================================================
// ── KARDEX LEDGER ──
// =============================================================================
let _kardexFiltro = '';
function renderKardex() {
  const tbody = document.getElementById('kardex-lista-wrap');
  if (!tbody) return;
  
  const lista = Object.values(_Kardex).sort((a,b) => b.fecha.localeCompare(a.fecha));
  const filtrados = _kardexFiltro ? lista.filter(m => m.tipo === _kardexFiltro) : lista;
  
  if (!filtrados.length) {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:20px; color:#94a3b8">Sin registros de movimientos</td></tr>';
    return;
  }
  
  tbody.innerHTML = filtrados.map(m => {
    let cantClass = 'kardex-in';
    let cantSign = '+';
    if (m.cantidad < 0) {
      cantClass = 'kardex-out';
      cantSign = '';
    } else if (m.tipo === 'Traslado') {
      cantClass = 'kardex-trans';
      cantSign = '';
    }
    
    return `<tr>
      <td class="td-mono">${new Date(m.fecha).toLocaleString()}</td>
      <td style="font-weight:700">${m.producto}</td>
      <td><span class="badge ${m.tipo.toLowerCase()}">${m.tipo}</span></td>
      <td class="${cantClass}">${cantSign}${m.cantidad}</td>
      <td>${m.bodega || 'Principal'}</td>
      <td>${m.origen_destino || '—'}</td>
      <td style="font-size:11px">${m.usuario || 'Operador'}</td>
    </tr>`;
  }).join('');
}

function filtrarKardex(val) {
  _kardexFiltro = val;
  renderKardex();
}

function registrarKardex(producto, tipo, cantidad, bodega, origenDestino, usuario) {
  const key = db.ref().child(R.kardex()).push().key;
  const record = {
    fecha: new Date().toISOString(),
    producto: producto,
    tipo: tipo,
    cantidad: parseFloat(cantidad),
    bodega: bodega || 'Principal',
    origen_destino: origenDestino || '',
    usuario: usuario || (_session ? _session.nombre : 'Operador')
  };
  return db.ref(R.kardex() + '/' + key).set(record);
}

function exportarKardexXLSX() {
  const data = Object.values(_Kardex).map(m => ({
    Fecha: new Date(m.fecha).toLocaleString(),
    Producto: m.producto,
    Tipo: m.tipo,
    Cantidad: m.cantidad,
    Bodega: m.bodega,
    'Origen/Destino': m.origen_destino,
    Operador: m.usuario
  }));
  const ws = XLSX.utils.json_to_sheet(data);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, "Kardex");
  XLSX.writeFile(wb, "Kardex_Ferreteria.xlsx");
}

// =============================================================================
// ── CONTROL DE BODEGAS ──
// =============================================================================
function renderBodegas() {
  const tbody = document.getElementById('bodegas-lista-wrap');
  if (!tbody) return;
  
  let html = '';
  Object.entries(_Pr).forEach(([cat, prods]) => {
    const arr = Array.isArray(prods) ? prods.map((p,i) => [i,p]) : Object.entries(prods);
    arr.forEach(([idx, p]) => {
      if (!p) return;
      const refKey = cat + '_' + idx;
      const b = _Bodegas[refKey] || { principal: p.stock || 0, secundaria: 0, sucursal: 0, exhibicion: 0 };
      const total = (parseInt(b.principal)||0) + (parseInt(b.secundaria)||0) + (parseInt(b.sucursal)||0) + (parseInt(b.exhibicion)||0);
      
      html += `<tr>
        <td style="font-weight:700">${p.n} <span style="font-weight:400; font-size:10px; color:#64748b">(${cat})</span></td>
        <td class="td-mono" style="text-align:center">${b.principal || 0}</td>
        <td class="td-mono" style="text-align:center">${b.secundaria || 0}</td>
        <td class="td-mono" style="text-align:center">${b.sucursal || 0}</td>
        <td class="td-mono" style="text-align:center">${b.exhibicion || 0}</td>
        <td class="td-mono" style="text-align:center; font-weight:800; color:var(--m-blue)">${total}</td>
      </tr>`;
    });
  });
  
  tbody.innerHTML = html || '<tr><td colspan="6" style="text-align:center; padding:20px">No hay productos registrados</td></tr>';
}

function abrirModalTraslado() {
  const modalHTML = `
    <div class="ov open" id="m-traslado">
      <div class="modal-box" style="max-width:450px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:16px">📦 Transferencia entre Bodegas</h3>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Seleccionar Producto</label>
          <select id="mt-prod" class="inp" style="width:100%"></select>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:12px">
          <div>
            <label class="fl">Desde Origen</label>
            <select id="mt-orig" class="inp">
              <option value="principal">Bodega Principal</option>
              <option value="secundaria">Bodega Secundaria</option>
              <option value="sucursal">Sucursal</option>
              <option value="exhibicion">Exhibición</option>
            </select>
          </div>
          <div>
            <label class="fl">Hacia Destino</label>
            <select id="mt-dest" class="inp">
              <option value="exhibicion">Exhibición</option>
              <option value="principal">Bodega Principal</option>
              <option value="secundaria">Bodega Secundaria</option>
              <option value="sucursal">Sucursal</option>
            </select>
          </div>
        </div>
        <div class="input-grp" style="margin-bottom:20px">
          <label class="fl">Cantidad a Trasladar</label>
          <input type="number" id="mt-qty" class="inp" min="1" value="1">
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarModalTraslado()">Cancelar</button>
          <button class="btn btn-primary" onclick="procesarTraslado()">Confirmar Traslado</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
  
  const sel = document.getElementById('mt-prod');
  let options = '';
  Object.entries(_Pr).forEach(([cat, prods]) => {
    const arr = Array.isArray(prods) ? prods.map((p,i) => [i,p]) : Object.entries(prods);
    arr.forEach(([idx, p]) => {
      if (!p) return;
      options += `<option value="${cat}_${idx}">${p.n} (${p.stock || 0} disp.)</option>`;
    });
  });
  sel.innerHTML = options;
}

function cerrarModalTraslado() {
  const el = document.getElementById('m-traslado');
  if (el) el.remove();
}

function procesarTraslado() {
  const pRef = document.getElementById('mt-prod').value;
  const orig = document.getElementById('mt-orig').value;
  const dest = document.getElementById('mt-dest').value;
  const qty = parseInt(document.getElementById('mt-qty').value) || 0;
  
  if (orig === dest) {
    toast('Origen y destino deben ser diferentes', 'err');
    return;
  }
  if (qty <= 0) {
    toast('Ingresa una cantidad válida', 'err');
    return;
  }
  
  const b = _Bodegas[pRef] || { principal: 0, secundaria: 0, sucursal: 0, exhibicion: 0 };
  const currentOrigVal = parseInt(b[orig]) || 0;
  
  if (currentOrigVal < qty) {
    toast('Stock insuficiente en origen (' + currentOrigVal + ' disp.)', 'err');
    return;
  }
  
  b[orig] = currentOrigVal - qty;
  b[dest] = (parseInt(b[dest]) || 0) + qty;
  
  db.ref(R.bodegas() + '/' + pRef).set(b).then(() => {
    const total = b.principal + b.secundaria + b.sucursal + b.exhibicion;
    const parts = pRef.split('_');
    const cat = parts[0];
    const idx = parts[1];
    
    db.ref(R.productos() + '/' + cat + '/' + idx + '/stock').set(total).then(() => {
      const pOriginal = _Pr[cat] && _Pr[cat][idx];
      const skuKey = pOriginal && pOriginal.sku ? 'sku_' + pOriginal.sku.replace(/[^a-zA-Z0-9]/g,'_') : null;
      const skid = skuKey || ('prod_' + cat.replace(/[^a-zA-Z0-9]/g,'_') + '_' + idx);
      db.ref('negocios/' + negocioID + '/stock/' + skid + '/stock').set(total);
      
      const prodName = pOriginal ? pOriginal.n : pRef;
      const desc = `Traslado de ${orig.toUpperCase()} a ${dest.toUpperCase()}`;
      registrarKardex(prodName, 'Traslado', qty, orig.toUpperCase(), desc);
      
      toast('Traslado procesado correctamente', 'ok');
      cerrarModalTraslado();
      renderBodegas();
    });
  });
}

// =============================================================================
// ── SERIES & MACHINERY ──
// =============================================================================
function renderSeries() {
  const tbody = document.getElementById('series-lista-wrap');
  if (!tbody) return;
  
  const lista = Object.values(_Series);
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:20px; color:#94a3b8">Sin números de serie registrados</td></tr>';
    return;
  }
  
  tbody.innerHTML = lista.map(s => {
    const parts = s.producto_ref.split('_');
    const prod = _Pr[parts[0]] && _Pr[parts[0]][parts[1]];
    const prodName = prod ? prod.n : s.producto_ref;
    const badgeColor = s.estado === 'Disponible' ? 'var(--m-green)' : 'var(--m-muted)';
    
    return `<tr>
      <td class="td-mono" style="font-weight:700">${s.numero_serie}</td>
      <td>${prodName}</td>
      <td style="text-align:center">${s.garantia_meses || 12}</td>
      <td><span style="background:${badgeColor}20; color:${badgeColor}; font-size:9.5px; font-weight:800; padding:2px 8px; border-radius:12px">${s.estado}</span></td>
      <td class="td-mono">${s.fecha_venta || '—'}</td>
      <td style="font-size:11px">${s.cliente_info || '—'}</td>
    </tr>`;
  }).join('');
}

function abrirModalSerie() {
  const modalHTML = `
    <div class="ov open" id="m-serie">
      <div class="modal-box" style="max-width:400px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:16px">🔍 Registrar Número de Serie</h3>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Producto (Maquinaria/Equipo)</label>
          <select id="ms-prod" class="inp" style="width:100%"></select>
        </div>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Número de Serie (SN)</label>
          <input type="text" id="ms-sn" class="inp" placeholder="Ej: SN-DEWALT-123456">
        </div>
        <div class="input-grp" style="margin-bottom:20px">
          <label class="fl">Meses de Garantía</label>
          <input type="number" id="ms-gar" class="inp" min="0" value="12">
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarModalSerie()">Cancelar</button>
          <button class="btn btn-primary" onclick="guardarSerie()">Guardar Serie</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
  
  const sel = document.getElementById('ms-prod');
  let options = '';
  Object.entries(_Pr).forEach(([cat, prods]) => {
    const arr = Array.isArray(prods) ? prods.map((p,i) => [i,p]) : Object.entries(prods);
    arr.forEach(([idx, p]) => {
      if (!p || !p.serie_control) return;
      options += `<option value="${cat}_${idx}">${p.n}</option>`;
    });
  });
  if (!options) options = '<option value="">No hay productos que requieran serie</option>';
  sel.innerHTML = options;
}

function cerrarModalSerie() {
  const el = document.getElementById('m-serie');
  if (el) el.remove();
}

function guardarSerie() {
  const pRef = document.getElementById('ms-prod').value;
  const sn = document.getElementById('ms-sn').value.trim();
  const gar = parseInt(document.getElementById('ms-gar').value) || 0;
  
  if (!pRef) {
    toast('No hay un producto seleccionado', 'err');
    return;
  }
  if (!sn) {
    toast('Ingresa el número de serie', 'err');
    return;
  }
  
  const record = {
    numero_serie: sn,
    producto_ref: pRef,
    garantia_meses: gar,
    estado: 'Disponible',
    fecha_venta: '',
    cliente_info: ''
  };
  
  db.ref(R.series() + '/' + sn).set(record).then(() => {
    toast('Número de serie ' + sn + ' registrado', 'ok');
    cerrarModalSerie();
    renderSeries();
  });
}

// =============================================================================
// ── LOTES & VENCIMIENTOS ──
// =============================================================================
function renderLotes() {
  const tbody = document.getElementById('lotes-lista-wrap');
  if (!tbody) return;
  
  const lista = Object.values(_Lotes);
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:20px; color:#94a3b8">Sin lotes registrados</td></tr>';
    return;
  }
  
  const hoy = new Date();
  const dentro30d = new Date(hoy.getTime() + 30 * 86400000);
  
  tbody.innerHTML = lista.map(l => {
    const parts = l.producto_ref.split('_');
    const prod = _Pr[parts[0]] && _Pr[parts[0]][parts[1]];
    const prodName = prod ? prod.n : l.producto_ref;
    const vencDate = new Date(l.fecha_vencimiento);
    let badgeText = 'Vigente';
    let badgeColor = 'var(--m-green)';
    
    if (vencDate <= hoy) {
      badgeText = 'Vencido 🚫';
      badgeColor = 'var(--m-red)';
    } else if (vencDate <= dentro30d) {
      badgeText = 'Por vencer ⚠️';
      badgeColor = '#d97706';
    }
    
    return `<tr>
      <td class="td-mono" style="font-weight:700">${l.lote}</td>
      <td>${prodName}</td>
      <td class="td-mono">${l.fecha_vencimiento}</td>
      <td class="td-mono">${l.stock || 0}</td>
      <td><span style="background:${badgeColor}20; color:${badgeColor}; font-size:9.5px; font-weight:800; padding:2px 8px; border-radius:12px">${badgeText}</span></td>
    </tr>`;
  }).join('');
}

function abrirModalLote() {
  const modalHTML = `
    <div class="ov open" id="m-lote">
      <div class="modal-box" style="max-width:400px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:16px">🏷️ Registrar Lote de Producto</h3>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Producto (Pinturas/Químicos/Adhesivos)</label>
          <select id="ml-prod" class="inp" style="width:100%"></select>
        </div>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Código de Lote</label>
          <input type="text" id="ml-code" class="inp" placeholder="Ej: LOT-304B">
        </div>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Fecha de Vencimiento</label>
          <input type="date" id="ml-venc" class="inp">
        </div>
        <div class="input-grp" style="margin-bottom:20px">
          <label class="fl">Stock Inicial de Lote</label>
          <input type="number" id="ml-stock" class="inp" min="1" value="10">
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarModalLote()">Cancelar</button>
          <button class="btn btn-primary" onclick="guardarLote()">Guardar Lote</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
  
  const sel = document.getElementById('ml-prod');
  let options = '';
  Object.entries(_Pr).forEach(([cat, prods]) => {
    const arr = Array.isArray(prods) ? prods.map((p,i) => [i,p]) : Object.entries(prods);
    arr.forEach(([idx, p]) => {
      if (!p || !p.lote_control) return;
      options += `<option value="${cat}_${idx}">${p.n}</option>`;
    });
  });
  if (!options) options = '<option value="">No hay productos que requieran lote</option>';
  sel.innerHTML = options;
}

function cerrarModalLote() {
  const el = document.getElementById('m-lote');
  if (el) el.remove();
}

function guardarLote() {
  const pRef = document.getElementById('ml-prod').value;
  const code = document.getElementById('ml-code').value.trim();
  const venc = document.getElementById('ml-venc').value;
  const stock = parseInt(document.getElementById('ml-stock').value) || 0;
  
  if (!pRef) {
    toast('No hay un producto seleccionado', 'err');
    return;
  }
  if (!code) {
    toast('Ingresa el código del lote', 'err');
    return;
  }
  if (!venc) {
    toast('Selecciona la fecha de vencimiento', 'err');
    return;
  }
  
  const key = db.ref().child(R.lotes()).push().key;
  const record = {
    id: key,
    lote: code,
    producto_ref: pRef,
    fecha_vencimiento: venc,
    stock: stock
  };
  
  db.ref(R.lotes() + '/' + key).set(record).then(() => {
    const parts = pRef.split('_');
    const cat = parts[0];
    const idx = parts[1];
    
    db.ref(R.bodegas() + '/' + pRef).once('value', s => {
      const b = s.val() || { principal: 0, secundaria: 0, sucursal: 0, exhibicion: 0 };
      b.principal = (parseInt(b.principal)||0) + stock;
      
      db.ref(R.bodegas() + '/' + pRef).set(b).then(() => {
        const total = b.principal + b.secundaria + b.sucursal + b.exhibicion;
        db.ref(R.productos() + '/' + cat + '/' + idx + '/stock').set(total).then(() => {
          const pOriginal = _Pr[cat] && _Pr[cat][idx];
          const skuKey = pOriginal && pOriginal.sku ? 'sku_' + pOriginal.sku.replace(/[^a-zA-Z0-9]/g,'_') : null;
          const skid = skuKey || ('prod_' + cat.replace(/[^a-zA-Z0-9]/g,'_') + '_' + idx);
          db.ref('negocios/' + negocioID + '/stock/' + skid + '/stock').set(total);
          
          const prodName = pOriginal ? pOriginal.n : pRef;
          registrarKardex(prodName, 'Compra', stock, 'PRINCIPAL', 'Entrada por lote nuevo ' + code);
          
          toast('Lote ' + code + ' guardado y stock actualizado', 'ok');
          cerrarModalLote();
          renderLotes();
        });
      });
    });
  });
}

// =============================================================================
// ── COMPRAS & COSTOS ──
// =============================================================================
function renderCompras() {
  const tbody = document.getElementById('compras-lista-wrap');
  if (!tbody) return;
  
  const lista = Object.values(_Compras).sort((a,b) => b.fecha.localeCompare(a.fecha));
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:20px; color:#94a3b8">Sin órdenes de compra registradas</td></tr>';
    return;
  }
  
  tbody.innerHTML = lista.map(c => {
    let btnHTML = '';
    let statusClass = 'badge-pending';
    if (c.estado === 'Creada') {
      btnHTML = `<button class="tbb" onclick="aprobarOC('${c.id}')" style="color:#059669; padding:4px 8px; font-size:10px">Aprobar</button>`;
      statusClass = 'badge-pending';
    } else if (c.estado === 'Aprobada') {
      btnHTML = `<button class="tbb" onclick="abrirRecepcionOC('${c.id}')" style="color:var(--m-blue); padding:4px 8px; font-size:10px"><i class="fa-solid fa-boxes-packing"></i> Recibir</button>`;
      statusClass = 'badge-active';
    } else {
      btnHTML = `<span style="font-size:10px; color:#94a3b8">Completado</span>`;
      statusClass = 'badge-done';
    }
    
    return `<tr>
      <td class="td-mono" style="font-weight:700">${c.id}</td>
      <td class="td-mono">${c.fecha}</td>
      <td style="font-weight:700">${c.proveedor}</td>
      <td class="td-mono">$${(parseFloat(c.total)||0).toFixed(2)}</td>
      <td><span class="badge ${statusClass}">${c.estado}</span></td>
      <td>${btnHTML}</td>
    </tr>`;
  }).join('');
}

function abrirModalNuevaOC() {
  const modalHTML = `
    <div class="ov open" id="m-nueva-oc">
      <div class="modal-box" style="max-width:550px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:16px">🛠️ Crear Orden de Compra</h3>
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Proveedor</label>
          <select id="moc-prov" class="inp" style="width:100%"></select>
        </div>
        <div class="sep" style="margin:12px 0"></div>
        <div style="font-size:11px; font-weight:800; margin-bottom:8px">AGREGAR ÍTEM</div>
        <div style="display:grid; grid-template-columns:2fr 1fr 1fr; gap:8px; margin-bottom:12px">
          <select id="moc-prod" class="inp"></select>
          <input type="number" id="moc-cost" class="inp" placeholder="Costo Unit." step="0.01">
          <input type="number" id="moc-qty" class="inp" placeholder="Cant." value="1">
        </div>
        <button class="btn btn-ghost" style="width:100%; margin-bottom:12px" onclick="agregarItemOC()">+ Agregar a la orden</button>
        
        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:10px; margin-bottom:20px; max-height:150px; overflow-y:auto">
          <table style="font-size:11px">
            <thead>
              <tr><th>Producto</th><th>Costo</th><th>Cant.</th><th>Subtotal</th><th>✕</th></tr>
            </thead>
            <tbody id="moc-items-table">
              <tr><td colspan="5" style="text-align:center; padding:10px; color:#94a3b8">No hay ítems agregados</td></tr>
            </tbody>
          </table>
        </div>
        
        <div style="display:flex; justify-content:space-between; font-weight:800; font-size:14px; margin-bottom:20px">
          <span>TOTAL ESTIMADO:</span>
          <span id="moc-total-txt">$0.00</span>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarModalNuevaOC()">Cancelar</button>
          <button class="btn btn-primary" onclick="guardarNuevaOC()">Crear Orden</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
  
  db.ref('negocios/'+negocioID+'/proveedores').once('value', s => {
    const pvs = s.val() || {};
    const provSel = document.getElementById('moc-prov');
    provSel.innerHTML = Object.values(pvs).map(p => `<option value="${p.nombre}">${p.nombre}</option>`).join('') || '<option value="">No hay proveedores registrados</option>';
  });
  
  const prodSel = document.getElementById('moc-prod');
  let prodOptions = '';
  Object.entries(_Pr).forEach(([cat, prods]) => {
    const arr = Array.isArray(prods) ? prods.map((p,i) => [i,p]) : Object.entries(prods);
    arr.forEach(([idx, p]) => {
      if (!p) return;
      prodOptions += `<option value="${cat}_${idx}" data-cost="${p.costo || 0}">${p.n}</option>`;
    });
  });
  prodSel.innerHTML = prodOptions;
  
  prodSel.onchange = function() {
    const selected = prodSel.options[prodSel.selectedIndex];
    document.getElementById('moc-cost').value = parseFloat(selected.dataset.cost || 0).toFixed(2);
  };
  if (prodSel.options.length) prodSel.onchange();
  
  window._ocItemsTemp = [];
  window.agregarItemOC = function() {
    const pSel = document.getElementById('moc-prod');
    const pRef = pSel.value;
    const pName = pSel.options[pSel.selectedIndex].text;
    const cost = parseFloat(document.getElementById('moc-cost').value) || 0;
    const qty = parseInt(document.getElementById('moc-qty').value) || 0;
    
    if (qty <= 0 || cost <= 0) {
      toast('Ingresa cantidad y costo válidos', 'err');
      return;
    }
    
    window._ocItemsTemp.push({ producto_ref: pRef, desc: pName, costo: cost, cantidad: qty, subtotal: cost * qty });
    renderMocItems();
  };
  
  window.eliminarItemOC = function(idx) {
    window._ocItemsTemp.splice(idx, 1);
    renderMocItems();
  };
  
  function renderMocItems() {
    const tbody = document.getElementById('moc-items-table');
    if (window._ocItemsTemp.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:10px; color:#94a3b8">No hay ítems agregados</td></tr>';
      document.getElementById('moc-total-txt').textContent = '$0.00';
      return;
    }
    
    tbody.innerHTML = window._ocItemsTemp.map((it, i) => `<tr>
      <td>${it.desc}</td>
      <td>$${it.costo.toFixed(2)}</td>
      <td>${it.cantidad}</td>
      <td>$${it.subtotal.toFixed(2)}</td>
      <td><button onclick="eliminarItemOC(${i})" style="border:none; background:none; color:red; cursor:pointer">✕</button></td>
    </tr>`).join('');
    
    const total = window._ocItemsTemp.reduce((sum, it) => sum + it.subtotal, 0);
    document.getElementById('moc-total-txt').textContent = '$' + total.toFixed(2);
  }
}

function cerrarModalNuevaOC() {
  const el = document.getElementById('m-nueva-oc');
  if (el) el.remove();
  delete window._ocItemsTemp;
  delete window.agregarItemOC;
  delete window.eliminarItemOC;
}

function guardarNuevaOC() {
  const prov = document.getElementById('moc-prov').value;
  if (!prov) {
    toast('Selecciona un proveedor', 'err');
    return;
  }
  if (!window._ocItemsTemp || window._ocItemsTemp.length === 0) {
    toast('Agrega ítems a la orden de compra', 'err');
    return;
  }
  
  const id = 'OC-' + Date.now().toString().slice(-6);
  const total = window._ocItemsTemp.reduce((sum, it) => sum + it.subtotal, 0);
  
  const record = {
    id: id,
    fecha: new Date().toISOString().slice(0, 10),
    proveedor: prov,
    items: window._ocItemsTemp,
    total: total,
    estado: 'Creada'
  };
  
  db.ref(R.compras() + '/' + id).set(record).then(() => {
    toast('Orden de Compra ' + id + ' creada', 'ok');
    cerrarModalNuevaOC();
    renderCompras();
  });
}

function aprobarOC(id) {
  if (!confirm('¿Aprobar la Orden de Compra ' + id + '?')) return;
  db.ref(R.compras() + '/' + id + '/estado').set('Aprobada').then(() => {
    toast('Orden de Compra ' + id + ' aprobada', 'ok');
    renderCompras();
  });
}

function abrirRecepcionOC(id) {
  const oc = _Compras[id];
  if (!oc) return;
  
  const modalHTML = `
    <div class="ov open" id="m-recepcion-oc">
      <div class="modal-box" style="max-width:550px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:12px">📦 Recepción de Mercadería: ${id}</h3>
        <p style="font-size:12px; color:var(--m-muted); margin-bottom:16px">Confirma las cantidades recibidas de cada producto.</p>
        
        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:10px; margin-bottom:20px; max-height:250px; overflow-y:auto">
          <table>
            <thead>
              <tr><th>Producto</th><th>Solicitado</th><th>Recibido</th></tr>
            </thead>
            <tbody>
              ${oc.items.map((it, i) => `<tr>
                <td style="font-weight:700">${it.desc}</td>
                <td style="text-align:center">${it.cantidad}</td>
                <td>
                  <input type="number" id="rec-qty-${i}" class="inp" style="width:70px; text-align:center" value="${it.cantidad}" min="0">
                </td>
              </tr>`).join('')}
            </tbody>
          </table>
        </div>
        
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarRecepcionOC()">Cancelar</button>
          <button class="btn btn-primary" onclick="procesarRecepcionOC('${id}')">Confirmar e Ingresar Stock</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
}

function cerrarRecepcionOC() {
  const el = document.getElementById('m-recepcion-oc');
  if (el) el.remove();
}

function procesarRecepcionOC(id) {
  const oc = _Compras[id];
  if (!oc) return;
  
  const itemsUpdates = [];
  const promises = [];
  
  for (let i = 0; i < oc.items.length; i++) {
    const qtyRec = parseInt(document.getElementById('rec-qty-' + i).value) || 0;
    if (qtyRec > 0) {
      itemsUpdates.push({ ...oc.items[i], qtyRec: qtyRec });
    }
  }
  
  if (itemsUpdates.length === 0) {
    toast('No se ha registrado ninguna cantidad recibida', 'err');
    return;
  }
  
  itemsUpdates.forEach(it => {
    const parts = it.producto_ref.split('_');
    const cat = parts[0];
    const idx = parts[1];
    
    const pPromise = db.ref(R.productos() + '/' + cat + '/' + idx).once('value').then(snap => {
      const p = snap.val();
      if (!p) return;
      
      const oldStock = parseInt(p.stock) || 0;
      const oldCost = parseFloat(p.costo) || 0;
      const newStock = oldStock + it.qtyRec;
      
      let newCost = oldCost;
      if (newStock > 0) {
        newCost = ((oldStock * oldCost) + (it.qtyRec * it.costo)) / newStock;
      }
      
      const updates = {
        stock: newStock,
        costo: parseFloat(newCost.toFixed(4))
      };
      
      return db.ref(R.productos() + '/' + cat + '/' + idx).update(updates).then(() => {
        const skuKey = p.sku ? 'sku_' + p.sku.replace(/[^a-zA-Z0-9]/g,'_') : null;
        const skid = skuKey || ('prod_' + cat.replace(/[^a-zA-Z0-9]/g,'_') + '_' + idx);
        db.ref('negocios/' + negocioID + '/stock/' + skid + '/stock').set(newStock);
        db.ref('negocios/' + negocioID + '/stock/' + skid + '/costo').set(parseFloat(newCost.toFixed(4)));
        
        return db.ref(R.bodegas() + '/' + it.producto_ref).once('value').then(bSnap => {
          const b = bSnap.val() || { principal: 0, secundaria: 0, sucursal: 0, exhibicion: 0 };
          b.principal = (parseInt(b.principal) || 0) + it.qtyRec;
          return db.ref(R.bodegas() + '/' + it.producto_ref).set(b);
        }).then(() => {
          return registrarKardex(p.n, 'Compra', it.qtyRec, 'PRINCIPAL', 'Recepción de OC: ' + id);
        });
      });
    });
    
    promises.push(pPromise);
  });
  
  const ocUpdatePromise = db.ref(R.compras() + '/' + id + '/estado').set('Recibida');
  promises.push(ocUpdatePromise);
  
  Promise.all(promises).then(() => {
    toast('Mercadería recibida e ingresada al Kardex', 'ok');
    cerrarRecepcionOC();
    renderCompras();
  }).catch(err => {
    toast('Error al procesar la recepción: ' + err.message, 'err');
  });
}

// =============================================================================
// ── CLIENTES, CRÉDITOS Y ABONOS ──
// =============================================================================
function abrirAbonoCliente(key) {
  const c = _C[key];
  if (!c) return;
  
  const modalHTML = `
    <div class="ov open" id="m-abono-cliente">
      <div class="modal-box" style="max-width:400px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:8px">💰 Registro de Abono</h3>
        <p style="font-size:13px; font-weight:800; color:var(--m-blue); margin-bottom:16px">${c.nombre}</p>
        
        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:12px; margin-bottom:16px; display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <div>
            <div style="font-size:9px; color:#94a3b8; font-weight:800; text-transform:uppercase">Límite Crédito</div>
            <div style="font-size:16px; font-weight:900">$${(parseFloat(c.limite_credito)||0).toFixed(2)}</div>
          </div>
          <div>
            <div style="font-size:9px; color:#94a3b8; font-weight:800; text-transform:uppercase">Saldo Pendiente</div>
            <div style="font-size:16px; font-weight:900; color:var(--m-red)">$${(parseFloat(c.saldo_pendiente)||0).toFixed(2)}</div>
          </div>
        </div>
        
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Monto del Abono ($)</label>
          <input type="number" id="ma-monto" class="inp" placeholder="0.00" step="0.01">
        </div>
        
        <div class="input-grp" style="margin-bottom:20px">
          <label class="fl">Forma de Pago</label>
          <select id="ma-fp" class="inp">
            <option value="Efectivo">Efectivo</option>
            <option value="Tarjeta">Tarjeta de Crédito/Débito</option>
            <option value="Transferencia">Transferencia Bancaria</option>
          </select>
        </div>
        
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarAbonoCliente()">Cancelar</button>
          <button class="btn btn-primary" onclick="guardarAbonoCliente('${key}')">Registrar Abono</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
}

function cerrarAbonoCliente() {
  const el = document.getElementById('m-abono-cliente');
  if (el) el.remove();
}

function guardarAbonoCliente(key) {
  const c = _C[key];
  if (!c) return;
  
  const monto = parseFloat(document.getElementById('ma-monto').value) || 0;
  const fp = document.getElementById('ma-fp').value;
  
  if (monto <= 0) {
    toast('Ingresa un monto de abono válido', 'err');
    return;
  }
  
  const saldoActual = parseFloat(c.saldo_pendiente) || 0;
  if (monto > saldoActual) {
    if (!confirm('El abono ($' + monto + ') es mayor al saldo pendiente ($' + saldoActual + '). ¿Deseas aplicar un saldo a favor del cliente?')) {
      return;
    }
  }
  
  const nuevoSaldo = Math.max(0, saldoActual - monto);
  const paymentKey = db.ref().child('negocios/' + negocioID + '/clientes/' + key + '/historial_pagos').push().key;
  
  const abonoRecord = {
    fecha: new Date().toISOString(),
    monto: monto,
    forma_pago: fp,
    usuario: _session ? _session.nombre : 'Operador'
  };
  
  const promises = [];
  
  promises.push(db.ref('negocios/' + negocioID + '/clientes/' + key + '/saldo_pendiente').set(nuevoSaldo));
  promises.push(db.ref('negocios/' + negocioID + '/clientes/' + key + '/historial_pagos/' + paymentKey).set(abonoRecord));
  
  const finKey = 'ING-' + Date.now();
  const finRecord = {
    id: finKey,
    fecha: new Date().toISOString().slice(0,10),
    monto: monto,
    descripcion: 'Abono de cliente crédito: ' + c.nombre,
    categoria: 'Abono Crédito',
    forma_pago: fp,
    usuario: _session ? _session.nombre : 'Operador'
  };
  promises.push(db.ref('negocios/' + negocioID + '/otros_ingresos/' + new Date().toISOString().slice(0,7) + '/' + finKey).set(finRecord));
  
  Promise.all(promises).then(() => {
    toast('Abono registrado con éxito. Nuevo saldo: $' + nuevoSaldo.toFixed(2), 'ok');
    cerrarAbonoCliente();
    
    db.ref(R.clientes()).once('value', snap => {
      _C = snap.val() || {};
      renderClientes();
    });
  });
}

function descargarEstadoCuentaPDF(key) {
  const c = _C[key];
  if (!c) return;
  
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF();
  
  doc.setFont("helvetica", "bold");
  doc.setFontSize(18);
  doc.setTextColor(249, 115, 22);
  doc.text("ESTADO DE CUENTA DE CRÉDITO", 14, 20);
  
  doc.setFontSize(10);
  doc.setFont("helvetica", "normal");
  doc.setTextColor(100, 116, 139);
  doc.text("Generado el: " + new Date().toLocaleString(), 14, 26);
  
  doc.setFont("helvetica", "bold");
  doc.setTextColor(15, 23, 42);
  doc.text((datosBiz && datosBiz.nombre) || "Mi Empresa", 130, 20);
  doc.setFont("helvetica", "normal");
  doc.setFontSize(9);
  doc.text("Giro: " + ((datosBiz && datosBiz.giro) || ""), 130, 25);
  doc.text("Tel: " + ((datosBiz && datosBiz.telefono) || ""), 130, 30);
  
  doc.setDrawColor(226, 232, 240);
  doc.line(14, 34, 196, 34);
  
  doc.setFontSize(10);
  doc.setFont("helvetica", "bold");
  doc.text("DATOS DEL CLIENTE:", 14, 42);
  doc.setFont("helvetica", "normal");
  doc.text("Nombre: " + c.nombre, 14, 48);
  doc.text("DUI/NIT: " + (c.dui || "—") + " / " + (c.nit || "—"), 14, 53);
  doc.text("NRC / Giro: " + (c.nrc || "—") + " / " + (c.giro || "—"), 14, 58);
  doc.text("Teléfono: " + (c.telefono || "—"), 14, 63);
  
  doc.setFillColor(248, 250, 252);
  doc.rect(130, 40, 66, 26, "F");
  doc.setDrawColor(226, 232, 240);
  doc.rect(130, 40, 66, 26, "S");
  
  doc.setFont("helvetica", "bold");
  doc.text("LÍMITE AUTORIZADO:", 133, 46);
  doc.setFont("helvetica", "normal");
  doc.text("$" + (parseFloat(c.limite_credito)||0).toFixed(2), 133, 51);
  
  doc.setFont("helvetica", "bold");
  doc.setTextColor(239, 68, 68);
  doc.text("SALDO PENDIENTE:", 133, 58);
  doc.text("$" + (parseFloat(c.saldo_pendiente)||0).toFixed(2), 133, 63);
  
  doc.setTextColor(15, 23, 42);
  
  const tableData = [];
  
  Object.entries(_P).forEach(([k, p]) => {
    if (p.cliente && p.cliente.toUpperCase() === c.nombre.toUpperCase() && p.estado === 'Pendiente') {
      const pendingAmt = parseMonto(p.total) - parseMonto(p.abono);
      if (pendingAmt > 0) {
        tableData.push({
          fecha: p.fecha || p.fecha_entrega || '',
          desc: "Compra de Orden: " + p.orden,
          cargo: parseMonto(p.total),
          abono: 0,
          timestamp: p.timestamp || Date.now()
        });
      }
    }
  });
  
  if (c.historial_pagos) {
    Object.values(c.historial_pagos).forEach(pay => {
      tableData.push({
        fecha: pay.fecha.slice(0,10),
        desc: "Abono registrado (" + pay.forma_pago + ")",
        cargo: 0,
        abono: parseFloat(pay.monto) || 0,
        timestamp: new Date(pay.fecha).getTime()
      });
    });
  }
  
  tableData.sort((a,b) => a.timestamp - b.timestamp);
  
  let balance = 0;
  const rows = tableData.map(r => {
    balance += r.cargo - r.abono;
    return [
      r.fecha,
      r.desc,
      r.cargo > 0 ? "$" + r.cargo.toFixed(2) : "—",
      r.abono > 0 ? "$" + r.abono.toFixed(2) : "—",
      "$" + balance.toFixed(2)
    ];
  });
  
  doc.autoTable({
    startY: 72,
    head: [['Fecha', 'Descripción / Concepto', 'Cargos (Compras)', 'Abonos (Pagos)', 'Saldo Restante']],
    body: rows,
    headStyles: { fillColor: [15, 23, 42] },
    alternateRowStyles: { fillColor: [248, 250, 252] },
    margin: { top: 70 }
  });
  
  doc.save("Estado_Cuenta_" + c.nombre.replace(/\\s+/g, "_") + ".pdf");
  toast("Estado de cuenta descargado como PDF", "ok");
}

function getDashboardFerreterriaStats() {
  let cxc = 0;
  Object.values(_C).forEach(c => { cxc += parseFloat(c.saldo_pendiente || 0); });
  
  let agotados = 0;
  let porComprar = 0;
  Object.values(_Pr).forEach(arr => {
    const pArr = Array.isArray(arr) ? arr : Object.values(arr);
    pArr.forEach(p => {
      if (!p) return;
      if (parseInt(p.stock || 0) <= 0) agotados++;
      else if (parseInt(p.stock || 0) <= parseInt(p.minimo || 5)) porComprar++;
    });
  });
  
  let ventasTotal = 0;
  let costosTotal = 0;
  
  Object.values(_P).forEach(p => {
    ventasTotal += parseMonto(p.total);
    if (p.items && Array.isArray(p.items)) {
      p.items.forEach(it => {
        const parts = (it.idx && it.cat) ? (it.cat + '_' + it.idx) : null;
        const prod = parts && _prods && _prods[parts];
        const cost = prod ? parseFloat(prod.costo || 0) : parseFloat(it.costo || 0);
        costosTotal += cost * (parseInt(it.cant) || 1);
      });
    }
  });
  
  const profit = Math.max(0, ventasTotal - costosTotal);
  
  const elCxC = document.getElementById('dash-cxc-txt');
  if (elCxC) elCxC.textContent = '$' + cxc.toFixed(2);
  
  const elAgot = document.getElementById('dash-agot-txt');
  if (elAgot) elAgot.textContent = agotados;
  
  const elComp = document.getElementById('dash-comp-txt');
  if (elComp) elComp.textContent = porComprar;
  
  const elProfit = document.getElementById('dash-profit-txt');
  if (elProfit) elProfit.textContent = '$' + profit.toFixed(2);
}

const originalRenderResumen = renderResumen;
renderResumen = function() {
  if (typeof originalRenderResumen === 'function') originalRenderResumen();
  
  const statsGrid = document.querySelector('#page-resumen .stats-grid');
  if (statsGrid && !document.getElementById('dash-cxc-box')) {
    const ferreCards = `
      <div class="stat-box" id="dash-cxc-box" style="border-top:3px solid var(--m-blue)">
        <div class="stat-n" id="dash-cxc-txt" style="color:var(--m-blue)">$0.00</div>
        <div class="stat-l">Cuentas por Cobrar</div>
        <div class="stat-sub">Saldos de crédito activos</div>
      </div>
      <div class="stat-box" id="dash-profit-box" style="border-top:3px solid var(--m-green)">
        <div class="stat-n" id="dash-profit-txt" style="color:var(--m-green)">$0.00</div>
        <div class="stat-l">Utilidad Estimada</div>
        <div class="stat-sub">Ventas - Costos de productos</div>
      </div>
      <div class="stat-box" id="dash-agot-box" style="border-top:3px solid var(--m-red)">
        <div class="stat-n" id="dash-agot-txt" style="color:var(--m-red)">0</div>
        <div class="stat-l">Productos Agotados</div>
        <div class="stat-sub">Sin existencias en stock</div>
      </div>
      <div class="stat-box" id="dash-comp-box" style="border-top:3px solid #d97706">
        <div class="stat-n" id="dash-comp-txt" style="color:#d97706">0</div>
        <div class="stat-l">Productos por Comprar</div>
        <div class="stat-sub">Bajo stock mínimo</div>
      </div>`;
    statsGrid.insertAdjacentHTML('beforeend', ferreCards);
  }
  
  getDashboardFerreterriaStats();
};

const originalRenderClientes = renderClientes;
renderClientes = function() {
  if (typeof originalRenderClientes === 'function') originalRenderClientes();
  
  const table = document.querySelector('#page-clientes table');
  if (!table) return;
  
  const thead = table.querySelector('thead tr');
  if (thead && !thead.innerText.includes('SALDO')) {
    thead.insertAdjacentHTML('beforeend', `
      <th>Límite Crédito</th>
      <th>Saldo Pendiente</th>
      <th>Acciones Crédito</th>
    `);
  }
  
  const rows = table.querySelectorAll('tbody tr');
  rows.forEach(row => {
    const actionBtn = row.querySelector('button[onclick*="abrirDet"]');
    if (!actionBtn) return;
    
    const match = actionBtn.getAttribute('onclick').match(/'([^']+)'/);
    if (!match) return;
    const key = match[1];
    
    const c = _C[key];
    if (c && !row.querySelector('.c-credit-td')) {
      const limit = parseFloat(c.limite_credito || 0).toFixed(2);
      const balance = parseFloat(c.saldo_pendiente || 0).toFixed(2);
      
      row.insertAdjacentHTML('beforeend', `
        <td class="td-mono c-credit-td">$${limit}</td>
        <td class="td-mono" style="font-weight:700; color:${balance > 0 ? 'var(--m-red)' : 'inherit'}">$${balance}</td>
        <td>
          <div style="display:flex; gap:4px">
            <button class="tbb" style="padding:4px 8px; font-size:10.5px; color:var(--m-blue)" onclick="abrirAbonoCliente('${key}')"><i class="fa-solid fa-money-bill-wave"></i> Abono</button>
            <button class="tbb" style="padding:4px 8px; font-size:10.5px; color:#64748b" onclick="descargarEstadoCuentaPDF('${key}')"><i class="fa-solid fa-file-pdf"></i> Estado</button>
          </div>
        </td>
      `);
    }
  });
};

// =============================================================================
// ── PROVEEDORES MANAGER ──
// =============================================================================
function renderProveedores() {
  const tbody = document.getElementById('proveedores-lista-wrap');
  if (!tbody) return;
  
  const lista = Object.entries(_Pv);
  if (!lista.length) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:20px; color:#94a3b8">No hay proveedores registrados</td></tr>';
    return;
  }
  
  tbody.innerHTML = lista.map(([key, p]) => `<tr>
    <td style="font-weight:700">${p.nombre}</td>
    <td class="td-mono">${p.nit || '—'} / ${p.nrc || '—'}</td>
    <td>${p.contacto_nombre || '—'}</td>
    <td class="td-mono">${p.contacto_telefono || '—'}</td>
    <td style="font-size:11px; max-width:180px; overflow:hidden; text-overflow:ellipsis">${p.marcas_distribuidas || '—'}</td>
    <td>
      <div style="display:flex; gap:4px">
        <button class="tbb" style="padding:4px 8px; font-size:10px" onclick="abrirModalProveedor('${key}')">Editar</button>
        <button class="tbb" style="padding:4px 8px; font-size:10px; color:red" onclick="eliminarProveedor('${key}')">Eliminar</button>
      </div>
    </td>
  </tr>`).join('');
}

function abrirModalProveedor(key = '') {
  const p = key ? _Pv[key] : { nombre:'', nit:'', nrc:'', giro:'', direccion:'', contacto_nombre:'', contacto_telefono:'', marcas_distribuidas:'' };
  
  const modalHTML = `
    <div class="ov open" id="m-proveedor">
      <div class="modal-box" style="max-width:480px">
        <h3 style="font-size:16px; font-weight:900; margin-bottom:16px">${key ? '✏️ Editar Proveedor' : '🤝 Agregar Proveedor'}</h3>
        
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Razón Social / Nombre</label>
          <input type="text" id="mprov-nombre" class="inp" value="${p.nombre}">
        </div>
        
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:12px">
          <div>
            <label class="fl">NIT</label>
            <input type="text" id="mprov-nit" class="inp" value="${p.nit}">
          </div>
          <div>
            <label class="fl">NRC</label>
            <input type="text" id="mprov-nrc" class="inp" value="${p.nrc}">
          </div>
        </div>
        
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Giro Comercial</label>
          <input type="text" id="mprov-giro" class="inp" value="${p.giro}">
        </div>
        
        <div class="input-grp" style="margin-bottom:12px">
          <label class="fl">Dirección</label>
          <input type="text" id="mprov-dir" class="inp" value="${p.direccion}">
        </div>
        
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:12px">
          <div>
            <label class="fl">Nombre Contacto</label>
            <input type="text" id="mprov-cname" class="inp" value="${p.contacto_nombre}">
          </div>
          <div>
            <label class="fl">Teléfono Contacto</label>
            <input type="text" id="mprov-ctel" class="inp" value="${p.contacto_telefono}">
          </div>
        </div>
        
        <div class="input-grp" style="margin-bottom:20px">
          <label class="fl">Marcas que Distribuye</label>
          <input type="text" id="mprov-marcas" class="inp" placeholder="Ej: Truper, Dewalt..." value="${p.marcas_distribuidas}">
        </div>
        
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px">
          <button class="btn btn-ghost" onclick="cerrarModalProveedor()">Cancelar</button>
          <button class="btn btn-primary" onclick="guardarProveedor('${key}')">Guardar</button>
        </div>
      </div>
    </div>`;
  document.body.insertAdjacentHTML('beforeend', modalHTML);
}

function cerrarModalProveedor() {
  const el = document.getElementById('m-proveedor');
  if (el) el.remove();
}

function guardarProveedor(key = '') {
  const nombre = document.getElementById('mprov-nombre').value.trim();
  const nit = document.getElementById('mprov-nit').value.trim();
  const nrc = document.getElementById('mprov-nrc').value.trim();
  const giro = document.getElementById('mprov-giro').value.trim();
  const direccion = document.getElementById('mprov-dir').value.trim();
  const cname = document.getElementById('mprov-cname').value.trim();
  const ctel = document.getElementById('mprov-ctel').value.trim();
  const marcas = document.getElementById('mprov-marcas').value.trim();
  
  if (!nombre) {
    toast('Ingresa el nombre del proveedor', 'err');
    return;
  }
  
  const record = {
    nombre: nombre,
    nit: nit,
    nrc: nrc,
    giro: giro,
    direccion: direccion,
    contacto_nombre: cname,
    contacto_telefono: ctel,
    marcas_distribuidas: marcas
  };
  
  const pkey = key || db.ref().child('negocios/' + negocioID + '/proveedores').push().key;
  
  db.ref('negocios/' + negocioID + '/proveedores/' + pkey).set(record).then(() => {
    toast('Proveedor guardado correctamente', 'ok');
    cerrarModalProveedor();
    
    db.ref(R.proveedores()).once('value', snap => {
      _Pv = snap.val() || {};
      renderProveedores();
    });
  });
}

function eliminarProveedor(key) {
  if (!confirm('¿Seguro que deseas eliminar este proveedor?')) return;
  db.ref('negocios/' + negocioID + '/proveedores/' + key).remove().then(() => {
    toast('Proveedor eliminado', 'ok');
    
    db.ref(R.proveedores()).once('value', snap => {
      _Pv = snap.val() || {};
      renderProveedores();
    });
  });
}
"""

# Find the last closing </script> tag and append JS logic before it
idx_script_end = content.rfind('</script>')
if idx_script_end != -1:
    content = content[:idx_script_end] + custom_js + content[idx_script_end:]
else:
    print("Error: closing </script> tag not found.")

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("COMPLETE PORTAL GENERATED SUCCESSFULLY!")
