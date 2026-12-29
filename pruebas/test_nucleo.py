"""python -m unittest discover -s pruebas   (no usa internet ni toca LEYES)"""
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pymupdf

from nucleo import base
from nucleo import conocidas
from nucleo import enlinea
from nucleo import lector
from nucleo import reformas
from nucleo import registro


def pdf(ruta, paginas):
    d = pymupdf.open()
    for t in paginas:
        d.new_page().insert_textbox((50, 50, 560, 800), t, fontsize=10)
    d.save(ruta)
    d.close()


class Lector(unittest.TestCase):
    def partes(self, *lineas):
        return lector.trozos([list(lineas)])

    def test_articulos(self):
        t = self.partes('LEY', 'Art. 1.- Ámbito.- Rige todo.', 'Art. 2.- Objeto. Es este.', 'Art. 3.- Texto citado en el', 'Art. 1 de la Constitución sigue aquí.', 'Art. 35.1.- Nuevo.- Algo.', 'Art. 36-A.- Otro.- Algo.')
        self.assertEqual([x['num'] for x in t], ['', '1', '2', '3', '35.1', '36-A'])
        self.assertEqual([x['epigrafe'] for x in t[1:3]], ['Ámbito', 'Objeto'])
        self.assertIn('Constitución sigue', t[3]['texto'])

    def test_norma_transcrita_no_confunde(self):
        t = self.partes(*[f'Art. {n}.- Uno.- Texto.' for n in range(1, 9)], 'Art. 2.- Otro.- Resolución transcrita.', 'Art. 9.- Nueve.- Texto.')
        self.assertEqual([x['num'] for x in t if x['num']], [str(n) for n in range(1, 10)])
        self.assertEqual(sum('otra numeración' in x['etiqueta'] for x in t), 1)

    def test_fechas(self):
        for texto, iso in [('Registro Oficial 382, 2-X-2026', '2026-10-02'), ('2025-10-07', '2025-10-07'), ('miércoles 9 de diciembre de 2026', '2026-12-09'), ('08-abr.-2020', '2020-04-08'), ('sin fecha', None)]:
            self.assertEqual(lector.fecha_iso(texto), iso)


