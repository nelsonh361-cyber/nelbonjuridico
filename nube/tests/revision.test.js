// La revisión diaria de la nube, con un Registro Oficial de mentira.
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { detectar, interes, leerCanal } from '../src/detector.js';
import { Nucleo } from '../src/nucleo.js';
import { Revision } from '../src/revision.js';

let n, v, reloj, sitio, pedidos;
const LUNES = Date.parse('2026-12-28T12:00:00Z') / 1000;
const item = ([id, titulo, categoria, fecha, sumario]) => `<item><title>${titulo}</title><link>https://www.registroficial.gob.ec/x-${id}/</link><pubDate>${new Date(`${fecha}T15:00:00Z`).toUTCString()}</pubDate><category><![CDATA[${categoria}]]></category><guid isPermaLink="false">https://www.registroficial.gob.ec/?p=${id}</guid><content:encoded><![CDATA[<p>${sumario}</p>]]></content:encoded></item>`;
const canal = (...x) => `<?xml version="1.0"?><rss><channel>${x.map(item).join('')}</channel></rss>`;
const PDF = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/';
const ley = (sigla, mas = {}) => ({ sigla, nombre: sigla, huella: null, aprobada: false, reforma: null, estado: 'Solo avisos', detalle: 'x', fuentes: [], reformas: [], ...mas });
const cargar = async (d) => (await n.atender(new Request('https://a/api/carga', { method: 'POST', headers: { authorization: `Bearer ${'c'.repeat(40)}`, 'content-type': 'application/json' }, body: JSON.stringify(d) }))).json();
const correr = async (tope = 60) => { const esperas = []; for (let i = 0; i < tope; i++) { const s = await v.seguir(); if (s === null) return esperas; esperas.push(s); reloj += s; } throw new Error('no termina'); };

beforeEach(async () => {
  const bd = new DatabaseSync(':memory:');
  reloj = LUNES; pedidos = [];
  const todas = (q, ...x) => { const p = bd.prepare(q); return /^\s*(select|insert.*returning)/is.test(q) ? p.all(...x) : (p.run(...x), []); };
  n = new Nucleo({ todas, junto: (f) => { bd.exec('BEGIN'); try { const r = f(); bd.exec('COMMIT'); return r; } catch (e) { bd.exec('ROLLBACK'); throw e; } }, claveCarga: 'c'.repeat(40), ahora: () => reloj });
  sitio = {
    canal: [canal([12, 'Suplemento No. 9', 'Suplemento', '2026-12-28', 'FUNCIÓN LEGISLATIVA:<br>LEY:<br>Ley Orgánica Reformatoria a la Ley Orgánica del Sistema Nacional de Contratación Pública'], [11, 'Registro Oficial No. 8', 'Registro Oficial', '2026-12-28', 'GOBIERNOS AUTÓNOMOS:<br>ORDENANZA MUNICIPAL:<br>Cantón Latacunga: Que regula los mercados']), canal([3, 'Registro Oficial No. 1', 'Registro Oficial', '2026-12-01', 'ACUERDO:<br>Viejo'])],
    enlaces: { 12: 'doce.pdf', 11: 'once.pdf' }, paginas: ['PORTADA', 'Artículo 1.- En la Ley Orgánica del Sistema Nacional de Contratación Pública, sustitúyase el artículo 71 por el siguiente: algo'], miradas: {}, cae: 0,
  };
  const r = (cuerpo, estado = 200) => ({ ok: estado === 200, estado, texto: async () => cuerpo, bytes: async () => new Uint8Array(3) });
  v = new Revision({
    nucleo: n,
    traer: async (url, { datos } = {}) => {
      pedidos.push(url);
      if (sitio.cae > 0) { sitio.cae--; throw new Error('sin respuesta'); }
      if (url.includes('/feed/')) { const p = +(/paged=(\d+)/.exec(url)?.[1] || 1); return sitio.canal[p - 1] ? r(sitio.canal[p - 1]) : r('', 404); }
      if (url.endsWith('admin-ajax.php')) return r(JSON.stringify({ data: datos.page > 1 ? '' : Object.entries(sitio.enlaces).map(([i, u]) => `<a href='${PDF}${u}' data-post-id='${i}'>`).join('') }));
      if (url.startsWith(PDF)) return r('');
      return r('<b>2026</b><a data-year-id="1" data-mes-id="2" data-id-carpeta="3" data-name="Diciembre">');
    },
    abrir: async () => ({ paginas: sitio.paginas.length, texto: async (i) => sitio.paginas[i - 1], escaneada: (t) => t === '', mirar: async (i) => { if (sitio.miradas[i] === undefined) throw new Error('sin memoria'); return sitio.miradas[i]; }, cerrar() {} }),
  });
  await cargar({ accion: 'norma', sigla: 'LOSNCP', huella: 'h', partes: [{ num: '71', etiqueta: 'Art. 71', texto: 'Artículo 71.- Uno.', versiones: [{ desde: '2026-12-09', nombre: 'Ley', url: '' }] }] });
  await cargar({ accion: 'ediciones', filas: [{ id: 3, titulo: 'Registro Oficial No. 1', fecha: '2026-12-01', sumario: 'Viejo', enlace: null, pdf: `${PDF}tres.pdf`, tipo: 'registro', clases: [], leyes: [], interesa: false, huella: 'x' }] });
  await cargar({ accion: 'estados', alias: {}, revisado: new Date((LUNES - 86400) * 1000).toISOString(), desde: '2025-02-25', hasta: '2026-12-24', leyes: [ley('LOSNCP', { huella: 'h', aprobada: true, reforma: '2026-12-09', estado: 'Vigente' }), ley('COIP')] });
});
const fila = (s) => n.una('SELECT * FROM ley WHERE sigla=?', s);

