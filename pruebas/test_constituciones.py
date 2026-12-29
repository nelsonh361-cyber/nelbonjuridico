"""Las constituciones: completas, con cada reforma en su fecha y con los periodos en que rigieron."""
import json
import re
import unittest
from pathlib import Path

NORMAS = Path(__file__).resolve().parent.parent / 'normas'
ARTICULOS = {1830: 75, 1835: 112, 1843: 111, 1845: 147, 1851: 139, 1852: 149, 1861: 137, 1869: 117, 1878: 128, 1884: 140, 1897: 144, 1906: 133, 1929: 169, 1945: 166, 1946: 195, 1967: 260, 1979: 186, 1998: 284}


def leer(sigla):
    return json.loads((NORMAS / f'{sigla}.json').read_text('utf8'))


def texto(d, num, dia):
    v = [x for x in next(p for p in d['articulos'] if p['num'] == num)['versiones'] if x['desde'] <= dia]
    return re.sub(r'\s+', ' ', v[-1]['texto']) if v and not v[-1].get('sin') else None


class Constituciones(unittest.TestCase):
    def test_todas_completas(self):
        for anio, n in ARTICULOS.items():
            partes = [p for p in leer(f'CRE-{anio}')['articulos'] if p['num']]
            self.assertEqual((anio, n), (anio, len(partes)))
            self.assertEqual(n, len({p['num'] for p in partes}))
        cre = [int(p['num']) for p in leer('CRE')['articulos'] if p['num'].isdigit()]
        self.assertEqual(list(range(1, 445)), cre)

    def test_versiones_en_orden_y_con_texto(self):
        for f in NORMAS.glob('CRE*.json'):
            for p in json.loads(f.read_text('utf8'))['articulos']:
                fechas = [v['desde'] for v in p['versiones']]
                self.assertEqual(sorted(set(fechas)), fechas, (f.name, p['etiqueta']))
                self.assertTrue(all(v.get('texto', '').strip() for v in p['versiones']), (f.name, p['etiqueta']))

    def test_sin_letras_cambiadas(self):
        for f in NORMAS.glob('CRE-*.json'):
            for p in json.loads(f.read_text('utf8'))['articulos']:
                for v in p['versiones']:
                    self.assertIsNone(re.search(r'\be1\b|\bdo (?:la|cual)|\bquo\b|\b\dlas\b|Fueras Armadas', v['texto']), (f.name, p['etiqueta']))

    def test_la_reeleccion_cambia_con_cada_reforma(self):
        d = leer('CRE')
        una = 'reelecto por una sola vez'
        self.assertIn(una, texto(d, '144', '2016-01-01'))      # la enmienda de 2015 no rigió para este artículo hasta mayo de 2017
        self.assertNotIn(una, texto(d, '144', '2017-06-01'))
        self.assertRegex(texto(d, '144', '2018-02-14'), 'una sola vez')

    def test_la_sentencia_de_2018_devuelve_el_texto_original(self):
        d = leer('CRE')
        for num in ('104', '158', '211', '229', '261', '326', '370'):
            antes, enmendado, despues = (texto(d, num, x) for x in ('2015-12-20', '2016-06-01', '2018-08-02'))
            self.assertNotEqual(antes, enmendado, num)
            self.assertEqual(antes, despues, num)

    def test_extradicion_desde_2024(self):
        d = leer('CRE')
        self.assertIn('En ningún caso se concederá la extradición', texto(d, '79', '2024-05-08'))
        self.assertNotIn('En ningún caso se concederá', texto(d, '79', '2024-05-09'))
        self.assertEqual('2024-05-30', d['ultima_reforma'])

    def test_voto_y_religion_en_su_epoca(self):
        self.assertRegex(texto(leer('CRE-1929'), '13', '1930-01-01'), 'hombre o mujer')
        self.assertRegex(' '.join(p['versiones'][0]['texto'] for p in leer('CRE-1869')['articulos']), r'(?i)cat[óo]lic')


if __name__ == '__main__':
    unittest.main()
