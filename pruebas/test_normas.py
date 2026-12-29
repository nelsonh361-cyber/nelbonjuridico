"""Comprueba las normas armadas (normas/*.json) contra lo que dicen los documentos oficiales."""
import json
import re
import unittest
from pathlib import Path

import consolidar as c

RAIZ = Path(__file__).resolve().parents[1]


def norma(sigla):
    return json.loads((RAIZ / 'normas' / f'{sigla}.json').read_text('utf8'))


class Reglamento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = norma('RGLOSNCP')
        cls.a = {x['num']: x for x in cls.n['articulos'] if x['num']}

    def texto(self, num, v=-1):
        return self.a[num]['versiones'][v]['texto']

    def test_original_completo(self):
        originales = [x['num'] for x in self.n['articulos'] if x['num'] and x['versiones'][0]['fuente']['ro'] == '153-9S']
        self.assertEqual(originales, [str(i) for i in range(1, 437)])
        self.assertTrue(self.texto('65', 0).startswith('Artículo 65.- Determinación de la necesidad y análisis de mejor valor por dinero.-'))

    def test_articulos_agregados(self):
        nuevos = [x['num'] for x in self.n['articulos'] if x['num'] and x['versiones'][0]['fuente']['ro'] != '153-9S']
        self.assertEqual(nuevos, ['62.1', '114.1', '114.2', '125.1', '128.1', '128.2', '128.3', '128.4', '128.5', '128.6', '128.7', '185.1', '185.2', '365.1', '426.1', '431.1', '437'])

    def test_versiones(self):
        self.assertEqual([v['desde'] for v in self.a['3']['versiones']], ['2025-10-28', '2026-04-08', '2026-07-30'])
        for x in self.n['articulos']:
            fechas = [v['desde'] for v in x['versiones']]
            self.assertEqual(fechas, sorted(set(fechas)), x['num'])
            for v in x['versiones']:
                self.assertTrue(v['fuente']['url'].startswith('https://') and v['fuente']['pagina'] > 0 and v['fuente']['ro'])

    def test_cada_articulo_empieza_y_termina_bien(self):
        for num, x in self.a.items():
            for v in x['versiones']:
                self.assertRegex(v['texto'], rf'^(?:Artículo|Art\.) {re.escape(num)}\.?\s?[-–—]', num)
                if num not in ('96', '238', '273', '296'):  # así terminan en el Registro Oficial
                    self.assertRegex(v['texto'], r'[.;:”")]$', f'{num}: …{v["texto"][-60:]}')
                self.assertNotRegex(v['texto'], r'[\x00-\x08\x0b-\x1f]', num)
                self.assertNotRegex(v['texto'][-120:], r'(?:TÍTULO|CAPÍTULO) [IVX]+|(?:Sección|Parágrafo) \w+ [A-ZÁÉÍÓÚ]{4}', num)
                self.assertNotRegex(v['texto'], r'Registro Oficial - |Suplemento N[º°O]|(?m:^\d{1,3}$)', num)

    def test_cambios_conocidos(self):
        self.assertIn('mejor valor por dinero, orientado', self.texto('65', 1))
        self.assertIn('| 14.000.000 |', self.texto('106'))
        self.assertNotIn('140.000.000', self.texto('106'))
        self.assertIn('cincuenta por ciento (50%)', self.texto('281'))
        self.assertIn('f) La adquisición de combustibles, lubricantes y derivados', self.texto('129'))
        self.assertNotIn('6. Se analizará la medida', self.texto('426', 1))
        self.assertTrue(self.a['248']['derogado'])
        self.assertIn('Mayor o igual a $279.472.01 | 180 días plazo | 360 días plazo', self.texto('437'))
        self.assertTrue(self.texto('432').endswith('hubiere lugar.'))

    def test_lo_parcial_queda_marcado(self):
        for num in ('60', '106', '143', '144', '190', '223', '284', '350', '362', '378'):
            self.assertTrue(self.a[num]['versiones'][-1]['manual'], num)


