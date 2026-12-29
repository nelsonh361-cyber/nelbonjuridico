// Consulta pública: lee archivos ya armados por consulta.py. No hay cuentas, servidor ni registro de lo que se busca.
import { entender, epocaDe, porNombre, sinTildes } from './buscar.js';

const { Texto, crearPdf } = globalThis;
const $ = (s) => document.querySelector(s);
const principal = $('#principal');
const AVISOS = 'https://github.com/nelsonh361-cyber/nelbonjuridico/issues/new';
const hoy = () => new Date().toLocaleDateString('sv');
let turno = 0, base = null;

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
  s.setAttribute('class', 'icono'); s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', `iconos.svg#${nombre}`);
  s.append(u);
  return s;
}
const fecha = (f) => f.split('-').reverse().join('/');
const vispera = (f) => new Date(Date.parse(f) - 86400_000).toISOString().slice(0, 10);
const externo = (u, texto) => (/^https:\/\//.test(u || '') ? nodo('a', { href: u, target: '_blank', rel: 'noopener noreferrer' }, texto) : texto);
const rutaDe = (sigla, clave, q, f) => `#/norma/${encodeURIComponent(sigla)}${clave == null ? '' : `/${encodeURIComponent(clave)}`}${q || f ? `?${new URLSearchParams({ ...(q && { q }), ...(f && { fecha: f }) })}` : ''}`;
const rutaBuscar = (q) => `#/buscar?${new URLSearchParams({ q })}`;
const ojo = (...x) => nodo('p', { className: 'caja ojo' }, ...x);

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

// ---------- datos ----------
const guardados = new Map();
function traer(ruta) {
  if (!guardados.has(ruta)) {
    guardados.set(ruta, fetch(`datos/${ruta}.json`).then((r) => { if (!r.ok) throw new Error(); return r.json(); }).catch(() => {
      guardados.delete(ruta);
      throw new Error('No se pudo leer el archivo. Revise su internet e intente de nuevo.');
    }));
  }
  return guardados.get(ruta);
}
const ley = (sigla) => base.leyes.find((l) => l.sigla === sigla);
const familia = (sigla) => Object.values(base.familias).find((f) => f.some((x) => x.sigla === sigla)) || [];
async function abrir(sigla) {
  const l = ley(sigla);
  if (!l) throw new Error('Esa norma no está en la consulta.');
  return { ...l, ...await traer(`normas/${l.archivo}`) };
}
// La versión que rige ese día, o null si el artículo no existía o estaba eliminado.
function version(p, dia) {
  const i = Texto.vigente(p.versiones, dia);
  return i < 0 || p.versiones[i].sin ? null : p.versiones[i];
}
const primera = (n) => n.partes.reduce((a, p) => (p.versiones.at(-1).desde < a ? p.versiones.at(-1).desde : a), '9999-12-31');
function documento(n, v) {
  const [nombre, url] = n.documentos[v.f];
  return { nombre, enlace: `${url}#page=${v.pagina || 1}` };
}
const comienzo = (t) => { const x = t.replace(/^(?:Art[íi]culo|Art\.)\s*[\d.]+[^\n]{0,12}?[-–—]\s*/, '').replace(/\n/g, ' '); return x.length > 130 ? `${x.slice(0, 130).replace(/ \S*$/, '')}…` : x; };

// Con normas sucesivas, la fecha decide cuál se abre. El número del artículo solo sirve dentro de la misma norma.
function enFecha(sigla, clave, q, f) {
  const fam = familia(sigla), cual = f ? fam.find((x) => x.desde <= f && (!x.hasta || f < x.hasta)) || fam[0] : fam.at(-1);
  if (!cual || cual.sigla === sigla) return rutaDe(sigla, clave, q, f);
  return cual.sigla ? rutaDe(cual.sigla, null, '', f) : `#/sin-constitucion?fecha=${f}`;
}
function elegirFecha(f, ir) {
  const caja = nodo('input', { type: 'date', value: f, min: '1830-01-01', max: hoy() });
  const forma = nodo('form', { className: 'en-linea' }, nodo('label', {}, 'Ver como regía el día', caja), nodo('button', {}, icono('tiempo'), 'Ver'), f && nodo('button', { type: 'button', onclick: () => ir('') }, 'Ver la actual'));
  forma.onsubmit = (e) => { e.preventDefault(); ir(caja.value); };
  return forma;
}

// ---------- lado ----------
function estado(l) {
  const vieja = l.estado === 'Derogada';
  return [nodo('h2', {}, 'Estado'), nodo('p', {}, nodo('span', { className: `sello ${vieja ? 'mal' : l.aprobada ? 'bien' : 'ojo'}` }, icono(l.aprobada && !vieja ? 'vigente' : 'aviso'), vieja ? 'Ya no rige' : l.aprobada ? 'Texto revisado' : 'Borrador')),
    nodo('p', { className: 'nota' }, vieja ? `${l.detalle}.` : `Última reforma incorporada: ${fecha(l.reforma)}. Puede haber reformas posteriores que no estén aquí.`),
    l.reformas?.length > 0 && [nodo('h2', {}, 'Reformas mientras rigió'), nodo('ul', {}, l.reformas.map((r) => nodo('li', {}, `${fecha(r.fecha)}: `, externo(r.url, r.titulo), r.aviso && nodo('div', { className: 'nota' }, r.aviso))))]];
}
function sucesion(sigla) {
  const fam = familia(sigla);
  if (fam.length < 2) return false;
  const lista = nodo('ul', {}, fam.map((x) => nodo('li', {}, !x.sigla ? 'Sin constitución' : x.sigla === sigla ? nodo('b', {}, x.sigla) : nodo('a', { href: rutaDe(x.sigla) }, x.sigla),
    x.hasta ? `: ${x.sigla ? 'rigió ' : ''}del ${fecha(x.desde)} al ${fecha(vispera(x.hasta))}` : `: rige desde el ${fecha(x.desde)}`, x.nota && nodo('div', { className: 'nota' }, x.nota))));
  return [nodo('h2', {}, 'Textos sucesivos'), fam.length > 5 ? nodo('details', {}, nodo('summary', {}, 'Ver cuál rigió en cada época'), lista) : lista];
}

// ---------- pantallas: devuelven [título, ...contenido] ----------
function verInicio() {
  const fila = (l) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(l.sigla) }, nodo('b', {}, l.sigla), nodo('span', {}, l.nombre), nodo('span', { className: 'fecha' }, l.estado === 'Derogada' ? '' : `Reforma: ${fecha(l.reforma)}`)));
  const caja = nodo('input', { type: 'search', maxLength: 200, ariaLabel: 'Buscar una ley, artículo o tema', placeholder: 'Ley, artículo o tema' });
  const f = nodo('form', { className: 'grande', role: 'search' }, caja, nodo('button', {}, icono('buscar'), 'Buscar'));
  f.onsubmit = (e) => { e.preventDefault(); if (caja.value.trim()) location.hash = rutaBuscar(caja.value.trim()); };
  const ejemplo = (q) => nodo('a', { href: rutaBuscar(q) }, q);
  const rigen = base.leyes.filter((l) => l.estado !== 'Derogada'), viejas = base.leyes.filter((l) => l.estado === 'Derogada');
  const cual = nodo('select', {}, rigen.map((l) => nodo('option', { value: l.sigla }, `${l.sigla}: ${l.nombre}`))), dia = nodo('input', { type: 'date', min: '1830-01-01', max: hoy(), required: true });
  cual.value = 'LOSNCP';
  const epoca = nodo('form', { className: 'caja epoca' }, nodo('h2', {}, '¿Qué decía la ley ese día?'), nodo('label', {}, 'Norma', cual), nodo('label', {}, 'Fecha', dia), nodo('button', { className: 'fuerte' }, icono('tiempo'), 'Ver la ley'));
  epoca.onsubmit = (e) => { e.preventDefault(); location.hash = enFecha(cual.value, null, '', dia.value); };
  return ['Inicio', nodo('section', { className: 'apertura' }, nodo('h1', {}, '¿Qué ley necesita?'), f, nodo('p', { className: 'ejemplos' }, 'Por ejemplo: ', ejemplo('LOSNCP 51'), ', ', ejemplo('COIP legítima defensa'), ', ', ejemplo('vacaciones'), ' o ', ejemplo('constitución 1950'), '.')),
    epoca,
    nodo('h2', {}, 'Normas que rigen'), nodo('ul', { className: 'lista' }, rigen.map(fila)),
    nodo('h2', {}, 'Normas anteriores'), nodo('p', { className: 'nota' }, 'Ya no rigen. Sirven para revisar documentos de esos años.'), nodo('details', { className: 'caja-lisa' }, nodo('summary', {}, `Ver las ${viejas.length} normas anteriores`), nodo('ul', { className: 'lista' }, viejas.map(fila)))];
}

