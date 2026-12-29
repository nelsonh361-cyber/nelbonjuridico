'use strict';
const $ = (s) => document.querySelector(s);
const principal = $('#principal');
let yo = null, turno = 0;

// ---------- piezas ----------
// Todo texto entra como nodo de texto: nunca se inserta HTML de un documento.
function nodo(tipo, props = {}, ...hijos) {
  const n = document.createElement(tipo);
  for (const [k, v] of Object.entries(props)) {
    if (v == null || v === false) continue;
    if (k in n) n[k] = v; else n.setAttribute(k, v === true ? '' : v);
  }
  n.append(...hijos.flat(9).filter((h) => h != null && h !== false && h !== ''));
  return n;
}
const SVG = 'http://www.w3.org/2000/svg';
function icono(nombre) {
  const s = document.createElementNS(SVG, 'svg'), u = document.createElementNS(SVG, 'use');
  s.setAttribute('class', 'icono'); s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', `/iconos.svg#${nombre}`);
  s.append(u);
  return s;
}
class Falla extends Error { constructor(texto, codigo) { super(texto); this.codigo = codigo; } }
async function pedir(ruta, datos) {
  let r, j;
  try {
    r = await fetch(`/api/${ruta}`, datos === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) });
    j = await r.json();
  } catch { throw new Falla('No hay conexión con la app. Revise su internet e intente de nuevo.', 0); }
  if (!r.ok) throw new Falla(j.error || 'No se pudo completar.', r.status);
  return j;
}
const fecha = (f) => (f ? f.slice(0, 10).split('-').reverse().join('/') : 'sin fecha');
const segura = (u) => (/^https:\/\//.test(u || '') ? u : null);
const externo = (u, texto) => segura(u) && nodo('a', { href: segura(u), target: '_blank', rel: 'noopener noreferrer' }, texto);
const COLOR = { Derogada: 'mal', 'Vigente': 'bien', 'Sin reformas detectadas': 'bien', 'Posible reforma, en revisión': 'ojo' };
const sello = (texto, color) => nodo('span', { className: `sello ${color ?? COLOR[texto] ?? ''}` }, icono((color ?? COLOR[texto]) === 'bien' ? 'vigente' : 'aviso'), texto);
const resaltar = (t) => t.split(/(\x02[^\x03]*\x03)/).map((p) => (p[0] === '\x02' ? nodo('mark', {}, p.slice(1, -1)) : p));
const rutaDe = (sigla, clave, q, fecha) => `#/norma/${encodeURIComponent(sigla)}${clave == null ? '' : `/${encodeURIComponent(clave)}`}${q || fecha ? `?${new URLSearchParams({ ...(q && { q }), ...(fecha && { fecha }) })}` : ''}`;
// "Ver la ley como estaba el…": sirve para revisar documentos de otra época.
function elegirFecha(fecha, ir) {
  const caja = nodo('input', { type: 'date', value: fecha, min: '1830-01-01', max: new Date().toLocaleDateString('sv') });
  const f = nodo('form', { className: 'en-linea' }, nodo('label', {}, 'Ver como regía el día', caja), nodo('button', {}, icono('tiempo'), 'Ver'), fecha && nodo('button', { type: 'button', onclick: () => ir('') }, 'Ver la actual'));
  f.onsubmit = (e) => { e.preventDefault(); ir(caja.value); };
  return f;
}
function poner(titulo, ...cosas) {
  document.title = titulo === 'Inicio' ? 'NelbonJuridico' : `${titulo}. NelbonJuridico`;
  document.body.className = titulo === 'Inicio' ? 'portada-a' : '';
  principal.replaceChildren(...cosas.flat(9).filter(Boolean));
}
function fallo(e) {
  if (e.codigo === 401 && yo) { yo = null; return entrada('Su sesión terminó. Ingrese de nuevo.'); }
  poner('Aviso', nodo('h1', {}, 'No se pudo mostrar'), nodo('p', { className: 'error', role: 'alert' }, e.message), nodo('p', {}, nodo('a', { href: '#/' }, 'Ir al inicio')));
}
function parrafos(texto) {
  const sale = [];
  let tabla = null;
  for (const linea of texto.split('\n')) {
    const celdas = linea.split(' | ');
    if (celdas.length < 2) { tabla = null; sale.push(nodo('p', {}, linea)); continue; }
    if (!tabla || tabla.columnas !== celdas.length) {
      tabla = { columnas: celdas.length, cuerpo: nodo('tbody') };
      sale.push(nodo('div', { className: 'tabla', tabIndex: 0 }, nodo('table', {}, nodo('thead', {}, nodo('tr', {}, celdas.map((c) => nodo('th', { scope: 'col' }, c)))), tabla.cuerpo)));
    } else tabla.cuerpo.append(nodo('tr', {}, celdas.map((c) => nodo('td', {}, c))));
  }
  return sale;
}

// ---------- entrar y activar ----------
function formulario(titulo, ayuda, campos, boton, hacer) {
  const error = nodo('p', { className: 'error', role: 'alert' });
  const b = nodo('button', { className: 'fuerte' }, boton);
  const f = nodo('form', {}, campos, error, b);
  f.onsubmit = async (e) => {
    e.preventDefault();
    b.disabled = true; error.textContent = '';
    try { await hacer(Object.fromEntries(new FormData(f))); } catch (x) { error.textContent = x.message; } finally { b.disabled = false; }
  };
  $('#barra').hidden = true; $('#alarma').hidden = true;
  const marca = document.createElementNS(SVG, 'svg'), u = document.createElementNS(SVG, 'use');
  marca.setAttribute('aria-hidden', 'true'); u.setAttribute('href', '/iconos.svg#nelbon'); marca.append(u);
  poner(titulo, nodo('div', { className: 'lema' }, marca, nodo('b', {}, 'NelbonJuridico')), nodo('section', { className: 'entrada caja' }, nodo('h1', {}, titulo), ayuda, f));
  document.body.className = 'fuera';
  f.querySelector('input')?.focus();
}
const campo = (texto, props, ayuda) => nodo('label', {}, texto, ayuda && nodo('small', {}, ayuda), nodo('input', { required: true, ...props }));
const codigo = () => campo('Código de verificación', { name: 'codigo', inputMode: 'numeric', autocomplete: 'one-time-code', maxLength: 7, pattern: '[0-9 ]{6,7}' }, 'Los 6 números que muestra la aplicación de su celular');
function entrada(aviso) {
  formulario('Ingresar', nodo('p', { className: 'nota' }, aviso || 'Ingrese con su cuenta. Solo se entra por invitación.'),
    [campo('Correo', { name: 'correo', type: 'email', autocomplete: 'username' }), campo('Clave', { name: 'clave', type: 'password', autocomplete: 'current-password' }), codigo()],
    'Ingresar', async (d) => { await pedir('entrar', d); await iniciar(); });
}
function activacion(token) {
  formulario('Crear su cuenta', nodo('p', { className: 'nota' }, 'Paso 1 de 2. Elija una clave que no use en otro sitio.'),
    [campo('Clave', { name: 'clave', type: 'password', autocomplete: 'new-password', minLength: 12, maxLength: 200 }, 'Al menos 12 caracteres. Una frase de varias palabras sirve.'),
      campo('Repita la clave', { name: 'otra', type: 'password', autocomplete: 'new-password' })],
    'Continuar', async (d) => {
      if (d.clave !== d.otra) throw new Error('Las dos claves no son iguales.');
      const r = await pedir('activar', { token, clave: d.clave });
      formulario('Conectar su celular', nodo('div', {}, nodo('p', { className: 'nota' }, 'Paso 2 de 2. Abra Google Authenticator, Microsoft Authenticator u otra aplicación de códigos y escanee esta imagen.'),
        nodo('img', { src: r.qr, alt: 'Código QR para la aplicación de códigos' }), nodo('p', {}, 'Si no puede escanear, escriba esta clave en la aplicación: ', nodo('code', {}, r.secreto.match(/.{1,4}/g).join(' ')))),
      [codigo()], 'Terminar', async (x) => {
        await pedir('activar', { token, codigo: x.codigo });
        entrada('Cuenta lista. Ingrese con su correo y su clave. Espere a que cambie el código antes de escribirlo.');
      });
    });
}

// ---------- vistas ----------
// Una barra por año: se toca un año y se abre lo publicado en él. El mismo salto está en el selector, para el teclado.
function lineaDelTiempo(anios) {
  const primero = +anios.at(-1)[0], ultimo = +anios[0][0], cuantas = new Map(anios.map(([a, n]) => [+a, n])), tope = Math.sqrt(Math.max(...cuantas.values()));
  const barras = Array.from({ length: ultimo - primero + 1 }, (_, i) => {
    const n = cuantas.get(primero + i) || 0, b = nodo('i', { className: n ? '' : 'vacio' });
    b.style.height = `${n ? Math.max(4, 100 * Math.sqrt(n) / tope) : 1.5}%`;
    return b;
  });
  const lectura = nodo('output', {}, `Publicaciones oficiales de ${primero} a ${ultimo}. Toque un año.`), caja = nodo('div', { className: 'barras', ariaHidden: 'true' }, barras);
  const anio = (e) => { const c = caja.getBoundingClientRect(); return Math.min(ultimo, Math.max(primero, primero + Math.floor((e.clientX - c.left) / c.width * barras.length))); };
  const senalar = (a) => {
    caja.querySelector('.aqui')?.classList.remove('aqui');
    barras[a - primero].classList.add('aqui');
    const n = cuantas.get(a) || 0;
    lectura.textContent = n ? `${a}: ${n.toLocaleString('es-EC')} ${n === 1 ? 'publicación' : 'publicaciones'}` : `${a}: sin publicaciones en línea`;
  };
  caja.onpointermove = (e) => senalar(anio(e));
  caja.onclick = (e) => { const a = anio(e); senalar(a); if (cuantas.get(a)) location.hash = `#/registro?anio=${a}`; };
  const elegir = nodo('select', { ariaLabel: 'Ir a un año' }, nodo('option', { value: '' }, 'Ir a un año'), anios.map(([a, n]) => nodo('option', { value: a }, `${a} (${n.toLocaleString('es-EC')})`)));
  elegir.onchange = () => { if (elegir.value) location.hash = `#/registro?anio=${elegir.value}`; };
  const marcas = [0, .25, .5, .75, 1].map((p) => nodo('span', {}, String(Math.round(primero + p * (ultimo - primero)))));
  return [nodo('div', { className: 'tiempo' }, lectura, caja, nodo('div', { className: 'eje', ariaHidden: 'true' }, marcas)), elegir];
}
// Qué dejó la última revisión de las 7h00, en una línea, con el detalle a un toque.
function revisado({ revisiones: [r, ...antes] = [], en_marcha, revisado: hora }) {
  const hoy = (x) => { const d = new Date(x.cuando); return `${d.toLocaleDateString('sv') === new Date().toLocaleDateString('sv') ? 'hoy' : `el ${fecha(d.toLocaleDateString('sv'))}`} a las ${d.toLocaleTimeString('es-EC', { hour: '2-digit', minute: '2-digit', hour12: false }).replace(':', 'h')}`; };
  const cuantas = (n, una, varias) => (n === 1 ? `1 ${una}` : `${n || 'ninguna'} ${n ? varias : una}`);
  const linea = (x) => (x.bien ? `Registro Oficial revisado ${hoy(x)}: ${cuantas(x.nuevas, 'publicación nueva', 'publicaciones nuevas')} y ${cuantas(x.avisos.length, 'posible reforma', 'posibles reformas')} a leyes conocidas.` : `No se pudo revisar ${hoy(x)}. ${x.error}`);
  const estado = nodo('span', { role: 'status', className: 'nota' });
  const boton = yo.rol === 'admin' && nodo('button', { type: 'button', disabled: !!en_marcha, onclick: async () => {
    boton.disabled = true;
    try { estado.textContent = (await pedir('revisar', {})).empezo ? 'La revisión empezó. Tarda unos minutos y sigue aunque cierre la app.' : 'Ya hay una revisión en marcha.'; } catch (x) { estado.textContent = x.message; }
  } }, icono('tiempo'), 'Revisar ahora');
  return nodo('section', { className: 'caja revision' }, nodo('p', {}, nodo('b', {}, r ? linea(r) : `Registro Oficial revisado el ${hora || 'todavía no'}.`)),
    r?.avisos.length > 0 && nodo('ul', {}, r.avisos.map((a) => nodo('li', {}, nodo('a', { href: rutaDe(a.sigla) }, a.sigla), a.articulos ? `, artículos ${a.articulos}` : '', `: ${a.titulo}, ${fecha(a.fecha)}`))),
    r?.sin_leer.length > 0 && nodo('ul', {}, r.sin_leer.map((a) => nodo('li', {}, `Falta mirar ${a.titulo}, ${fecha(a.fecha)}: ${a.porque}.`))),
    nodo('p', { className: 'nota' }, en_marcha ? 'Hay una revisión en marcha.' : 'Se revisa sola todos los días a las 7h00.'),
    antes.length > 0 && nodo('details', {}, nodo('summary', {}, 'Revisiones anteriores'), nodo('ul', {}, antes.map((x) => nodo('li', {}, linea(x))))),
    boton && nodo('div', { className: 'acciones' }, boton, estado));
}
async function verLeyes() {
  const [{ normas, anios }, estado] = await Promise.all([pedir('normas'), pedir('estado')]);
  const fila = (n) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(n.sigla) }, nodo('b', {}, n.sigla),
    nodo('span', {}, n.nombre, nodo('br'), nodo('span', { className: 'fecha' }, n.reforma ? `Última reforma: ${fecha(n.reforma)}. ${n.detalle}` : n.detalle)), sello(n.estado)));
  const con = normas.filter((n) => n.completa && n.estado !== 'Derogada'), pasadas = normas.filter((n) => n.estado === 'Derogada'), avisos = normas.filter((n) => !n.completa);
  const caja = nodo('input', { type: 'search', maxLength: 200, ariaLabel: 'Buscar una ley, artículo, tema o cantón', placeholder: 'Ley, artículo, tema o cantón' });
  const f = nodo('form', { className: 'grande', role: 'search' }, caja, nodo('button', {}, icono('buscar'), 'Buscar'));
  f.onsubmit = (e) => { e.preventDefault(); if (caja.value.trim()) location.hash = `#/buscar?${new URLSearchParams({ q: caja.value.trim() })}`; };
  const ejemplo = (q) => nodo('a', { href: `#/buscar?${new URLSearchParams({ q })}` }, q);
  const [tiempo, elegir] = anios.length ? lineaDelTiempo(anios) : [null, null];
  return ['Inicio', nodo('section', { className: 'apertura' }, nodo('h1', {}, '¿Qué ley necesita?'), f,
    nodo('p', { className: 'ejemplos' }, 'Por ejemplo: ', ejemplo('artículo 121 compra corporativa'), ', ', ejemplo('constitución 1950'), ', ', ejemplo('ordenanza Latacunga'), ' o ', ejemplo('LOSNCP 51'), '.'), tiempo),
  nodo('ul', { className: 'clases' }, Object.entries(CLASES).map(([c, [texto, i]]) => nodo('li', {}, nodo('a', { href: `#/registro?clase=${c}` }, icono(i), texto)))),
  elegir && nodo('div', { className: 'en-linea' }, nodo('label', {}, 'También puede ir directo a un año', elegir)),
  revisado(estado),
  con.length > 0 && [nodo('h2', {}, 'Con el texto actualizado y sus reformas'), nodo('p', { className: 'nota' }, 'Puede leerlas como rigen hoy o como regían en otra fecha. Los avisos de reforma son automáticos y pueden fallar: confirme en el Registro Oficial antes de citar.'), nodo('ul', { className: 'lista' }, con.map(fila))],
  pasadas.length > 0 && [nodo('h2', {}, 'Normas anteriores'), nodo('p', { className: 'nota' }, 'Ya no rigen. Sirven para revisar documentos de esos años. También las halla por año: por ejemplo, ', ejemplo('constitución 1950'), '.'),
    nodo('details', { className: 'caja-lisa' }, nodo('summary', {}, `Ver las ${pasadas.length} normas anteriores`), nodo('ul', { className: 'lista' }, [...pasadas].sort((a, b) => (a.sigla < b.sigla ? 1 : -1)).map(fila)))],
  avisos.length > 0 && [nodo('h2', {}, 'Con avisos de reforma'), nodo('p', { className: 'nota' }, 'Su texto actualizado todavía no está armado. Al abrirlas verá lo que publicó el Registro Oficial.'), nodo('ul', { className: 'lista' }, avisos.map((n) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(n.sigla) },
    nodo('b', {}, n.sigla), nodo('span', {}, n.nombre), nodo('span', { className: 'fecha' }, n.publicaciones === 1 ? '1 publicación' : `${n.publicaciones} publicaciones`)))))]];
}
// "Constitución 1950": lo que regía entonces, cómo estaba, y lo publicado hasta esa época.
async function verEpoca(q, r) {
  const { epoca, normas } = r, unica = normas.length === 1 && normas[0].completa && normas[0].sigla;
  if (unica && !r.pide) { location.replace(rutaDe(unica, null, '', normas[0].fecha)); return null; }
  if (unica && r.filas.length === 1) { location.replace(rutaDe(unica, r.filas[0].clave, r.resto, r.filas[0].fecha)); return null; }
  const p = r.resto ? await pedir(`ediciones?${new URLSearchParams({ q: r.resto, hasta: epoca.hasta })}`).catch(() => ({ filas: [] })) : await pedir(`ediciones?${new URLSearchParams({ anio: epoca.desde.slice(0, 4) })}`);
  const suyas = p.filas.filter((e) => e.fecha >= epoca.desde && e.fecha <= epoca.hasta), sinLeyes = r.falta && epoca.hasta < '1979-08-10', antes = sinLeyes || normas.some((n) => n.completa) && !r.pide ? [] : p.filas.filter((e) => e.fecha < epoca.desde); // hallada la norma, lo demás distrae
  return [`Buscar ${q}`, nodo('h1', {}, `Resultados de «${q}»`),
    r.falta && nodo('p', { className: 'caja ojo', role: 'status' }, `La app no tiene el texto que regía entonces. ${r.falta.nombre}: su texto en la app empieza el ${fecha(r.falta.inicio)}. ${sinLeyes ? 'De antes de agosto de 1979 la app solo tiene las constituciones y las actas del Congreso. ' : ''}`, nodo('a', { href: rutaDe(r.falta.sigla) }, 'Ver la actual')),
    normas.length > 0 && [nodo('h2', {}, `Qué regía en ${epoca.dicho.replace(/^(?:año|anio) (?:de )?/i, '')}`), nodo('ul', { className: 'lista' }, normas.map((n) => nodo('li', {}, n.sigla && n.completa
      ? nodo('a', { className: 'fila', href: rutaDe(n.sigla, null, '', n.fecha) }, nodo('b', {}, n.sigla), nodo('span', {}, n.nombre, nodo('br'), nodo('span', { className: 'fecha' }, [n.desde && `Rigió desde el ${fecha(n.desde)}${n.ultimo ? ` hasta el ${fecha(n.ultimo)}` : ''}.`, n.nota].filter(Boolean).join(' '))))
      : nodo('div', { className: 'caja-lisa' }, n.nombre ? `${n.nombre}: el texto de esa época todavía no está armado. Abajo está lo que se publicó.` : `Del ${fecha(n.desde)} al ${fecha(n.ultimo)} no regía ninguna con certeza. ${n.nota}`))))],
    r.filas.length > 0 && [nodo('h2', {}, 'Artículos, como decían entonces'), nodo('p', { className: 'nota', role: 'status' }, `${r.aviso ? `${r.aviso} ` : ''}${r.total === 1 ? '1 artículo' : `${r.total} artículos`}${r.total > r.filas.length ? `, se muestran ${r.filas.length}` : ''}.`),
      nodo('ul', { className: 'lista' }, r.filas.map((f) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(f.sigla, f.clave, r.resto, f.fecha) }, nodo('b', {}, `${f.sigla}, ${f.etiqueta}`), nodo('span', {}, f.epigrafe || ''), nodo('span', { className: 'fecha' }, `al ${fecha(f.fecha)}`), nodo('span', { className: 'extracto' }, f.extracto)))))],
    suyas.length > 0 && [nodo('h2', {}, `Publicado en ${epoca.dicho.replace(/^(?:año|anio) (?:de )?/i, '')}`), publicaciones(suyas.slice(0, 20), r.resto)],
    antes.length > 0 && [nodo('h2', {}, 'Publicado antes, lo más cercano primero'), nodo('p', { className: 'nota' }, 'Puede ser lo que estaba vigente en esa fecha.'), publicaciones(antes.slice(0, 15), r.resto)],
    !r.falta && !normas.length && !r.filas.length && !suyas.length && !antes.length && nodo('p', { className: 'nota', role: 'status' }, 'No hay nada publicado en línea para esa época con esas palabras. Pruebe con menos palabras o con otro año.')];
}
async function verBusqueda(q) {
  $('#q').value = q;
  const [r, p] = await Promise.all([pedir(`buscar?${new URLSearchParams({ q })}`), pedir(`ediciones?${new URLSearchParams({ q })}`).catch(() => ({ filas: [], mas: false }))]);
  if (r.epoca) return verEpoca(q, r);
  if (r.norma) { location.replace(rutaDe(r.norma)); return null; }
  if (r.filas.length === 1 && !r.aviso) { location.replace(rutaDe(r.filas[0].sigla, r.filas[0].clave, q)); return null; }
  const cuantos = r.total === 1 ? '1 artículo' : `${r.total} artículos${r.total > r.filas.length ? `, se muestran los ${r.filas.length} mejores` : ''}`;
  const todas = `#/registro?${new URLSearchParams({ q })}`;
  const flojo = p.filas.length > 0 && /tiene todas las palabras/.test(r.aviso); // ningún artículo coincide del todo: van primero las publicaciones
  const articulos = [(r.filas.length > 0 || r.aviso) && [nodo('h2', {}, 'En los artículos de las leyes actualizadas'), nodo('p', { className: 'nota', role: 'status' }, [r.aviso, r.total && !flojo ? `${cuantos}.` : ''].filter(Boolean).join(' '))],
    r.ver && nodo('p', {}, nodo('a', { href: rutaDe(r.ver) }, `Ver las publicaciones sobre ${r.ver}`)),
    r.filas.length > 0 && nodo('ul', { className: 'lista' }, r.filas.slice(0, flojo ? 5 : 40).map((f) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(f.sigla, f.clave, q) }, nodo('b', {}, `${f.sigla}, ${f.etiqueta}`),
      nodo('span', {}, f.epigrafe || ''), f.reformado ? sello('Posible reforma, en revisión') : nodo('span'), nodo('span', { className: 'extracto' }, resaltar(f.extracto))))))];
  const otras = [nodo('h2', {}, 'En las publicaciones de todos los años'),
    p.filas.length ? [publicaciones(p.filas.slice(0, 15), q), nodo('p', {}, nodo('a', { href: todas }, 'Ver todas y filtrar por año'))] : nodo('p', { className: 'nota', role: 'status' }, 'Sin resultados. Pruebe con menos palabras o con otra forma de decirlo.')];
  return [`Buscar ${q}`, nodo('h1', {}, `Resultados de «${q}»`),
    !flojo && p.filas.length > 0 && r.filas.length > 0 && nodo('p', {}, nodo('a', { href: todas }, `También hay ${p.mas ? 'más de ' : ''}${p.filas.length} publicaciones de otros años`)),
    flojo ? [otras, articulos] : [articulos, otras]];
}
// Con reglamentos sucesivos, la fecha decide cuál se abre. `clave` solo sirve dentro de la misma norma: la numeración cambia de una a otra.
function enFecha(familia, sigla, clave, q, f) {
  const cual = f ? familia.find((x) => x.desde <= f && (!x.hasta || f < x.hasta)) || familia[0] : familia.at(-1);
  if (cual && !cual.sigla) return `#/buscar?${new URLSearchParams({ q: `${familia.at(-1).sigla} ${fecha(f)}` })}`; // un gobierno de hecho, sin constitución
  return !cual || cual.sigla === sigla ? rutaDe(sigla, clave, q, f) : rutaDe(cual.sigla, null, '', f);
}
function sucesion(familia, sigla) {
  const antes = (f) => { const d = new Date(`${f}T12:00:00`); d.setDate(d.getDate() - 1); return d.toLocaleDateString('sv'); };
  if (familia.length < 2) return false;
  const lista = nodo('ul', {}, familia.map((x) => nodo('li', {}, !x.sigla ? 'Sin constitución' : x.sigla === sigla ? nodo('b', {}, x.sigla) : nodo('a', { href: rutaDe(x.sigla) }, x.sigla), x.hasta ? `: ${x.sigla ? 'rigió ' : ''}del ${fecha(x.desde)} al ${fecha(antes(x.hasta))}` : `: rige desde el ${fecha(x.desde)}`, x.nota && nodo('div', { className: 'nota' }, x.nota))));
  return [nodo('h2', {}, 'Textos sucesivos'), familia.length > 5 ? nodo('details', {}, nodo('summary', {}, 'Ver cuál rigió en cada época'), lista) : lista];
}
function control(c, sigla) {
  return [nodo('p', {}, sello(c.estado)), nodo('p', { className: 'nota' }, `Última reforma incorporada: ${fecha(c.reforma)}. ${c.detalle}`),
    c.estado === 'Derogada' && c.reformas.length > 0 && [nodo('h2', {}, 'Reformas mientras rigió'), nodo('ul', {}, c.reformas.map((r) => nodo('li', {}, `${fecha(r.fecha)}: `, externo(r.pdf || r.enlace, r.titulo) || r.titulo, r.extracto && nodo('div', { className: 'nota' }, r.extracto))))],
    c.estado !== 'Derogada' && c.reformas.length > 0 && nodo('details', {}, nodo('summary', {}, `Publicaciones posteriores (${c.reformas.length})`), nodo('ul', {}, c.reformas.map((r) => nodo('li', {},
      externo(r.pdf && `${r.pdf}#page=${r.pagina || 1}`, `${r.titulo}, ${fecha(r.fecha)}`) || `${r.titulo}, ${fecha(r.fecha)}`, r.articulos && nodo('div', { className: 'nota' }, `Nombra: ${r.articulos}`)))))];
}
async function verNorma(sigla, fecha_ = '') {
  const n = await pedir(`norma/${encodeURIComponent(sigla)}${fecha_ ? `?fecha=${fecha_}` : ''}`);
  if (!n.completa) {
    const lista = n.control.reformas, p = await pedir(`ediciones?${new URLSearchParams({ q: n.nombre.replace(/,.*$/, ''), clase: 'ley' })}`).catch(() => ({ filas: [] }));
    return [n.nombre, nodo('h1', {}, n.nombre), nodo('p', { className: 'nota' }, `${n.control.detalle}.`),
      p.filas.length > 0 && [nodo('h2', {}, 'La ley y sus reformas, como se publicaron'), publicaciones(p.filas, n.nombre), nodo('h2', {}, 'Otras publicaciones que la nombran')],
      lista.length ? nodo('ul', { className: 'lista' }, lista.map((r) => nodo('li', {}, nodo('details', { className: 'caja-lisa' }, nodo('summary', {}, nodo('b', {}, r.titulo), `, ${fecha(r.fecha)}`, r.articulos && `. Nombra: ${r.articulos}`),
        nodo('blockquote', {}, `…${r.extracto}…`), nodo('p', {}, externo(r.pdf && `${r.pdf}#page=${r.pagina || 1}`, `Abrir el Registro Oficial, página ${r.pagina || 1}`) || externo(r.enlace, 'Abrir en el Registro Oficial')))))) : nodo('p', {}, 'No se halló ninguna publicación que la reforme en ese periodo.')];
  }
  const grupos = [];
  for (const p of n.partes) {
    if (!grupos.length || grupos.at(-1).donde !== p.ubicacion) grupos.push({ donde: p.ubicacion, partes: [] });
    grupos.at(-1).partes.push(p);
  }
  const bajando = nodo('span', { role: 'status', className: 'nota' });
  const bajar = async (e) => {
    const b = e.currentTarget;
    b.disabled = true; bajando.textContent = 'Preparando el PDF';
    try {
      const x = await pedir(`texto/${encodeURIComponent(sigla)}${fecha_ ? `?fecha=${fecha_}` : ''}`), f = x.fuentes.filter((y) => !fecha_ || y.fecha <= fecha_).sort((p, s) => (p.fecha < s.fecha ? -1 : 1)).map((y) => Texto.publicacion({ nombre: y.nombre, desde: y.fecha }));
      let lugar = null;
      descargar(`${sigla}${fecha_ ? `-al-${fecha_}` : ''}.pdf`, x.nombre, [...portada(x.nombre, [...(fecha_ ? [`Texto vigente el ${Texto.larga(fecha_)}.`] : []), `Publicado en: ${f[0]}.`, ...(f.length > 1 ? [`Reformas y correcciones: ${f.slice(1).join('; ')}.`] : [])]),
        ...x.partes.flatMap((p) => { const nuevo = p.ubicacion && p.ubicacion !== lugar; lugar = p.ubicacion; return [...(nuevo ? [{ texto: p.ubicacion, negrita: true, antes: 16 }] : []), ...cuerpoPdf(p.texto).map((c, i) => (i ? c : { ...c, antes: 12 }))]; })]);
      bajando.textContent = 'PDF descargado.';
    } catch (x) { bajando.textContent = x.message; } finally { b.disabled = false; }
  };
  const vacia = fecha_ && !n.partes.length, pasada = n.control.estado === 'Derogada', tramos = n.familia.filter((x) => x.sigla === sigla);
  if (fecha_ && tramos.length && !tramos.some((x) => x.desde <= fecha_ && (!x.hasta || fecha_ < x.hasta)) && enFecha(n.familia, sigla, null, '', fecha_) !== rutaDe(sigla, null, '', fecha_)) { location.replace(enFecha(n.familia, sigla, null, '', fecha_)); return null; }
  return [n.nombre, nodo('h1', {}, n.nombre), fecha_ && !pasada && nodo('p', { className: 'caja ojo' }, vacia ? `El ${fecha(fecha_)} esta norma todavía no estaba publicada.` : `Así regía el ${fecha(fecha_)}. No es el texto actual.`), pasada && nodo('p', { className: 'caja ojo' }, `${fecha_ ? (vacia ? `El ${fecha(fecha_)} esta norma todavía no estaba publicada. ` : `Así regía el ${fecha(fecha_)}. `) : ''}${n.control.detalle}. Los números de los artículos no coinciden con los de hoy.`), elegirFecha(fecha_, (f) => { location.hash = enFecha(n.familia, sigla, null, '', f); }),
    !vacia && nodo('div', { className: 'acciones' }, nodo('button', { type: 'button', onclick: bajar }, icono('descargar'), `Descargar la norma ${fecha_ ? 'de esa fecha' : 'completa'} en PDF`), bajando),
    n.sin_vigencia > 0 && nodo('p', { className: 'nota' }, `${n.sin_vigencia} artículos ya no están vigentes. Para verlos, elija una fecha en que regían.`), nodo('div', { className: 'lectura' },
    nodo('div', { className: 'indice' }, grupos.map((g) => [g.donde && nodo('h2', {}, g.donde), nodo('ul', { className: 'lista' }, g.partes.map((p) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(sigla, p.clave, '', fecha_) }, nodo('b', {}, p.etiqueta), nodo('span', {}, p.epigrafe || p.inicio || '')))))])),
    nodo('aside', { className: 'lado' }, nodo('h2', {}, 'Estado'), control(n.control, sigla), sucesion(n.familia, sigla), n.revisado_el && nodo('p', {}, `Texto revisado el ${fecha(n.revisado_el)}.`),
      nodo('h2', {}, 'Fuentes'), nodo('ul', {}, n.fuentes.map((f) => nodo('li', {}, externo(f.url, f.nombre) || f.nombre, ` (${fecha(f.fecha)})`)))))];
}
function cita(a) {
  const donde = a.num ? (/^\d{3}(-\d{2})?$/.test(a.num) && a.sigla === 'NCI' ? `Norma ${a.num}` : `Art. ${a.num}`) : a.etiqueta;
  const verificado = a.revisado_el || new Date().toLocaleDateString('sv');
  return `${a.nombre}, ${donde} (última reforma: ${fecha(a.reforma)}; ${a.revisado_el ? 'verificado' : 'consultado'}: ${fecha(verificado)})`;
}
function descargar(nombre, titulo, bloques) {
  const url = URL.createObjectURL(new Blob([crearPdf(bloques, titulo)], { type: 'application/pdf' }));
  const a = nodo('a', { href: url, download: nombre });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
}
// La primera hoja dice en qué Registro Oficial salió; después va solo el texto de la ley.
const portada = (nombre, lineas) => [{ texto: nombre, cuerpo: 14, negrita: true }, ...lineas.map((l, i) => ({ texto: l, cuerpo: 10, gris: true, antes: i ? 0 : 6 })), { raya: true, antes: 10 }];
const cuerpoPdf = (texto) => texto.split('\n').map((l) => ({ texto: l, antes: 6 }));
function publicado(a) {
  const original = a.versiones.at(-1), ultima = a.versiones[0];
  const rige = (v) => (v.publicado && v.publicado !== v.desde ? ` Rige desde el ${Texto.larga(v.desde)}.` : '');
  return [`Publicado en: ${Texto.publicacion(original)}.${rige(original)}`, ...(a.versiones.length > 1 ? [`Última reforma de este artículo: ${Texto.publicacion(ultima)}.${rige(ultima)}`] : [])];
}
async function verArticulo(sigla, clave, q = '', fecha_ = '') {
  const a = await pedir(`articulo/${encodeURIComponent(sigla)}/${encodeURIComponent(clave)}`);
  const ir = (f) => { location.hash = enFecha(a.familia, sigla, clave, q, f); };
  if (fecha_) { // desde aquí, el artículo es el que regía ese día
    const i = Texto.vigente(a.versiones, fecha_), v = a.versiones[i];
    if (!v || v.sin) return [a.etiqueta, nodo('h1', {}, `${a.etiqueta}, ${sigla}`), elegirFecha(fecha_, ir), nodo('p', { className: 'caja ojo' }, `El ${fecha(fecha_)} este artículo no estaba vigente.${v ? ` ${v.texto.replace(/^Artículo [\d.]+\.-\s*/, '')}` : ''}`), nodo('p', {}, nodo('a', { href: rutaDe(sigla, null, '', fecha_) }, 'Ver la norma en esa fecha'))];
    Object.assign(a, { texto: v.texto, epigrafe: v.epigrafe, enlace: v.enlace, pagina: v.pagina, fuente: v.nombre, reforma: v.publicado, reformas: [], nota: null, ubicacion: '', versiones: a.versiones.slice(i) });
  }
  const copiado = nodo('span', { role: 'status', className: 'nota' });
  const copiar = (texto, aviso) => async () => { try { await navigator.clipboard.writeText(texto); copiado.textContent = aviso; } catch { copiado.textContent = 'El navegador no permitió copiar.'; } };
  const parte = nodo('blockquote', { className: 'texto' }), bParte = nodo('button', { type: 'button', className: 'fuerte' }, icono('pertinente'), 'Copiar la parte pertinente');
  const tema = nodo('input', { type: 'search', maxLength: 200, value: q, placeholder: 'Palabras del tema' });
  const buscarParte = () => {
    const t = Texto.pertinente(a.texto, tema.value);
    bParte.disabled = !t;
    bParte.onclick = copiar(t, 'Parte pertinente copiada.');
    parte.replaceChildren(...(t ? parrafos(t) : [nodo('p', { className: 'nota' }, tema.value.trim() ? 'Este artículo no tiene esas palabras.' : 'Escriba de qué trata lo que necesita y aquí saldrá solo esa parte.')]));
  };
  tema.oninput = buscarParte; buscarParte();
  const donde = [...(fecha_ ? [`Texto vigente el ${Texto.larga(fecha_)}.`] : []), ...publicado(a)], numero = a.num ? `Art-${a.num}` : a.etiqueta.replace(/[^\p{L}\p{N}]+/gu, '-');
  const bajar = () => { descargar(`${sigla}-${numero}${fecha_ ? `-al-${fecha_}` : ''}.pdf`, `${a.nombre}, ${a.etiqueta}`, [...portada(a.nombre, donde), ...cuerpoPdf(a.texto)]); copiado.textContent = 'PDF descargado.'; };
  return [`${a.etiqueta}, ${sigla}`, nodo('div', { className: 'lectura' },
    nodo('article', { className: 'ley' }, nodo('p', { className: 'nota' }, nodo('a', { href: rutaDe(sigla, null, '', fecha_) }, a.nombre), a.ubicacion && `. ${a.ubicacion}`),
      nodo('h1', {}, a.epigrafe ? `${a.etiqueta}. ${a.epigrafe}` : a.etiqueta),
      a.reformas.map((r) => nodo('div', { className: 'caja ojo' }, nodo('p', {}, nodo('b', {}, 'Una publicación posterior nombra este artículo. '), `${r.titulo}, ${fecha(r.fecha)}.`), nodo('blockquote', {}, `…${r.extracto}…`),
        nodo('p', {}, externo(r.pdf && `${r.pdf}#page=${r.pagina || 1}`, `Abrir el Registro Oficial, página ${r.pagina || 1}`)))),
      a.nota && nodo('div', { className: 'caja ojo' }, nodo('p', {}, nodo('b', {}, 'Tome en cuenta. '), a.nota.texto), nodo('p', {}, externo(a.nota.enlace, `${a.nota.nombre} (${fecha(a.nota.desde)})`))),
      a.control.estado === 'Derogada' && nodo('p', { className: 'caja ojo' }, `Esta norma ya no rige. ${a.control.detalle}.`),
      fecha_ && nodo('p', { className: 'caja ojo' }, `Así regía el ${fecha(fecha_)}. No es necesariamente el texto actual.`),
      nodo('p', { className: 'nota' }, donde.join(' ')),
      a.versiones.length > 1 || a.familia.length > 1 || fecha_ ? elegirFecha(fecha_, ir) : false,
      a.aviso && nodo('p', { className: 'caja ojo' }, a.aviso),
      nodo('div', { className: 'acciones' }, nodo('button', { type: 'button', className: 'fuerte', onclick: copiar(a.texto, 'Artículo copiado.') }, icono('copiar'), 'Copiar todo el artículo'), nodo('button', { type: 'button', className: 'fuerte', onclick: bajar }, icono('descargar'), 'Descargar en PDF'),
        nodo('button', { type: 'button', onclick: copiar(cita(a), 'Cita copiada.') }, icono('cita'), 'Copiar cita'), externo(a.enlace, `Ver el documento oficial, página ${a.pagina || 1}`), copiado),
      nodo('div', { className: 'texto' }, parrafos(a.texto)),
      nodo('section', { className: 'caja' }, nodo('h2', {}, 'Solo la parte pertinente'), nodo('label', {}, 'Tema', tema), parte, bParte),
      nodo('div', { className: 'pasos' }, a.anterior ? nodo('a', { href: rutaDe(sigla, a.anterior.clave, '', fecha_) }, `‹ ${a.anterior.etiqueta}`) : nodo('span'), a.siguiente && nodo('a', { href: rutaDe(sigla, a.siguiente.clave, '', fecha_) }, `${a.siguiente.etiqueta} ›`))),
    nodo('aside', { className: 'lado' }, nodo('h2', {}, 'Estado de la ley'), control(a.control, sigla), sucesion(a.familia, sigla), nodo('h2', {}, 'Fuente'), nodo('p', {}, a.fuente),
      a.versiones.length > 1 && [nodo('h2', {}, 'Versiones'), a.versiones.map((v, i) => nodo('details', {}, nodo('summary', {}, `${v.sin ? 'Sin vigencia' : 'Texto que rige'} desde el ${fecha(v.desde)}`), nodo('p', {}, externo(v.enlace, v.nombre) || v.nombre), i > 0 && v.texto && nodo('blockquote', {}, parrafos(v.texto))))]))];
}
const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
const CLASES = { ley: ['Leyes y códigos', 'ley'], decreto: ['Decretos', 'decreto'], acuerdo: ['Acuerdos', 'acuerdo'], resolucion: ['Resoluciones', 'resolucion'], ordenanza: ['Ordenanzas', 'ordenanza'], sentencia: ['Sentencias', 'sentencia'], acta: ['Actas de congresos', 'acta'] };
const SENAL = [['ley', /^(?:LEY|C[ÓO]DIGO)\b/m], ['ordenanza', /ordenanza/i], ['sentencia', /\bSENTENCIA/], ['decreto', /\bDECRETO/], ['resolucion', /\bRESOLUCI/], ['acuerdo', /\bACUERDO/]];
const dibujo = (e) => (/^Ley /.test(e.titulo) ? 'ley' : /^Decreto /.test(e.titulo) ? 'decreto' : /^Resoluci/.test(e.titulo) ? 'resolucion' : e.fecha < '1979' ? 'acta' : SENAL.find(([, p]) => p.test(e.sumario))?.[0] || 'tiempo');
// Del sumario, solo los renglones que hablan de lo buscado; si no hay, el comienzo.
function renglones(sumario, q) {
  const raices = Texto.raices(q || ''), lineas = sumario.split('\n').filter((l, _, todas) => todas.length < 2 || l.length > 45 || !l.endsWith(':')); // sin los títulos sueltos
  const puntos = lineas.map((l) => { const p = Texto.palabras(l); return raices.filter((b) => p.some((x) => x.startsWith(b))).length; }), mejor = Math.max(0, ...puntos);
  const van = mejor ? lineas.filter((_, i) => puntos[i] === mejor) : [];
  return van.length ? van.slice(0, 3).map((l) => (l.length > 260 ? `${l.slice(0, 260)}…` : l)) : [sumario.replace(/\s+/g, ' ').slice(0, 200) + (sumario.length > 200 ? '…' : '')];
}
const publicaciones = (filas, q) => nodo('ul', { className: 'lista' }, filas.map((e) => nodo('li', { className: 'publicacion' }, icono(dibujo(e)), nodo('div', {},
  nodo('p', {}, nodo('b', {}, e.titulo), `, ${fecha(e.fecha)} `, e.leyes.map((l) => [sello(l, 'ojo'), ' '])),
  e.sumario ? renglones(e.sumario, q).map((l) => nodo('p', { className: 'extracto' }, l)) : nodo('p', { className: 'nota' }, 'Sin sumario. Abra el documento para ver el contenido.'),
  nodo('div', { className: 'acciones' }, e.pdf ? [nodo('a', { className: 'boton', href: `/api/pdf/${e.id}`, target: '_blank', rel: 'noopener' }, icono('ver'), 'Ver'), nodo('a', { className: 'boton', href: `/api/pdf/${e.id}?descargar=1`, download: '' }, icono('descargar'), 'Descargar')] : externo(e.enlace, 'Abrir la ficha en el sitio oficial (no tiene PDF)'),
    e.sumario.length > 200 && nodo('details', {}, nodo('summary', {}, 'Todo el sumario'), nodo('blockquote', {}, e.sumario)))))));