class Reformas(unittest.TestCase):
    def ve(self, texto, sumario=''):
        return {r['sigla']: r['articulos'] for r in reformas.detectar([texto], sumario)}

    def test_articulo_por_articulo(self):
        self.assertEqual(self.ve('PRIMERA. - Agréguese a continuación del artículo 35 de la Ley Orgánica del Sistema Nacional de Contratación Pública el siguiente artículo: "Artículo 35.1. - Márgenes. - El SERCOP…" '
                                 'SEGUNDA. - Agéguese a continuación del inciso final del artículo 71 de la Ley Orgánica del Sistema Nacional de Contratación Pública el siguiente inciso: "…"'), {'LOSNCP': '35, 35.1, 71'})

    def test_cada_articulo_con_su_pagina(self):
        r = reformas.detectar(['Agréguese al artículo 35 de la Ley Orgánica del Sistema Nacional de Contratación Pública un inciso.', 'Deróguese el artículo 71 de la Ley Orgánica del Sistema Nacional de Contratación Pública.'])[0]
        self.assertEqual([r['detalle'][a][0] for a in ('35', '71')], [1, 2])
        self.assertTrue(r['detalle']['71'][1].startswith('Deróguese el artículo 71'))

    def test_en_bloque(self):
        self.assertEqual(self.ve('En el Código Orgánico Integral Penal, efectúense las siguientes reformas: 1. Sustitúyase el artículo 140 por el siguiente: "…". 2. Derógase el artículo 141. '
                                 'En la Ley de Compañías, realícense las siguientes reformas: 1. Sustitúyase el artículo 9 por otro.'), {'COIP': '140, 141'})

    def test_reformese_en_lo_siguiente(self):
        self.assertEqual(self.ve('PRIMERA. - Refórmese en el Código Orgánico General de Procesos lo siguiente: Uno. - Sustitúyase en el artículo 319 el texto: "x" por "y". '
                                 'SEGUNDA. - Refórmese en la Ley de Régimen Tributario Interno lo siguiente: Uno. - Elimínese el punto y coma del numeral 11 del artículo 55.'), {'COGEP': '319', 'LRTI': '55'})

    def test_otras_redacciones(self):
        self.assertEqual(self.ve('TERCERA. - En el Código Orgánico de Organización Territorial, Autonomía y Descentralización, incorpórese la siguiente disposición general: "x"'), {'COOTAD': ''})
        self.assertEqual(self.ve('y su normativa técnica.” A LA LEY ORGÁNICA DE TRANSPORTE TERRESTRE, TRÁNSITO Y SEGURIDAD VIAL Artículo 12.- Realícense las siguientes reformas: 1. Sustitúyase el artículo 64 por otro.'), {'LOTTTSV': '64'})
        self.assertEqual(self.ve('x ' * 2000 + 'Capítulo II DE LAS REFORMAS AL CÓDIGO ORGÁNICO INTEGRAL PENAL Artículo 7.- Agréguese como último párrafo del artículo 565 el siguiente texto: "x"'), {'COIP': '565'})

    def test_cortes(self):
        self.assertEqual(self.ve('x', 'Se declara la inconstitucionalidad aditiva del segundo inciso del artículo 46.1 del Código del Trabajo'), {'CT': '46.1'})
        self.assertEqual(self.ve('RESUELVE: Declarar como precedente el punto de derecho: la regla 1 del artículo 216 del Código del Trabajo señala que', '16-2025 Se declara como precedente jurisprudencial obligatorio, el punto de derecho'), {'CT': '216'})

    def test_considerando_de_decreto_y_de_precedente(self):
        self.assertEqual(self.ve('Que la Disposición General Quinta de la Ley Orgánica Reformatoria a la Ley Orgánica del Servicio Público y al Código del Trabajo señala: "El Presidente podrá"; Decreta: Artículo 1.- Suspender la jornada.'), {})
        self.assertEqual(self.ve('Se declara como precedente; Que, el artículo 65 del Código Orgánico Administrativo define la competencia;', 'Se declara como precedente jurisprudencial obligatorio, el punto de derecho'), {})

    def test_titulo_que_el_escaneo_desordena(self):
        self.assertEqual(self.ve('CONSIDERANDO: Que el artículo 1 dice algo; expide la ley reformatoria a la ley orgánica de transporte artículo 1. inciso: terrestre. Artículo 4.- Sustitúyase el artículo 27 por el siguiente: "x"',
                                 'LEY ORGÁNICA REFORMATORIA A LA LEY ORGÁNICA DE TRANSPORTE TERRESTRE, TRÁNSITO Y SEGURIDAD VIAL'), {'LOTTTSV': '27'})

    def test_considerando_y_ley_interpretativa(self):
        self.assertEqual(self.ve('Que el último inciso del artículo 45 del Código Orgánico Administrativo establece que: "el presidente puede crear, reformar o suprimir órganos"; '
                                 'Deróguese la disposición única de la Ley de Incentivos e Interpretativa del artículo 547 del Código Orgánico de Organización Territorial, Autonomía y Descentralización.'), {})

    def test_solo_el_sumario(self):
        self.assertEqual(self.ve('x', '295 Se reforma el Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública'), {'RGLOSNCP': ''})
        self.assertEqual(self.ve('x', '530 Se expide el Reglamento para la aplicación de la Ley de Régimen Tributario Interno'), {'RALRTI': ''})
        self.assertEqual(self.ve('x', 'SB-1 Se reforma el Reglamento de la jurisdicción coactiva de la SB, según el Código Orgánico Administrativo'), {})

    def test_citar_no_es_reformar(self):
        self.assertEqual(self.ve('Considerando: Que, de conformidad con el artículo 71 de la Ley Orgánica del Sistema Nacional de Contratación Pública, la entidad podrá contratar; '
                                 'Resuelve: Artículo 1.- Contratar conforme lo previsto en el artículo 50 de la Ley Orgánica del Sistema Nacional de Contratación Pública.'), {})

    def test_reglamento_no_es_ley(self):
        m = conocidas.menciones(lector.normal('Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública y la Ley Orgánica del Servicio Público de Energía Eléctrica'))
        self.assertEqual([x[2] for x in m], ['RGLOSNCP'])