async function verNorma(sigla, f) {
  const n = await abrir(sigla), dia = f || hoy(), fam = familia(sigla);
  if (f && fam.length && !fam.some((x) => x.sigla === sigla && x.desde <= f && (!x.hasta || f < x.hasta))) {
    const otra = enFecha(sigla, null, '', f);
    if (otra !== rutaDe(sigla, null, '', f)) { location.replace(otra); return null; }
  }
  const partes = n.partes.map((p) => ({ p, v: version(p, dia) })).filter((x) => x.v), grupos = [];
  const actual = dia >= n.reforma; // antes de la última reforma, los títulos y capítulos podían ser otros
  for (const x of partes) {
    const donde = actual ? x.p.ubicacion : '';
    if (!grupos.length || grupos.at(-1).donde !== donde) grupos.push({ donde, partes: [] });
    grupos.at(-1).partes.push(x);
  }
  const listo = nodo('span', { role: 'status', className: 'nota' });
  const bajar = () => {
    const pubs = n.publicaciones.filter(([d]) => d <= dia).map(([d, nombre]) => Texto.publicacion({ nombre, desde: d }));
    descargar(`${n.archivo}${f ? `-al-${f}` : ''}.pdf`, n.nombre, [...portada(n, [...(f ? [`Texto vigente el ${Texto.larga(f)}.`] : []), `Publicado en: ${pubs[0]}.`, ...(pubs.length > 1 ? [`Reformas y correcciones: ${pubs.slice(1).join('; ')}.`] : [])]),
      ...grupos.flatMap((g) => [...(g.donde ? [{ texto: g.donde, negrita: true, antes: 16 }] : []), ...g.partes.flatMap(({ v }) => cuerpoPdf(v.texto).map((c, i) => (i ? c : { ...c, antes: 12 })))])]);
    listo.textContent = 'PDF descargado.';
  };
  const vieja = n.estado === 'Derogada', fuera = n.partes.length - partes.length;
  return [n.nombre, nodo('h1', {}, n.nombre),
    f && ojo(partes.length ? `Así regía el ${fecha(f)}. No es necesariamente el texto actual.` : `La consulta no tiene el texto que regía el ${fecha(f)}. El más antiguo que tiene de esta norma rige desde el ${fecha(primera(n))}. Si antes hubo otra ley, búsquela en el Registro Oficial.`),
    vieja && ojo(`Esta norma ya no rige. ${n.detalle}. Los números de los artículos no coinciden con los de hoy.`),
    elegirFecha(f, (x) => { location.hash = enFecha(sigla, null, '', x); }),
    partes.length > 0 && nodo('div', { className: 'acciones' }, nodo('button', { type: 'button', onclick: bajar }, icono('descargar'), `Descargar la norma ${f ? 'de esa fecha' : 'completa'} en PDF`), listo),
    !f && fuera > 0 && nodo('p', { className: 'nota' }, `${fuera === 1 ? '1 artículo ya no está vigente' : `${fuera} artículos ya no están vigentes`}. Para verlos, elija una fecha en que regían.`),
    nodo('div', { className: 'lectura' },
      nodo('div', { className: 'indice' }, grupos.map((g) => [g.donde && nodo('h2', {}, g.donde), nodo('ul', { className: 'lista' }, g.partes.map(({ p, v }) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(sigla, p.clave, '', f) }, nodo('b', {}, p.etiqueta), nodo('span', {}, v.epigrafe || comienzo(v.texto))))))])),
      nodo('aside', { className: 'lado' }, estado(n), sucesion(sigla), nodo('h2', {}, 'Fuentes'), nodo('ul', {}, n.publicaciones.map(([d, nombre, url]) => nodo('li', {}, externo(url, nombre), ` (${fecha(d)})`)))))];
}

