// Lee el Registro Oficial en la nube: qué trae una edición y qué leyes conocidas puede reformar.
// Es la misma lógica de nucleo/registro.py y nucleo/reformas.py; los patrones salen de allí (patrones.js).
import P from './patrones.js';

const re = ([fuente, banderas], mas = '') => new RegExp(fuente, banderas + mas);
const R = Object.fromEntries(Object.entries(P).filter(([, v]) => Array.isArray(v) && typeof v[0] === 'string').map(([k, v]) => [k, re(v)]));
const LEYES = P.LEYES.map(([s, f, b]) => [s, new RegExp(f, `${b}g`)]);
const CLASES = Object.entries(P.CLASES).map(([k, v]) => [k, re(v)]);
export const LISTAS = P.LISTAS;
const desde = (patron, texto, pos) => { const x = new RegExp(patron.source, `${patron.flags.replace(/[gy]/g, '')}y`); x.lastIndex = pos; return x.exec(texto); };
const todos = (patron, texto, mas = '') => [...texto.matchAll(new RegExp(patron.source, `${patron.flags.replace(/[gy]/g, '')}g${mas}`))];

export const normal = (t) => t.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/[\s\x1c-\x1f\x85]+/g, ' ');
export const ajeno = (t) => R.PLATAFORMA.test(t || '');
export const clasesDe = (sumario) => CLASES.filter(([, p]) => p.test(sumario || '')).map(([k]) => k);
export function tipoDe(categoria) {
  const c = normal(categoria || '');
  return ['suplemento', 'especial', 'constitucional', 'juridica'].find((k) => c.includes(k)) || 'registro';
}

// [inicio, fin, sigla] sin cruces: gana el nombre más largo.
export function menciones(texto) {
  const halladas = LEYES.flatMap(([s, p], i) => [...texto.matchAll(p)].map((m) => [m.index, m.index + m[0].length, i, s])).sort((a, b) => a[0] - b[0] || b[1] - a[1] || a[2] - b[2]);
  const sale = [];
  let fin = 0;
  for (const [a, b, , s] of halladas) if (a >= fin) { fin = b; sale.push([a, b, s]); }
  return sale;
}

