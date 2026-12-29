// npm test   (no usa internet ni Cloudflare: la base es SQLite de Node)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { beforeEach, describe, test } from 'node:test';
import { codigoDe } from '../src/cuentas.js';
import { entender, tocaArticulo } from '../src/buscar.js';
import { Nucleo, recortar } from '../src/nucleo.js';

const SITIO = 'https://leyes.test';
const CLAVE = 'caballo verde sobre el puente';
const CARGA = 'x'.repeat(40);
const LARGO = `La ínfima cuantía y ${'otras palabras muy distintas '.repeat(40)}hasta el final.`;
let reloj, n, db, galleta, consultas = 0;

function crear() {
  db = new DatabaseSync(':memory:');
  const todas = (q, ...v) => { consultas++; const s = db.prepare(q); return /^\s*(SELECT|INSERT.*RETURNING)/is.test(q) ? s.all(...v).map((f) => ({ ...f })) : (s.run(...v), []); };
  let dentro = false;
  const junto = (f) => {
    if (dentro) return f();
    db.exec('BEGIN'); dentro = true;
    try { const r = f(); db.exec('COMMIT'); return r; } catch (e) { db.exec('ROLLBACK'); throw e; } finally { dentro = false; }
  };
  return new Nucleo({ todas, junto, claveCarga: CARGA, ahora: () => reloj });
}
beforeEach(() => { reloj = 1_800_000_000; n = crear(); galleta = ''; });

async function pedir(ruta, dato, { metodo, cabeceras = {} } = {}) {
  const enviar = dato !== undefined;
  const r = await n.atender(new Request(SITIO + ruta, { method: metodo || (enviar ? 'POST' : 'GET'), body: enviar ? (typeof dato === 'string' ? dato : JSON.stringify(dato)) : undefined, headers: { ...(enviar ? { origin: SITIO, 'content-type': 'application/json' } : {}), ...(galleta ? { cookie: galleta } : {}), 'cf-connecting-ip': '1.1.1.1', ...cabeceras } }));
  return { codigo: r.status, cabeceras: r.headers, dato: await r.json() };
}
const cargar = (dato) => pedir('/api/carga', dato, { cabeceras: { authorization: `Bearer ${CARGA}` } });
const codigo = (secreto, mas = 0) => codigoDe(secreto, Math.floor((reloj + mas) / 30));
function cuenta(correo = 'jefe@ejemplo.com', rol = 'admin') {
  const t = n.cuentas.crearAdmin(correo);
  if (rol !== 'admin') db.prepare('UPDATE invitacion SET rol=? WHERE correo=?').run(rol, correo);
  const { secreto } = n.cuentas.activar(t, CLAVE);
  assert.ok(n.cuentas.confirmar(t, codigo(secreto)));
  reloj += 30;
  return secreto;
}
async function entrar(rol = 'admin', correo = 'jefe@ejemplo.com') {
  const s = cuenta(correo, rol);
  const r = await pedir('/api/entrar', { correo, clave: CLAVE, codigo: codigo(s) });
  assert.equal(r.codigo, 200, JSON.stringify(r.dato));
  galleta = r.cabeceras.get('set-cookie').split(';')[0];
  return r;
}
const parte = (num, texto, mas = {}) => ({ num, etiqueta: `Art. ${num}`, epigrafe: `Título ${num}`, ubicacion: 'TÍTULO I', texto, versiones: [{ desde: '2026-07-30', nombre: 'Decreto', url: 'https://ro.test/a.pdf', pagina: 9 }, { desde: '2025-10-28', nombre: 'Original', url: 'https://ro.test/b.pdf', pagina: 3, texto: `Antes ${texto}` }], ...mas });
const ley = (sigla, mas = {}) => ({ sigla, nombre: `Nombre de ${sigla}`, huella: null, aprobada: false, reforma: null, estado: 'Solo avisos', detalle: 'En preparación', fuentes: [], reformas: [], ...mas });
const REFORMA = { titulo: 'Suplemento 9', fecha: '2026-12-01', articulos: '65, 65.1', pagina: 2, extracto: LARGO, pdf: 'https://ro.test/9.pdf', enlace: 'https://ro.test/9', detalle: { 65: [7, `sesenta y cinco ${LARGO}`] } };
async function datos({ aprobada = true, reformas = [], horas = 0 } = {}) {
  await cargar({ accion: 'norma', sigla: 'RGX', huella: 'h1', partes: [parte('64', 'Artículo 64.- Vehículos y combustible.'), parte('65', `Artículo 65.- ${LARGO}`, { nota: { texto: 'Se amplió 30 días', desde: '2026-11-26', nombre: 'Resolución', url: 'https://ro.test/n.pdf', pagina: 8 } }), parte('', 'Disposición general única.', { etiqueta: 'Disposiciones generales' })] });
  const r = await cargar({ accion: 'estados', alias: { RGX: 'RGX', LOSX: 'LOSX', CC: 'CC', 'SERCOP-2026-0006': 'RGX' }, revisado: new Date((reloj - horas * 3600) * 1000).toISOString(), desde: '2025-02-25', hasta: new Date(reloj * 1000).toISOString().slice(0, 10),
    leyes: [ley('RGX', { huella: 'h1', aprobada, estado: aprobada ? 'Vigente' : 'Sin verificar', reforma: '2026-07-30', reformas }), ley('LOSX', { reformas: [REFORMA] }), ley('CC')] });
  assert.equal(r.codigo, 200, JSON.stringify(r.dato));
}