async function verArticulo(sigla, clave, q, f) {
  const n = await abrir(sigla), i = n.partes.findIndex((p) => p.clave.toLowerCase() === clave.toLowerCase()), p = n.partes[i], dia = f || hoy();
  if (!p) return ['Sin resultados', nodo('h1', {}, `No existe ese artículo en ${sigla}`), nodo('p', {}, nodo('a', { href: rutaDe(sigla) }, `Ver ${n.nombre}`))];
  const ir = (x) => { location.hash = enFecha(sigla, p.clave, q, x); };
  const k = Texto.vigente(p.versiones, dia), v = p.versiones[k], futura = !f && k > 0 && p.versiones[k - 1];
  const vecino = (paso) => { for (let j = i + paso; n.partes[j]; j += paso) if (version(n.partes[j], dia)) return n.partes[j]; return null; };
  const historia = () => nodo('aside', { className: 'lado' }, estado(n), sucesion(sigla), nodo('h2', {}, `Versiones de este artículo (${p.versiones.length})`), p.versiones.map((x, j) => {
    const d = documento(n, x);
    return nodo('details', {}, nodo('summary', {}, `${x.sin ? 'Sin vigencia' : j === k ? 'Este texto rige' : 'Rige'} desde el ${fecha(x.desde)}`), nodo('p', {}, externo(d.enlace, d.nombre)), j !== k && nodo('blockquote', {}, parrafos(x.texto)));
  }));
  const nombre = nodo('p', { className: 'nota' }, nodo('a', { href: rutaDe(sigla, null, '', f) }, n.nombre), dia >= n.reforma && p.ubicacion && `. ${p.ubicacion}`);
  if (!v || v.sin) {
    return [`${p.etiqueta}, ${sigla}`, nodo('div', { className: 'lectura' }, nodo('article', { className: 'ley' }, nombre, nodo('h1', {}, p.etiqueta), elegirFecha(f, ir),
      ojo(v ? `${f ? `El ${fecha(f)} este artículo no estaba vigente.` : 'Este artículo ya no está vigente.'} ${v.texto.replace(/^Artículo [\d.]+\.-\s*/, '')}` : `La consulta no tiene un texto de este artículo para el ${fecha(dia)}. El más antiguo que tiene rige desde el ${fecha(p.versiones.at(-1).desde)}.`)), historia())];
  }
  const doc = documento(n, v), listo = nodo('span', { role: 'status', className: 'nota' });
  const copiar = (texto, aviso) => async () => { try { await navigator.clipboard.writeText(texto); listo.textContent = aviso; } catch { listo.textContent = 'El navegador no permitió copiar.'; } };
  const original = p.versiones.at(-1), rige = (x) => (x.publicado && x.publicado !== x.desde ? ` Rige desde el ${Texto.larga(x.desde)}.` : '');
  const salio = (x) => Texto.publicacion({ nombre: documento(n, x).nombre, desde: x.desde, publicado: x.publicado });
  const donde = [...(f ? [`Texto vigente el ${Texto.larga(f)}.`] : []), `Publicado en: ${salio(original)}.${rige(original)}`, ...(v !== original ? [`Última reforma de este artículo: ${salio(v)}.${rige(v)}`] : [])];
  const cita = `${n.nombre}, ${p.num ? (sigla === 'NCI' ? `Norma ${p.num}` : `Art. ${p.num}`) : p.etiqueta} (${salio(v)}; ${f ? `texto vigente el ${fecha(f)}; ` : ''}consultado: ${fecha(hoy())}${n.aprobada ? '' : '; borrador sin revisar'})`;
  const parte = nodo('blockquote', { className: 'texto' }), bParte = nodo('button', { type: 'button' }, icono('pertinente'), 'Copiar la parte pertinente'), tema = nodo('input', { type: 'search', maxLength: 200, value: q, placeholder: 'Palabras del tema' });
  const buscarParte = () => {
    const t = Texto.pertinente(v.texto, tema.value);
    bParte.disabled = !t; bParte.onclick = copiar(t, 'Parte pertinente copiada.');
    parte.replaceChildren(...(t ? parrafos(t) : [nodo('p', { className: 'nota' }, tema.value.trim() ? 'Este artículo no tiene esas palabras.' : 'Escriba de qué trata lo que necesita y aquí saldrá solo esa parte.')]));
  };
  tema.oninput = buscarParte; buscarParte();
  const bajar = () => { descargar(`${n.archivo}-${p.num ? `Art-${p.num}` : p.etiqueta.replace(/[^\p{L}\p{N}]+/gu, '-')}${f ? `-al-${f}` : ''}.pdf`, `${n.nombre}, ${p.etiqueta}`, [...portada(n, donde), ...cuerpoPdf(v.texto)]); listo.textContent = 'PDF descargado.'; };
  const error = `${AVISOS}?${new URLSearchParams({ title: `Error en ${sigla}, ${p.etiqueta}`, body: `Norma: ${n.nombre}\nArtículo: ${p.etiqueta}\nTexto que rige desde: ${fecha(v.desde)}\nPublicación: ${doc.nombre}\n\nQué está mal:\n` })}`;
  const antes = vecino(-1), despues = vecino(1);
  return [`${p.etiqueta}, ${sigla}`, nodo('div', { className: 'lectura' },
    nodo('article', { className: 'ley' }, nombre, nodo('h1', {}, v.epigrafe ? `${p.etiqueta}. ${v.epigrafe}` : p.etiqueta),
      futura && nodo('div', { className: 'caja ojo' }, nodo('p', {}, `Desde el ${fecha(futura.desde)} este artículo dirá otra cosa: `, externo(documento(n, futura).enlace, documento(n, futura).nombre), '.')),
      p.nota && !f && nodo('div', { className: 'caja ojo' }, nodo('p', {}, nodo('b', {}, 'Tome en cuenta. '), p.nota.texto), nodo('p', {}, externo(`${p.nota.url}#page=${p.nota.pagina || 1}`, `${p.nota.nombre} (${fecha(p.nota.desde)})`))),
      n.estado === 'Derogada' && ojo(`Esta norma ya no rige. ${n.detalle}.`),
      f && ojo(`Así regía el ${fecha(f)}. No es necesariamente el texto actual.`),
      nodo('p', { className: 'nota' }, donde.join(' ')),
      elegirFecha(f, ir),
      nodo('div', { className: 'acciones' }, nodo('a', { className: 'boton fuerte', href: doc.enlace, target: '_blank', rel: 'noopener noreferrer' }, icono('oficial'), `Comparar con el documento oficial, página ${v.pagina || 1}`),
        nodo('button', { type: 'button', onclick: copiar(v.texto, 'Artículo copiado.') }, icono('copiar'), 'Copiar artículo'), nodo('button', { type: 'button', onclick: copiar(cita, 'Cita copiada.') }, icono('cita'), 'Copiar cita'), nodo('button', { type: 'button', onclick: bajar }, icono('descargar'), 'Descargar en PDF'), listo),
      nodo('div', { className: 'texto' }, parrafos(v.texto)),
      nodo('p', {}, externo(error, 'Avisar de un error en este artículo'), ' (necesita una cuenta de GitHub)'),
      nodo('section', { className: 'caja' }, nodo('h2', {}, 'Solo la parte pertinente'), nodo('label', {}, 'Tema', tema), parte, bParte),
      nodo('div', { className: 'pasos' }, antes ? nodo('a', { href: rutaDe(sigla, antes.clave, '', f) }, `‹ ${antes.etiqueta}`) : nodo('span'), despues && nodo('a', { href: rutaDe(sigla, despues.clave, '', f) }, `${despues.etiqueta} ›`))),
    historia())];
}

