// Lee un PDF en la nube, página por página. Las páginas escaneadas pasan por reconocimiento de letras (Tesseract, dentro del mismo Worker).
import { extractImages, getDocumentProxy } from 'unpdf';

const POCO = 260; // con menos letras que estas, la página puede ser una imagen (igual que nucleo/lector.py)
const LIGADURAS = { ﬁ: 'fi', ﬂ: 'fl', ﬀ: 'ff', ﬃ: 'ffi', ﬄ: 'ffl', '\u00ad': '', '\u00a0': ' ', '\u2003': ' ', '\u2002': ' ' };
const latino = new TextDecoder('windows-1252');
// Algunos PDF guardan el texto en la zona privada de Unicode: \uf041 es una "A".
const legible = (t) => t.replace(/[ﬁﬂﬀﬃﬄ\u00ad\u00a0\u2002\u2003]/g, (c) => LIGADURAS[c]).replace(/[\uf020-\uf0ff]/g, (c) => latino.decode(new Uint8Array([c.charCodeAt(0) - 0xf000])));

// Junta las capas de la página en grises. Los escaneos guardan el fondo por un lado y las letras, recortadas, por otro.
export function armar(imagenes, [vx, vy, vx2, vy2], ancho = 1300) {
  const k = ancho / (vx2 - vx), alto = Math.round((vy2 - vy) * k), gris = new Uint8ClampedArray(ancho * alto).fill(255);
  for (const { data, width: w, height: h, bounds: b } of imagenes) {
    const X = (b.x - vx) * k, Y = (vy2 - b.y - b.height) * k, ex = (b.width * k) / w, ey = (b.height * k) / h;
    const xa = Math.max(0, Math.ceil(X)), xb = Math.min(ancho, Math.floor(X + b.width * k)), ya = Math.max(0, Math.ceil(Y)), yb = Math.min(alto, Math.floor(Y + b.height * k));
    for (let y = ya; y < yb; y++) {
      const j0 = Math.floor((y - Y) / ey), j1 = Math.min(h, Math.max(j0 + 1, Math.floor((y + 1 - Y) / ey)));
      for (let x = xa; x < xb; x++) {
        const i0 = Math.floor((x - X) / ex), i1 = Math.min(w, Math.max(i0 + 1, Math.floor((x + 1 - X) / ex)));
        let g = 0, a = 0, n = 0;
        for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { const p = (j * w + i) * 4, al = data[p + 3]; a += al; g += al * (data[p] * 0.3 + data[p + 1] * 0.59 + data[p + 2] * 0.11); n++; }
        if (a) { const c = a / n / 255, q = y * ancho + x; gris[q] = (g / a) * c + gris[q] * (1 - c); }
      }
    }
  }
  const data = new Uint8ClampedArray(ancho * alto * 4);
  for (let i = 0; i < gris.length; i++) { data[i * 4] = data[i * 4 + 1] = data[i * 4 + 2] = gris[i]; data[i * 4 + 3] = 255; }
  return { data, width: ancho, height: alto };
}

// `motor()` prepara el reconocedor la primera vez que hace falta: {loadImage, getText}.
export async function abrir(bytes, motor) {
  const doc = await getDocumentProxy(bytes);
  return {
    paginas: doc.numPages,
    async texto(n) {
      const c = await (await doc.getPage(n)).getTextContent();
      return legible(c.items.map((i) => (i.str ?? '') + (i.hasEOL ? '\n' : '')).join(''));
    },
    escaneada: (t) => t.trim().length < POCO,
    // El texto que se ve en una página escaneada, o '' si no tiene una imagen grande.
    async mirar(n) {
      const vista = (await doc.getPage(n)).view, imagenes = await extractImages(doc, n);
      const area = (vista[2] - vista[0]) * (vista[3] - vista[1]);
      if (!imagenes.some((i) => i.bounds.width * i.bounds.height > 0.3 * area)) return '';
      const o = await motor();
      o.loadImage(armar(imagenes, vista));
      return o.getText();
    },
    cerrar: () => doc.destroy?.(),
  };
}