class Otras(unittest.TestCase):
    GRUPOS = ['100', '200', '300', '400', '401', '402', '403', '404', '405', '406', '407', '408', '409', '410', '500', '600']

    def test_nci(self):
        a = {x['num']: x for x in norma('NCI')['articulos'] if x['num']}
        self.assertEqual([n for n in a if len(n) == 3], self.GRUPOS)
        self.assertEqual(len(a), 142 + 16)
        self.assertEqual({n for n, x in a.items() if len(x['versiones']) > 1}, {'401-05', '403-02', '403-03', '406-07'})
        self.assertIn('Instituto Geográfico Militar siempre que cuente con capacidad técnica y tecnológica', a['403-03']['versiones'][-1]['texto'])
        self.assertIn('La máxima autoridad y los responsables de la administración', a['402']['versiones'][-1]['texto'])
        self.assertNotIn('EVALUACIÓN DEL RIESGO', a['200-09']['versiones'][-1]['texto'])

    def test_nci_sin_numeros_de_pagina(self):
        """En el PDF de la Contraloría cada página empieza con su número impreso (página menos 3)."""
        from nucleo import lector
        textos, _ = lector.paginas(RAIZ / 'fuentes' / 'cge-004-CG-2023.pdf')
        t = ' '.join(re.sub(r'\s+', ' ', x['versiones'][0]['texto']) for x in norma('NCI')['articulos'])
        vistos = 0
        for n, h in enumerate(lector.limpiar(textos), 1):
            if h[0] == str(n - 3):
                vistos += 1
                self.assertNotIn(f'{h[0]} {h[1]}'[:60], t, n)
        self.assertGreater(vistos, 80)

    def test_sin_bloques_de_firmas(self):
        for f in sorted((RAIZ / 'normas').glob('*.json')):
            self.assertNotRegex(f.read_text('utf8'), 'FirmaEC|Firmado electr', f.name)
        self.assertTrue(norma('SERCOP-2026-0006')['articulos'][-1]['versiones'][0]['texto'].endswith('Comuníquese y publíquese.'))
        final = next(x for x in norma('NCI')['articulos'] if x['etiqueta'] == 'Disposición final')['versiones'][0]['texto']
        self.assertIn('COMUNÍQUESE.\nNORMAS DE CONTROL INTERNO', final)

    def test_sercop(self):
        n = norma('SERCOP-2026-0006')
        self.assertEqual([x['num'] for x in n['articulos'] if x['num']], [str(i) for i in range(1, 11)])
        diez = next(x for x in n['articulos'] if x['num'] == '10')
        self.assertIn('R.E-SERCOP-2026-0007', diez['nota']['texto'])
        self.assertEqual(n['ultima_reforma'], '2026-11-26')

    def test_metodologia_con_su_anexo(self):
        t = ' '.join(x['versiones'][-1]['texto'] for x in norma('SERCOP-2026-0001')['articulos'])
        self.assertIn('ENCÁRGUESE a la Dirección de Comunicación Social', t)
        self.assertIn('constarán de forma organizada y secuencial en la sede electrónica', t)
        self.assertNotIn('Comité Interinstitucional de la Subasta Inversa Corporativa', t.split('ANTECEDENTES', 1)[1])

    def test_transcripcion(self):
        a = {x['num']: x['versiones'] for x in norma('RGLOSNCP')['articulos'] if x['num']}
        self.assertIn('Ventanilla Única', a['9'][-1]['texto'])
        self.assertIn('auditores externos del Banco Central del Ecuador;', a['149'][-1]['texto'])
        self.assertEqual(a['125'][-1]['fuente']['pagina'], 26)


