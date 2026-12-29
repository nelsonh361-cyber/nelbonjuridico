// Entiende la consulta y arma la búsqueda. Es la misma lógica del Buscador de Leyes (nucleo/base.py).
const VACIAS = new Set('a al ante con de del el en la las lo los o para por que se su sus un una y e u'.split(' '));
export const sinTildes = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
export const INI = '\x02';
export const FIN = '\x03';

const MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(' ');
const dos = (n) => String(n).padStart(2, '0');

// Saca de la consulta la época que nombra: "constitución 1950", "marzo de 2015", "10 de octubre de 2008", "05/06/2012".
// Devuelve {resto, epoca}, con epoca = {desde, hasta, dicho} o null. El número de una norma no es un año: "decreto 1950".
export function epocaDe(consulta) {
  const quitar = (m, desde, hasta) => ({ resto: `${consulta.slice(0, m.index)} ${consulta.slice(m.index + m[0].length)}`.replace(/\s+/g, ' ').trim(), epoca: { desde, hasta, dicho: consulta.slice(m.index, m.index + m[0].length).trim().replace(/^(?:del? |en |el )+/i, '') } });
  const anio = '(1[89]\\d\\d|20\\d\\d)', ultimo = (a, m) => new Date(Date.UTC(a, m, 0)).getUTCDate(), vale = (a) => a >= 1830 && a <= 2099;
  let m = new RegExp(`(?<![\\d/-])(\\d{1,2})[/-](\\d{1,2})[/-]${anio}(?![\\d/-])`).exec(consulta);
  if (m && vale(+m[3]) && +m[2] >= 1 && +m[2] <= 12 && +m[1] >= 1 && +m[1] <= ultimo(+m[3], +m[2])) { const f = `${m[3]}-${dos(m[2])}-${dos(m[1])}`; return quitar(m, f, f); }
  const sin = sinTildes(consulta).toLowerCase(); // mismas posiciones: quitar tildes no cambia el largo de un texto en NFC
  const base = sin.length === consulta.length ? sin : consulta.toLowerCase();
  m = new RegExp(`(?:\\b(?:del?|en|el) )?(?:(?<!\\bart(?:iculos?|s?\\.)? )\\b(\\d{1,2}) (?:de )?)?\\b(${MESES.join('|')}|setiembre)(?: del?| del ano)? ${anio}\\b`).exec(base);
  if (m && vale(+m[3])) {
    const mes = (m[2] === 'setiembre' ? 8 : MESES.indexOf(m[2])) + 1, fin = ultimo(+m[3], mes), d = +m[1];
    if (d >= 1 && d <= fin) { const f = `${m[3]}-${dos(mes)}-${dos(d)}`; return quitar(m, f, f); }
    const i = m[1] ? m[0].indexOf(m[2]) : 0; // "99 octubre 2008": el 99 no es un día, es el artículo
    if (!m[1] || d > 31) return quitar({ index: m.index + i, 0: m[0].slice(i) }, `${m[3]}-${dos(mes)}-01`, `${m[3]}-${dos(mes)}-${dos(fin)}`);
  }
  for (const x of base.matchAll(new RegExp(`(?:\\b(?:(?:del?|en|el) )?(?:ano|anio) (?:de )?|\\b(?:del?|en) )?(?<![\\d./-])${anio}(?![\\d/-]|\\.\\d)`, 'g'))) {
    const antes = base.slice(0, x.index).trimEnd(), dicho = /ano|anio/.test(x[0]);
    if (!vale(+x[1]) || (!dicho && /(?:\b(?:decretos?|acuerdos?|resoluci[a-z]+|leyes|ley|oficios?|articulos?|arts?\.?|numeros?|nros?\.?|no\.?|suplementos?|oficial|circular|ejecutivo|ministerial)|n[°º.])$/.test(antes) && !/\b(?:de|del|en) $/.test(x[0].slice(0, -4)))) continue;
    if (!antes && !base.slice(x.index + x[0].length).trim() && !dicho) return { resto: consulta, epoca: null }; // solo un número
    return quitar(x, `${x[1]}-01-01`, `${x[1]}-12-31`);
  }
  return { resto: consulta, epoca: null };
}