test('un día normal: guarda lo nuevo, halla los PDF, lee la ley y avisa qué artículo toca', async () => {
  assert.equal(v.empezar(), true);
  assert.equal(v.empezar(), false, 'no se empiezan dos a la vez');
  await correr();
  assert.deepEqual(n.todas('SELECT id, pdf, interesa, leyes FROM edicion WHERE id>10 ORDER BY id').map((x) => ({ ...x })), [{ id: 11, pdf: `${PDF}once.pdf`, interesa: 0, leyes: '[]' }, { id: 12, pdf: `${PDF}doce.pdf`, interesa: 1, leyes: '["LOSNCP"]' }]);
  assert.match(fila('LOSNCP').estado, /Posible reforma/);
  assert.match(fila('LOSNCP').detalle, /Suplemento No\. 9, 28\/12\/2026/);
  assert.equal(JSON.parse(fila('LOSNCP').reformas)[0].articulos, '71');
  const [r] = JSON.parse(n.ajuste('revisiones'));
  assert.deepEqual([r.bien, r.nuevas, r.leidas, r.avisos.length, r.sin_leer.length], [true, 2, 1, 1, 0]);
  assert.equal(n.ajuste('hasta'), '2026-12-28');
  assert.equal(n.todas('SELECT * FROM lectura').length, 0, 'no deja textos guardados');
  assert.equal(n.ediciones('mercados Latacunga').filas.length, 1);
  assert.equal(v.empezar(), true); await correr();
  assert.equal(JSON.parse(n.ajuste('revisiones'))[0].nuevas, 0, 'al repetir no duplica');
  assert.equal(JSON.parse(fila('LOSNCP').reformas).length, 1);
});
test('sin nada que reforme, la ley queda revisada hasta la última edición', async () => {
  sitio.canal[0] = canal([11, 'Registro Oficial No. 8', 'Registro Oficial', '2026-12-28', 'ORDENANZA MUNICIPAL:<br>Cantón Latacunga: Mercados']);
  v.empezar(); await correr();
  assert.deepEqual([fila('LOSNCP').estado, fila('LOSNCP').detalle], ['Vigente', 'Registro Oficial revisado del 09/12/2026 al 28/12/2026']);
});
test('si el sitio no responde, espera y reintenta; si no vuelve, lo dice y no da nada por revisado', async () => {
  sitio.cae = 2;
  v.empezar();
  assert.deepEqual((await correr()).slice(0, 2), [60, 600]);
  assert.equal(JSON.parse(n.ajuste('revisiones'))[0].bien, true);
  const antes = n.ajuste('revisado');
  sitio.cae = 99; reloj += 3600; v.empezar(); await correr();
  assert.equal(JSON.parse(n.ajuste('revisiones'))[0].bien, false);
  assert.equal(n.ajuste('revisado'), antes);
});
test('una ley publicada como imagen se lee mirando la página', async () => {
  sitio.miradas = { 2: sitio.paginas[1] }; sitio.paginas = ['PORTADA', ''];
  v.empezar(); await correr();
  assert.equal(JSON.parse(fila('LOSNCP').reformas)[0].articulos, '71');
});
test('si una página no se puede leer, sigue con lo demás y lo deja dicho', async () => {
  sitio.paginas = ['PORTADA', '', sitio.paginas[1]];
  v.empezar(); await correr();
  const [r] = JSON.parse(n.ajuste('revisiones'));
  assert.match(r.sin_leer[0].porque, /1 de sus 3 páginas/);
  assert.equal(JSON.parse(fila('LOSNCP').reformas)[0].articulos, '71');
});
test('si la vuelta se corta a la mitad, la página se intenta sola antes de darla por perdida', async () => {
  sitio.paginas = ['PORTADA', '', '']; sitio.miradas = { 2: 'nada', 3: 'Artículo 1.- En la Ley Orgánica del Sistema Nacional de Contratación Pública, sustitúyase el artículo 71 por el siguiente: algo' };
  const abrir = v.abrir; let cortes = 0;
  v.abrir = async () => { const d = await abrir(); return { ...d, mirar: async (i) => { if (i === 3 && !cortes++) throw new Error('se acabó el tiempo'); return d.mirar(i); } }; };
  v.empezar(); await correr();
  const [r] = JSON.parse(n.ajuste('revisiones'));
  assert.deepEqual([r.sin_leer.length, JSON.parse(fila('LOSNCP').reformas)[0].articulos], [0, '71']);
});
test('una revisión trabada se detiene sola y lo dice', async () => {
  v.empezar();
  v._canal = async () => {};
  assert.equal((await correr(500)).length, 400);
  const [r] = JSON.parse(n.ajuste('revisiones'));
  assert.deepEqual([r.bien, /400 vueltas/.test(r.error)], [false, true]);
  assert.equal(v.empezar(), true, 'al día siguiente vuelve a empezar');
});
test('sin el PDF todavía, avisa por el sumario y lo busca otra vez al día siguiente', async () => {
  sitio.enlaces = { 11: 'once.pdf' };
  v.empezar(); await correr();
  assert.match(JSON.parse(n.ajuste('revisiones'))[0].sin_leer[0].porque, /todavía no muestra/);
  assert.match(fila('LOSNCP').estado, /Posible reforma/);
  sitio.enlaces[12] = 'doce.pdf'; reloj += 86400; v.empezar(); await correr();
  assert.equal(n.una('SELECT pdf FROM edicion WHERE id=12').pdf, `${PDF}doce.pdf`);
});
test('lo que envía la PC después no borra los avisos ni la fecha de la nube', async () => {
  v.empezar(); await correr();
  const cuando = n.ajuste('revisado');
  assert.deepEqual(await cargar({ accion: 'estados', alias: {}, revisado: new Date((LUNES - 7200) * 1000).toISOString(), desde: '2025-02-25', hasta: '2026-12-24', leyes: [ley('LOSNCP', { huella: 'h', aprobada: true, reforma: '2026-12-09', estado: 'Vigente' }), ley('COIP')] }), { leyes: 2 });
  assert.equal(n.ajuste('revisado'), cuando);
  assert.match(fila('LOSNCP').estado, /Posible reforma/);
  await cargar({ accion: 'estados', alias: {}, revisado: new Date(reloj * 1000).toISOString(), desde: '2025-02-25', hasta: '2026-12-28', leyes: [ley('LOSNCP', { huella: 'h', aprobada: true, reforma: '2026-12-28', estado: 'x' }), ley('COIP')] });
  assert.equal(fila('LOSNCP').estado, 'Vigente', 'cuando el texto ya incorpora la reforma, el aviso se retira');
});
test('entiende el canal y separa lo que importa', () => {
  const [a] = leerCanal(canal([5, 'Suplemento N&#186; 3', 'Suplemento', '2026-12-28', 'Decreto &amp; ley']));
  assert.deepEqual([a.id, a.titulo, a.fecha, a.sumario], [5, 'Suplemento Nº 3', '2026-12-28', 'Decreto & ley']);
  assert.equal(interes('x', 'Cantón Ambato: Ordenanza que regula los mercados'), 0);
  assert.equal(detectar(['de conformidad con el artículo 5 de la Ley Orgánica del Sistema Nacional de Contratación Pública']).length, 0);
});
test('los patrones de la nube son los mismos de la PC', () => {
  assert.match(readFileSync(new URL('../src/patrones.js', import.meta.url), 'utf8'), /exportar_patrones\.py/);
});
