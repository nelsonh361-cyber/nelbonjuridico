// Buscar por época: "constitución 1950", "ínfima cuantía marzo de 2015".
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { beforeEach, test } from 'node:test';
import { epocaDe, porNombre } from '../src/buscar.js';
import { Nucleo } from '../src/nucleo.js';

let n;
const C = 'c'.repeat(40);
const cargar = async (d) => (await n.atender(new Request('https://a/api/carga', { method: 'POST', headers: { authorization: `Bearer ${C}`, 'content-type': 'application/json' }, body: JSON.stringify(d) }))).json();
const v = (desde, texto, mas = {}) => ({ desde, nombre: 'R.O.', url: '', texto, ...mas });
const ley = (sigla, mas = {}) => ({ sigla, nombre: `Nombre ${sigla}`, huella: 'h', aprobada: false, reforma: '2008-10-20', estado: 'Derogada', detalle: 'x', fuentes: [], reformas: [], ...mas });
const ver = (q) => n.buscar(q);
const corto = (r) => r.normas.map((x) => `${x.sigla} ${x.fecha}`);

beforeEach(async () => {
  const bd = new DatabaseSync(':memory:');
  n = new Nucleo({ todas: (q, ...x) => { const p = bd.prepare(q); return /^\s*(select|insert.*returning)/is.test(q) ? p.all(...x) : (p.run(...x), []); }, junto: (f) => f(), claveCarga: C, ahora: () => 1_798_000_000 });
  const norma = (sigla, partes) => cargar({ accion: 'norma', sigla, huella: 'h', partes });
  await norma('CRE-1945', [{ num: '1', etiqueta: 'Art. 1', texto: 'Artículo 1.- De 1945.', versiones: [v('1945-03-06')] }]);
  await norma('CRE-1946', [{ num: '1', etiqueta: 'Art. 1', texto: 'Artículo 1.- La Nación con la reforma.', versiones: [v('1950-02-10'), v('1946-12-31', 'Artículo 1.- La Nación de 1946.')] }, { num: '2', etiqueta: 'Art. 2', texto: 'Artículo 2.- El sufragio.', versiones: [v('1946-12-31')] }]);
  await norma('CRE', [{ num: '1', etiqueta: 'Art. 1', texto: 'Artículo 1.- El Ecuador.', versiones: [v('2008-10-20')] }]);
  await cargar({ accion: 'ediciones', filas: [['2', 'Ley A', '1989-05-01'], ['3', 'Ley B', '1990-07-01'], ['4', 'Ley C', '2005-01-01']].map(([id, titulo, fecha]) => ({ id: +id, titulo, fecha, sumario: 'REFORMAS AL CODIGO DEL TRABAJO', enlace: null, pdf: null, tipo: 'ley', clases: ['ley'], leyes: [], interesa: true, huella: 'x' })) });
  const r = await cargar({ accion: 'estados', alias: { CRE: 'CRE', CONSTITUCION: 'CRE' }, revisado: new Date(1_797_990_000_000).toISOString(), desde: '2025-02-25', hasta: '2026-12-24',
    familias: { CRE: [{ sigla: 'CRE-1945', desde: '1945-03-06', hasta: '1946-03-30' }, { sigla: null, desde: '1946-03-30', hasta: '1946-12-31', nota: 'Gobierno de hecho' }, { sigla: 'CRE-1946', desde: '1946-12-31', hasta: '1963-07-11' }, { sigla: null, desde: '1963-07-11', hasta: '1972-02-15', nota: 'Junta' }, { sigla: 'CRE-1945', desde: '1972-02-15', hasta: '1979-08-10', nota: 'Puesta otra vez en vigor' }, { sigla: 'CRE', desde: '2008-10-20', hasta: null }] },
    leyes: [ley('CRE', { estado: 'Sin reformas detectadas' }), ley('CRE-1945'), ley('CRE-1946'), ley('CT', { huella: null, estado: 'Solo avisos' })] });
  assert.equal(r.leyes, 4, JSON.stringify(r));
});
test('constitución 1950: la de 1946, como estaba al terminar ese año', () => {
  for (const q of ['Constitución 1950', 'constitución año 1950', 'Constitución de la República del Ecuador de 1950', 'CONSTITUCION 1950']) {
    const r = ver(q);
    assert.deepEqual([corto(r), r.pide], [['CRE-1946 1950-12-31'], false], q);
  }
  assert.deepEqual(ver('constitución artículo 1 enero de 1950').filas.map((f) => f.extracto), ['Artículo 1.- La Nación de 1946.…']);
  assert.deepEqual(ver('constitución artículo 1 1950').filas.map((f) => f.extracto), ['Artículo 1.- La Nación con la reforma.…']);
});
test('en un año de cambios se ven todas, y también el tiempo sin constitución', () => {
  const r = ver('constitución 1946');
  assert.deepEqual(corto(r), ['CRE-1945 1946-03-29', 'null 1946-12-30', 'CRE-1946 1946-12-31']);
  assert.equal(r.normas[1].nota, 'Gobierno de hecho');
  assert.deepEqual(corto(ver('constitución 1975')), ['CRE-1945 1975-12-31']);
});
test('dice el último día que rigió y ayuda si no están todas las palabras', () => {
  assert.equal(ver('constitución 1946').normas[0].ultimo, '1946-03-29');
  const r = ver('sufragio universal obligatorio 1950');
  assert.deepEqual([r.filas.length, r.aviso], [0, '']);
  const s = ver('sufragio obligatorio nación 1950'); // una de tres palabras no basta
  assert.equal(s.filas.length, 0);
  const t = ver('nación reforma mundial 1950');
  assert.deepEqual([t.filas.map((f) => f.clave), /Ningún artículo/.test(t.aviso)], [['1'], true]);
});
test('halla palabras de la misma familia', () => {
  const r = ver('sufragistas 1950');
  assert.deepEqual([r.filas.map((f) => f.clave), /parecidas/.test(r.aviso)], [['2'], true]);
  assert.equal(ver('sufragio 1950').aviso, '');
});
test('la lista muestra cómo empieza un artículo sin título', () => {
  assert.deepEqual(n.norma('CRE-1946', '1947-01-01').partes.map((p) => p.inicio), ['La Nación de 1946.', 'El sufragio.']);
  assert.deepEqual(n.norma('CRE-1946', '1950-12-31').partes.map((p) => p.inicio), ['La Nación con la reforma.', 'El sufragio.']);
});
test('sin nombrar la ley, busca en los textos que regían entonces', () => {
  assert.deepEqual(ver('sufragio 1950').filas.map((f) => `${f.sigla} ${f.clave}`), ['CRE-1946 2']);
  assert.deepEqual(ver('sufragio 2020').filas, []);
});
test('una ley sin texto armado: lo publicado ese año y antes, nunca después', () => {
  const r = ver('código del trabajo 1990');
  assert.deepEqual([r.sigla, r.normas[0].completa], ['CT', false]);
  assert.deepEqual(n.ediciones('código del trabajo', { hasta: r.epoca.hasta }).filas.map((f) => f.titulo), ['Ley B', 'Ley A']);
});
test('no confunde el número de una norma con un año', () => {
  for (const q of ['decreto 1950', 'decreto ejecutivo 1869', 'acuerdo 1990', 'SERCOP-2026-0006', 'artículo 1850', '1950']) assert.equal(epocaDe(q).epoca, null, q);
  assert.deepEqual(epocaDe('decreto 1950 de 2010').epoca, { desde: '2010-01-01', hasta: '2010-12-31', dicho: '2010' });
  assert.equal(epocaDe('Constitución año 1950').epoca.dicho, 'año 1950');
  assert.equal(epocaDe('ley 31 de febrero de 2010').epoca.desde, '2010-01-01');
});
test('una norma cotejada con otra copia no queda sin verificar al recalcular', async () => {
  const cre = () => n.una("SELECT estado, detalle FROM ley WHERE sigla='CRE'"), cuando = new Date(1_797_990_000_000).toISOString();
  n.cerrarRevision(cuando);
  assert.equal(cre().estado, 'Sin verificar');
  n.ajuste('cotejadas', JSON.stringify({ CRE: '2026-10-26' }));
  n.cerrarRevision(cuando);
  assert.equal(cre().estado, 'Sin reformas detectadas');
  assert.match(cre().detalle, /revisado del 25\/02\/2025.*se cotejó con otra copia, del 26\/10\/2026/);
});
test('«reglamento LOSNCP» es el reglamento, no la ley, y con el año da el que regía', async () => {
  const norma = (sigla, partes) => cargar({ accion: 'norma', sigla, huella: 'h', partes });
  await norma('LOSNCP', [{ num: '99', etiqueta: 'Art. 99', texto: 'Artículo 99.- De la ley.', versiones: [v('2008-08-04')] }]);
  await norma('RGLOSNCP', [{ num: '99', etiqueta: 'Art. 99', texto: 'Artículo 99.- Del reglamento actual.', versiones: [v('2025-10-28')] }]);
  await norma('RGLOSNCP-2008', [{ num: '99', etiqueta: 'Art. 99', texto: 'Artículo 99.- Del reglamento de 2008.', versiones: [v('2008-08-08')] }]);
  await cargar({ accion: 'estados', alias: { LOSNCP: 'LOSNCP', RGLOSNCP: 'RGLOSNCP', 'RGLOSNCP-2008': 'RGLOSNCP-2008', RALRTI: 'RALRTI', RLRTI: 'RALRTI', LRTI: 'LRTI' }, revisado: new Date(1_797_990_000_000).toISOString(), desde: '2025-02-25', hasta: '2026-12-24',
    familias: { RGLOSNCP: [{ sigla: 'RGLOSNCP-2008', desde: '2008-08-08', hasta: '2009-05-12' }, { sigla: 'RGLOSNCP', desde: '2025-10-28', hasta: null }] }, leyes: [ley('LOSNCP', { estado: 'Vigente' }), ley('RGLOSNCP', { estado: 'Vigente' }), ley('RGLOSNCP-2008')] });
  for (const q of ['reglamento LOSNCP 99', 'reglamento de la LOSNCP artículo 99', 'Reglamento General a la losncp art 99']) assert.deepEqual(ver(q).filas.map((f) => f.sigla), ['RGLOSNCP'], q);
  assert.deepEqual(ver('reglamento LOSNCP 99 octubre 2008').filas.map((f) => [f.sigla, f.fecha]), [['RGLOSNCP-2008', '2008-10-31']]);
  assert.deepEqual(ver('LOSNCP 99').filas.map((f) => f.sigla), ['LOSNCP']);
  assert.equal(ver('reglamento de la LRTI').norma, 'RALRTI'); // su sigla no empieza con RG
});

test('una ley se reconoce por su nombre, y si no es segura no se adivina', () => {
  const ley = (sigla, nombre, estado = '') => ({ sigla, nombre, estado }), leyes = [ley('LOTTTSV', 'Ley Orgánica de Transporte Terrestre, Tránsito y Seguridad Vial'), ley('LOSNCP', 'Ley Orgánica del Sistema Nacional de Contratación Pública'), ley('LOSEP', 'Ley Orgánica del Servicio Público'), ley('RGLOSNCP-2009', 'Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública (2009)', 'Derogada'), ley('RGLOSNCP', 'Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública'), ley('COIP', 'Código Orgánico Integral Penal')];
  for (const [q, s] of [['ley orgánica de tránsito', 'LOTTTSV'], ['Ley de Transito', 'LOTTTSV'], ['ley de contratación pública', 'LOSNCP'], ['reglamento de la ley de contratación pública', 'RGLOSNCP'], ['código penal', 'COIP'], ['constitución del Ecuador', 'CRE'],
    ['ley orgánica', null], ['tránsito', null], ['ley de aguas', null], ['ley tránsito licencias', null]]) assert.equal(porNombre(q, leyes), s, q);
});