class Canal(unittest.TestCase):
    def test_interes(self):
        self.assertEqual(registro.interes('', 'LEY ORGÁNICA REFORMATORIA AL CÓDIGO TRIBUTARIO'), 2)
        self.assertEqual(registro.interes('', '295 Se reforma el Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública'), 2)
        self.assertEqual(registro.interes('', 'MDG-1 Se aprueba la reforma al estatuto de la Iglesia Evangélica de Cotopaxi'), 0)
        self.assertEqual(registro.interes('', 'FUNCIÓN EJECUTIVA\nDECRETOS:\n57 Se expide el Reglamento General a la Ley Orgánica de Integridad Pública'), 2)
        self.assertEqual(registro.interes('', 'ACUERDO: Se expide el REGLAMENTO DE\nCARRERA PROFESIONAL DE LA POLICÍA NACIONAL'), 2)
        self.assertEqual(registro.interes('', 'ARCH-1 Se fijan los precios del combustible'), 1)

    def test_leer_canal(self):
        x = ('<rss xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><item><title>Quinto Suplemento No.427</title><link>https://x/</link>'
             '<pubDate>Sat, 12 Dec 2026 02:22:30 +0000</pubDate><category>Suplemento</category><guid>https://x/?p=319313</guid>'
             '<content:encoded><![CDATA[<p>DECRETOS:<br>545 Se reforma el<br>Reglamento\x02……..</p>]]></content:encoded></item></channel></rss>')
        e = registro.leer_canal(x)[0]
        self.assertEqual((e['id'], e['numero'], e['fecha']), (319313, 427, '2026-12-11'))
        self.assertEqual(e['sumario'], 'DECRETOS:\n545 Se reforma el Reglamento')


class Alcance(unittest.TestCase):
    def test_no_declara_revisado_lo_que_el_sitio_no_entrego(self):
        uno = {'id': 9, 'titulo': 'R.O. 9', 'numero': 9, 'categoria': '', 'fecha': '2025-02-24', 'enlace': '', 'sumario': 'x'}
        paginas = iter([[uno], []])
        for nombre, valor in [('_pedir', lambda *a, **k: b''), ('leer_canal', lambda x: next(paginas)), ('DESDE', '2024-01-01')]:
            self.addCleanup(setattr, registro, nombre, getattr(registro, nombre))
            setattr(registro, nombre, valor)
        with tempfile.TemporaryDirectory() as t:
            registro.sumarios(lambda x: None, db=Path(t, 'p.db'))
            with base.abrir(Path(t, 'p.db')) as con:
                self.assertEqual(base.ajuste(con, 'ro_desde'), '2025-02-25')