describe('cuentas', () => {
  test('código según el estándar (RFC 6238)', () => {
    assert.equal(codigoDe('GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ', Math.floor(59 / 30)), '287082');
    assert.equal(codigoDe('GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ', Math.floor(1111111109 / 30)), '081804');
  });
  test('la invitación sirve una vez y caduca', () => {
    cuenta();
    const t = n.cuentas.invitar(1, 'ana@ejemplo.com', 'lector'), { secreto } = n.cuentas.activar(t, CLAVE);
    assert.equal(n.cuentas.confirmar(t, codigo(secreto) === '000000' ? '111111' : '000000'), false);
    assert.equal(n.cuentas.confirmar(t, codigo(secreto)), true);
    assert.throws(() => n.cuentas.activar(t, CLAVE), /caducó/);
    const otra = n.cuentas.invitar(1, 'eva@ejemplo.com', 'lector');
    reloj += 48 * 3600 + 1;
    assert.throws(() => n.cuentas.activar(otra, CLAVE), /caducó/);
  });
  test('máximo diez cuentas', () => {
    cuenta();
    for (let i = 0; i < 9; i++) n.cuentas.invitar(1, `p${i}@ejemplo.com`, 'lector');
    assert.throws(() => n.cuentas.invitar(1, 'otra@ejemplo.com', 'lector'), /10 cuentas/);
    n.cuentas.invitar(1, 'p3@ejemplo.com', 'lector');
  });
  test('claves débiles', () => {
    const t = n.cuentas.crearAdmin('jefe@ejemplo.com');
    for (const mala of ['corta', 'aaaaaaaaaaaaaaa', 'jefe jefe jefe']) assert.throws(() => n.cuentas.activar(t, mala));
  });
  test('nada se guarda a la vista', async () => {
    const t = (await entrar()).cabeceras.get('set-cookie').match(/sesion=([^;]+)/)[1];
    assert.match(db.prepare('SELECT clave FROM usuario').get().clave, /^scrypt\$/);
    assert.equal(db.prepare('SELECT huella FROM sesion').get().huella.length, 64);
    assert.ok(!JSON.stringify([...db.prepare('SELECT * FROM sesion').all(), ...db.prepare('SELECT * FROM registro').all()]).includes(t));
  });
  test('reloj desajustado y código repetido', () => {
    const s = cuenta(), paso = Math.floor(reloj / 30);
    for (const d of [-30, 0, 30]) assert.ok(n.cuentas.pasoValido(s, codigo(s, d), 0));
    assert.equal(n.cuentas.pasoValido(s, codigo(s, 90), 0), null);
    assert.equal(n.cuentas.pasoValido(s, codigo(s), paso + 1), null);
    assert.ok(n.cuentas.entrar('jefe@ejemplo.com', CLAVE, codigo(s), 'a'));
    assert.equal(n.cuentas.entrar('jefe@ejemplo.com', CLAVE, codigo(s), 'a'), null);
  });
  test('bloqueo por cuenta, por conexión y al renovar', () => {
    const s = cuenta();
    for (let i = 0; i < 5; i++) assert.equal(n.cuentas.entrar('jefe@ejemplo.com', 'mala', '1', 'a'), null);
    assert.throws(() => n.cuentas.entrar('jefe@ejemplo.com', CLAVE, codigo(s), 'b'), /15 minutos/);
    const nuevo = cuenta();
    assert.ok(n.cuentas.entrar('jefe@ejemplo.com', CLAVE, codigo(nuevo), 'b'));
    for (let i = 0; i < 20; i++) n.cuentas.entrar(`x${i}@ejemplo.com`, 'mala', '1', '2001:db8:1:2::' + i.toString(16));
    assert.throws(() => n.cuentas.entrar('x@ejemplo.com', 'mala', '1', '2001:db8:1:2:ffff::9'), /15 minutos/);
    n.cuentas.entrar('x@ejemplo.com', 'mala', '1', '2001:db8:1:3::1');
    reloj += 15 * 60 + 1;
    assert.equal(n.cuentas.entrar('x@ejemplo.com', 'mala', '1', 'c'), null);
  });
  test('miles de intentos de un extraño casi no gastan y no dejan afuera a nadie', () => {
    const s = cuenta(), antes = consultas, t = Date.now();
    for (let i = 0; i < 1500; i++) assert.equal(n.cuentas.entrar(`x${i}@malo.test`, 'mala', '1', `10.${i >> 8}.${i & 255}.1`), null);
    assert.ok(consultas - antes <= 1500, `${consultas - antes} consultas`);
    assert.ok(Date.now() - t < 60_000);
    assert.equal(db.prepare('SELECT count(*) n FROM intento').get().n, 0);
    assert.ok(db.prepare('SELECT count(*) n FROM registro').get().n < 5);
    assert.ok(n.cuentas.entrar('jefe@ejemplo.com', CLAVE, codigo(s), '9.9.9.9'));
  });
  test('desactivar y caducar cierran la sesión', () => {
    cuenta();
    const s = cuenta('ana@ejemplo.com', 'lector'), t = n.cuentas.entrar('ana@ejemplo.com', CLAVE, codigo(s), 'a');
    assert.equal(n.cuentas.sesion(t).rol, 'lector');
    assert.throws(() => n.cuentas.invitar(2, 'z@ejemplo.com', 'admin'), /administrador/);
    assert.throws(() => n.cuentas.desactivar(1, 1));
    reloj += 12 * 3600 + 1;
    assert.equal(n.cuentas.sesion(t), undefined);
    const t2 = n.cuentas.entrar('ana@ejemplo.com', CLAVE, codigo(s), 'a');
    n.cuentas.desactivar(1, 2);
    assert.equal(n.cuentas.sesion(t2), undefined);
  });
});