// 2: hay que leer el PDF entero; 1: tema de interés; 0: nada.
export function interes(titulo, sumario) {
  let grado = 0;
  const junto = normal(sumario.split('\n').join(' '));
  for (const [ini] of menciones(junto)) {
    if (/(?:\bexpide[n]?|reform\w+|sustituy\w+|derog\w+|modific\w+)(?: (?:parcialmente|al?|del?|el|la|las|los|siguiente))* ?[:"“]? ?$/.test(junto.slice(Math.max(0, ini - 60), ini))) return 2;
  }
  for (const x of sumario.split('\n').map((y) => normal(y).trim())) {
    if (R.LEY.test(x) || R.SENTENCIA.test(x) || R.SIEMPRE.test(x)) return 2;
    if (R.AJENO.test(x)) continue;
    if (R.REFORMA.test(x) || (/reform|derog|sustitu|modific|fe de errat/.test(x) && menciones(x).length)) return 2;
    const m = /\bexpide[n]? (?:el|la|las|los) /.exec(x);
    if (m && menciones(x.slice(m.index + m[0].length)).some(([ini]) => ini === 0)) return 2;
    if (R.TEMAS.test(x)) grado = 1;
  }
  return grado;
}

const clave = (a) => a.split(/[.-]/).map((x) => (/^\d+$/.test(x) ? +x : 0));
const porNumero = (a, b) => { const x = clave(a), y = clave(b); for (let i = 0; i < Math.max(x.length, y.length); i++) if ((x[i] ?? -1) !== (y[i] ?? -1)) return (x[i] ?? -1) - (y[i] ?? -1); return 0; };
const numeros = (t) => t.match(/\d+(?:\.\d+)*/g) || [];

// [{sigla, articulos, pagina, extracto, detalle: {artículo: [página, extracto]}}] según los textos por página.
export function detectar(paginas, sumario = '') {
  const partes = [], originales = [], donde = [];
  let largo = 0;
  paginas.forEach((p, i) => {
    const junta = p.replace(/-\n(?=[a-záéíóúñ])/g, ''), t = `${normal(junta)} `, o = `${junta.normalize('NFC').replace(/\s+/g, ' ')} `;
    donde.push([largo, i + 1]); partes.push(t); originales.push(o.length === t.length ? o : t); largo += t.length;
  });
  const texto = partes.join(''), original = originales.join(''), considera = /\bconsiderando ?:/.exec(texto), sumarioN = normal(sumario);
  const portada = donde.length ? Math.min(donde.length > 1 ? donde[Math.min(3, donde.length - 1)][0] : 3000, considera ? considera.index : largo) : 0;
  const pagina = (pos) => donde.findLast(([ini]) => ini <= pos)[1];
  const pasaje = (pos) => {
    const corte = Math.max(...['. ', '; ', '" ', '” '].map((x) => { const i = texto.lastIndexOf(x, pos - x.length); return i >= Math.max(0, pos - 220) ? i : -1; }));
    return original.slice(corte >= 0 ? corte + 2 : Math.max(0, pos - 100), pos + 480).replace(/^[ -]+|[ -]+$/g, '');
  };
  const halla = new Map();
  const anotar = (sigla, pos, arts = []) => {
    if (!halla.has(sigla)) halla.set(sigla, { pos, arts: new Set(), firme: false, detalle: {} });
    const r = halla.get(sigla);
    if (arts.length && !r.firme) { r.pos = pos; r.firme = true; }
    for (const a of arts) { r.arts.add(a); r.detalle[a] ??= [pagina(pos), pasaje(pos)]; }
  };
  // ¿Está dentro de un "Que, el artículo 65 de la Ley X dispone…"?
  const considerando = (pos) => {
    const m = /(?:[;:.,”"]|^|\by|considerando)\s*que,? (?:[^;]{0,330})$/.exec(texto.slice(Math.max(0, pos - 340), pos));
    return !!m && !/\b(?:resuelve|decreta|acuerda|expide|expedir|reforme(?:n)?se|sustituya(?:n)?se|agregue(?:n)?se)\b/.test(m[0]);
  };
  const dichas = menciones(texto), inicio = new Map(dichas.map(([ini, , s]) => [ini, s]));
  const tramos = todos(/\bconsiderando ?:/, texto).map((m) => [m.index, null]);
  for (const m of [...todos(R.BLOQUE, texto, 'd'), ...todos(R.SIGUIENTES_A, texto, 'd')]) {
    const ini = m.indices[1][0], s = inicio.get(ini) ?? [...inicio].find(([i]) => ini - 45 <= i && i <= ini + 45)?.[1] ?? null;
    if (!R.CITA.test(texto.slice(Math.max(0, m.index - 120), m.index))) { tramos.push([m.index, s]); if (s) anotar(s, m.index); }
  }
  for (const [ini, fin, s] of dichas) {
    const antes = texto.slice(Math.max(0, ini - 230), ini);
    if ((R.CITA.test(antes) && !R.PLAZO.test(antes)) || considerando(ini)) continue;
    if (R.BLOQUE_ANTES.test(antes) && (ini < portada || /(?:reform|modifi[qc])[a-z]*se(?: en)?(?: la| el| las)? ?$|\b(?:expide(?:n|se)?|expidense|expedir|resuelve|decreta|acuerda)\b/.test(antes))) { tramos.push([ini, s]); anotar(s, ini); }
    else if ((/\b(?:en|al?)(?: el| la| los| las)? $/.test(antes) && desde(R.ORDEN_DIRECTA, texto, fin))
      || (/\b(?:reformas?|reformatorias?|modificaciones) (?:al?|en)(?: el| la)? ["“]?$/.test(antes) && desde(R.TRAS_SUBTITULO, texto, fin) && R.MANDA.test(texto.slice(fin, fin + 260)))) { tramos.push([ini, s]); anotar(s, ini); }
    else if (R.INCONST.test(antes) && s !== 'CRE') {
      const m = /art(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)[^.;]{0,60}$/.exec(antes);
      anotar(s, ini, m ? [m[1]] : []);
    } else if (R.PLAZO.test(antes)) {
      const m = /art(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)(?:[^.;]|\bn(?:ro|o)\.){0,60}$/.exec(antes);
      anotar(s, ini, m ? [m[1]] : []);
    }
  }
  const primera = (s, tras = 0) => dichas.find(([i, , x]) => x === s && i >= tras)?.[0] ?? 0;
  for (const linea of sumario.split('\n').map(normal)) {
    if (/declara\w*[^.;]{0,60}inconstitucional/.test(linea)) {
      for (const [ini, , s] of menciones(linea)) {
        const m = /\bart(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)[^.;]{0,60}$/.exec(linea.slice(0, ini));
        if (m && s !== 'CRE') anotar(s, primera(s), [m[1]]);
      }
    }
    for (const m of todos(/(?:reform|modific|expid|codific)\w* (?:parcial(?:mente|es)? )?(?:al?|del?|el|la|las|los)(?: la| el| las| los)? /, linea)) {
      const cola = m.index + m[0].length, nombradas = menciones(linea.slice(cola, cola + 260));
      if (nombradas.length && nombradas[0][0] <= 3 && !linea.slice(0, m.index).includes('reglamento')) anotar(nombradas[0][2], donde.length > 1 ? primera(nombradas[0][2], donde[1][0]) : 0);
    }
  }
  if (R.PRECEDENTE.test(sumarioN)) {
    for (const p of todos(/(?:declara\w*|establec\w*|aprob\w*|punto de derecho)/, texto)) for (const [ini, , s] of dichas) {
      if (ini - p.index > 0 && ini - p.index < 1500 && s !== 'CRE' && !considerando(ini)) {
        const m = /\bart(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)[^.;]{0,60}$/.exec(texto.slice(Math.max(0, ini - 110), ini));
        if (m) anotar(s, ini, [m[1]]);
      }
    }
  }
  tramos.sort((a, b) => a[0] - b[0]);
  const una = /^\W*(?:(?:asamblea nacional|funcion legislativa|presidencia de la republica)\W+)?(?:decreto n\S+ \d+ )?(?:ley|se expiden) /.test(sumarioN);
  const titulo = una && sumario.length < 450 ? sumarioN.match(/reforma(?:s|toria)? (?:al?|del?|a los?) [^.;]{0,200}/g) || [] : [];
  const principal = titulo.length === 1 ? menciones(titulo[0])[0]?.[2] ?? null : null;
  const mandaTras = new RegExp(`[^.;"“”]{0,170}?${R.MANDA.source}`, 'y'), normaTras = new RegExp(`${R.NORMA.source}.*`), otraNorma = new RegExp(`[^.;:"“”]{0,90}?\\b(?:de la|del|de las) (?=${R.NORMA.source})`, 'y');
  for (const m of todos(R.ARTS, texto)) {
    const fin = m.index + m[0].length, antes = texto.slice(Math.max(0, m.index - 190), m.index).split(/[.;"“”] /).at(-1), despues = texto.slice(fin, fin + 230);
    if (/^\s?\.? ?[-–—]/.test(despues)) continue;
    mandaTras.lastIndex = 0;
    if (!(R.MANDA.test(antes) || mandaTras.test(despues)) || R.CITA.test(antes)) continue;
    const mandos = todos(R.MANDA, antes);
    if (!mandos.length && /\bque,? (?:en )?(?:el|la|los|las)\b[^.;]{0,80}$/.test(antes)) continue;
    const medio = mandos.length ? normaTras.exec(antes.slice(mandos.at(-1).index + mandos.at(-1)[0].length)) : null, arts = [m[1], ...numeros(m[2])];
    if (medio) {
      const nombradas = menciones(medio[0]);
      if (!nombradas.length || nombradas[0][0] > 3 || /interpretativa|reformatoria/.test(medio[0])) continue;
      anotar(nombradas[0][2], m.index, arts);
      continue;
    }
    const nuevo = /^[^"“]{0,200}siguientes? articulos?[^"“]{0,40}["“] ?art(?:iculo|\.) ?(\d+\.\d+)/.exec(despues);
    if (nuevo) arts.push(nuevo[1]);
    otraNorma.lastIndex = 0;
    const otra = otraNorma.exec(despues);
    let s = null;
    if (otra) {
      const lugar = fin + otra[0].length;
      s = inicio.get(lugar) ?? null;
      if (s === null && /^(?:ley|codigo|reglamento)(?: |,)(?=[a-z])(?!y |que |se |el |la |por )/.test(texto.slice(lugar, lugar + 60))) continue;
    }
    if (s === null) s = tramos.findLast(([p]) => p <= m.index)?.[1] ?? principal;
    if (s && !(s === 'CRE' && !otra)) anotar(s, m.index, arts);
  }
  if (halla.has('CRE') && !/(?:enmienda|reforma)\w* (?:parcial )?(?:constitucional|a la constitucion)/.test(sumarioN + texto.slice(0, portada))) halla.delete('CRE');
  return [...halla].map(([s, r]) => ({ sigla: s, articulos: [...r.arts].sort(porNumero).join(', '), pagina: pagina(r.pos), extracto: pasaje(r.pos), detalle: r.detalle }));
}

// ---------- el canal y las listas del sitio oficial ----------

const ENTIDADES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0', ndash: '–', mdash: '—', hellip: '…', laquo: '«', raquo: '»', ldquo: '“', rdquo: '”', lsquo: '‘', rsquo: '’', deg: '°', ordm: 'º', ordf: 'ª', iexcl: '¡', iquest: '¿',
  aacute: 'á', eacute: 'é', iacute: 'í', oacute: 'ó', uacute: 'ú', ntilde: 'ñ', uuml: 'ü', Aacute: 'Á', Eacute: 'É', Iacute: 'Í', Oacute: 'Ó', Uacute: 'Ú', Ntilde: 'Ñ', Uuml: 'Ü' };
const legible = (t) => t.replace(/&(?:#x([\da-f]+)|#(\d+)|(\w+));/gi, (todo, h, d, n) => (h ? String.fromCodePoint(parseInt(h, 16)) : d ? String.fromCodePoint(+d) : ENTIDADES[n] ?? todo));
const mayus = (x) => x === x.toUpperCase() && x !== x.toLowerCase();

function textoDe(h) {
  const t = legible(h.replace(/<br\s*\/?>|<\/p>|<\/li>|<\/h\d>/g, '\n').replace(/<[^>]+>/g, '')).replace(/[….]{4,}|…+|\.{3,}/g, ' ').replace(/[ \t\xa0]+/g, ' ');
  // Los sumarios vienen con cortes de línea del PDF: se unen los que no cierran frase.
  const sale = [];
  for (const x of t.split('\n').map((y) => y.trim())) {
    if (!x) continue;
    const u = sale.at(-1);
    if (sale.length && (/^\p{Ll}/u.test(x) || (mayus(x) && mayus(u) && /^(?:ASAMBLEA NACIONAL )?(?:LEY|CÓDIGO|DECRETO N)/.test(u) && !u.endsWith(':')) || (!/[.:;]$/.test(u) && !/^(?:\d|[A-ZÁÉÍÓÚÑ]{4,}|[A-Z]+-)/.test(x)))) sale[sale.length - 1] += ` ${x}`;
    else sale.push(x);
  }
  return sale.join('\n');
}

// Ediciones de una página del canal del Registro Oficial.
export function leerCanal(xml) {
  const campo = (i, n) => { const m = new RegExp(`<${n}(?: [^>]*)?>([\\s\\S]*?)</${n}>`).exec(i); if (!m) return ''; const c = /^\s*<!\[CDATA\[([\s\S]*?)\]\]>\s*$/.exec(m[1]); return c ? c[1] : legible(m[1]); };
  return [...xml.matchAll(/<item>([\s\S]*?)<\/item>/g)].flatMap(([, i]) => {
    const id = /[?&]p=(\d+)/.exec(campo(i, 'guid')), fecha = Date.parse(campo(i, 'pubDate'));
    if (!id || Number.isNaN(fecha)) return [];
    return [{ id: +id[1], titulo: legible(campo(i, 'title')).trim(), categoria: campo(i, 'category').trim(), fecha: new Date(fecha - 5 * 3600_000).toISOString().slice(0, 10), // la hora viene en UTC
      enlace: campo(i, 'link').trim(), sumario: textoDe(campo(i, 'content:encoded') || campo(i, 'description')) }];
  });
}

const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
// {'2026-12': {year_id, mes_id, id_carpeta, name_folder}} según la página de una lista.
export function leerArbol(pagina) {
  const arbol = {};
  let anio = null;
  for (const m of pagina.matchAll(/>\s*((?:19|20)\d{2})\s*<|data-year-id="(\d+)" data-mes-id="(\d+)" data-id-carpeta="(\d+)" data-name="([\p{L}\p{N}_]+)"/gu)) {
    if (m[1]) anio = m[1];
    else if (anio && MESES.includes(m[5])) arbol[`${anio}-${String(MESES.indexOf(m[5]) + 1).padStart(2, '0')}`] ??= { year_id: m[2], mes_id: m[3], id_carpeta: m[4], name_folder: m[5] };
  }
  return arbol;
}
export const leerEnlaces = (html) => [...(html || '').matchAll(/href='([^']+)'[^>]*data-post-id='(\d+)'/g)].map((m) => [+m[2], m[1]]);