export function entender(consulta, alias) {
  const frases = [...consulta.matchAll(/"([^"]+)"/g)].map((m) => m[1]).filter((f) => /[\p{L}\p{N}]/u.test(f));
  let resto = consulta.replace(/"[^"]*"?/g, ' ').replace(/\b(DE|CARRERA) (308|PN)\b/gi, '$1$2');
  let sigla = null, num = null;
  // "reglamento LOSNCP", "reglamento general de la LOSEP": el reglamento, no la ley.
  resto = resto.replace(/(?<![\p{L}\p{N}_])reglamento(?: general)?(?: (?:de|a|para|del|al)(?: la| el)?)? ([\p{L}]{3,12})(?![\p{L}\p{N}_])/giu, (todo, ley) => {
    const l = sinTildes(ley).toUpperCase();
    return alias[l] && (alias[`RG${l}`] || alias[`R${l}`]) || todo;
  });
  const s = /\bsercop[- ]*(2026)[- ]*0*(\d{1,4})\b/i.exec(resto);
  if (s && alias[`SERCOP-${s[1]}-${s[2].padStart(4, '0')}`]) {
    sigla = alias[`SERCOP-${s[1]}-${s[2].padStart(4, '0')}`];
    resto = `${resto.slice(0, s.index)} ${resto.slice(s.index + s[0].length)}`;
  }
  // "RGLOSNCP 2009": un reglamento anterior, por su año.
  const a = /(?<![\p{L}\p{N}_])([a-z]{3,})[- ]((?:19|20)\d\d)(?![\p{L}\p{N}_])/iu.exec(resto);
  if (!sigla && a && alias[`${a[1]}-${a[2]}`.toUpperCase()]) {
    sigla = alias[`${a[1]}-${a[2]}`.toUpperCase()];
    resto = `${resto.slice(0, a.index)} ${resto.slice(a.index + a[0].length)}`;
  }
  const m = /(?<![\p{L}\p{N}_])art(?:[íi]culos?|s?\.?)\s*(\d+(?:\.\d+)*(?:[-.]?[a-z](?![\p{L}\p{N}_]))?)/iu.exec(resto);
  if (m) { num = m[1]; resto = `${resto.slice(0, m.index)} ${resto.slice(m.index + m[0].length)}`; }
  const palabras = [];
  for (const [p] of resto.matchAll(/\d+(?:[.-][\p{L}\p{N}_]+)*|[\p{L}\p{N}_]+/gu)) {
    const limpia = sinTildes(p).toUpperCase();
    if (!sigla && alias[limpia] && (p === p.toUpperCase() || limpia.length >= 4 && !/^(CIVIL|TRABAJO|BIENES|CARRERA|TRANSITO|CONSTITUCION|CTRIBUTARIO)$/.test(limpia))) sigla = alias[limpia];
    else if (!num && sigla && /^\d+(?:[.-][\p{L}\p{N}_]+)*$/u.test(p)) num = p;
    else palabras.push(p);
  }
  if (!num && palabras.length === 1 && /^\d{1,4}(?:\.\d+)?$/.test(palabras[0]) && !frases.length) num = palabras.pop();
  return { sigla, num, palabras: palabras.filter((p) => !VACIAS.has(sinTildes(p).toLowerCase()) || palabras.length === 1), frases };
}

// "ley orgánica de tránsito", "código penal", "reglamento de la ley de contratación pública": la norma que tiene ese nombre.
// Todas las palabras deben estar en el nombre y debe empezar igual (ley, código, reglamento…). Si varias calzan, no adivina.
const CLASE_NORMA = /^(ley|codigo|reglamento|estatuto|constitucion|normas?)$/, RELLENO = /^(vigente|actual|ecuador|ecuatorian[ao]|republica|general|organic[ao])$/;
export function porNombre(texto, leyes) {
  const partir = (x) => (sinTildes(x).toLowerCase().match(/[a-z0-9]+/g) || []).filter((w) => !VACIAS.has(w)).map((w) => (w.length > 4 ? w.replace(/s$/, '') : w));
  const q = partir(texto), clase = q[0];
  if (!CLASE_NORMA.test(clase || '')) return null;
  const pide = q.slice(1).filter((w) => !RELLENO.test(w));
  if (!pide.length) return clase === 'constitucion' ? 'CRE' : null;
  if (clase === 'constitucion' && pide.every((w) => w === 'politica')) return 'CRE';
  const son = leyes.filter((l) => l.estado !== 'Derogada').map((l) => ({ sigla: l.sigla, n: partir(l.nombre) })).filter(({ n }) => n[0] === clase && pide.every((w) => n.includes(w)));
  return son.length === 1 ? son[0].sigla : null;
}

// Permite plural y singular: "vehículos" encuentra "vehículo" y al revés.
function raiz(p) {
  let q = sinTildes(p).toLowerCase();
  const fin = ['es', 's'].find((f) => q.endsWith(f) && q.length - f.length >= 4);
  if (fin) q = q.slice(0, -fin.length);
  return q.length >= 4 ? `"${q}"*` : `"${q}"`;
}
export const expresion = (palabras, frases, union) => [...palabras.map(raiz), ...frases.map((f) => `"${f}"`)].join(` ${union} `);

export const baseNum = (n) => /^\d+/.exec(n || '')?.[0] ?? '';

// Pasaje y página de una reforma que hablan de ese artículo, si lo nombra.
// `exacto`: las Normas de Control Interno, donde 401 y 401-05 son normas distintas.
export function tocaArticulo(r, num, exacto = false) {
  if (!num || exacto && !r.articulos.split(', ').includes(num)) return null;
  if (!r.articulos.split(', ').some((a) => baseNum(a) === baseNum(num))) return null;
  const claves = Object.keys(r.detalle || {});
  const c = claves.find((a) => a.toLowerCase() === num.toLowerCase()) ?? claves.find((a) => baseNum(a) === baseNum(num));
  const { detalle, ...sale } = r;
  return c ? { ...sale, pagina: detalle[c][0], extracto: detalle[c][1] } : sale;
}