describe('permisos y pedidos', () => {
  test('sin sesión, nada', async () => {
    await datos();
    for (const r of ['yo', 'estado', 'normas', 'buscar?q=a', 'ediciones', 'norma/RGX', 'articulo/RGX/65', 'cuentas', 'inventada']) assert.equal((await pedir(`/api/${r}`)).codigo, 401, r);
    assert.equal((await pedir('/api/cuentas', { accion: 'invitar', correo: 'a@b.co', rol: 'admin' })).codigo, 401);
  });
  test('un lector no administra', async () => {
    await entrar('lector');
    assert.equal((await pedir('/api/cuentas')).codigo, 403);
    assert.equal((await pedir('/api/cuentas', { accion: 'invitar', correo: 'a@b.co', rol: 'admin' })).codigo, 403);
  });
  test('otra página no puede enviar pedidos', async () => {
    await entrar();
    for (const origin of ['https://malo.test', 'null', '', 'https://leyes.test.malo.test']) assert.equal((await pedir('/api/salir', {}, { cabeceras: { origin } })).codigo, 403, origin);
    assert.equal((await pedir('/api/salir', '{}', { cabeceras: { 'content-type': 'text/plain' } })).codigo, 415);
    assert.equal((await pedir('/api/yo')).codigo, 200);
  });
  test('galleta y cabeceras', async () => {
    const g = (await entrar()).cabeceras.get('set-cookie');
    for (const x of ['__Host-sesion=', 'HttpOnly', 'Secure', 'SameSite=Lax', 'Path=/', 'Max-Age=43200']) assert.ok(g.includes(x), x);
    for (const r of ['/api/yo', '/api/nada', '/salud']) {
      const { cabeceras: h } = await pedir(r);
      assert.equal(h.get('cache-control'), 'no-store');
      assert.equal(h.get('x-content-type-options'), 'nosniff');
      assert.match(h.get('content-security-policy'), /frame-ancestors 'none'/);
    }
    const pagina = readFileSync(new URL('../../web/_headers', import.meta.url), 'utf8');
    assert.match(pagina, /default-src 'self'/);
    assert.doesNotMatch(pagina, /unsafe-inline/);
  });
  test('mismo mensaje exista o no el correo', async () => {
    cuenta();
    const r = [];
    for (const correo of ['jefe@ejemplo.com', 'nadie@ejemplo.com']) r.push(await pedir('/api/entrar', { correo, clave: 'x', codigo: '1' }));
    assert.deepEqual([r[0].codigo, r[0].dato], [r[1].codigo, r[1].dato]);
    assert.equal(r[0].codigo, 401);
  });
  test('pedidos raros no rompen', async () => {
    for (const d of ['', '[]', 'null', '5', '{"correo":"\\ud800","clave":"x","codigo":"1"}', '{"correo":{"a":1}}', '{"token":null}']) assert.equal((await pedir('/api/entrar', d)).codigo, 400, d);
    await datos(); await entrar();
    for (const q of ['"', '*', 'a"b', "' OR 1=1", '()', 'NEAR(', '-', '%', 'ñ', '65', 'a\x00', '\x02', '""', '"*"', 'AND', 'x:y', '{a}', '^']) for (const r of ['buscar', 'ediciones']) assert.equal((await pedir(`/api/${r}?q=${encodeURIComponent(q)}`)).codigo, 200, `${r} ${q}`);
    for (const r of ['norma/%E0', 'articulo/RGX/~99999', 'articulo/RGX/999', 'norma/NADA', 'articulo/RGX/~1;DROP']) assert.ok([400, 404].includes((await pedir(`/api/${r}`)).codigo), r);
  });
  test('sesenta consultas por minuto', async () => {
    await datos(); await entrar();
    for (let i = 0; i < 60; i++) assert.equal((await pedir('/api/articulo/RGX/64')).codigo, 200);
    assert.equal((await pedir('/api/articulo/RGX/64')).codigo, 429);
    reloj += 61;
    assert.equal((await pedir('/api/articulo/RGX/64')).codigo, 200);
  });
  test('una falla no revela detalles', async () => {
    await entrar();
    n.resumen = () => { throw new Error('secreto'); };
    const error = console.error; console.error = () => {};
    const r = await pedir('/api/estado');
    console.error = error;
    assert.equal(r.codigo, 500);
    assert.ok(!JSON.stringify(r.dato).includes('secreto'));
  });
  test('activar por la página', async () => {
    const token = n.cuentas.crearAdmin('jefe@ejemplo.com');
    const r = await pedir('/api/activar', { token, clave: CLAVE });
    assert.match(r.dato.qr, /^data:image\/svg\+xml;base64,/);
    assert.deepEqual((await pedir('/api/activar', { token, codigo: codigo(r.dato.secreto) })).dato, { listo: true });
  });
});

