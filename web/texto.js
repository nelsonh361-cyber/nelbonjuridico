'use strict';
// Piezas de texto que no tocan la pantalla: la parte pertinente de un artículo y dónde se publicó.
(() => {
  const VACIAS = new Set('art arts articulo articulos norma ley una uno unos unas las los del que por para con sin sobre entre como sus'.split(' '));
  const plano = (t) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const raiz = (p) => { const f = ['es', 's'].find((x) => p.endsWith(x) && p.length - x.length >= 4); return f ? p.slice(0, -f.length) : p; };
  const raices = (q) => [...new Set((plano(q).match(/[\p{L}\p{N}]+/gu) || []).filter((p) => p.length > 2 && !/^\d+$/.test(p) && !VACIAS.has(p)).map(raiz))];

  const clase = (t) => (/^\d{1,3}[.)]/.test(t) ? 'numero' : /^\(?[ivx]+\)/.test(t) ? 'romano' : /^[a-zñ]\)/.test(t) ? 'letra' : /^[-•]/.test(t) ? 'viñeta' : '');

  // Devuelve solo los párrafos (o frases, si el párrafo es largo) que hablan de lo buscado. "(…)" marca lo omitido.
  function pertinente(texto, q) {
    const buscadas = raices(q);
    if (!buscadas.length) return '';
    const partes = [];
    texto.split('\n').forEach((linea, l) => {
      const frases = linea.length > 600 ? linea.split(/(?<=[^\d\s]{3}[.;]) (?=[A-ZÁÉÍÓÚÑ¿])/u) : [linea];
      frases.forEach((t, f) => partes.push({ t, l, f }));
    });
    const puntos = partes.map(({ t }) => { const palabras = (plano(t).match(/[\p{L}\p{N}]+/gu) || []); return buscadas.filter((b) => palabras.some((p) => p.startsWith(b))).length; });
    const mejor = Math.max(...puntos);
    if (!mejor) return '';
    const van = new Set(puntos.map((n, i) => (n === mejor ? i : -1)).filter((i) => i >= 0));
    for (const i of [...van]) { // un numeral o literal necesita la frase que lo introduce
      const tipo = clase(partes[i].t);
      if (!tipo) continue;
      for (let j = i - 1; j >= 0; j--) if (/:\s*$/.test(partes[j].t) && clase(partes[j].t) !== tipo) { van.add(j); break; }
    }
    const sale = [];
    let antes = -1;
    for (const i of [...van].sort((a, b) => a - b)) {
      if (i > antes + 1) {
        const inicio = antes < 0 && /^(?:Art[íi]culo|Art\.)\s*[\d.]+[^\n]{0,12}?(?:\.\s?[-–—]|[-–—])\s*(?:[^.\n]{3,160}\.\s?[-–—]\s?)?/.exec(texto)?.[0].trim();
        sale.push(inicio ? `${inicio} (…)` : '(…)');
      }
      if (sale.length && partes[i].f && i === antes + 1) sale[sale.length - 1] += ` ${partes[i].t}`; else sale.push(partes[i].t);
      antes = i;
    }
    if (antes < partes.length - 1) sale.push('(…)');
    return sale.join('\n');
  }

  const MES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
  const larga = (f) => { const [a, m, d] = f.split('-').map(Number); return `${d} de ${MES[m - 1]} de ${a}`; };
  // "Decreto Ejecutivo 193, Noveno Suplemento del R.O. 153" -> "Registro Oficial No. 153, Noveno Suplemento, de fecha 28 de octubre de 2025"
  function publicacion({ nombre, desde: rige, publicado }) {
    const desde = publicado || rige;
    const m = /(?:(?:(\p{L}+) )?(Suplemento) del )?R\.O\. (\d+)/u.exec(nombre);
    return m ? `Registro Oficial No. ${m[3]}${m[2] ? `, ${[m[1], m[2]].filter(Boolean).join(' ')}` : ''}, de fecha ${larga(desde)}` : `${nombre.replace(/ \(.*\)$/, '')}, de fecha ${larga(desde)}`;
  }
  // Versión que regía ese día. Las versiones vienen de la más nueva a la más vieja.
  const vigente = (versiones, fecha) => versiones.findIndex((v) => v.desde <= fecha);
  const palabras = (t) => plano(t).match(/[\p{L}\p{N}]+/gu) || [];
  globalThis.Texto = { palabras, vigente, larga, pertinente, publicacion, raices };
})();