class Comparar(unittest.TestCase):
    def test_ignora_forma_y_ve_el_fondo(self):
        a = [{'num': '1', 'texto': 'Artículo 1.- Contra- tación\nPÚBLICA, vigente.'}, {'num': '2', 'texto': 'Diez días.'}]
        b = [{'num': '1', 'texto': 'Artículo 1.- Contratación publica vigente'}, {'num': '2', 'texto': 'Quince días.'}, {'num': '3', 'texto': 'x'}]
        r = c.comparar(a, b)
        self.assertEqual([(x['num'], x['falta_en']) for x in r], [('2', None), ('3', 'propia')])
        self.assertEqual(r[0]['cambios'][0][1:], ('diez', 'quince'))



class Losncp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = norma('LOSNCP')
        cls.a = {x['num'] or x['etiqueta']: x for x in cls.n['articulos']}

    def el(self, dia, num):
        """Texto que regía ese día, o None."""
        v = [v for v in self.a[num]['versiones'] if v['desde'] <= dia]
        return v[-1]['texto'] if v and not v[-1].get('sin') else None

    def rigen(self, dia):
        return [n for n, a in self.a.items() if a['num'] and self.el(dia, n)]

    def test_completa_en_cada_etapa(self):
        self.assertEqual(self.rigen('2008-08-04'), [str(i) for i in range(1, 106)])
        self.assertEqual(self.rigen('2025-10-07'), [str(i) for i in range(1, 122)])
        self.assertEqual(set(self.rigen('2026-12-26')) - set(self.rigen('2025-10-07')), {'35.1'})
        self.assertEqual(self.rigen('2008-08-03'), [])

    def test_ninguna_version_vacia_ni_en_desorden(self):
        for n, a in self.a.items():
            fechas = [v['desde'] for v in a['versiones']]
            self.assertEqual(fechas, sorted(set(fechas)), n)
            for v in a['versiones']:
                self.assertGreater(len(re.sub(r'^Artículo [\d.]+A?\.-', '', v['texto']).strip()), 20, n)
                self.assertTrue(not a['num'] or v['texto'].startswith(f"Artículo {n}.-") or v['texto'].startswith('Art. '), (n, v['texto'][:40]))

    def test_cada_reforma_en_su_fecha(self):
        self.assertIn('INCP', self.el('2013-10-13', '35'))
        self.assertIn('SERCOP', self.el('2013-10-14', '35'))
        self.assertIn('0,000007', self.el('2017-03-20', '53'))
        self.assertIsNone(self.el('2013-10-14', '25'))
        self.assertIn('entrega de anticipos', self.el('2018-08-21', '25.2'))
        self.assertIn('Tampoco se admitirá acciones constitucionales', self.el('2023-12-03', '95'))
        self.assertNotIn('Tampoco se admitirá acciones constitucionales', self.el('2023-12-04', '95'))

    def test_rige_despues_de_publicarse(self):
        self.assertIsNone(self.el('2021-08-15', '57.1'))
        self.assertIsNotNone(self.el('2021-08-16', '57.1'))
        self.assertIsNone(self.el('2018-07-06', '58A'))
        self.assertEqual(self.a['57.1']['versiones'][0]['publicado'], '2021-02-17')

    def test_la_ley_anulada_por_la_corte_deja_el_texto_anterior(self):
        for n in ('4', '6', '9', '47', '71'):
            self.assertNotEqual(self.el('2025-06-26', n), self.el('2025-06-25', n), n)
            self.assertEqual(self.el('2025-10-03', n), self.el('2025-06-25', n), n)
        self.assertIsNone(self.el('2025-10-03', '25.4'))

    def test_vigente(self):
        self.assertTrue(self.el('2026-12-26', '121').startswith('Artículo 121.- Procedimiento sancionatorio'))
        self.assertIn('Se exceptúan del procedimiento de pública subasta', self.el('2026-12-09', '71'))
        self.assertNotIn('Se exceptúan del procedimiento de pública subasta', self.el('2026-12-08', '71'))


if __name__ == '__main__':
    unittest.main()
