"""Vigilancia del Registro Oficial y envío a la app. No usa internet."""
import datetime
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import novedades
from nucleo import archivo, base, enlinea, reformas, registro


class Caso(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        p = mock.patch.object(base, 'DATOS', Path(self.t.name))
        p.start()
        self.addCleanup(self.t.cleanup)
        self.addCleanup(p.stop)

    def edicion(self, n, fecha, sigla=None, articulos=''):
        with base.abrir() as con:
            con.execute('INSERT INTO edicion(id,titulo,numero,categoria,fecha,enlace,sumario,pdf,interesa,leida) VALUES(?,?,?,?,?,?,?,?,1,1)', (n, f'Suplemento {n}', n, '', fecha, 'https://ro/x', 'Se reforma algo', 'https://ro/x.pdf'))
            con.execute('INSERT INTO indice_ro(rowid,titulo,sumario) VALUES(?,?,?)', (n, f'Suplemento {n}', 'x'))
            if sigla:
                con.execute("INSERT INTO reforma(edicion,sigla,articulos,pagina,extracto,detalle) VALUES(?,?,?,3,'cambia','{}')", (n, sigla, articulos))

    def revisado(self, horas=0):
        with base.abrir() as con:
            base.ajuste(con, 'ro_desde', '2025-02-25')
            base.ajuste(con, 'ro_revisado', (datetime.datetime.now() - datetime.timedelta(hours=horas)).isoformat())


class Vigilancia(Caso):
    def test_un_enlace_roto_no_detiene_lo_demas(self):
        for n, f in ((1, '2026-12-01'), (2, '2026-12-02')):
            self.edicion(n, f)
        with base.abrir() as con:
            con.execute("UPDATE edicion SET leida=0, pdf='https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/' || id")

        def pedir(url, *a, **k):
            if url.endswith('/2'):
                raise registro.NoExiste('404')
            return b'%PDF-1'
        with mock.patch.object(registro, '_pedir', pedir), mock.patch.object(registro.lector, 'paginas', return_value=(['texto'], 0)):
            self.assertEqual(registro.leer_ediciones(lambda t: None), (2, 1))
        with base.abrir() as con:
            self.assertEqual([tuple(r) for r in con.execute('SELECT id, leida, pdf IS NULL FROM edicion ORDER BY id')], [(1, 1, 0), (2, 0, 1)])

    def test_no_sigue_redirecciones_ajenas(self):
        self.assertTrue(registro.permitida('https://www.registroficial.gob.ec/feed/'))
        for u in ('http://www.registroficial.gob.ec/', 'https://malo.test/', 'https://registroficial.gob.ec.malo.test/', 'file:///etc/passwd', 'http://169.254.169.254/'):
            self.assertFalse(registro.permitida(u), u)
            with self.assertRaises(OSError):
                registro._Solo().redirect_request(mock.Mock(), None, 302, '', {}, u)
            with self.assertRaises(OSError):
                enlinea._Solo().redirect_request(mock.Mock(), None, 302, '', {}, u)

    def test_se_leen_las_resoluciones_del_sercop(self):
        s = 'SERVICIO NACIONAL DE CONTRATACIÓN PÚBLICA:\nR.E-SERCOP-2026-0007 Se amplía el término y se emiten lineamientos para la presentación de la declaración'
        self.assertEqual(registro.interes('Quinto Suplemento No. 417', s), 2)

    def test_detecta_una_ampliacion(self):
        t = ('Artículo 3.- Ampliación del término.- Se dispone la ampliación del término previsto en el segundo inciso del numeral 7 del artículo 10 de la Resolución Nro. R.E-SERCOP-\n2026-0006, en treinta (30) días término')
        self.assertEqual([(r['sigla'], r['articulos']) for r in reformas.detectar([t])], [('SERCOP-2026-0006', '10')])

    def test_sin_internet_o_canal_vacio_no_cuenta_como_revision(self):
        self.revisado(120)
        with base.abrir() as con:
            antes = base.ajuste(con, 'ro_revisado')
        for falla in ({'side_effect': registro.SinConexion('x')}, {'return_value': b''}):
            with mock.patch.object(registro, '_pedir', **falla), mock.patch.object(registro, 'leer_canal', return_value=[]), mock.patch.object(enlinea, 'actualizar'):
                self.assertTrue(novedades.revisar())
            with base.abrir() as con:
                self.assertEqual(base.ajuste(con, 'ro_revisado'), antes)

    def test_no_se_pierde_una_edicion_publicada_tarde(self):
        def ed(n, fecha):
            return {'id': n, 'titulo': f'Suplemento {n}', 'numero': n, 'categoria': '', 'fecha': fecha, 'enlace': 'https://ro/x', 'sumario': 'Ordenanza municipal'}
        paginas = {1: [ed(10, '2026-12-20'), ed(9, '2026-12-19')], 2: [ed(8, '2026-12-15'), ed(7, '2026-12-14')], 3: [ed(6, '2026-10-02'), ed(5, '2026-10-01')], 4: []}

        def correr():
            with mock.patch.object(registro, '_pedir', side_effect=lambda url, *a, **k: url), mock.patch.object(registro, 'leer_canal', side_effect=lambda u: paginas[int(u.split('=')[1]) if '=' in u else 1]), mock.patch.object(enlinea, 'actualizar'):
                self.assertEqual(novedades.revisar(True), [])
            with base.abrir() as con:
                return {r[0] for r in con.execute('SELECT id FROM edicion')}
        correr()
        paginas[1] = [ed(12, '2026-12-22'), ed(3, '2026-12-21')]  # el 3 es un número bajo publicado después
        paginas[2] = [ed(11, '2026-12-20'), ed(10, '2026-12-20'), ed(9, '2026-12-19')]
        paginas[3], paginas[4], paginas[5] = [ed(8, '2026-12-15'), ed(7, '2026-12-14')], [ed(13, '2026-10-03'), ed(6, '2026-10-02'), ed(5, '2026-10-01')], []
        self.assertTrue({12, 3, 11} <= correr())
        with base.abrir() as con:  # la semanal llega más atrás
            base.ajuste(con, 'ro_repaso', '2026-01-01')
        self.assertIn(13, correr())

    def test_lo_que_rige_despues_no_sale_como_vigente(self):
        f = {'ro': 'x', 'nombre': 'Decreto 557', 'url': 'https://ro/x', 'pagina': 3}
        n = {'sigla': 'DE 308', 'articulos': [{'num': '4', 'etiqueta': 'Art. 4', 'epigrafe': '', 'ubicacion': '', 'derogado': False, 'versiones': [
            {'desde': '2026-06-01', 'texto': 'Art. 4.- Hoy.', 'fuente': f}, {'desde': '2027-01-01', 'publicado': '2026-12-15', 'texto': 'Art. 4.- Mañana.', 'fuente': f}]}]}
        antes, despues = (novedades.partes_de(n, dia)[0] for dia in ('2026-12-31', '2027-01-01'))
        self.assertEqual(('Art. 4.- Hoy.', 1), (antes['texto'], len(antes['versiones'])))
        self.assertIn('01/01/2027', antes['nota']['texto'])
        self.assertEqual(('Art. 4.- Mañana.', 2, None), (despues['texto'], len(despues['versiones']), despues['nota']))

    def test_la_tarea_de_cada_dos_horas_no_se_salta_vueltas(self):
        # La marca se guarda al terminar, así que en la vuelta siguiente han pasado algo menos de 2 horas.
        with base.abrir() as con:
            base.ajuste(con, 'ro_revisado', (datetime.datetime.now() - datetime.timedelta(minutes=110)).isoformat())
        with mock.patch.object(registro, 'actualizar') as ro, mock.patch.object(enlinea, 'actualizar'):
            novedades.revisar()
        ro.assert_called_once()

    def test_interrupcion_no_duplica(self):
        lote = [{'id': n, 'titulo': f'Suplemento {n}', 'numero': n, 'categoria': '', 'fecha': '2026-12-0' + str(n), 'enlace': 'https://ro/x', 'sumario': 'Ordenanza municipal'} for n in (3, 2, 1)]
        with mock.patch.object(registro, '_pedir', return_value=b''), mock.patch.object(enlinea, 'actualizar'):
            with mock.patch.object(registro, 'leer_canal', side_effect=[lote, OSError('corte')]):
                self.assertTrue(novedades.revisar())
            with mock.patch.object(registro, 'leer_canal', side_effect=[lote, []]):
                self.assertEqual(novedades.revisar(), [])
        with base.abrir() as con:
            self.assertEqual(con.execute('SELECT count(*) FROM edicion').fetchone()[0], 3)


class Nube:
    """Recuerda lo enviado, como la app."""

    def __init__(self):
        self.leyes, self.ediciones, self.pedidos = {}, {}, []

    def pedir(self, d=None):
        if d is None:
            return {'leyes': dict(self.leyes), 'ediciones': {str(k): v for k, v in self.ediciones.items()}}
        self.pedidos.append(d)
        if d['accion'] == 'norma':
            self.leyes[d['sigla']] = d['huella']
        if d['accion'] == 'ediciones':
            self.ediciones.update({e['id']: e['huella'] for e in d['filas']})
        return {'escritas': 3 * len(d['filas'])} if d['accion'] == 'ediciones' else {}


class Envio(Caso):
    def test_envia_solo_lo_que_cambia_y_los_estados_al_final(self):
        self.edicion(1, '2026-12-01', 'COIP', '140')
        with self.assertRaises(RuntimeError):
            novedades.enviar(Nube())
        self.revisado()
        n = Nube()
        r = novedades.enviar(n)
        self.assertEqual((len(r['normas']), r['ediciones']), (len(novedades.leer_normas()), 1))
        self.assertEqual(n.pedidos[-1]['accion'], 'estados')
        self.assertEqual(novedades.enviar(n), {'normas': [], 'ediciones': 0})
        self.edicion(2, '2026-12-02')
        self.assertEqual(novedades.enviar(n)['ediciones'], 1)

    def test_respeta_el_cupo_diario_y_sigue_despues(self):
        for i in range(1, 6):
            self.edicion(i, f'2026-12-0{i}')
        self.revisado()
        n = Nube()
        with mock.patch.object(novedades, 'LOTE', 2), mock.patch.object(archivo, 'CUPO_NOVEDADES', 10):
            self.assertEqual(novedades.enviar(n)['ediciones'], 4)
            self.assertEqual(n.pedidos[-1]['accion'], 'estados')  # el estado de las leyes se envía igual
        self.assertEqual(novedades.enviar(n)['ediciones'], 1)

    def test_lo_derogado_espera_si_el_cupo_esta_casi_lleno(self):
        self.edicion(1, '2026-12-01')
        self.revisado()
        n, viejas = Nube(), {s for s, x in novedades.leer_normas().items() if novedades._derogada(x)}
        self.assertIn('RGLOSNCP-2009', viejas)
        with mock.patch.object(novedades, 'CUPO_DEROGADAS', 0):
            r = novedades.enviar(n)
        self.assertIn('RGLOSNCP', r['normas'])
        self.assertFalse(viejas & set(r['normas']))
        e = n.pedidos[-1]
        self.assertFalse(viejas & {x['sigla'] for x in e['leyes']})
        self.assertEqual({}, e['familias'])
        self.assertEqual(viejas, set(novedades.enviar(n)['normas']))
        self.assertEqual(4, len(n.pedidos[-1]["familias"]["RGLOSNCP"]))

    def test_en_pausa_no_sube_nada(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(novedades, 'NUBE', Path(d)), mock.patch.object(novedades, 'revisar', return_value=[]), \
                mock.patch.object(novedades, 'App') as app, mock.patch.object(archivo, 'catalogar', return_value=False), mock.patch.object(archivo, 'enviar') as sube:
            Path(d, 'EN_PAUSA').touch()
            novedades.main([])
            novedades.main(['archivo', '1'])
            app.assert_not_called()
            sube.assert_not_called()

    def test_nada_de_plataformas_juridicas(self):
        with base.abrir() as con:  # una copia ajena en la base de esta PC no debe salir
            d = {'nombre': 'x', 'sigla': 'COIP', 'tipo': 'ley', 'hasta': None, 'publicacion': '', 'reforma': '2026-10-02', 'reforma_txt': '', 'paginas': 1, 'ocr': 0,
                 'trozos': [{'etiqueta': 'Art. 1', 'num': '1', 'epigrafe': '', 'ubicacion': '', 'texto': 'texto de una copia ajena, descargado de LEXIS', 'pagina': 1}]}
            base.guardar(con, d, ruta='https://x.gob.ec/coip.pdf', huella='x', vigente=1, origen='linea', fuente='x')
        self.edicion(1, '2026-12-01', 'COIP', '140')
        self.edicion(2, '2026-12-02')
        with base.abrir() as con:  # tampoco si la marca viene en el propio Registro Oficial
            con.execute("UPDATE edicion SET sumario='Contrato con LEXIS S.A.', enlace='https://vip.fielweb.com/x' WHERE id=1")
            con.execute("UPDATE edicion SET sumario='Alexis Mera, secretario' WHERE id=2")
            con.execute("UPDATE reforma SET extracto='según Ediciones Legales', detalle=?", (json.dumps({'140': [3, 'ver Fiel Web']}),))
        self.revisado()
        n = Nube()
        novedades.enviar(n)
        self.assertIn('Alexis Mera', json.dumps(n.pedidos, ensure_ascii=False))
        self.assertEqual(len(n.ediciones), 2)
        todo = json.dumps(n.pedidos, ensure_ascii=False)
        self.assertIsNone(novedades.AJENO.search(todo))
        self.assertNotIn('copia ajena', todo)
        self.assertNotIn('x.gob.ec', todo)

    def test_se_niega_si_una_norma_trae_marcas(self):
        n = novedades.leer_normas()['SERCOP-2026-0006']
        n['articulos'][0]['versiones'][0]['texto'] += ' https://edicioneslegales.com.ec/ Pág. 1'
        with self.assertRaises(ValueError):
            novedades.partes_de(n)

    def test_estados(self):
        n = {**novedades.leer_normas()['NCI'], 'estado': 'aprobada'}

        def ver(norma, sigla='NCI'):
            with base.abrir() as con:
                return novedades.estado(con, sigla, norma)
        self.edicion(1, '2026-12-01')
        self.assertEqual(ver(n)['estado'], 'Sin verificar')
        self.revisado()
        self.assertEqual(ver(n)['estado'], 'Vigente')
        self.assertEqual(ver({**n, 'estado': 'borrador'})['estado'], 'Sin reformas detectadas')
        self.edicion(2, '2026-12-05', 'NCI', '401-05')
        self.assertEqual((ver(n)['estado'], ver(n)['reformas'][0]['titulo']), ('Posible reforma, en revisión', 'Suplemento 2'))
        self.edicion(3, '2025-06-05', 'COIP', '140')
        self.assertEqual((ver(None, 'COIP')['estado'], len(ver(None, 'COIP')['reformas'])), ('Solo avisos', 1))

    def test_una_norma_reemplazada_dice_cuando_rigio(self):
        n = {'sigla': 'RGLOSNCP-2009', 'nombre': 'R', 'estado': 'borrador', 'ultima_reforma': '2022-02-01', 'rigio': {'desde': '2009-05-12', 'hasta': '2022-08-20', 'sigue': 'RGLOSNCP', 'por': 'el Decreto 458'}}
        self.revisado()
        with base.abrir() as con:
            e = novedades.estado(con, 'RGLOSNCP-2009', n)
        self.assertEqual('Derogada', e['estado'])
        self.assertIn('Rigió del 12/05/2009 al 19/08/2022. La reemplazó el Decreto 458', e['detalle'])
        f = novedades.familias({'RGLOSNCP-2009': n, 'RGLOSNCP': {'sigla': 'RGLOSNCP'}})
        self.assertEqual([('RGLOSNCP-2009', '2022-08-20'), ('RGLOSNCP', None)], [(x['sigla'], x['hasta']) for x in f['RGLOSNCP']])
        self.assertEqual({}, novedades.familias({'RGLOSNCP-2009': n}))  # sin la que sigue, no se enlaza

    def test_una_norma_cotejada_con_otra_copia(self):
        n = {'sigla': 'CRE', 'nombre': 'C', 'estado': 'borrador', 'ultima_reforma': '2020-01-01', 'cotejada': '2099-01-01'}
        self.edicion(1, '2026-12-01')
        self.revisado()
        with base.abrir() as con:
            self.assertEqual('Sin verificar', novedades.estado(con, 'CRE', {**n, 'cotejada': ''})['estado'])
            e = novedades.estado(con, 'CRE', n)
        self.assertEqual('Sin reformas detectadas', e['estado'], e)
        self.assertIn('Lo anterior se cotejó con otra copia, del 01/01/2099', e['detalle'])
        self.edicion(2, '2026-12-05', 'CRE', '140')
        with base.abrir() as con:
            self.assertEqual('Posible reforma, en revisión', novedades.estado(con, 'CRE', n)['estado'])

    def test_constituciones_que_rigieron_varias_veces(self):
        n = {'sigla': 'CRE-1906', 'nombre': 'x', 'estado': 'borrador', 'ultima_reforma': '1906-12-23', 'fuentes': [], 'articulos': []}
        e = novedades.estado(None, 'CRE-1906', n)
        self.assertEqual('Derogada', e['estado'])
        self.assertIn('Rigió del ', e['detalle'])
        self.assertEqual(3, e['detalle'].count(' al '), e['detalle'])
        self.assertTrue(all(r['extracto'] for r in e['reformas']))  # las dos dicen que no están en el texto
        tramos = novedades._vigencia()['tramos']
        siglas = {t['sigla'] for t in tramos} - {None}
        f = novedades.familias({s: {**n, 'sigla': s} for s in siglas})['CRE']
        regia = lambda d: next(t['sigla'] for t in f if t['desde'] <= d and (not t['hasta'] or d < t['hasta']))
        self.assertEqual(['CRE-1946', 'CRE-1906', 'CRE-1945', 'CRE-1979', 'CRE-1998', 'CRE', None], [regia(d) for d in ('1950-12-31', '1940-01-01', '1975-06-01', '1990-01-01', '2008-10-19', '2008-10-20', '1964-01-01')])
        self.assertEqual([t['hasta'] for t in f[:-1]], [t['desde'] for t in f[1:]])
        self.assertEqual({}, novedades.familias({'CRE': n}))

    def test_solo_habla_por_https(self):
        for u in ('http://malo.test', 'http://localhost.malo.test', 'ftp://x'):
            with self.assertRaises(ValueError):
                novedades.App(u, 'x')
        novedades.App('http://localhost:8787', 'x')
        novedades.App('https://leyes.test', 'x')

    def test_la_clave_no_sigue_redirecciones(self):
        import http.server
        import threading
        vistos = []

        class M(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                vistos.append((self.path, self.headers.get('Authorization')))
                self.send_response(302 if self.path == '/api/carga' else 200)
                self.send_header('Location', '/otro')
                self.send_header('Content-Length', '0')
                self.end_headers()

            def log_message(self, *a):
                pass
        s = http.server.HTTPServer(('127.0.0.1', 0), M)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        with self.assertRaises(RuntimeError):
            novedades.App(f'http://127.0.0.1:{s.server_address[1]}', 'clave').pedir()
        self.assertEqual(len(vistos), 1)

    def test_una_sola_a_la_vez(self):
        with novedades.turno():
            with self.assertRaises(RuntimeError), novedades.turno():
                pass
        with novedades.turno():
            pass

    def test_la_hora_viaja_en_utc(self):
        self.edicion(1, '2026-12-01')
        self.revisado()
        r = datetime.datetime.fromisoformat(novedades.leyes_de(novedades.leer_normas())['revisado'])
        self.assertLess(abs((datetime.datetime.now(datetime.timezone.utc) - r).total_seconds()), 90)


if __name__ == '__main__':
    unittest.main()
