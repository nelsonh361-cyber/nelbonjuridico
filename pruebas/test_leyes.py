"""Las leyes armadas desde el Registro Oficial: completas, en orden de fecha y sin restos de la publicación."""
import json
import re
import unittest
from pathlib import Path

NORMAS = Path(__file__).resolve().parent.parent / 'normas'


def leer(sigla):
    return json.loads((NORMAS / f'{sigla}.json').read_text('utf8'))


def texto(d, num, dia):
    """El artículo como decía ese día, o None si no existía o no regía."""
    v = [x for x in next(p for p in d['articulos'] if num in (p['num'], p['etiqueta']))['versiones'] if x['desde'] <= dia]
    return re.sub(r'\s+', ' ', v[-1]['texto']) if v and not v[-1].get('sin') else None


class Todas(unittest.TestCase):
    def test_versiones_en_orden_con_texto_y_fuente(self):
        for f in NORMAS.glob('*.json'):
            d = json.loads(f.read_text('utf8'))
            fuentes = {x['ro'] for x in d['fuentes']}
            for p in d['articulos']:
                fechas = [v['desde'] for v in p['versiones']]
                self.assertEqual(sorted(set(fechas)), fechas, (f.name, p['etiqueta']))
                for v in p['versiones']:
                    self.assertTrue(v['texto'].strip(), (f.name, p['etiqueta']))
                    self.assertIn(v['fuente']['ro'], fuentes, (f.name, p['etiqueta']))
                    if (d['sigla'], p['num']) != ('RGLOSNCP-2022', '219.1'):  # aviso: esa publicación no está en línea
                        self.assertTrue(v['fuente']['url'].startswith('https://') and v['fuente']['pagina'] > 0, (f.name, p['etiqueta']))

    def test_sin_encabezados_ni_notas_de_copias(self):
        malo = re.compile(r'-- ?Registro Oficial N|Registro Oficial N\S+ \d+ -- |\((?:Reformad|Sustituid|Agregad|Derogad)[oa]s? por (?:el|la|los) (?:Art|Disp|num|lit)|edicioneslegales|\blexis\b(?! nexis)|fiel ?web', re.I)
        for f in NORMAS.glob('*.json'):
            for p in json.loads(f.read_text('utf8'))['articulos']:
                for v in p['versiones']:
                    self.assertIsNone(malo.search(v['texto']), (f.name, p['etiqueta'], v['desde']))