class Busqueda(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.leyes, self.db = Path(self.t.name, 'LEYES'), Path(self.t.name, 'p.db')
        (self.leyes / 'leyes antiguas').mkdir(parents=True)
        cab = 'Normativa: Vigente\nÚltima Reforma: Suplemento del Registro Oficial 140, {}\nLEY ORGÁNICA DEL SISTEMA NACIONAL DE CONTRATACIÓN PÚBLICA\n'
        arts = '\n'.join(f'Art. {n}.- {e}.- Texto sobre {c}.' for n, (e, c) in enumerate([('Ámbito', 'entidades'), ('Ínfima cuantía', 'compras pequeñas'), ('Vehículos', 'el mantenimiento'), ('Garantías', 'anticipos'), ('Final', 'cierre')], 1))
        pdf(self.leyes / 'ley.pdf', [cab.format('7-X-2025') + arts])
        pdf(self.leyes / 'ley copia.pdf', [cab.format('7-X-2024') + arts])
        pdf(self.leyes / 'leyes antiguas' / 'ley (vigente hasta 2024-01-01).pdf', [cab.format('1-I-2020') + arts])
        self.antes = {f: f.read_bytes() for f in self.leyes.rglob('*.pdf')}
        base.indexar(leyes=self.leyes, db=self.db)

    def busca(self, q, **k):
        return base.buscar(q, db=self.db, **k)

    def test_por_numero_y_palabra(self):
        self.assertEqual([f['num'] for f in self.busca('losncp art. 2')['filas']], ['2'])
        self.assertEqual(self.busca('infima cuantia')['filas'][0]['epigrafe'], 'Ínfima cuantía')
        self.assertEqual(self.busca('vehiculo')['filas'][0]['num'], '3')
        self.assertEqual(self.busca('mantenimientos')['total'], 1)
        for raro in ('"', "'; DROP TABLE doc;--", '* OR (', 'NEAR/2', '', '   '):
            self.busca(raro)

    def test_una_sola_copia_y_antiguas(self):
        f = self.busca('garantias')['filas']
        self.assertEqual([(x['reforma'], x['vigente']) for x in f], [('2025-10-07', 1)])
        self.assertEqual([x['vigente'] for x in self.busca('garantias', antiguas=True)['filas']], [1, 0])

    def test_aviso_de_reforma(self):
        with base.abrir(self.db) as con:
            con.execute("INSERT INTO edicion(id,titulo,fecha) VALUES(1,'R.O. 425','2026-12-09'),(2,'R.O. 100','2025-01-01')")
            con.execute("INSERT INTO reforma(edicion,sigla,articulos,pagina,extracto) VALUES(1,'LOSNCP','3, 35.1',53,'x'),(2,'LOSNCP','4',1,'x')")
        self.assertEqual([self.busca(f'LOSNCP {n}')['filas'][0]['aviso'] for n in (3, 4)], [True, False])
        self.assertEqual(self.busca('LOSNCP 35.1')['reformas'][0]['edicion'], 1)
        a = base.articulo(self.busca('LOSNCP 3')['filas'][0]['id'], db=self.db)
        self.assertEqual([(r['edicion'], r['toca']) for r in a['reformas']], [(1, True)])

    def test_cambios_en_la_carpeta(self):
        self.assertEqual(base.indexar(leyes=self.leyes, db=self.db)['nuevas'], [])
        (self.leyes / 'ley.pdf').unlink()
        (self.leyes / 'malo.pdf').write_bytes(b'no es un pdf')
        c = base.indexar(leyes=self.leyes, db=self.db)
        self.assertEqual((c['quitadas'], c['errores']), (['ley.pdf'], ['malo.pdf']))
        self.assertEqual(self.busca('garantias')['filas'][0]['reforma'], '2024-10-07')

    def test_no_modifica_las_leyes(self):
        self.assertEqual({f: f.read_bytes() for f in self.leyes.rglob('*.pdf')}, self.antes)


class EnLinea(unittest.TestCase):
    """Sitios del Estado simulados: {dirección: contenido}."""

    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.leyes, self.db = Path(self.t.name, 'LEYES'), Path(self.t.name, 'p.db')
        self.leyes.mkdir()
        base.indexar(leyes=self.leyes, db=self.db)  # el programa siempre lee LEYES primero
        self.pedidos, self.sitio = [], {}
        arts = '\n'.join(f'Art. {n}.- Tema {n}.- Texto sobre garantías y contratos del artículo {n}, escrito con palabras suficientes para la prueba.' for n in range(1, 8))
        cab = 'TÍTULO: {}\nTIPO NORMA: Ley\nESTADO: Reformado\nÚLTIMA REFORMA: {}\n'
        ley = 'LEY ORGÁNICA DEL SISTEMA NACIONAL DE CONTRATACIÓN PÚBLICA'
        self.copias = []
        for nombre, subida, texto in [('LOSNCP vieja', '2026-11-08', cab.format(ley, '2023-05-16')), ('LOSNCP', '2026-09-08', cab.format(ley, '2025-10-07')),
                                      ('LOSNCP mal rotulada', '2026-12-01', cab.format('REGLAMENTO GENERAL A LA ' + ley, '2026-07-30')), ('LOSNCP sin fecha', '2026-12-02', ley + '\n')]:
            f = Path(self.t.name, 'x.pdf')
            pdf(f, [texto + arts])
            url = f"https://www.seps.gob.ec/{nombre.replace(' ', '-')}.pdf"
            self.sitio[url] = f.read_bytes()
            self.copias.append({'url': url, 'fuente': 'SEPS', 'titulo': nombre, 'subida': subida})
        for nombre, valor in [('pedir', self.pedir), ('consultar', lambda *a, **k: (self.copias, [])), ('POR_SITIO', 9)]:
            self.addCleanup(setattr, enlinea, nombre, getattr(enlinea, nombre))
            setattr(enlinea, nombre, valor)

    def pedir(self, url, **_):
        self.pedidos.append(url)
        if url not in self.sitio:
            raise enlinea.NoExiste('404')
        return self.sitio[url]

    def copia(self):
        return next(x for x in enlinea.leyes(self.db)['leyes'] if x['sigla'] == 'LOSNCP')['copia']

    def test_elige_por_contenido_y_no_por_fecha_de_subida(self):
        enlinea.actualizar(siglas=['LOSNCP'], db=self.db)
        self.assertEqual(self.copia()['reforma'], '2025-10-07')
        self.assertEqual(list(self.leyes.iterdir()), [])  # buscar no guarda nada en LEYES
        self.assertEqual([f['origen'] for f in base.buscar('garantias', origen='linea', db=self.db)['filas']], ['linea'] * 7)
        self.assertEqual(base.buscar('garantias', db=self.db)['total'], 0)
        self.assertEqual(base.buscar('3', origen='linea', ley='LOSNCP', db=self.db)['filas'][0]['num'], '3')
        self.pedidos.clear()
        enlinea.actualizar(siglas=['LOSNCP'], db=self.db)
        self.assertEqual(self.pedidos, [])  # lo ya leído no se baja otra vez

    def test_si_la_retiran_usa_la_siguiente(self):
        enlinea.actualizar(siglas=['LOSNCP'], db=self.db)
        del self.sitio[self.copia()['ruta']]
        with base.abrir(self.db) as con:  # el sitio la retiró y se dejó de publicar
            con.execute("UPDATE copia SET directa=directa || '?otra' WHERE reforma=(SELECT max(reforma) FROM copia WHERE error IS NULL)")
        enlinea.actualizar(siglas=['LOSNCP'], db=self.db)
        self.assertEqual(self.copia()['reforma'], '2023-05-16')

    def test_verificacion(self):
        def estado(reforma='2025-10-07', **ajustes):
            with base.abrir(self.db) as con:
                for k, v in ajustes.items():
                    base.ajuste(con, k, v)
                return base.verificar(con, 'LOSNCP', reforma)['estado']
        hoy = base.datetime.datetime.now()
        self.assertEqual(estado(), 'sin comprobar')
        with base.abrir(self.db) as con:
            con.execute("INSERT INTO edicion(id,titulo,fecha,leida) VALUES(1,'R.O. 425','2026-12-09',1)")
        self.assertEqual(estado(ro_desde='2025-07-01', ro_revisado=hoy.isoformat()), 'al dia')
        self.assertEqual(estado('2025-01-01'), 'sin comprobar')  # anterior a lo revisado
        self.assertEqual(estado(None), 'sin comprobar')
        self.assertEqual(estado(ro_revisado=(hoy - base.datetime.timedelta(days=3)).isoformat()), 'sin comprobar')
        base_ = dict(ro_revisado=hoy.isoformat())
        with base.abrir(self.db) as con:
            con.execute("INSERT INTO edicion(id,titulo,fecha,leida) VALUES(2,'R.O. 426','2026-12-10',0)")
        self.assertEqual(estado(**base_), 'sin comprobar')  # falta leer un PDF
        with base.abrir(self.db) as con:
            con.execute('UPDATE edicion SET leida=1')
            con.execute("INSERT INTO copia(url,sigla,reforma) VALUES('x','LOSNCP','2026-01-01')")
        self.assertEqual(estado(), 'atrasada')  # otra copia declara una reforma más nueva
        with base.abrir(self.db) as con:
            con.execute('DELETE FROM copia')
            con.execute("INSERT INTO reforma(edicion,sigla,articulos,pagina,extracto) VALUES(1,'LOSNCP','71',54,'x')")
        self.assertEqual(estado(), 'atrasada')

    def test_nombres_y_direcciones(self):
        for nombre, sigla in [('LEY-ORGANICA-DE-SERVICIO-PUBLICO-LOSEP.pdf', 'LOSEP'), ('REGLAMENTO-LOSNCP.pdf', 'RGLOSNCP'), ('COA.pdf', 'COA'), ('Proyecto-Ley-COOTAD.pdf', None), ('Acta-31.pdf', None)]:
            self.assertEqual(enlinea.sigla_de(enlinea.nombre_de(nombre)), sigla, nombre)
        for url, vale in [('https://isspol.org.ec/a.pdf', True), ('https://www.isspol.org.ec/a.pdf', True), ('http://www.seps.gob.ec/a.pdf', False), ('https://otra.com/a.pdf', False),
                          ('https://seps.gob.ec.otra.com/a.pdf', False), ('https://seps.gob.ec@otra.com/a.pdf', False), ('file:///C:/a.pdf', False)]:
            self.assertEqual(enlinea.permitida(url), vale, url)


class Entorno(unittest.TestCase):
    def test_datos_configurable(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            raiz = Path(__file__).resolve().parents[1]
            r = subprocess.run([sys.executable, '-X', 'utf8', '-c', 'from nucleo import base; print(base.DATOS)'], cwd=raiz, env={**os.environ, 'LEYES_DATOS': d}, capture_output=True, text=True, encoding='utf8')
            self.assertEqual(Path(r.stdout.strip()), Path(d))

    def test_sin_carpeta_leyes(self):
        with tempfile.TemporaryDirectory() as d:
            r = base.indexar(leyes=Path(d, 'no-existe'), db=Path(d, 'x.db'))
            self.assertEqual(r, {'nuevas': [], 'quitadas': [], 'errores': []})

    def test_ocr_linux(self):
        from nucleo import ocr
        with tempfile.TemporaryDirectory() as d:
            archivo = Path(d, 'a.pdf')
            pdf(archivo, ['uno', 'dos'])
            pedidos = []

            def falso(orden, **k):
                pedidos.append(orden)
                return mock.Mock(returncode=0, stdout='texto leído'.encode())
            with mock.patch.object(ocr.sys, 'platform', 'linux'), mock.patch.object(ocr.subprocess, 'run', falso):
                r = ocr.leer_paginas(archivo, [0, 1], Path(d, 'c.json'))
                ocr.leer_paginas(archivo, [0, 1], Path(d, 'c.json'))
            self.assertEqual(r, {0: 'texto leído', 1: 'texto leído'})
            self.assertEqual(len(pedidos), 2)
            self.assertEqual(pedidos[0][0], 'tesseract')
            self.assertEqual(pedidos[0][pedidos[0].index('-l') + 1], 'spa')


if __name__ == '__main__':
    unittest.main()