// ---------- buscar ----------
const raiz = (p) => { const q = sinTildes(p).toLowerCase(), fin = ['es', 's'].find((x) => q.endsWith(x) && q.length - x.length >= 4); return fin ? q.slice(0, -fin.length) : q; };
const calza = (palabra, r) => (r.length >= 4 ? palabra.startsWith(r) : palabra === r);
// Artículos vigentes con esas palabras: primero los que tienen más de ellas, y entre esos, los que las llevan en el título.
async function enTodas(raices) {
  const puntos = new Map();
  await Promise.all(raices.map(async (r) => {
    if (!base.cubos.includes(r.slice(0, 2))) return;
    const cubo = await traer(`indice/${r.slice(0, 2)}`), suyos = new Map();
    for (const [w, [texto, titulo]] of Object.entries(cubo)) {
      if (!calza(w, r)) continue;
      for (const x of texto) if (!suyos.has(x)) suyos.set(x, 0);
      for (const x of titulo) suyos.set(x, 1);
    }
    for (const [x, t] of suyos) { const a = puntos.get(x) || [0, 0]; puntos.set(x, [a[0] + 1, a[1] + t]); }
  }));
  const todas = [...puntos].some(([, [n]]) => n === raices.length);
  return { todas, filas: [...puntos].filter(([, [n]]) => !todas || n === raices.length).sort(([a, x], [b, y]) => y[0] - x[0] || y[1] - x[1] || a - b).map(([x]) => x) };
}
function enUna(n, raices, frases, dia) {
  const cuenta = (t) => { const w = Texto.palabras(t); return raices.filter((r) => w.some((x) => calza(x, r))).length; }, plano = (t) => sinTildes(t).toLowerCase();
  const filas = n.partes.flatMap((p) => {
    const v = version(p, dia);
    if (!v || !frases.every((f) => plano(v.texto).includes(plano(f)))) return [];
    const c = cuenta(`${v.epigrafe || ''} ${v.texto}`);
    return c || !raices.length ? [{ p, v, c, t: cuenta(v.epigrafe || '') }] : [];
  });
  const todas = filas.some((x) => x.c === raices.length);
  return { todas, filas: filas.filter((x) => !todas || x.c === raices.length).sort((a, b) => b.c - a.c || b.t - a.t) };
}
async function verBusqueda(q) {
  const alias = base.alias, conEpoca = epocaDe(q), nombrada = (t) => { const e = entender(t, alias); if (!e.sigla && !e.frases.length) { e.sigla = porNombre(e.palabras.join(' '), base.leyes); if (e.sigla) e.palabras = []; } return e; };
  let e = nombrada(q), f = '';
  if (conEpoca.epoca && !/-\d{4}$/.test(e.sigla || '')) {
    const x = nombrada(conEpoca.resto);
    if (x.sigla) { e = x; f = conEpoca.epoca.hasta > hoy() ? hoy() : conEpoca.epoca.hasta; }
  }
  let { sigla, num, palabras, frases } = e, aviso = '';
  if (sigla && f) {
    const destino = enFecha(sigla, null, '', f);
    if (destino !== rutaDe(sigla, null, '', f) || (!num && !palabras.length && !frases.length)) { location.replace(destino); return null; }
  }
  if (sigla && !palabras.length && !frases.length) { location.replace(rutaDe(sigla, num, '', f)); return null; }
  const cabeza = [`Buscar ${q}`, nodo('h1', {}, `Resultados de «${q}»`)], tema = [...palabras, ...frases].join(' ');
  const lista = (filas) => nodo('ul', { className: 'lista' }, filas.slice(0, 60).map(([s, clave, etiqueta, titulo, extracto]) => nodo('li', {}, nodo('a', { className: 'fila', href: rutaDe(s, clave, tema, f) }, nodo('b', {}, `${s}, ${etiqueta}`), nodo('span', {}, titulo), extracto && nodo('span', { className: 'extracto' }, extracto)))));
  const total = (n) => nodo('p', { className: 'nota', role: 'status' }, `${aviso}${n === 1 ? '1 artículo' : `${n} artículos`}${n > 60 ? '. Se muestran 60: agregue una palabra o la ley para afinar' : ''}.`);
  const nada = [...cabeza, nodo('p', { className: 'nota', role: 'status' }, 'Sin resultados. Pruebe con menos palabras o con otra forma de decirlo.')];
  const raices = [...new Set(palabras.map(raiz))];
  if (sigla) {
    const n = await abrir(sigla), propio = num && n.partes.find((p) => p.num.toLowerCase() === num.toLowerCase());
    if (propio && version(propio, f || hoy()) && Texto.pertinente(version(propio, f || hoy()).texto, tema)) { location.replace(rutaDe(sigla, propio.clave, tema, f)); return null; }
    const r = enUna(n, raices, frases, f || hoy());
    if (!r.filas.length) return nada;
    if (num) aviso = `El artículo ${num} no trata de eso. Esto es lo que hay sobre el tema en ${sigla}. `;
    if (!r.todas && raices.length > 1) aviso += 'Ningún artículo tiene todas las palabras. Estos tienen alguna. ';
    return [...cabeza, total(r.filas.length), lista(r.filas.map(({ p, v }) => [sigla, p.clave, p.etiqueta, v.epigrafe || comienzo(v.texto), Texto.pertinente(v.texto, tema).split('\n').filter((x) => x !== '(…)').at(-1)?.slice(0, 220)]))];
  }
  const titulos = await traer('titulos'), dato = ([n, ...x]) => [base.leyes[n].sigla, ...x];
  if (num && !palabras.length && !frases.length) {
    const filas = titulos.filter((x) => x[1].toLowerCase() === num.toLowerCase()).map(dato);
    return filas.length ? [...cabeza, total(filas.length), lista(filas)] : nada;
  }
  const todasRaices = [...new Set([...raices, ...frases.flatMap((x) => entender(x, {}).palabras).map(raiz)])];
  if (!todasRaices.length) return nada;
  const r = await enTodas(todasRaices);
  let filas = r.filas.map((x) => dato(titulos[x]));
  if (num) { const suyo = filas.filter((x) => x[1].toLowerCase() === num.toLowerCase()); if (suyo.length && r.todas) filas = suyo; else aviso = `Ningún artículo ${num} trata de eso. Esto es lo que hay sobre el tema. `; }
  if (!filas.length) return nada;
  if (!r.todas && todasRaices.length > 1) aviso += 'Ningún artículo tiene todas las palabras. Estos tienen alguna. ';
  if (frases.length) aviso += 'Para buscar la frase exacta, escriba también la ley. ';
  return [...cabeza, total(filas.length), lista(filas)];
}
function verVacio(f) {
  const x = familia('CRE').find((t) => !t.sigla && t.desde <= f && f < t.hasta);
  return ['Sin constitución', nodo('h1', {}, `El ${fecha(f)} no regía ninguna constitución con certeza`), x && nodo('p', {}, `Ese periodo va del ${fecha(x.desde)} al ${fecha(vispera(x.hasta))}. ${x.nota || ''}`), elegirFecha(f, (d) => { location.hash = enFecha('CRE', null, '', d); }), nodo('div', { className: 'lectura' }, nodo('div', {}, sucesion('CRE')))];
}

