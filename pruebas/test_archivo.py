"""python -m unittest pruebas.test_archivo   (sin internet)"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import novedades
from nucleo import archivo, base, registro

TARJETA = """<h4 class='card__title_post_imagen'>Primer Suplemento</h4><h4 class='card__title_numero_imagen'>Año I -  Nº  {n}</h4>
<p class='txt_fecha_post_imagen'>viernes, 29 agosto 2008</p><p class='txt_fecha_post_imagen'> 48 PÁGINAS </p>
<a href='http://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/{n}' class='x' data-post-id='{n}' target='_blank'>Descargar</a>"""
FICHA = """<article class="x"><a href="/index.php/{s}">{foto}</a><a class="h5" href="/index.php/{s}" title="{t}">{t}</a><span class="text-primary">I-79-004</span>
<span class="text-muted">
 Unidad documental simple </span><span class="text-muted">
 {f} </span><p>REFORMAS A LA LEY DE PARTIDOS</p></article>"""
FOTO = '<img src="/uploads/r/rep/1/e/a/I-79-004_142.jpg"/>'


class Nube:
    def __init__(self):
        self.filas, self.pendientes = {}, []

    def pedir(self, d):
        self.pendientes.append(d['pendientes'])
        self.filas.update({e['id']: e for e in d['filas']})
        return {'escritas': 10 * len(d['filas'])}


class Archivo(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        p = mock.patch.object(base, 'DATOS', Path(self.t.name))
        p.start()
        self.addCleanup(self.t.cleanup)
        self.addCleanup(p.stop)

    def poner(self, n, fecha, sumario=None, lista='suplemento'):
        with archivo.abrir() as con:
            con.execute('INSERT INTO edicion(id,lista,titulo,fecha,pdf,sumario) VALUES(?,?,?,?,?,?)', (n, lista, f'Suplemento No. {n}', fecha, f'https://ro/{n}', sumario))

    def test_tarjetas_antiguas_con_enlace_http(self):
        e = archivo.leer_tarjetas(TARJETA.format(n=414) + TARJETA.format(n=411), 'suplemento')
        self.assertEqual([x['titulo'] for x in e], ['Primer Suplemento No. 414', 'Primer Suplemento No. 411'])
        self.assertEqual((e[0]['fecha'], e[0]['paginas'], e[0]['pdf'][:8]), ('2008-08-29', 48, 'https://'))

    def test_el_mes_se_lee_hasta_el_final(self):
        hojas = {1: ''.join(TARJETA.format(n=i) for i in range(12)), 2: ''.join(TARJETA.format(n=i) for i in range(12, 24)), 3: TARJETA.format(n=30)}
        r = archivo.leer_mes(('1', '2', '3', 'Agosto'), 'suplemento', pedir=lambda u, d: json.dumps({'data': hojas.get(d['page'], '')}))
        self.assertEqual(len(r), 25)

    def test_leyes_de_la_asamblea(self):
        t = FICHA.format(s='ley-1', foto=FOTO, t='Ley-1979-1980', f='08/29/1979') + FICHA.format(s='ley-2', foto='', t='Ley', f='05/06/2003') + FICHA.format(s='ley-3', foto='', t='Ley', f='sin fecha')
        a, b = archivo.leer_asamblea(t, 'ley')
        self.assertEqual((a['titulo'], a['fecha'], a['sumario']), ('Ley I-79-004', '1979-08-29', 'REFORMAS A LA LEY DE PARTIDOS'))
        self.assertTrue(a['pdf'].endswith('/I-79-004.pdf') and a['pdf'].startswith('https://archivo.asambleanacional'))
        self.assertIsNone(b['pdf'])
        self.assertLess(max(a['id'], b['id']), 2 ** 53)
        actas = FICHA.format(s='acta-1', foto=FOTO, t='CONGRESO 1830', f='1830-08-14') + FICHA.format(s='acta-2', foto=FOTO, t='ACUERDOS LEGISLATIVOS', f='1950-01-01') + FICHA.format(s='acta-3', foto=FOTO, t='ACTAS', f='2023-0413')
        self.assertEqual([x['fecha'] for x in archivo.leer_asamblea(actas, 'acta')], ['1830-08-14'])

    def test_sumario(self):
        hojas = ['Año II\nSUMARIO:\nPágs.\nACUERDOS:\n0027\nEstablécese el procedi-\nmiento de pago ......\n3\n \n0211\nDeclárase en comisión ……… 6\n-\nCantón Jama: Que regula', 'Registro Oficial Nº 184 -- Viernes\nPágs.\nla patente ......... 8\nCONSIDERANDO:\nQue, el cuerpo', 'Que no entra']
        self.assertEqual(archivo.sumario_de(hojas), 'ACUERDOS:\n0027 Establécese el procedimiento de pago (pág. 3)\n0211 Declárase en comisión (pág. 6)\nCantón Jama: Que regula la patente (pág. 8)')

    def test_envio_con_cupo_diario_y_sin_repetir(self):
        for i in range(10):
            self.poner(i + 1, f'20{10 + i}-01-01', 'Ordenanza' if i == 0 else '')
        self.poner(98, '2012-01-01')  # sin leer todavía: espera
        self.poner(99, '2026-01-01')  # lo reciente lo envía la otra tarea
        n = Nube()
        self.assertEqual(archivo.enviar(n, novedades.ajeno, lote=2, cupo=30), (4, 6))
        self.assertIn(1, n.filas)  # primero las que tienen sumario
        self.assertEqual(archivo.enviar(n, novedades.ajeno, lote=2, cupo=30), (0, 6))
        self.assertEqual(archivo.enviar(n, novedades.ajeno, lote=50, cupo=999), (6, 0))
        self.assertEqual(archivo.enviar(n, novedades.ajeno, cupo=999), (0, 0))
        self.assertNotIn(98, n.filas)
        self.assertEqual(n.pendientes[-1], 1)
        self.assertEqual(n.filas[1]['clases'], ['ordenanza'])
        self.assertNotIn(99, n.filas)

    def test_nada_de_plataformas_juridicas(self):
        self.poner(1, '2015-01-01', 'Contrato con LEXIS S.A.')
        n = Nube()
        archivo.enviar(n, novedades.ajeno)
        self.assertNotIn('LEXIS', json.dumps(n.filas))

    def test_la_tarea_programada_llega_al_archivo(self):
        import logging
        raiz = logging.getLogger()
        self.addCleanup(lambda: [(h.close(), raiz.removeHandler(h)) for h in list(raiz.handlers)])
        with mock.patch.object(novedades, 'ampliar') as f:
            novedades.main(['archivo', '50'])
        f.assert_called_once_with(50)

    def test_clases(self):
        for texto, espera in (('LEY ORGÁNICA DE AVIACIÓN CIVIL', ['ley']), ('FUNCIÓN LEGISLATIVA\nLEY:\n2008-1 Ley Orgánica', ['ley']), ('CODIFICACIÓN DE LA ORDENANZA QUE', ['ordenanza']), ('FUNCIÓN EJECUTIVA\nDECRETOS:\n12 Refórmase el reglamento a la Ley de Caminos', ['decreto']),
                              ('GOBIERNOS AUTÓNOMOS\nORDENANZAS MUNICIPALES:\nCantón Pujilí', ['ordenanza']), ('ÍNDICE MENSUAL', [])):
            self.assertEqual(archivo.clases_de(texto), espera, texto)
        self.assertEqual(archivo.clases_de('ACUERDO', 'acta'), ['acta'])

    def test_sin_conexion_se_detiene_sin_marcar_nada(self):
        self.poner(1, '2015-01-01')
        with mock.patch.object(registro, '_pedir', side_effect=registro.SinConexion('x')), self.assertRaises(registro.SinConexion):
            archivo.leer_antiguas(lambda t: None)
        with archivo.abrir() as con:
            self.assertEqual(con.execute('SELECT intentos FROM edicion').fetchone()[0], 0)

    def test_un_pdf_malo_no_detiene_y_se_reintenta_tres_veces(self):
        self.poner(1, '2015-01-01')
        with mock.patch.object(registro, '_pedir', return_value=b'<html>'):
            self.assertEqual([archivo.leer_antiguas(lambda t: None) for _ in range(4)], [1, 1, 1, 0])


if __name__ == '__main__':
    unittest.main()