async function verRegistro(c) {
  const d = Object.fromEntries(['q', 'anio', 'mes', 'clase', 'todas'].map((k) => [k, c.get(k) || '']));
  if (!d.anio) d.mes = '';
  const r = await pedir(`ediciones?${new URLSearchParams(d)}`), filtrado = !!(d.q || d.anio || d.clase);
  const total = r.anios.reduce((s, a) => s + a[1], 0);
  const caja = nodo('input', { type: 'search', name: 'q', value: d.q, maxLength: 200, placeholder: 'Nombre de la ley, tema, cantón o número' });
  const lista = (name, valor, nada, opciones, mas = {}) => nodo('select', { name, ...mas }, nodo('option', { value: '' }, nada), opciones.map(([v, t]) => nodo('option', { value: v, selected: v === valor }, t)));
  const meses = lista('mes', d.mes, 'Todos', MESES.map((m, i) => [String(i + 1).padStart(2, '0'), m]), { disabled: !d.anio });
  const anios = lista('anio', d.anio, 'Todos', r.anios.map(([a]) => [a, a]), { onchange: (e) => { meses.disabled = !e.target.value; } });
  const f = nodo('form', { className: 'en-linea', role: 'search' }, nodo('label', {}, 'Buscar', caja), nodo('label', {}, 'Qué busca', lista('clase', d.clase, 'Todo', Object.entries(CLASES).map(([v, [x]]) => [v, x]))), nodo('label', {}, 'Año', anios), nodo('label', {}, 'Mes', meses), nodo('button', { className: 'fuerte' }, icono('buscar'), 'Buscar'));
  f.onsubmit = (e) => {
    e.preventDefault();
    const x = new URLSearchParams([...new FormData(f)].map(([k, v]) => [k, v.trim()]).filter(([, v]) => v)), h = `#/registro?${x}`;
    if (location.hash === h) mostrar(); else location.hash = h;
  };
  const cuantos = r.filas.length === 1 ? '1 publicación.' : r.mas ? `Se muestran las ${r.filas.length} más recientes. ${d.anio ? 'Elija un mes' : 'Elija un año'} o agregue palabras para ver otras.` : `${r.filas.length} publicaciones.`;
  return ['Todas las leyes', nodo('h1', {}, 'Leyes y normas de todos los años'), nodo('p', { className: 'nota' }, `${total.toLocaleString('es-EC')} publicaciones oficiales, de ${r.anios.at(-1)?.[0] ?? 'hoy'} a hoy. No están guardadas aquí: al abrir una, la app la trae del sitio oficial.`,
    r.pendientes > 0 && ` Faltan ${r.pendientes.toLocaleString('es-EC')} de años anteriores, que se siguen agregando.`), f,
    nodo('p', { className: 'nota', role: 'status' }, r.filas.length ? cuantos : 'Sin resultados. Pruebe con menos palabras o quite un filtro.',
      !filtrado && [' ', nodo('a', { href: `#/registro${d.todas ? '' : '?todas=true'}` }, d.todas ? 'Ver solo las de interés' : 'Son las de interés para la oficina. Ver todas')]),
    r.filas.length > 0 && publicaciones(r.filas, d.q)];
}
async function verCuentas(aviso) {
  const c = await pedir('cuentas');
  const error = nodo('p', { className: 'error', role: 'alert' });
  const correo = nodo('input', { type: 'email', required: true, autocomplete: 'off' });
  const rol = nodo('select', {}, [['lector', 'Lector'], ['revisor', 'Revisor'], ['admin', 'Administrador']].map(([v, t]) => nodo('option', { value: v }, t)));
  const invitar = async (a, b) => {
    error.textContent = '';
    try {
      const r = await pedir('cuentas', { accion: 'invitar', correo: a, rol: b });
      const enlace = `${location.origin}/#activar=${r.token}`;
      poner(...await verCuentas(nodo('div', { className: 'caja ojo' }, nodo('p', {}, `Envíe este enlace a ${a}. Sirve una vez y vence en 48 horas. No se volverá a mostrar.`), nodo('p', {}, nodo('code', {}, enlace)),
        nodo('button', { type: 'button', onclick: () => navigator.clipboard.writeText(enlace) }, 'Copiar enlace'))));
    } catch (e) { error.textContent = e.message; }
  };
  const f = nodo('form', { className: 'en-linea' }, nodo('label', {}, 'Correo', correo), nodo('label', {}, 'Rol', rol), nodo('button', { className: 'fuerte' }, 'Invitar'));
  f.onsubmit = (e) => { e.preventDefault(); invitar(correo.value, rol.value); };
  const activas = c.usuarios.filter((u) => u.activo).length;
  return ['Cuentas', nodo('h1', {}, 'Cuentas'), nodo('p', { className: 'nota' }, `${activas} de ${c.tope} cuentas activas.`), aviso, f, error,
    nodo('div', { className: 'tabla' }, nodo('table', {}, nodo('thead', {}, nodo('tr', {}, ['Correo', 'Rol', 'Estado', 'Acciones'].map((t) => nodo('th', { scope: 'col' }, t)))), nodo('tbody', {},
      c.usuarios.map((u) => nodo('tr', {}, nodo('td', {}, u.correo), nodo('td', {}, u.rol), nodo('td', {}, u.activo ? 'Activa' : 'Desactivada'), nodo('td', {}, nodo('div', { className: 'acciones' },
        nodo('button', { type: 'button', onclick: () => invitar(u.correo, u.rol) }, u.activo ? 'Renovar acceso' : 'Volver a invitar'),
        u.activo && u.correo !== yo.correo && nodo('button', { type: 'button', onclick: async (e) => {
          const b = e.currentTarget;
          if (b.dataset.seguro !== '1') { b.dataset.seguro = '1'; b.textContent = 'Confirmar: desactivar'; return; }
          try { await pedir('cuentas', { accion: 'desactivar', id: u.id }); poner(...await verCuentas()); } catch (x) { error.textContent = x.message; }
        } }, 'Desactivar'))))),
      c.pendientes.map((u) => nodo('tr', {}, nodo('td', {}, u.correo), nodo('td', {}, u.rol), nodo('td', {}, 'Invitación pendiente'), nodo('td', {}, '')))))) ];
}