class Reglamento2008(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = leer('RGLOSNCP-2008')

    def test_completo(self):
        self.assertEqual([str(i) for i in range(1, 166)], [p['num'] for p in self.n['articulos'] if p['num']])
        self.assertEqual({'desde': '2008-08-08', 'hasta': '2009-05-12', 'sigue': 'RGLOSNCP-2009', 'por': 'el Decreto Ejecutivo 1700'}, self.n['rigio'])

    def test_cada_reforma_en_su_fecha(self):
        self.assertIn('se evitarán medidas restrictivas', texto(self.n, '3', '2008-09-16'))
        self.assertIn('se procurará medidas para', texto(self.n, '3', '2008-09-17'))
        self.assertIn('con un proveedor habilitado en el RUP', texto(self.n, '99', '2008-09-01'))
        self.assertIn('escogido por sorteo público', texto(self.n, '99', '2008-10-01'))
        self.assertIn('hasta el 31 de diciembre de 2008', texto(self.n, 'Disposición transitoria Sexta', '2008-12-30'))
        self.assertIn('hasta el 28 de febrero de 2009', texto(self.n, 'Disposición transitoria Sexta', '2008-12-31'))
        self.assertIn('hasta el 30 de abril de 2009', texto(self.n, 'Disposición transitoria Sexta', '2009-03-09'))
        self.assertIsNone(texto(self.n, 'Disposición transitoria Novena', '2008-12-30'))


COMPLETAS = {'LOCGE': 100, 'COPLAFIP': 181, 'COA': 344, 'COESCOP': 305, 'DE 308': 10, 'RGLOCGE': 69, 'RGBIENES': 171, 'RGCOPLAFIP': 247, 'LOSEP': 136, 'RGLOSEP': 291, 'COGEP': 439, 'CNA': 426, 'CT': 637, 'CC': 2424, 'LOTTTSV': 240, 'COOTAD': 598, 'CTRIB': 366, 'LRTI': 122, 'COIP': 734, 'RALRTI': 279, 'CARRERA PN': 443}  # hasta qué artículo llega cada ley
SALTOS = {'LOSEP': {133}}  # números que la propia publicación se saltó
FECHAS = [  # (ley, artículo, víspera, lo que decía, día de la reforma, lo que dice desde entonces)
    ('LOCGE', '57', '2018-07-06', 'resoluciones confirmatorias ejecutoriadas', '2018-07-07', 'La recaudación de las obligaciones'),
    ('LOCGE', '23.1', '2025-07-28', None, '2025-07-29', 'Auditoría forense preventiva'),
    ('COPLAFIP', '124', '2018-08-20', 'cuarenta por ciento (40%) del PIB', '2018-08-21', 'Sostenibilidad fiscal, regla fiscal'),
    ('COPLAFIP', '124', '2020-07-23', 'Sostenibilidad fiscal', '2020-07-24', None),
    ('COESCOP', '1', '2017-12-17', None, '2017-12-18', 'Objeto'),
    ('COPLAFIP', '107', '2024-11-21', 'y del Sistema de Educación Superior en los años', '2024-11-22', 'y de Sistema de Educación Superior, en los años'),
    ('COESCOP', '281', '2018-06-26', 'a) El Alcalde o su delegado', '2018-06-27', 'a) La máxima autoridad del Cuerpo de Bomberos, quien lo presidirá'),
    ('COESCOP', '180', '2020-07-12', 'Ámbito de protección', '2020-07-13', None),
    ('NCI', '406-07', '2023-04-04', 'los bienes del Estado. finalidad de identificar', '2023-04-05', 'Los directivos mantendrán actualizado el registro'),
    ('COGEP', '53', '2015-05-21', None, '2015-05-22', 'itación'),
    ('COGEP', '1', '2016-05-21', None, '2016-05-22', 'mbito'),
    ('CNA', '371', '2014-08-09', 'Art', '2014-08-10', 'Art'),
    ('CT', '1', '2005-12-15', None, '2005-12-16', 'Los preceptos'),
    ('CC', '81', '2015-06-18', 'atrimonio', '2015-06-19', 'atrimonio'),
    ('LOTTTSV', '139', '2009-01-08', 'realizar actividades de comercio', '2009-01-09', 'colgados de las carrocerías'),
    ('LOTTTSV', '139', '2014-08-09', 'contravención leve', '2014-08-10', None),
    ('COOTAD', '179', '2017-01-23', 'precio de los combustibles', '2017-01-24', 'Facultad tributaria'),
    ('COIP', '1', '2014-08-09', None, '2014-08-10', 'inalidad'),
    ('COIP', '725.2', '2023-05-11', None, '2023-05-12', 'Art'),  # treinta días término, solo para el COIP
    ('RALRTI', '77.2', '2025-10-02', 'Policía Nacional', '2025-10-03', None),
    ('RALRTI', '202', '2021-12-29', 'régimen simplificado para microempresas', '2021-12-30', 'mensuales o semestrales'),
    ('CARRERA PN', '1', '2025-05-20', None, '2025-05-21', 'Art'),  # rige desde su firma
    ('COA', '1', '2018-07-06', None, '2018-07-07', 'Objeto'),
]


class SentenciaIntegridad(unittest.TestCase):
    def test_lo_que_cambio_la_ley_anulada_vuelve_a_su_texto(self):
        """Del 03/10/2025 en adelante no queda nada de la Ley de Integridad ni de su reglamento, salvo lo que otra ley repitió después."""
        for sigla, anuladas in (('RGLOSNCP-2022', ('87-3S', '96-4S')), ('RGLOCGE', ('87-3S',)), ('LOSNCP', ('68-3S',)), ('LOCGE', ('68-3S',)), ('COPLAFIP', ('68-3S',)), ('COA', ('68-3S',)), ('LOSEP', ('68-3S',)), ('COGEP', ('68-3S',)), ('CNA', ('68-3S',)), ('LOTTTSV', ('68-3S',)), ('COOTAD', ('68-3S',)), ('CTRIB', ('68-3S',)), ('LRTI', ('68-3S',)), ('COIP', ('68-3S',)), ('RGLOSEP', ('87-3S',))):
            for p in leer(sigla)['articulos']:
                v = [x for x in p['versiones'] if x['desde'] <= '2025-10-03'][-1:]
                if v and not v[0].get('sin'):
                    self.assertNotIn(v[0]['fuente']['ro'], anuladas, (sigla, p['etiqueta']))


class Completas(unittest.TestCase):
    def test_no_falta_ningun_articulo(self):
        for sigla, ultimo in COMPLETAS.items():
            numeros = [p['num'] for p in leer(sigla)['articulos'] if p['num']]
            self.assertEqual(len(set(numeros)), len(numeros), sigla)
            self.assertEqual([n for n in range(1, ultimo + 1) if n not in SALTOS.get(sigla, ())], [int(n) for n in numeros if n.isdigit()], sigla)

    def test_cada_reforma_rige_desde_su_dia(self):
        for sigla, num, antes, decia, desde, dice in FECHAS:
            d = leer(sigla)
            for dia, frase in ((antes, decia), (desde, dice)):
                t = texto(d, num, dia)
                self.assertTrue(frase in t if frase and t else frase is None and t is None, (sigla, num, dia, (t or '')[:80]))


if __name__ == '__main__':
    unittest.main()