// ---------- PDF ----------
const portada = (n, lineas) => [{ texto: n.nombre, cuerpo: 14, negrita: true }, ...(n.aprobada ? [] : [{ texto: 'BORRADOR. Texto sin revisar por una persona. Compárelo con el Registro Oficial antes de citarlo.', negrita: true, antes: 6 }]), ...lineas.map((l, i) => ({ texto: l, cuerpo: 10, gris: true, antes: i ? 0 : 6 })), { raya: true, antes: 10 }];
const cuerpoPdf = (texto) => texto.split('\n').map((l) => ({ texto: l, antes: 6 }));
function descargar(nombre, titulo, bloques) {
  const url = URL.createObjectURL(new Blob([crearPdf(bloques, titulo)], { type: 'application/pdf' })), a = nodo('a', { href: url, download: nombre });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 60_000);
}

// ---------- rutas ----------
async function mostrar() {
  if (location.hash === '#principal') return;
  const mio = ++turno, [camino, consulta] = location.hash.slice(2).split('?'), datos = new URLSearchParams(consulta);
  const f = /^\d{4}-\d{2}-\d{2}$/.test(datos.get('fecha') || '') && !Number.isNaN(Date.parse(datos.get('fecha'))) ? datos.get('fecha') : '', q = (datos.get('q') || '').slice(0, 200);
  const espera = setTimeout(() => { if (mio === turno) principal.replaceChildren(nodo('p', { id: 'cargando', role: 'status' }, 'Abriendo…')); }, 250);
  let sale;
  try {
    base ??= await traer('leyes');
    const [seccion, sigla, clave] = camino.split('/').map(decodeURIComponent);
    sale = seccion === 'norma' ? await (clave ? verArticulo(sigla, clave, q, f) : verNorma(sigla, f)) : seccion === 'buscar' && q.trim() ? await verBusqueda(q.normalize('NFC').trim()) : seccion === 'sin-constitucion' && f ? verVacio(f) : verInicio();
  } catch (e) { sale = ['Aviso', nodo('h1', {}, 'No se pudo mostrar'), nodo('p', { className: 'error', role: 'alert' }, e instanceof URIError ? 'La dirección está incompleta.' : e.message), nodo('p', {}, nodo('a', { href: '#/' }, 'Ir al inicio'))]; }
  clearTimeout(espera);
  if (mio !== turno || !sale) return;
  const [titulo, ...cosas] = sale;
  document.title = titulo === 'Inicio' ? 'NelbonJuridico' : `${titulo}. NelbonJuridico`;
  document.body.className = titulo === 'Inicio' ? 'portada-a' : '';
  $('#borrador').hidden = base?.leyes.every((l) => l.aprobada) ?? false;
  $('#q').value = q;
  principal.replaceChildren(...cosas.flat(9).filter(Boolean));
  scrollTo(0, 0);
  if (mio > 1) principal.focus({ preventScroll: true });
}
$('#f-buscar').onsubmit = (e) => { e.preventDefault(); const q = $('#q').value.trim(); if (q) location.hash = rutaBuscar(q); };
addEventListener('hashchange', mostrar);
mostrar();