// ---------- moverse ----------
const dia = (q) => (/^\d{4}-\d{2}-\d{2}$/.test(q.get('fecha') || '') ? q.get('fecha') : '');
async function mostrar() {
  const mio = ++turno;
  if (location.hash.startsWith('#activar=')) {
    const token = location.hash.slice(9);
    history.replaceState(null, '', '/'); // que el enlace no quede en el historial
    return activacion(token);
  }
  if (!yo) return entrada();
  const [ruta, consulta] = (location.hash.slice(2) || '').split('?');
  const partes = ruta.split('/').map(decodeURIComponent), q = new URLSearchParams(consulta);
  for (const a of document.querySelectorAll('nav a')) {
    const aqui = a.getAttribute('href') === `#/${partes[0] === 'norma' ? '' : partes[0]}`;
    if (aqui) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  }
  if (partes[0] !== 'buscar') $('#q').value = '';
  const lento = setTimeout(() => { if (mio === turno) principal.replaceChildren(nodo('p', { className: 'nota', role: 'status' }, 'Cargando')); }, 300);
  try {
    const v = partes[0] === 'buscar' ? await verBusqueda(q.get('q') || '') : partes[0] === 'norma' && partes[2] ? await verArticulo(partes[1], partes[2], q.get('q') || '', dia(q)) : partes[0] === 'norma' ? await verNorma(partes[1], dia(q))
      : partes[0] === 'registro' ? await verRegistro(q) : partes[0] === 'cuentas' ? await verCuentas() : await verLeyes();
    if (v && mio === turno) { poner(...v); scrollTo(0, 0); principal.focus({ preventScroll: true }); }
  } catch (e) { if (mio === turno) fallo(e); } finally { clearTimeout(lento); }
}
async function iniciar() {
  try { yo = await pedir('yo'); } catch (e) { yo = null; return e.codigo === 401 ? mostrar() : fallo(e); }
  $('#barra').hidden = false;
  $('#ir-cuentas').hidden = yo.rol !== 'admin';
  mostrar();
  try { const e = await pedir('estado'); $('#alarma').hidden = !e.alarma; $('#alarma').textContent = e.alarma; } catch { /* la vista ya muestra el problema */ }
}
$('#f-buscar').onsubmit = (e) => {
  e.preventDefault();
  const q = $('#q').value.trim();
  if (!q) return;
  const h = `#/buscar?${new URLSearchParams({ q })}`;
  if (location.hash === h) mostrar(); else location.hash = h;
};
$('#salir').onclick = async () => { try { await pedir('salir', {}); } catch { /* igual se cierra aquí */ } yo = null; history.replaceState(null, '', '/'); entrada('Sesión cerrada.'); };
addEventListener('hashchange', mostrar);
$('.saltar').onclick = (e) => { e.preventDefault(); principal.focus(); };
iniciar();
