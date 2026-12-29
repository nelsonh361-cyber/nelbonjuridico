import assert from 'node:assert/strict';
import { test } from 'node:test';
import '../../web/pdf.js';
import '../../web/texto.js';

const { pertinente, publicacion } = globalThis.Texto;
const ART = 'Artículo 9.- Compra corporativa.- Las entidades podrán:\n1. Comprar medicinas:\na) por catálogo; y,\nb) por subasta.\n2. Alquilar equipos.\nLos pagos se hacen en treinta días.';

test('la parte pertinente trae la frase que la introduce y marca lo omitido', () => {
  assert.equal(pertinente(ART, 'alquiler de equipo'), 'Artículo 9.- Compra corporativa.- Las entidades podrán:\n(…)\n2. Alquilar equipos.\n(…)');
  assert.equal(pertinente(ART, 'subastas'), 'Artículo 9.- Compra corporativa.- (…)\n1. Comprar medicinas:\n(…)\nb) por subasta.\n(…)');
  assert.equal(pertinente(ART, 'pagos'), 'Artículo 9.- Compra corporativa.- (…)\nLos pagos se hacen en treinta días.');
  assert.equal(pertinente(ART, 'zapato'), '');
  assert.equal(pertinente(ART, 'artículo 9'), '');
});
test('de un párrafo largo salen solo las frases que hablan del tema', () => {
  const largo = `Artículo 1.- ${'Palabras de relleno que no importan aquí. '.repeat(20)}El combustible se liquida cada mes. ${'Otra frase cualquiera. '.repeat(5)}`.trim();
  assert.equal(pertinente(largo, 'combustible').split('\n').at(-2), 'El combustible se liquida cada mes.');
});
test('dice en qué Registro Oficial salió, sin nombrar el decreto', () => {
  assert.equal(publicacion({ nombre: 'Decreto Ejecutivo 193, Noveno Suplemento del R.O. 153', desde: '2025-10-28' }), 'Registro Oficial No. 153, Noveno Suplemento, de fecha 28 de octubre de 2025');
  assert.equal(publicacion({ nombre: 'Acuerdo 077, Suplemento del R.O. 160', desde: '2025-11-10' }), 'Registro Oficial No. 160, Suplemento, de fecha 10 de noviembre de 2025');
  assert.equal(publicacion({ nombre: 'Acuerdo 023, R.O. 74', desde: '2025-07-04' }), 'Registro Oficial No. 74, de fecha 4 de julio de 2025');
  assert.equal(publicacion({ nombre: 'Resolución 6 (portal del SERCOP)', desde: '2026-08-27' }), 'Resolución 6, de fecha 27 de agosto de 2026');
});
test('el PDF es ASCII, con sus índices en su lugar y texto que no rompe el formato', () => {
  const t = crearPdf([{ texto: 'Título (con paréntesis) \\ y ñ', negrita: true }, ...Array.from({ length: 200 }, (_, i) => ({ texto: `Línea ${i} «áéíóú» – “x” ${'m'.repeat(i)}` }))], 'Prueba');
  assert.match(t, /^[\x00-\x7f]*$/);
  const inicio = +/startxref\n(\d+)/.exec(t)[1], filas = t.slice(inicio).split('\n').slice(3).filter((f) => f.endsWith(' n '));
  filas.forEach((f, i) => assert.ok(t.slice(+f.slice(0, 10)).startsWith(`${i + 1} 0 obj`)));
  assert.ok(t.includes('\\050con par\\351ntesis\\051 \\134 y \\361'));
});
test('elige la versión que regía ese día y cita la fecha en que se publicó', () => {
  const v = [{ desde: '2025-10-07' }, { desde: '2021-08-16', publicado: '2021-02-17', nombre: 'Ley, Segundo Suplemento del R.O. 392' }, { desde: '2008-08-04' }];
  assert.deepEqual(['2026-01-01', '2021-08-16', '2021-08-15', '2008-08-03'].map((f) => globalThis.Texto.vigente(v, f)), [0, 1, 2, -1]);
  assert.equal(publicacion(v[1]), 'Registro Oficial No. 392, Segundo Suplemento, de fecha 17 de febrero de 2021');
});
