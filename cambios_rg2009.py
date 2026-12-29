"""Reglamento General de la LOSNCP de 2009 (Decreto 1700, R.O. 588-S, 12/05/2009), con sus reformas hasta que lo reemplazó el Decreto 458.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import cambios_losncp as l
import consolidar as c
from cambios_losncp import cita

NOMBRE = 'Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública (2009)'
CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
c.DOCS.update({
    '588-S': ('2009-05-12', 'Decreto Ejecutivo 1700, Suplemento del R.O. 588', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzQwOGI2NGYtZDE0Yy00ZDU5LTgzNTUtYjZiNTIxZTc2YTJlLnBkZiJ9'),
    '648-S': ('2009-08-04', 'Decreto Ejecutivo 1869, Suplemento del R.O. 648', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTUyZjkxOWEtMTkwOS00Mjg0LTk5MTktZTZhNjZkM2RkM2JiLnBkZiJ9'),
    '51': ('2009-10-21', 'Decreto Ejecutivo 94, R.O. 51', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiM2ZmZjFlYzItNjZiZS00MDc1LWI5YTktZjczYzg1MzM0NzQ0LnBkZiJ9'),
    '71-S': ('2009-11-20', 'Decreto Ejecutivo 143, Suplemento del R.O. 71', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmQ1YzA5NDctYjk2OS00M2NiLWJhYzQtMjAzMmFhYTMwNmFmLnBkZiJ9'),
    '230': ('2010-07-07', 'Decreto Ejecutivo 401, R.O. 230', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTYwYWJjMjUtODMyNC00OTQ3LWJkOGUtNWQ5ZDE0Y2Y4ZTBiLnBkZiJ9'),
    '469': ('2011-06-14', 'Decreto Ejecutivo 791, R.O. 469', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjE3MmE3YmQtOGEwMy00OWZjLWFiYWQtZjEwMDBmZjY0M2JmLnBkZiJ9'),
    '512': ('2011-08-15', 'Decreto Ejecutivo 841, R.O. 512', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTViYmY0YWQtNWE4ZC00ZTk2LTgxZDctYzhjOGQ2OTIzMjEyLnBkZiJ9'),
    '916': ('2013-03-20', 'Decreto Ejecutivo 1449, R.O. 916', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTFhZjQyMGItN2Q3Ni00NjM4LTg5ZWMtODRiNTRkMWEwYzM2LnBkZiJ9'),
    '134-3S': ('2013-11-29', 'Decreto Ejecutivo 153, Tercer Suplemento del R.O. 134', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzNhZTI0YWUtMzQzNS00MjhmLWFjYmUtODIwMTNmODNiZjg1LnBkZiJ9'),
    '422-3S': ('2015-01-22', 'Decreto Ejecutivo 540, Tercer Suplemento del R.O. 422', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDk4MzdjZDEtMzM4MS00Zjc2LWIyNzItNDQwNWY5NWVmZWU2LnBkZiJ9'),
    '521': ('2015-06-12', 'Decreto Ejecutivo 687, R.O. 521', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmNhOWNmYTYtOGI2Yi00OTgwLWJjZDAtMGU1NTFlZmE2YzhhLnBkZiJ9'),
    '791': ('2016-07-06', 'Decreto Ejecutivo 1071, R.O. 791', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTY4YTc1ZDctYjg2Ny00OWZhLWE3YmEtNzE4ZTU0MWY2MzMwLnBkZiJ9'),
    '876': ('2016-11-08', 'Decreto Ejecutivo 1203, R.O. 876', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODE4Yzc5NjktM2JmOC00MzhkLWI0MGItMDQyYjgzYmU3MzA3LnBkZiJ9'),
    '354-S': ('2018-10-24', 'Decreto Ejecutivo 540, Suplemento del R.O. 354', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGY1OGU5MjUtNjY0OC00NjIyLWI2NDQtYTVmOWEwZjQ0YmFlLnBkZiJ9'),
    '208-2S': ('2020-05-21', 'Decreto Ejecutivo 1033, Segundo Suplemento del R.O. 208', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMWEzNTU0NzEtZjBkYi00NjM5LWEwM2UtZTM2NTMwMGJjMjk0LnBkZiJ9'),
    '260-S': ('2020-08-04', 'Decreto Ejecutivo 1113, Suplemento del R.O. 260', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiZDBhZjMzODgtOTI4Ni00OWZjLWIwMTktNTU5ZGNkZWE0YjJlLnBkZiJ9'),
    '422-4S': ('2021-03-31', 'Decreto Ejecutivo 1276, Cuarto Suplemento del R.O. 422', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjkwMWM4M2ItNDI2NS00MTkwLWI3ZDQtOGI0YjhlMDY5ZjQ0LnBkZiJ9'),
    '516-4S': ('2021-08-16', 'Decreto Ejecutivo 155, Cuarto Suplemento del R.O. 516', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTM4NDY2MWQtZWJmYi00OTBhLThmNGEtYTEyMmI2MmQ4ODQ1LnBkZiJ9'),
    '610-3S': ('2022-01-04', 'Decreto Ejecutivo 303, Tercer Suplemento del R.O. 610', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTkxNTgyODktYTA5ZC00ZmZlLWE0NjctNGY0N2M5MDZkM2UwLnBkZiJ9'),
    '630-4S': ('2022-02-01', 'Decreto Ejecutivo 337, Cuarto Suplemento del R.O. 630', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzM0N2M3YjUtMWE0Yy00NzdkLWExYjgtNzAwY2VmNDUyZWYwLnBkZiJ9'),
})


def original():
    """El reglamento de 2009: páginas 3 a 31 de la publicación."""
    from nucleo import lector
    paginas = [h if 3 <= n <= 31 else [] for n, h in enumerate(c.hojas('588-S'), 1)]
    for h in paginas:  # "Artículo" quedó en una línea y su número en la siguiente
        for i in range(len(h) - 1, 0, -1):
            if h[i - 1].strip() == 'Artículo' and re.match(r'\d+\.-', h[i].strip()):
                h[i - 1:i + 1] = [f'Artículo {h[i].strip()}']
    return [{**t, 'texto': c.ordenar(t['texto'])} for t in lector.trozos(paginas)]


_TITULO = re.compile(r'\s*\n?(?:T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N|A(?:PARTADO|partado)|AC[ÁA]PITE) (?:[IVXL]+|\d)\b(?:(?!www)[^.;:a-z]|www\.compraspublicas\.gov\.ec|Apartado|Las\s+entidades\s+contratantes\s+como\s+arrenda\w+|Subasta Inversa Institucional|Proveedor único para fármacos|Adquisición a través de organismos o convenios internacionales e importación directa)*$')


def limpio(t):
    """Sin los títulos de la sección siguiente, que quedan pegados al final de un artículo."""
    while True:
        n = _TITULO.sub('', t).rstrip()
        if n == t:
            return t
        t = n


def _una_vez(t, a, b):
    if t.count(a) != 1:
        raise ValueError(f'«{a}» aparece {t.count(a)} veces')
    return t.replace(a, b)


class Reglamento(l.Ley):
    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = 'RGLOSNCP-2009', NOMBRE, '2009-05-12', ['588-S'], []
        for t in original():
            if t['num']:
                self._nueva(t['num'], f"Art. {t['num']}", limpio(t['texto']), '588-S', t['pagina'], t['ubicacion'])
            elif re.search(r'\bPRIMERA\.-', t['texto']):
                clase = 'general' if 'generales' in t['etiqueta'] else 'transitoria'
                texto = re.split(r'\nDEROGATORIAS\.-', t['texto'])[0]
                for x in re.split(r'\s*\n?(?=\b(?:' + '|'.join(l.ORDINALES) + r')\.-)', texto)[1:]:
                    if not x.strip():
                        continue
                    nombre = x.split('.')[0]
                    self._nueva('', f"Disposición {clase} {l.ACENTOS.get(nombre, nombre.capitalize())}", x.strip(), '588-S', t['pagina'], f'Disposiciones {clase}es' if clase == 'general' else 'Disposiciones transitorias')

    def pone(self, num, clave, empieza, termina, **k):
        """El artículo se sustituye completo, o entra nuevo si `tras` dice después de cuál va."""
        tras, ubicacion = k.pop('tras', None), k.pop('ubicacion', None)
        pagina, t = cita(clave, empieza, termina, **k)
        t = re.sub(r'^(?:Art[íi]culo|Art)\.?\s*\d[\d.]*\s*\.?\s*[-–]*\s*', f'Artículo {num}.- ', limpio(t), count=1)
        if tras:
            return self._nueva(num, f'Art. {num}', t, clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)
        return self.poner(num, clave, pagina, t)

    def nombres(self, clave, pagina):
        """Transitoria Tercera de la ley de 2013: en leyes y reglamentos, el Instituto pasa a ser el Servicio, y sus siglas, SERCOP."""
        for p in self.partes:
            viejo = p['versiones'][-1]['texto']
            nuevo = re.sub(r'\bInstituto Nacional de Contratación Pública\b', 'Servicio Nacional de Contratación Pública', viejo)
            nuevo = re.sub(r'\b(?:INCOP|INCP)\b', 'SERCOP', nuevo)
            if nuevo != viejo:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)


def _hasta_2011(n):
    pagina, t = cita('648-S', '"Artículo... En las', 'Artículo 2.-')
    n._nueva('', 'Art. innumerado después del 93', t, '648-S', pagina, n.parte('93')['ubicacion'], '93')
    n.disposicion('Sexta', '648-S', 'SEXTA.- La amortización', 'Suplemento --')
    n.disposicion('Séptima', '51', 'SEPTIMA.- Se entenderá', 'Artículo Final', clase='transitoria')
    n.pone('45', '71-S', 'Art. 45.- Calificación', 'Art. 47.- Casos')
    n.pone('47', '71-S', 'Art. 47.- Casos', 'Art. 48.- Adjudicación')
    n.pone('48', '71-S', 'Art. 48.- Adjudicación', 'Artículo Final')
    pagina, t = cita('230', 'así como aquellos contemplados', 'Artículo 2.-')
    n.cambiar('73', '230', pagina, 'y los demás contemplados en sus respectivos Planes Anuales de Contrataciones.', t)
    n.parrafo('80', '230', -1, 'En los casos en que el proceso', 'Artículo 3.-', 'despues')
    n.inciso('80', '230', pagina, '1. Certificado de buenas prácticas', '')
    n.inciso('80', '230', pagina, '3. Certificación de fijación', '')
    n.disposicion('Sexta', '469', 'El anticipo entregado con ocasión', 'Artículo final')
    n.poner('Disposición general Sexta', '469', cita('469', 'El anticipo entregado con ocasión', 'Artículo final')[0], 'SEXTA.- ' + n.texto('Disposición general Sexta').rstrip('.') + '.')


def _decreto_841(n):
    n.parrafo('13', '512', -1, 'En general, cualquier otro documento', 'Artículo 2.-', 'despues')
    n.pone('16', '512', '...Art. 16.- Micro', 'Artículo 3.-')
    pagina, t = cita('512', 'que se reconocen a las firmas consultoras', 'Artículo 4.-')
    n.cambiar('34', '512', pagina, 'que se reconocen a los consultores', t.strip(' ”.'))
    n.parrafo('40', '512', 1, 'Si en un término máximo de hasta cinco días', 'Artículo 5.-')
    n.pone('59', '512', 'Art. 59.- Obras', 'Artículo 6.-')
    n.parrafo('68', '512', -1, 'Dentro de las contrataciones de régimen especial', 'Artículo 7.-', 'despues')
    n.parrafo('98', '512', '2.1 ', '2.1. Las empresas públicas', '“3. Entre sí')
    n.parrafo('98', '512', '3. ', '3. Entre sí, las empresas públicas', 'Artículo 8.-')
    n.parrafo('103', '512', '1. ', '1. Las empresas públicas o las empresas cuyo capital suscrito pertenezca, por lo menos en el', 'Artículo 9.-')
    n.parrafo('104', '512', 1, 'Para el efecto, la máxima autoridad', 'Artículo 10.-')
    n.parrafo('106', '512', 0, 'Artículo 106.- Procedimiento', 'Artículo 11.-')
    n.cambiar('107', '512', 4, 'en los artículos 96 y siguientes', 'en los artículos 98 y siguientes')
    n.parrafo('123', '512', 0, 'Sin perjuicio de lo dispuesto', 'DISPOSICIÓN TRANSITORIA', 'despues')


def _hasta_2018(n):
    n.pone('63', '916', 'Art. 63.- Avalúo', 'Artículo 2.-')
    x = n.texto('89').split('\n')
    i = x.index('Para el propósito señalado, se observará el siguiente procedimiento:')
    pagina, t = cita('916', 'En el caso de contratación directa se observará', 'El presente Decreto Ejecutivo')
    n.poner('89', '916', pagina, '\n'.join(x[:i]) + '\n' + t, True)
    n.nombres('100-2S', 23)
    for tras, etiqueta, a, b in (('146', 'Art. innumerado primero después del 146', 'Artículo innumerado PRIMERO', 'Artículo innmuerado SEGUNDO'),
                                 ('Art. innumerado primero después del 146', 'Art. innumerado segundo después del 146', 'Artículo innmuerado SEGUNDO', 'DISPOSICIONES TRANSITORIAS')):
        pagina, t = cita('134-3S', a, b)
        n._nueva('', etiqueta, limpio(t).replace('SEGUNDO:\n', 'SEGUNDO: '), '134-3S', pagina, n.parte('146')['ubicacion'], tras)
    n.pone('74', '422-3S', 'Artículo 74.- Provisión', 'Artículo 2.-')
    pagina = cita('422-3S', 'En el Artículo 80', None)[0]
    n.inciso('80', '422-3S', pagina, 'Requisitos Sanitarios.-', '')
    n.inciso('80', '422-3S', pagina, '2. Certificado sanitario', '')
    n._nueva('', 'Apartado V de la Sección II', AVISO_687, '521', 1, n.parte('85')['ubicacion'], '85')
    pagina, t = cita('791', '; siempre que estén habilitados', 'ARTICULO FINAL')
    n.lineas('104', '791', pagina, 0, n.texto('104').split('\n')[0].rstrip('.') + t)
    pagina, t = cita('876', ', excepto para el caso', 'Artículo Final')
    n.lineas('34', '876', pagina, -1, n.texto('34').split('\n')[-1].rstrip('.') + t)
    n.lineas('112', '354-S', 2, -1, (c.FUENTES / 'transcripcion-354-S.txt').read_text('utf8').split(']]\n')[1].strip(), 'despues')


AVISO_687 = ('El Decreto Ejecutivo 687 agregó aquí el Apartado V, «Adquisición de medicamentos de consulta externa a través de farmacias calificadas por la Autoridad Sanitaria Nacional». '
             'El archivo del Registro Oficial 521 en línea trae solo 2 de sus 48 páginas y ese texto no está en ellas, por eso no se muestra.')
FARMACOS = [str(x) for x in range(72, 86)]
SIN_303 = ('El Decreto Ejecutivo 303 derogó el Decreto Ejecutivo 1033, que había puesto el texto de esta sección (fármacos y bienes estratégicos en salud). '
           'El texto siguiente se publicó el 1 de febrero de 2022, con el Decreto Ejecutivo 337.')


def _transcrito(clave):
    """[(página, número, texto)] de un decreto publicado como imagen, que se transcribió a la vista, página por página."""
    hojas = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{clave}.txt').read_text('utf8'))
    for pagina, texto in zip(hojas[1::2], hojas[2::2]):
        for t in re.split(r'\n(?=Artículo \d)', texto.strip()):
            yield int(pagina), re.match(r'Artículo ([\d.]+)\.-', t)[1], t


def _hasta_2022(n):
    tras = '85'
    for pagina, num, t in _transcrito('208-2S'):
        if num in FARMACOS:
            n.poner(num, '208-2S', pagina, t)
        else:
            n._nueva(num, f'Art. {num}', t, '208-2S', pagina, n.parte('85')['ubicacion'], tras)
            tras = num
    n.deroga('Apartado V de la Sección II', '208-2S', 7, 'El Decreto Ejecutivo 1033 sustituyó toda la Sección II y este apartado dejó de constar.')
    pagina, t = cita('260-S', 'SÉPTIMA.- La máxima autoridad del SERCOP', 'DISPOSICIÓN DEROGATORIA', desde=30)
    for a, b in (('públicos. a efectos', 'públicos, a efectos'), ('eI puntual', 'el puntual'), ('referida Ley,', 'referida Ley.')):  # lectura óptica
        t = _una_vez(t, a, b)
    n._nueva('', 'Disposición general Séptima', t, '260-S', pagina, 'Disposiciones generales', 'Disposición general Sexta')
    for pagina, num, t in _transcrito('422-4S'):
        n.poner(num, '422-4S', pagina, t)
    tras = '27'
    for pagina, num, t in _transcrito('516-4S'):
        if num == '107':
            n.poner(num, '516-4S', pagina, t)
        else:
            n._nueva(num, f'Art. {num}', t, '516-4S', pagina, 'SECCIÓN IV INFORME DE PERTINENCIA PARA LA CONTRATACIÓN PÚBLICA', tras)
            tras = num
    for num in [*FARMACOS, *(f'85.{i}' for i in range(1, 9))]:
        n.deroga(num, '610-3S', 11, SIN_303)
    for num in FARMACOS[:-1]:
        n.pone(num, '630-4S', f'Art. {num}.- ', {'81': 'APARTADO II', '82': 'APARTADO III', '83': 'ACÁPITE II', '84': 'ACÁPITE III'}.get(num, f'Art. {int(num) + 1}.- '), desde=18, hasta=24)
        n.parte(num)['derogado'] = False
    for tras, num, fin in (('84', '84.1', 'Art. 84.2'), ('84.1', '84.2', 'Art. 84.5'), ('84.2', '84.5', 'DISPOSICIONES GENERALES')):
        n.pone(num, '630-4S', f'Art. {num}.- ', fin, tras=tras, desde=18, hasta=24)


def rg2009():
    n = Reglamento()
    _hasta_2011(n)
    _decreto_841(n)
    _hasta_2018(n)
    _hasta_2022(n)
    return n
