'use strict';
// Escribe un PDF sencillo en el propio navegador: solo texto, con las letras que todo lector ya trae.
(() => {
  const ANCHO = 595.28, ALTO = 841.89, MARGEN = 64, UTIL = ANCHO - 2 * MARGEN;
  const ASCII = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584];
  const OTROS = { 'º': 365, 'ª': 370, '«': 556, '»': 556, '–': 556, '—': 1000, '“': 333, '”': 333, '‘': 222, '’': 222, '•': 350, '…': 1000, '°': 400, '¿': 611, '¡': 333, '§': 556, '·': 278 };
  const WIN = { '€': 128, '‚': 130, '„': 132, '…': 133, '‘': 145, '’': 146, '“': 147, '”': 148, '•': 149, '–': 150, '—': 151, '™': 153 };
  const CAMBIOS = { '≤': '<=', '≥': '>=', '−': '-', '‐': '-', '‑': '-', '●': '•', '▪': '•', '': '•', '′': "'", '″': '"', '\t': ' ', '\u00a0': ' ', 'ﬁ': 'fi', 'ﬂ': 'fl' };
  const propio = (c) => (c >= ' ' && c <= '~') || (c >= '\u00a1' && c <= '\u00ff') || c in WIN;
  const limpiar = (t) => [...t.normalize('NFC')].map((c) => CAMBIOS[c] ?? c).join('').replace(/[\x00-\x1f\x7f\u200b-\u200f\ufeff]/g, '').replace(/./gu, (c) => (propio(c) ? c : '?'));
  function anchoDe(t, cuerpo, negrita) {
    let s = 0;
    for (const c of t) {
      if (OTROS[c]) { s += OTROS[c]; continue; }
      const base = c.normalize('NFD')[0], n = base.charCodeAt(0) - 32;
      s += base === 'i' && c !== 'i' ? 278 : ASCII[n] ?? 600;
    }
    return s * cuerpo * (negrita ? 1.09 : 1) / 1000;
  }
  function renglones(texto, cuerpo, negrita, ancho = UTIL) {
    const sale = [];
    let linea = '';
    for (let p of limpiar(texto).split(/ +/)) {
      while (anchoDe(p, cuerpo, negrita) > ancho) { // una palabra más larga que la hoja
        let n = p.length;
        while (anchoDe(p.slice(0, n), cuerpo, negrita) > ancho) n--;
        if (linea) { sale.push(linea); linea = ''; }
        sale.push(p.slice(0, n)); p = p.slice(n);
      }
      if (linea && anchoDe(`${linea} ${p}`, cuerpo, negrita) > ancho) { sale.push(linea); linea = p; } else linea = linea ? `${linea} ${p}` : p;
    }
    return [...sale, linea];
  }
  const cadena = (t) => `(${[...t].map((c) => { const n = WIN[c] ?? c.charCodeAt(0); return n > 126 || '()\\'.includes(c) ? `\\${n.toString(8).padStart(3, '0')}` : c; }).join('')})`;

  // bloques: [{ texto, cuerpo, negrita, gris, antes, raya }]
  globalThis.crearPdf = (bloques, titulo) => {
    const hojas = [[]];
    let y = ALTO - MARGEN;
    for (const b of bloques) {
      const cuerpo = b.cuerpo || 11, alto = cuerpo * 1.42;
      y -= b.antes || 0;
      if (b.raya) { hojas.at(-1).push(`0.6 G ${MARGEN} ${y.toFixed(1)} m ${ANCHO - MARGEN} ${y.toFixed(1)} l S`); y -= 6; continue; }
      const filas = renglones(b.texto, cuerpo, b.negrita);
      for (const [i, r] of filas.entries()) {
        // Un título no queda solo al pie de la hoja.
        if (y - alto * (b.negrita && !i ? filas.length + 2 : 1) < MARGEN) { hojas.push([]); y = ALTO - MARGEN; }
        y -= alto;
        hojas.at(-1).push(`BT /${b.negrita ? 'F2' : 'F1'} ${cuerpo} Tf ${b.gris ? '0.35' : '0'} g ${MARGEN} ${y.toFixed(1)} Td ${cadena(r)} Tj ET`);
      }
    }
    const objetos = ['<< /Type /Catalog /Pages 2 0 R /Lang (es-EC) >>', '', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>', `<< /Title ${cadena(limpiar(titulo))} /Producer (Leyes en L\\355nea) >>`];
    const paginas = hojas.map((h, i) => {
      const pie = `${i + 1} de ${hojas.length}`, dibujo = [...h, `BT /F1 9 Tf 0.35 g ${(ANCHO / 2 - anchoDe(pie, 9) / 2).toFixed(1)} 36 Td ${cadena(pie)} Tj ET`].join('\n');
      objetos.push(`<< /Length ${dibujo.length} >>\nstream\n${dibujo}\nendstream`);
      objetos.push(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${ANCHO} ${ALTO}] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents ${objetos.length} 0 R >>`);
      return objetos.length;
    });
    objetos[1] = `<< /Type /Pages /Count ${paginas.length} /Kids [${paginas.map((n) => `${n} 0 R`).join(' ')}] >>`;
    let sale = '%PDF-1.4\n';
    const lugar = objetos.map((o, i) => { const n = sale.length; sale += `${i + 1} 0 obj\n${o}\nendobj\n`; return n; });
    const tabla = sale.length;
    sale += `xref\n0 ${objetos.length + 1}\n0000000000 65535 f \n${lugar.map((n) => `${String(n).padStart(10, '0')} 00000 n \n`).join('')}trailer\n<< /Size ${objetos.length + 1} /Root 1 0 R /Info 5 0 R >>\nstartxref\n${tabla}\n%%EOF`;
    return sale; // todo es ASCII: un carácter, un byte
  };
})();