describe('leyes', () => {
  test('entiende lo que se escribe', () => {
    const alias = { LOSNCP: 'LOSNCP', CC: 'CC', CIVIL: 'CC', 'SERCOP-2026-0006': 'SERCOP-2026-0006' };
    const ver = (q) => { const e = entender(q, alias); return [e.sigla, e.num, e.palabras]; };
    assert.deepEqual(ver('losncp art. 71'), ['LOSNCP', '71', []]);
    assert.deepEqual(ver('LOSNCP 128.1'), ['LOSNCP', '128.1', []]);
    assert.deepEqual(ver('artículo 65'), [null, '65', []]);
    assert.deepEqual(ver('estado civil'), [null, null, ['estado', 'civil']]);
    assert.deepEqual(ver('sercop 2026 6'), ['SERCOP-2026-0006', null, []]);
    assert.deepEqual(ver('401-05'), [null, null, ['401-05']]);
  });
  test('buscar', async () => {
    await datos(); await entrar();
    const b = async (q) => (await pedir(`/api/buscar?q=${encodeURIComponent(q)}`)).dato;
    assert.deepEqual((await b('RGX 65')).filas.map((f) => f.clave), ['65']);
    assert.deepEqual(await b('ínfima cuantía'), await b('INFIMA cuantia'));
    assert.equal((await b('ínfima cuantía')).filas.length, 1);
    assert.equal((await b('vehículo')).filas[0].clave, '64');
    assert.match((await b('RGX 999')).aviso, /No existe el artículo 999 en esta norma/);
    assert.equal((await b('RGX')).norma, 'RGX');
    assert.equal((await b('LOSX')).norma, 'LOSX');
    assert.equal((await b('LOSX 5')).ver, 'LOSX');
    assert.equal((await b('disposición general')).filas[0].clave, '~2');
  });
  test('artículo aprobado: completo, con versiones, nota y vecinos', async () => {
    await datos(); await entrar();
    const a = (await pedir('/api/articulo/RGX/65')).dato;
    assert.deepEqual([a.aviso, a.versiones.length, a.anterior.clave, a.siguiente.clave, a.enlace], ['', 2, '64', '~2', 'https://ro.test/a.pdf#page=9']);
    assert.equal(a.versiones[0].texto, a.texto);
    assert.match(a.versiones[1].texto, /^Antes/);
    assert.match(a.nota.texto, /30 días/);
  });
  test('sin aprobar se lee completo, siempre con la advertencia', async () => {
    await datos({ aprobada: false }); await entrar();
    const a = (await pedir('/api/articulo/RGX/65')).dato, x = (await pedir('/api/texto/RGX')).dato;
    assert.equal(a.texto, `Artículo 65.- ${LARGO}`);
    assert.match(a.aviso, /no lo revisa una persona/); assert.match(x.aviso, /no lo revisa una persona/);
    assert.deepEqual([x.partes.length, x.partes[1].texto], [3, a.texto]);
    assert.equal((await pedir('/api/texto/CC')).codigo, 404);
  });
  test('la ley como regía en una fecha', async () => {
    await datos(); await entrar();
    const v = (desde, texto, mas = {}) => ({ desde, nombre: 'Ley', url: 'https://ro.test/l.pdf', pagina: 1, texto, ...mas });
    await cargar({ accion: 'norma', sigla: 'RGX', huella: 'h9', partes: [
      parte('1', 'Artículo 1.- Nuevo.- Texto de hoy.', { epigrafe: 'Nuevo', versiones: [v('2025-10-07', undefined, { epigrafe: 'Nuevo' }), v('2008-08-04', 'Artículo 1.- Viejo.- Texto de antes.', { epigrafe: 'Viejo' })] }),
      parte('2', 'Artículo 2.- Sin vigencia.', { derogado: true, epigrafe: 'Sin vigencia', versiones: [v('2025-10-07', undefined, { sin: true }), v('2021-08-16', 'Artículo 2.- Emergencia.- Algo.', { epigrafe: 'Emergencia', publicado: '2021-02-17' })] })] });
    const claves = async (f) => (await pedir(`/api/norma/RGX${f ? `?fecha=${f}` : ''}`)).dato.partes.map((x) => `${x.clave} ${x.epigrafe}`);
    assert.deepEqual(await claves(), ['1 Nuevo']);
    assert.deepEqual(await claves('2008-08-03'), []);
    assert.deepEqual(await claves('2021-03-01'), ['1 Viejo']);
    assert.deepEqual(await claves('2022-01-01'), ['1 Viejo', '2 Emergencia']);
    assert.equal((await pedir('/api/norma/RGX')).dato.sin_vigencia, 1);
    assert.deepEqual((await pedir('/api/texto/RGX?fecha=2022-01-01')).dato.partes.map((x) => x.texto), ['Artículo 1.- Viejo.- Texto de antes.', 'Artículo 2.- Emergencia.- Algo.']);
    assert.equal((await pedir('/api/texto/RGX')).dato.partes.length, 1);
    const a = (await pedir('/api/articulo/RGX/2')).dato;
    assert.deepEqual(a.versiones.map((x) => [x.desde, x.publicado, x.sin]), [['2025-10-07', '2025-10-07', true], ['2021-08-16', '2021-02-17', false]]);
    for (const f of ['ayer', '2020-13-45', "2020-01-01'"]) assert.equal((await pedir(`/api/norma/RGX?fecha=${encodeURIComponent(f)}`)).codigo, 400, f);
  });
  test('un reglamento derogado no se mezcla en las búsquedas, pero se encuentra si lo piden', async () => {
    const fam = { RGX: [{ sigla: 'RGX-2009', desde: '2009-05-12', hasta: '2025-10-28' }, { sigla: 'RGX', desde: '2025-10-28', hasta: null }] };
    await cargar({ accion: 'norma', sigla: 'RGX', huella: 'h1', partes: [parte('64', 'Artículo 64.- Vehículos y combustible.')] });
    await cargar({ accion: 'norma', sigla: 'RGX-2009', huella: 'h2', partes: [parte('64', 'Artículo 64.- Vehículos arrendados.')] });
    const r = await cargar({ accion: 'estados', alias: { RGX: 'RGX', 'RGX-2009': 'RGX-2009' }, familias: fam, revisado: new Date(reloj * 1000).toISOString(), desde: '2025-02-25', hasta: '2026-12-01',
      leyes: [ley('RGX', { huella: 'h1', estado: 'Vigente' }), ley('RGX-2009', { huella: 'h2', estado: 'Derogada' })] });
    assert.equal(r.codigo, 200, JSON.stringify(r.dato));
    await entrar();
    const siglas = async (q) => (await pedir(`/api/buscar?q=${encodeURIComponent(q)}`)).dato.filas.map((f) => f.sigla);
    assert.deepEqual(await siglas('vehículos'), ['RGX']);
    assert.deepEqual(await siglas('art. 64'), ['RGX']);
    assert.deepEqual(await siglas('artículo 64 vehículos'), ['RGX']);
    assert.deepEqual(await siglas('RGX 2009 vehículos'), ['RGX-2009']);
    assert.deepEqual(await siglas('RGX-2009 64'), ['RGX-2009']);
    assert.deepEqual((await pedir('/api/norma/RGX')).dato.familia, fam.RGX);
    assert.deepEqual((await pedir('/api/articulo/RGX-2009/64')).dato.familia, fam.RGX);
  });
  test('artículo y tema: abre ese artículo o avisa que trata de otra cosa', async () => {
    await datos(); await entrar();
    const b = async (q) => (await pedir(`/api/buscar?q=${encodeURIComponent(q)}`)).dato;
    assert.deepEqual((await b('artículo 64 vehículos')).filas.map((f) => f.clave), ['64']);
    const otro = await b('artículo 64 ínfima cuantía');
    assert.match(otro.aviso, /artículo 64 no trata de eso/); assert.equal(otro.filas[0].clave, '65');
  });
  test('una reforma posterior avisa sin ocultar el texto', async () => {
    await datos({ reformas: [REFORMA] }); await entrar();
    const a = (await pedir('/api/articulo/RGX/65')).dato;
    assert.equal(a.texto, `Artículo 65.- ${LARGO}`);
    assert.equal(a.reformas[0].pagina, 7);
    assert.match(a.reformas[0].extracto, /^sesenta y cinco/);
    assert.deepEqual((await pedir('/api/articulo/RGX/64')).dato.reformas, []);
    assert.equal((await pedir('/api/buscar?q=RGX 65')).dato.filas[0].reformado, true);
    const r = { articulos: '128.1, 200-A', detalle: {} };
    assert.ok(tocaArticulo(r, '128') && tocaArticulo(r, '200'));
    assert.equal(tocaArticulo({ articulos: '401-05' }, '401', true), null);
    assert.ok(tocaArticulo({ articulos: '401-05' }, '401-05', true));
  });
  test('si la PC deja de avisar, la app lo dice y ya no da por vigente', async () => {
    await entrar();
    assert.match((await pedir('/api/estado')).dato.alarma, /todavía/);
    await datos();
    assert.equal((await pedir('/api/estado')).dato.alarma, '');
    assert.equal((await pedir('/api/normas')).dato.normas[0].estado, 'Vigente');
    reloj += 27 * 3600; await entrar('admin', 'otro@ejemplo.com');
    assert.match((await pedir('/api/estado')).dato.alarma, /no se ha podido revisar desde/);
    reloj += 10 * 3600 - 60; await entrar('admin', 'mas@ejemplo.com');
    assert.equal((await pedir('/api/normas')).dato.normas[0].estado, 'Sin verificar');
  });
  test('recortar no deja abierto el resaltado', () => {
    const t = recortar(`${'a '.repeat(140)}\x02${'palabra '.repeat(20)}\x03`);
    assert.equal(t.split('\x02').length, t.split('\x03').length);
    assert.ok(t.replace(/[\x02\x03]/g, '').length <= 300);
  });
});

