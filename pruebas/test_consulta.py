"""La consulta pública: que lo que se publica sea lo mismo que dicen las normas."""
import json
import tempfile
import unittest
from pathlib import Path

import consulta
import novedades


class Consulta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.normas = novedades.leer_normas()
        cls.dir = tempfile.TemporaryDirectory()
        cls.sitio = Path(cls.dir.name) / 'sitio'
        cls.fichas = consulta.armar(cls.sitio, '2026-12-28')
        cls.leer = lambda _, r: json.loads((cls.sitio / 'datos' / f'{r}.json').read_text('utf8'))

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_ningun_texto_cambia(self):
        for f in self.fichas:
            n, p = self.normas[f['sigla']], self.leer(f"normas/{f['archivo']}")
            self.assertEqual(len(n['articulos']), len(p['partes']), f['sigla'])
            for a, b in zip(n['articulos'], p['partes']):
                self.assertEqual([(v['desde'], v['texto'], v['fuente']['url'], bool(v.get('sin'))) for v in reversed(a['versiones'])],
                                 [(v['desde'], v['texto'], p['documentos'][v['f']][1], bool(v.get('sin'))) for v in b['versiones']], (f['sigla'], a['etiqueta']))

    def test_estan_todas_y_dicen_su_estado(self):
        self.assertEqual({f['sigla'] for f in self.fichas}, set(self.normas))
        for f in self.fichas:
            self.assertEqual(f['aprobada'], self.normas[f['sigla']]['estado'] == 'aprobada')
        self.assertEqual({f['sigla'] for f in self.fichas if f.get('estado') == 'Derogada'}, {s for s, n in self.normas.items() if novedades._derogada(n)})

    def test_el_indice_solo_lleva_lo_que_rige(self):
        titulos = self.leer('titulos')
        siglas = {self.fichas[t[0]]['sigla'] for t in titulos}
        self.assertFalse(siglas & {s for s, n in self.normas.items() if novedades._derogada(n)})
        vigentes = sum(not p['derogado'] for s in siglas for p in novedades.partes_de(self.normas[s], '2026-12-28'))
        self.assertEqual(len(titulos), vigentes)
        texto, titulo = self.leer('indice/va')['vacaciones']
        self.assertTrue(any(self.fichas[titulos[i][0]]['sigla'] == 'CT' for i in titulo))

    def test_sin_datos_de_cuentas_ni_rutas_absolutas(self):
        for f in self.sitio.glob('*.*'):
            if f.suffix in ('.html', '.js', '.css'):
                t = f.read_text('utf8')
                self.assertNotIn('/api/', t, f.name)
                self.assertNotRegex(t, r'(?:href|src)="/|url\(/', f.name)


if __name__ == '__main__':
    unittest.main()