describe('novedades de la PC', () => {
  test('exige la clave', async () => {
    for (const authorization of ['', 'Bearer ', 'Bearer x', `Bearer ${CARGA}x`]) for (const d of [undefined, { accion: 'crear-admin', correo: 'a@b.co' }]) assert.equal((await pedir('/api/carga', d, { cabeceras: { authorization } })).codigo, 401);
    n.claveCarga = undefined;
    assert.equal((await pedir('/api/carga', undefined, { cabeceras: { authorization: 'Bearer undefined' } })).codigo, 401);
  });
  test('una norma nueva queda sin aprobar hasta que lleguen los estados', async () => {
    await datos(); await entrar();
    await cargar({ accion: 'norma', sigla: 'RGX', huella: 'h2', partes: [parte('65', `Artículo 65.- ${LARGO}`)] });
    assert.equal((await pedir('/api/articulo/RGX/65')).dato.aviso.length > 0, true);
    assert.equal((await cargar({ accion: 'estados', revisado: new Date(reloj * 1000).toISOString(), leyes: [ley('RGX', { huella: 'h1', aprobada: true })] })).codigo, 409);
    assert.equal((await pedir('/api/buscar?q=combustible')).dato.total, 0);
  });
  test('un estado más viejo no pisa al nuevo', async () => {
    await datos();
    assert.equal((await cargar({ accion: 'estados', revisado: new Date((reloj - 3600) * 1000).toISOString(), leyes: [ley('CC')] })).codigo, 409);
  });
  test('una norma incompleta se rechaza antes de tocar la anterior', async () => {
    await datos(); await entrar();
    for (const mala of [{ num: '2' }, { ...parte('2', 'x'), versiones: [] }, { ...parte('2', 'x'), texto: undefined }, null]) assert.equal((await cargar({ accion: 'norma', sigla: 'RGX', huella: 'h2', partes: [parte('1', 'uno'), mala] })).codigo, 400);
    assert.match((await pedir('/api/articulo/RGX/65')).dato.texto, /ínfima cuantía/);
  });
  const pub = (id, fecha, mas = {}) => ({ id, titulo: `Suplemento No. ${id}`, fecha, sumario: 'resolución', enlace: 'https://ro.test', pdf: null, leyes: [], tipo: 'suplemento', clases: [], interesa: false, huella: 'a', ...mas });
  const ver = async (q = '') => (await pedir(`/api/ediciones?${q}`)).dato;
  test('la lista del archivo usa índices', async () => {
    await entrar();
    await cargar({ accion: 'ediciones', filas: Array.from({ length: 900 }, (_, i) => pub(i + 1, `2026-${String(1 + (i % 12)).padStart(2, '0')}-01`, { interesa: i % 2 === 1 })) });
    for (const q of ['SELECT id FROM edicion ORDER BY fecha DESC, id DESC LIMIT 61', 'SELECT id FROM edicion WHERE interesa=1 ORDER BY fecha DESC, id DESC LIMIT 61']) {
      const plan = db.prepare(`EXPLAIN QUERY PLAN ${q}`).all().map((x) => x.detail).join(' ');
      assert.match(plan, /USING (COVERING )?INDEX/); assert.doesNotMatch(plan, /TEMP B-TREE/);
    }
    const r = await ver('todas=true');
    assert.deepEqual([r.filas.length, r.mas, r.anios], [60, true, [['2026', 900, 900]]]);
    const m = await ver('anio=2026&mes=03');
    assert.deepEqual([m.filas.length, m.mas, new Set(m.filas.map((f) => f.fecha.slice(0, 7))).size], [75, false, 1]);
    assert.ok((await ver('anio=2026')).filas.every((f) => f.fecha >= '2026-12'));
  });
  test('archivo: por año, mes, tipo, tema y número, de lo más nuevo a lo más viejo', async () => {
    await entrar();
    await cargar({ accion: 'ediciones', filas: [pub(305317, '2008-08-29', { titulo: 'Primer Suplemento No. 414', sumario: '' }), pub(400, '2008-08-04', { sumario: 'Ley Orgánica del Sistema Nacional de Contratación Pública' }), pub(500, '2016-05-12', { tipo: 'especial', clases: ['ordenanza', 'resolucion'], sumario: 'Cantón Jama: patente' }), pub(1e10 + 5, '1979-08-29', { titulo: 'Ley I-79-007', tipo: 'ley', clases: ['ley'], sumario: 'Reformas a la contratación' }), pub(300000, '2024-01-02', { sumario: 'Contratación de personal' })] });
    const f = async (q) => (await ver(q)).filas.map((x) => x.fecha);
    assert.deepEqual(await f('q=contratacion'), ['2024-01-02', '2008-08-04', '1979-08-29']);
    assert.deepEqual(await f('q=contratacion&anio=2008'), ['2008-08-04']);
    assert.deepEqual(await f('q=414&anio=2008'), ['2008-08-29']);
    assert.deepEqual(await f('anio=2008&mes=08'), ['2008-08-29', '2008-08-04']);
    assert.deepEqual(await f('clase=ordenanza'), ['2016-05-12']);
    assert.deepEqual(await f('clase=ley&q=contratación'), ['1979-08-29']);
    assert.deepEqual((await ver()).anios.at(-2), ['2008', 2, 1]);
    for (const q of ['anio=20', 'mes=13&anio=2008', 'clase=x', "anio=2008'"]) assert.equal((await pedir(`/api/ediciones?${encodeURI(q)}`)).codigo, 400, q);
  });
  test('el PDF se trae solo del sitio oficial y con sesión', async () => {
    await cargar({ accion: 'ediciones', pendientes: 7, filas: [pub(1, '2008-08-04', { titulo: 'Primer Suplemento No. 395', pdf: 'https://esacc.corteconstitucional.gob.ec/x' }), pub(2, '2008-08-04', { pdf: 'https://malo.test/x' }), pub(3, '2008-08-04'), pub(4, '2008-08-04', { titulo: 'Edición "rara"\r\nñ', pdf: 'https://archivo.asambleanacional.gob.ec/y.pdf' })] });
    assert.equal((await pedir('/api/pdf/1')).codigo, 401);
    const con = (c, r = 'pdf/1') => pedir(`/api/${r}`, undefined, { cabeceras: { authorization: `Bearer ${c}` } });
    assert.deepEqual([(await con(CARGA)).codigo, (await con('x')).codigo, (await con(CARGA, 'normas')).codigo], [200, 401, 401]);
    await entrar();
    assert.deepEqual((await pedir('/api/pdf/1')).dato, { url: 'https://esacc.corteconstitucional.gob.ec/x', nombre: 'Primer-Suplemento-No-395-2008-08-04.pdf' });
    assert.equal((await pedir('/api/pdf/4')).dato.nombre, 'Edicion-rara-n-2008-08-04.pdf');
    for (const n of ['2', '3', '99', 'x', '1/2']) assert.equal((await pedir(`/api/pdf/${n}`)).codigo, 404, n);
    const v = await ver('anio=2008');
    assert.deepEqual([v.pendientes, v.filas.map((f) => f.id).sort()], [7, [1, 2, 3, 4]]);
  });
  test('una edición incompleta se rechaza entera', async () => {
    for (const mala of [{ tipo: 'x' }, { clases: ['x'] }, { clases: undefined }, { fecha: '2008' }, { id: '1' }, { sumario: null }, { huella: '' }]) assert.equal((await cargar({ accion: 'ediciones', filas: [pub(1, '2008-01-01'), pub(2, '2008-01-01', mala)] })).codigo, 400);
    assert.equal(db.prepare('SELECT count(*) n FROM edicion').get().n, 0);
  });
  test('ediciones: se repiten sin duplicarse y el sumario nuevo se puede buscar', async () => {
    await datos(); await entrar();
    const e = pub(9, '2026-12-01', { sumario: '', leyes: ['CC'] });
    await cargar({ accion: 'ediciones', filas: [e, pub(10, '2026-12-01', { sumario: 'ordenanza' })] });
    assert.equal((await ver('q=combustible')).filas.length, 0);
    await cargar({ accion: 'ediciones', filas: [{ ...e, sumario: 'Precio del combustible', pdf: 'https://ro.test/9.pdf' }] });
    assert.equal((await ver('q=combustibles')).filas[0].pdf, 'https://ro.test/9.pdf');
    assert.deepEqual([(await ver()).filas.length, (await ver('todas=true')).filas.length, (await ver()).anios], [1, 2, [['2026', 2, 2]]]);
  });
  test('una ley retirada desaparece con su texto', async () => {
    await datos(); await entrar();
    await cargar({ accion: 'estados', revisado: new Date(reloj * 1000).toISOString(), leyes: [ley('CC')] });
    assert.equal((await pedir('/api/buscar?q=cuantia')).dato.total, 0);
    assert.equal((await pedir('/api/norma/RGX')).codigo, 404);
  });
});

test('la página nunca inserta HTML ni nombra plataformas jurídicas', () => {
  for (const f of ['app.js', 'index.html', 'estilo.css', 'icono.svg']) {
    const t = readFileSync(new URL(`../../web/${f}`, import.meta.url), 'utf8');
    assert.doesNotMatch(t, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(/, f);
    assert.doesNotMatch(t, /lexis|fiel ?web|ediciones ?legales/i, f);
  }
});
