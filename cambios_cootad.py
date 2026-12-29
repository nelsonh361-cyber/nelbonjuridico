"""Código Orgánico de Organización Territorial, Autonomía y Descentralización (R.O. 303-S, 19/10/2010), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Las piezas para leer órdenes de reforma son las de `cambios_lotttsv.py`.
"""
import re
from functools import lru_cache

import pymupdf

import cambios_losncp as l
import cambios_lotttsv as t
import consolidar as c
from nucleo import lector

NOMBRE = 'Código Orgánico de Organización Territorial, Autonomía y Descentralización'
O = 'ro2010-303-S'

_CABEZA = re.compile(r'(?=.{0,130}$).{0,40}(?:Suplemento\b.{0,8}[-–].{0,6}Registro +Ofi ?cial|Registro +Ofi ?cial\b.{0,14}[-–].{0,20}Suplemento|Suplemento +N\S* ?\d+$|Registro +Ofi ?cial +N\S* ?\d+ *(?:[-–]|$)|Edici[óo]n \w+ .{0,10}[-–] ?Registro)', re.I)
_DIA = r'(?:Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo),? \d+ de [a-z]+ de \d{4}'
_FECHA = re.compile(rf' ?\d+ ?[–-] ?{_DIA}$|(?:^| ){_DIA} ?[–-] ?\d+$')
_ITEM = re.compile(r'["“]?(?:[a-zñ]{1,2}|\d{1,2}|[ivx]+)(?:\)|\.-?|\.\))\s|[-•*–]\s')


def archivo(clave):
    return next(x for x in (c.FUENTES / f'{clave}.pdf', c.FUENTES / f'ro-{clave}.pdf') if x.is_file())


def _filas(pagina):
    """Columnas de la página: [[(arriba, izquierda, alto, texto)]], uniendo lo que está a la misma altura."""
    ancho, alto = pagina.rect.width, pagina.rect.height
    trozos = []
    for b in pagina.get_text('dict', flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)['blocks']:
        for x in b.get('lines', []):
            texto = ''.join(s['text'] for s in x['spans']).translate(lector.LIGADURAS)
            if texto.strip():
                trozos.append((*x['bbox'], texto.strip()))
    trozos = [x for x in trozos if not (x[1] < alto * 0.11 and (_CABEZA.match(x[4]) or re.fullmatch(r'[\d\s–-]+|(?:\d+ ?[–-] ?)?\w+,? \d+ de \w+ (?:de|del) \d{4}(?: ?[–-] ?\d+)?', x[4])) or x[1] > alto * 0.93 and re.fullmatch(r'[\d\s–-]+', x[4]))]
    medio = ancho / 2
    dos = sum(x[2] < medio + 12 for x in trozos) and sum(x[0] > medio - 12 for x in trozos) > 0.25 * len(trozos) and sum(x[0] < medio - 40 and x[2] > medio + 40 for x in trozos) < 0.2 * len(trozos)
    izquierda = [x for x in trozos if x[2] < medio + 14]
    columnas = [izquierda, [x for x in trozos if x not in izquierda]] if dos else [trozos]
    sale = []
    for col in columnas:
        filas = []
        for x in sorted(col, key=lambda x: (x[1] + x[3]) / 2):
            y = (x[1] + x[3]) / 2
            if filas and abs(filas[-1][0] - y) < 4:
                filas[-1][1].append(x)
            else:
                filas.append((y, [x]))
        sale.append([(y, min(x[0] for x in f), max(x[3] - x[1] for x in f), re.sub(r'(?<=[a-záéíóúñ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], re.sub(r'\s+', ' ', ' '.join(x[4] for x in sorted(f, key=lambda x: x[0])))).strip()) for y, f in filas])
    return sale


def _pega(a, b):
    if re.search(r'[a-záéíóúñ]-$', a) and re.match(r'[a-záéíóúñ]', b) or re.search(r'\b[A-ZÁÉÍÓÚÑ]{2,}-$', a) and re.match(r'[A-ZÁÉÍÓÚÑ]{3}', b):
        return a[:-1] + b
    return f'{a} {b}'


@lru_cache(None)
def renglones(clave):
    """[(página, párrafo)] leídos por su posición; las páginas escaneadas salen de su transcripción corregida contra la imagen."""
    escritas = {}
    for ley in ('cootad', 'lotttsv'):
        f = c.FUENTES / f'transcripcion-{ley}-{clave}.txt'
        if f.is_file():
            for m in re.finditer(r'\[\[p(\d+)\]\]\n(.*?)(?=\n\[\[p|\Z)', f.read_text('utf8'), re.S):
                escritas.setdefault(int(m[1]), [x for x in m[2].split('\n') if x.strip()])
    sale = []
    with pymupdf.open(archivo(clave)) as doc:
        for n, pagina in enumerate(doc, 1):
            if n in escritas:
                sale += [(n, x) for x in escritas[n]]
                continue
            for col in _filas(pagina):
                antes = None
                for y, _, alto, x in col:
                    x = _FECHA.sub('', x)
                    if not x:
                        continue
                    seguido = antes is None and sale and not re.search(r'[.:;]["”]?$|[;,] ?[ye],?$', sale[-1][1]) and not re.match(r'Art[íi]culo \d|Art\. ?\d', x)
                    junto = antes is not None and y - antes < alto * 1.55
                    if (seguido or junto) and not _ITEM.match(x) and not _nuevo(x, sale[-1][1]) or sale and re.match(r'[-–] ?[A-ZÁÉÍÓÚ]', x) and re.match(r'["“]?Art[íi.]', sale[-1][1]):
                        sale[-1] = (sale[-1][0], _pega(sale[-1][1], x))
                    else:
                        sale.append((n, x))
                    antes = y
    return sale


def _nuevo(x, previo):
    """El renglón abre un artículo o un título aunque venga pegado al anterior."""
    return bool(re.match(r'Art[íi]culo ?\d+[.-]|Art\. ?\d+ ?\.?-|DISPOSICI', x) or _TITULO.match(x))


_TITULO = re.compile(r'(T[ÍIíi][Tt][Uu][Ll][Oo]|C[Aa][Pp][ÍIíi][Tt][Uu][Ll][Oo]|S[Ee][Cc][Cc][Ii][ÓOóo][Nn]|P[Aa][Rr][ÁAáa][Gg][Rr][Aa][Ff][Oo]) (?:[IVX]+|[\wéáí]+(?: [Pp]rimera| [Ss]egunda)?)$')
_ORDINAL = re.compile(r'(?:DISPOSICIÓN TRANSITORIA )?((?:PRIMERA|SEGUNDA|TERCERA|CUARTA|QUINTA|SEXTA|S[ÉE]PTIMA|OCTAVA|NOVENA|D[ÉE]CIM[OA](?: \w+)?|VIG[ÉE]SIM[OA](?: \w+)?|TRIG[ÉE]SIM[OA](?: \w+)?|CUADRAG[ÉE]SIM[OA](?: \w+)?)) ?\.-')

def original():
    """Páginas 5 a 113 de la publicación: [(número o etiqueta, ubicación, página, texto)]. Las fórmulas y tablas de las páginas 50, 51 y 108 se transcribieron mirando la imagen."""
    lineas = renglones(O)
    a = next(i for i, (_, x) in enumerate(lineas) if x == 'TÍTULO I')
    b = next(i for i, (_, x) in enumerate(lineas) if x.startswith('Dado y suscrito en la sede'))
    titulos, partes, en_titulo, clase, sigue = {}, [], None, '', 1
    for n, x in lineas[a:b]:
        m, art, orden = _TITULO.match(x) or re.match(r'(Capítulo) IV(?= Transferencias)', x), re.match(r'Art(?:ículo|\.) ?(\d+)\b', x), _ORDINAL.match(x)
        if re.match(r'DISPOSICIONES (GENERALES|TRANSITORIAS)$|REFORMATORIAS Y DEROGATORIAS$', x):
            clase = {'GENERALES': 'general', 'TRANSITORIAS': 'transitoria', 'DEROGATORIAS': 'reformatoria y derogatoria'}[x.split()[-1]]
            titulos, en_titulo = {0: x.capitalize()}, None
        elif x.startswith('DISPOSICIÓN FINAL'):
            partes.append(['Disposición final', 'Disposición final', n, [x]])
        elif m and not clase:
            en_titulo = ('TIT', 'CAP', 'SEC', 'PAR').index(lector.sin_tildes(m[1]).upper()[:3])
            titulos = {k: v for k, v in titulos.items() if k < en_titulo} | {en_titulo: x}
        elif art and not clase and int(art[1]) == sigue:
            sigue += 1
            partes.append([art[1], ' · '.join(titulos[k] for k in sorted(titulos)), n, [x]])
            en_titulo = None
        elif orden and clase:
            partes.append([f'Disposición {clase} {t.ordinal(orden[1])}', titulos[0], n, [x]])
        elif en_titulo is not None:
            titulos[en_titulo] += f' {x}'
        else:
            partes[-1][3].append(x)
    return [(a, b, n, _forma(a, x)) for a, b, n, x in partes]


def _forma(num, lineas):
    texto = re.sub(r'(?<=\.)[”"]$', '', t.unir(lineas).strip())
    if num.isdigit():
        texto, veces = re.subn(rf'^Art(?:ículo|\.) ?{num} ?\.?-? ?', f'Art. {num}.- ', texto)
    return texto


MIOS = {
    'ro2017-852-EE': ('2017-01-24', 'Sentencia 058-16-SIN-CC, Edición Especial del R.O. 852', c.CORTE + 'MWFlZmYzYjItMDg3NS00MWY2LWE4OTAtOWFhMGI2MGM1NGE5LnBkZiJ9'),
    'ro2014-166-S': ('2014-01-21', 'Ley reformatoria al COOTAD, Suplemento del R.O. 166', c.CORTE + 'NDY1MDIyNGQtZGE5OS00ZjdkLWJiMTMtMDM2YmU2YTE3YjFjLnBkZiJ9'),
    'ro2014-180-S': ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', c.CORTE + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    'ro2014-249-S': ('2014-05-20', 'Ley de Fortalecimiento del Sector Societario y Bursátil, Suplemento del R.O. 249', c.CORTE + 'MjIyY2JkZjUtZDY3NC00MWI1LTg5OGEtMGNhNWU2M2IzYjVlLnBkZiJ9'),
    'ro2014-283-2S': ('2014-07-07', 'Ley de los Consejos Nacionales para la Igualdad, Segundo Suplemento del R.O. 283', c.CORTE + 'MmIwOGUzN2ItMzQ0MC00NzYxLWI3OWYtZDQ5YTdlZjFmODgzLnBkZiJ9'),
    'ro2015-418-3S': ('2015-01-16', 'Ley del Servicio Público de Energía Eléctrica, Tercer Suplemento del R.O. 418', c.CORTE + 'YzAzNzI5MWUtMmVkNS00NWQ5LWFiNjEtYjBjZGViYTlmODkyLnBkZiJ9'),
    'ro2015-506-S': ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', c.CORTE + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    'ro2015-520-2S': ('2015-06-11', 'Ley del Régimen Especial de Galápagos, Segundo Suplemento del R.O. 520', c.CORTE + 'OWFiZGVkNzItYWQ1Yi00ZWYxLWIyZGEtNjhhMDc4MTYxYWJiLnBkZiJ9'),
    'ro2016-711-S': ('2016-03-14', 'Ley de Tierras Rurales y Territorios Ancestrales, Suplemento del R.O. 711', c.CORTE + 'YzNkY2VjMmYtYTg1Ni00ZDU1LThjYzItMDdmNTFiOWM0YjRlLnBkZiJ9'),
    'ro2016-790-S': ('2016-07-05', 'Ley de Ordenamiento Territorial, Uso y Gestión de Suelo, Suplemento del R.O. 790', c.CORTE + 'ZjgyMWU4M2MtOWYyZC00YTc5LTlmZTgtYTUyN2JhMjZjZmM1LnBkZiJ9'),
    'ro2016-802-2S': ('2016-07-21', 'Ley para evitar la Elusión del Impuesto a la Renta sobre Herencias, Segundo Suplemento del R.O. 802', c.CORTE + 'MDAzYWM3NDctY2M5Ni00Y2IyLWEyNDktNWE5N2M0YWQzYThkLnBkZiJ9'),
    'ro2016-804-2S': ('2016-07-25', 'Ley reformatoria al COOTAD, Segundo Suplemento del R.O. 804', c.CORTE + 'MmQzMDNjMDEtNGQ5Zi00YTYwLTllYWItNjY3OTBlMGYxZmYxLnBkZiJ9'),
    '899-S': ('2016-12-09', 'Código de la Economía Social de los Conocimientos, Suplemento del R.O. 899', c.CORTE + 'NmNkYWQ4ZGQtYjRlYS00MTdlLThkMzMtZmVhMGYzYjY1NmY4LnBkZiJ9'),
    'ro2016-860-2S': ('2016-10-12', 'Ley de Incentivos Tributarios para Varios Sectores Productivos, Segundo Suplemento del R.O. 860', c.CORTE + 'YjcxMGI1NDQtZGM0MS00MGUyLTk2ZWEtZmZjN2ZlMzAyMjRkLnBkZiJ9'),
    'ro2016-913-6S': ('2016-12-30', 'Ley Orgánica de Cultura, Sexto Suplemento del R.O. 913', c.CORTE + 'MzFjNzQ3NzMtNzFiZC00MDFmLTk5OWMtN2UyM2M4MjJlOWRlLnBkZiJ9'),
    'ro2016-913-7S': ('2016-12-30', 'Ley para Evitar la Especulación sobre el Valor de las Tierras, Séptimo Suplemento del R.O. 913', c.CORTE + 'YzE4MDkyNWMtNWIzYy00NzgyLTkwMGEtYTI0MTFhNGRhNmViLnBkZiJ9'),
    '966-2S': ('2017-03-20', 'Ley para la Eficiencia en la Contratación Pública, Segundo Suplemento del R.O. 966', c.CORTE + 'MTgxNDdjZmUtNDI3Ni00MTlhLTljMzYtZjBjNjYyN2M2ZmM2LnBkZiJ9'),
    'ro2017-983-S': ('2017-04-12', 'Código Orgánico del Ambiente, Suplemento del R.O. 983', c.CORTE + 'ODk0Yjc3Y2YtZTIyMy00M2IwLTg3ODAtYTAyNWQ2YzM2NDBlLnBkZiJ9'),
    'ro2017-19-S': ('2017-06-21', 'Código de las Entidades de Seguridad Ciudadana, Suplemento del R.O. 19', c.CORTE + 'NjY4ZTBhYzYtZTg2MS00M2U1LTk0NmYtNzViY2M1MmVhY2Q2LnBkZiJ9'),
    '31-2S': ('2017-07-07', 'Código Orgánico Administrativo, Segundo Suplemento del R.O. 31', c.CORTE + 'ZTFhOGY3ZGYtZWMzMC00MTI0LWIzNDQtMzJjYTYzMzdkYjJmLnBkZiJ9'),
    '150-2S': ('2017-12-29', 'Ley para la Reactivación de la Economía, Segundo Suplemento del R.O. 150', c.CORTE + 'NzFiNTJhNDctOWRjMS00MjE2LThjZDktY2EwOWIyNDIxMWNmLnBkZiJ9'),
    'ro2018-175-S': ('2018-02-05', 'Ley para erradicar la violencia contra las mujeres, Suplemento del R.O. 175', c.CORTE + 'NWY4OGU1NWYtZGY1YS00NTcyLTgxNzUtNzIzYTVlNmJhZWUyLnBkZiJ9'),
    'ro2018-206-2S': ('2018-03-22', 'Ley derogatoria de la Ley para Evitar la Especulación sobre el Valor de las Tierras, Segundo Suplemento del R.O. 206', c.CORTE + 'NmUyOWE0MTktMDZhMy00ODYxLWIwZjUtNTc1OWVmNzhlODFhLnBkZiJ9'),
    'ro2018-245-S': ('2018-05-21', 'Ley para la Planificación Integral de la Circunscripción Territorial Especial Amazónica, Suplemento del R.O. 245', c.CORTE + 'MDlmZDU0YjgtY2RlMi00MTg0LTgyNWQtMzVhN2ZkZjgzMGIwLnBkZiJ9'),
    'ro2018-353-2S': ('2018-10-23', 'Ley para la Optimización y Eficiencia de Trámites Administrativos, Segundo Suplemento del R.O. 353', c.CORTE + 'MTczOTI0N2UtNWY2Yi00ZGYyLTk0NTAtNWQ5MThhZTk1NGY4LnBkZiJ9'),
    'ro2019-111-S': ('2019-12-31', 'Ley de Simplificación y Progresividad Tributaria, Suplemento del R.O. 111', c.CORTE + 'M2I1YWQ3ZTAtNWVjMC00OWViLTkxZWYtNWU2NTdkZGZiNWI1LnBkZiJ9'),
    'ro2020-134-S': ('2020-02-03', 'Ley reformatoria al Código de la Democracia, Suplemento del R.O. 134', 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiOWQxMTc0ZGItZmYxNi00ZjYwLWI4NDMtYzY4OTgyYmE0NzU4LnBkZiJ9'),
    'ro2020-187-S': ('2020-04-21', 'Ley para el Desarrollo de la Acuicultura y Pesca, Suplemento del R.O. 187', 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMWIwODYzODEtNDE5MC00Nzk4LWJkYmItZGM2MTM3ZTAwMjg0LnBkZiJ9'),
    'ro2020-266-S': ('2020-08-13', 'Ley contra el Consumo y Microtráfico de Drogas, Suplemento del R.O. 266', 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMWE1MTFkODItNTZkZi00NDJmLThhMTktYTI1YmUyOWQyMDlkLnBkZiJ9'),
    'ro2020-354-3S': ('2020-12-21', 'Ley de Plásticos de un Solo Uso, Tercer Suplemento del R.O. 354', 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMzExYTNkNDUtZTk1OS00N2U5LWIxOTMtMjBkYjk5MGQ5ZDg5LnBkZiJ9'),
    'ro2021-434-S': ('2021-04-19', 'Ley reformatoria de la Ley Orgánica de Educación Intercultural, Suplemento del R.O. 434', c.CORTE + 'Y2MwNzA1ZDUtZjAxMy00MDA0LWFhNjktODEyODI0NWJkOTIxLnBkZiJ9'),
    'ro2021-486-S': ('2021-07-02', 'Ley reformatoria a la Ley de Régimen Tributario Interno, Suplemento del R.O. 486', c.CORTE + 'ZWYxMDJmMmItMTA5ZS00N2I5LTliN2MtNzJjNTI1NjUwMDU0LnBkZiJ9'),
    'ro2021-561-5S': ('2021-10-19', 'Ley reformatoria a la Ley de Emprendimiento e Innovación, Quinto Suplemento del R.O. 561', c.CORTE + 'NjVlNzdhNGItMmQ2NS00MWEyLTk5NTgtZmFhNjNmMjU3NzBhLnBkZiJ9'),
    'ro2021-602-2S': ('2021-12-21', 'Ley reformatoria al Código del Ambiente y al COOTAD, Segundo Suplemento del R.O. 602', c.CORTE + 'OTRhMjI3MjUtOGRhNi00M2U0LWExNjctYTY5ZDZkNjRkMzIyLnBkZiJ9'),
    'ro2023-222-S': ('2023-01-04', 'Ley reformatoria al COOTAD, Suplemento del R.O. 222', c.CORTE + 'MDNmOTYyNTItYjQwOS00NWE3LTg3MzMtMGFmMzI2YTFkZjFhLnBkZiJ9'),
    'ro2023-309-S': ('2023-05-12', 'Ley reformatoria al COOTAD, Suplemento del R.O. 309', c.CORTE + 'MGJmMWM2MmMtNTViMy00NDA0LTk2ZWYtMjBmNDRmODA1MDU4LnBkZiJ9'),
    'ro2024-488-3S': ('2024-01-30', 'Ley para la Gestión Integral del Riesgo de Desastres, Tercer Suplemento del R.O. 488', c.CORTE + 'YjRhMDNlOWMtMzZjMy00ZTg0LTk4NDItOWMyZDdiNDZiYTUxLnBkZiJ9'),
    '525-S': ('2024-03-25', 'Ley de Actividades Turísticas, Suplemento del R.O. 525', c.CORTE + 'ZmZhZmQwMjEtYTI2NS00ZWVhLTllNDgtOWM5ZjFiNjBhZDc3LnBkZiJ9'),
    'ro2024-584-4S': ('2024-06-21', 'Ley reformatoria a la Ley de Participación Ciudadana, Cuarto Suplemento del R.O. 584', c.CORTE + 'ODdlMGRkNmItYTZhYy00MWE1LWI1NGQtYTQ3MGZjNTU1YzBmLnBkZiJ9'),
    'ro2024-689-5S': ('2024-11-22', 'Codificación de la Ley Orgánica de Educación Intercultural, Quinto Suplemento del R.O. 689', c.CORTE + 'MGUwMDA3NTEtODJhMS00ZTYzLWI3YmItYzBkZTVjYTc4NGEzLnBkZiJ9'),
    'ro2025-56-6S': ('2025-06-10', 'Ley Orgánica de Solidaridad Nacional, Sexto Suplemento del R.O. 56', c.CORTE + 'NDgxOGVjYzUtYTVjYi00Njk5LWFiZmQtODMxMTJlM2Q2Yjk0LnBkZiJ9'),
    'ro2025-64-5S': ('2025-06-20', 'Ley sobre derechos laborales de personas con discapacidad y enfermedades catastróficas, Quinto Suplemento del R.O. 64', c.CORTE + 'OWMxY2Q4ZjktYTIzOS00Nzc1LTg2YTAtNTJhN2FkMGU0NGFjLnBkZiJ9'),
    '96-EC': ('2025-10-03', 'Sentencia 51-25-IN/25, Edición Constitucional del R.O. 96', c.CORTE + 'Njk4MGI1YmMtMjM3MS00YmNlLThhZGUtZDEwZTllMzUxMzI0LnBkZiJ9'),
    'ro2026-229-6S': ('2026-02-23', 'Ley reformatoria al COOTAD para la sostenibilidad del gasto, Sexto Suplemento del R.O. 229', c.CORTE + 'ZjE2ZDc5YTQtYWRjOC00NjZjLTliMTAtMGRmZTAxZWY4MDk1LnBkZiJ9'),
    'ro2026-261-2S': ('2026-04-09', 'Ley para la vinculación del sector productivo con la educación, Segundo Suplemento del R.O. 261', c.CORTE + 'NTUzODI2MGItYzlmMy00ODI4LWFiMTItY2QyZTgxOWFlMTE1LnBkZiJ9'),
    'ro2026-305-3S': ('2026-06-15', 'Ley de Promoción, Prevención y Atención Psicosocial para Niñas, Niños y Adolescentes, Tercer Suplemento del R.O. 305', c.CORTE + 'NWQ3YTM4OTEtMTU0ZS00MzQ2LTlhZjQtOWE1MjJjYWIyYTZjLnBkZiJ9'),
    'ro2026-375-3S': ('2026-09-23', 'Ley de educación ambiental para el desarrollo sostenible, Tercer Suplemento del R.O. 375', c.CORTE + 'ZDBkYzAyYTEtODYzNS00MzYzLTk5MDItYzllNjFlYjMyMTZkLnBkZiJ9'),
    'ro2026-380-7S': ('2026-09-30', 'Ley reformatoria de la Ley de Transporte Terrestre, Séptimo Suplemento del R.O. 380', c.CORTE + 'NzExODE4Y2QtMmFlNy00NWE0LWIyZDMtNWU4ZTUwYjlhNTMxLnBkZiJ9'),
    'ro2026-382-7S': ('2026-10-02', 'Ley para la Prevención del Reclutamiento de Niñas, Niños y Adolescentes, Séptimo Suplemento del R.O. 382', c.CORTE + 'MzJlODE5YTMtYTkyNS00ZWFiLWFkODktOTFjMzQ3OWRiZWNiLnBkZiJ9'),
    '425-3S': ('2026-12-09', 'Ley reformatoria al COOTAD, Tercer Suplemento del R.O. 425', c.CORTE + 'ZDQ1OTgxMTQtOTYwOS00ZWVkLWJkOGEtODZlYmQzM2MxOGFmLnBkZiJ9'),
}
_E486 = 'ro2021-486-S'  # el catálogo le pone un día más que el impreso (viernes 2 de julio de 2021): se registra al armar, con la fecha que ya tenga
c.DOCS.update({k: v for k, v in MIOS.items() if k != _E486})
c.DOCS.update({O: ('2010-10-19', 'Código Orgánico de Organización Territorial, Suplemento del R.O. 303', c.CORTE + 'ZGI3OWJjNDUtNTMyZC00NmVlLWFjYjItMWZmZDViYTcyYWViLnBkZiJ9')})


def orden(clave, desde, hasta, **k):
    return t.Reforma(clave, desde, hasta, textos=renglones(clave), **k)


def suelta(clave, empieza, desde, hasta=None, termina=None):
    """Una orden sin número de artículo (disposición reformatoria): r[0] va desde el renglón que empieza así hasta el que empieza como `termina`."""
    r = t.Reforma.__new__(t.Reforma)
    lineas = [(n, x) for n, x in renglones(clave) if desde <= n <= (hasta or desde)]
    a = next((i for i, (_, x) in enumerate(lineas) if re.match(empieza, x)), None)
    if a is None:
        raise ValueError(f'{clave}: no se halló «{empieza}» en la página {desde}')
    b = next((i for i in range(a + 1, len(lineas)) if termina and re.match(termina, lineas[i][1])), len(lineas))
    if termina and b == len(lineas):
        raise ValueError(f'{clave}: no se halló el final «{termina}»')
    r.clave, r.ordenes = clave, {0: lineas[a:b]}
    return r


class Cootad(t.LeyRO):
    """La norma con sus reformas."""
    MIOS = MIOS
    DESDE = {'ro2014-180-S': '2014-08-10', 'ro2015-506-S': '2016-05-22', 'ro2017-19-S': '2017-12-18', 'ro2017-983-S': '2018-04-12', '31-2S': '2018-07-07'}

    def _version(self, clave, texto, pagina, manual):
        v = super()._version(clave, texto, pagina, manual)
        if clave == _E486:
            v['desde'] = MIOS[clave][0]
        return v

    def primero(self, num, r, k, empieza=None, termina=None, cuantos=1, cual=0):
        """El primer inciso, que trae el rótulo del artículo, cambia por el pasaje."""
        pagina, x = r.saca(k, empieza or r'(?m)^["“\s]*' + t.rotulo(num), termina, cual)
        self.lineas(num, r.clave, pagina, 0, self._rotula(num, x), 'cambia', cuantos)

    def cola(self, num, i, r, k, empieza=None, termina=None, une=' '):
        """El pasaje se agrega al final de un inciso."""
        pagina, x = r.saca(k, empieza, termina)
        L = self.texto(num).split('\n')
        if isinstance(i, str):
            i, = [n for n, y in enumerate(L) if y.startswith(i)]
        self.lineas(num, r.clave, pagina, i, L[i] + une + x)


def _hasta_2015(n):
    k = 'ro2014-166-S'
    r = orden(k, 2, 13, ultima=65, fin='REFORMAS AL CÓDIGO DE LA DEMOCRACIA')
    n.pasa('22', -2, r, 1)
    n.frase('26', r, 2, 'distrital correspondiente; y,', 'distrital correspondiente;')
    n.pasa('26', 'e) ', r, 2, r'“e\) Informe', r'2\. En el último')
    n.frase('26', r, 2, 'En las provincias amazónicas y fronterizas', 'En cantones amazónicos y en cantones ubicados en la franja fronteriza')
    n.pasa('26', -1, r, 2, '“Para las parroquias', modo='despues')
    n.frase('34', r, 3, 'f) Destituir', 'f) Remover')
    n.frase('47', r, 4, 'm) Destituir', 'm) Remover')
    n.frase('54', r, 5, 'fauna urbana; y,', 'fauna urbana;')
    n.pasa('54', 's) ', r, 5, r'“s\) Fomentar')
    n.pasa('57', 'n) ', r, 6, r'“n\) Remover', r'“v\) Crear')
    n.pasa('57', 'v) ', r, 6, r'“v\) Crear')
    n.frase('67', r, 7, 'l) Destituir', 'l) Remover')
    n.todo('71', r, 8)
    n.frase('87', r, 9, 'm) Decidir la destitución', 'm) Decidir la remoción')
    n.primero('93', r, 10)
    n.frase('128', r, 11, 'Art. 128.- inciso 3º.- Sistema integral y modelos de gestión.-', 'Art. 128.- Sistema integral y modelos de gestión.-')
    n.cola('139', 0, r, 12)
    n.primero('140', r, 13, cuantos=2)
    n.pasa('157', -1, r, 14, modo='despues')
    n.primero('186', r, 15)
    n.todo('198', r, 16)
    n.frase('238', r, 17, 'inciso', 'artículo')
    n.pasa('283', -1, r, 18)
    n.pasa('299', -1, r, 19, modo='despues')
    n.pasa('313', -1, r, 20, modo='despues')
    n.pasa('333', 'c) ', r, 21, r'“c\) Incumplimiento', r'2\. Sustitúyase')
    n.pasa('333', 'd) ', r, 21, r'“d\) Despilfarro')
    n.todo('336', r, 22)
    n.primero('337', r, 23)
    n.todo('357', r, 24)
    n.primero('358', r, 25)
    n.nuevo('381', '381.1', r, 26)
    n.frase('394', r, 27, 'en un término no mayor', 'en un plazo no mayor')
    n.frase('395', r, 28, 'plena competencia establecer', 'plena competencia para establecer')
    n.frase('401', r, 29, 'término probatorio por el plazo de diez días', 'término probatorio de diez días')
    n.frase('410', r, 30, ' Transcurrido este plazo, de no existir resolución alguna, se entenderá negado el recurso.', '')
    n.todo('413', r, 31)
    n.frase('413', r, 31, 'interesados.”', 'interesados.')
    n.todo('424', r, 32)
    n.frase('430', r, 33, 'lagos y lagunas,', 'lagos y lagunas, quebradas, cursos de agua, acequias y sus márgenes de protección,')
    n.todo('436', r, 34)
    n.pasa('447', 1, r, 35)
    n.todo('459', r, 36)
    n.primero('460', r, 37)
    n.primero('461', r, 38)
    n.nuevo('466', '466.1', r, 39)
    n.primero('470', r, 40)
    n.titulo('Lotes o Fajas Distritales o Cantonales', 'Lotes, Fajas y Excedentes Distritales o Cantonales')
    n.todo('481', r, 42)
    n.nuevo('481', '481.1', r, 43)
    n.cola('482', -1, r, 44)
    n.nuevo('482', '482.1', r, 45)
    n.todo('486', r, 46)
    n.todo('487', r, 47)
    n.frase('507', r, 48, 'agrícola,', 'agrícola, y/o ganadera')
    n.frase('507', r, 48, 'Cuando por incendio, terremoto', 'Cuando por terremoto')
    _507(n, r)
    n.todo('515', r, 49)
    x = n.texto('520').split('\n')
    x = [y for y in x if not re.match(r'[125]\. ', y)]
    x = [re.sub(r'^3\. (.*?);?$', r'1. \1; y,', y) if y.startswith('3. ') else re.sub(r'; y,$', '.', re.sub(r'^4\. ', '2. ', y)) if y.startswith('4. ') else y for y in x]
    n.poner('520', k, r[50][0][0], '\n'.join(x), True)
    n.pasa('526', 1, r, 51)
    n.pasa('534', 'b) ', r, 52, r'“b\) En la venta')
    n.frase('539', r, 53, 'en la jefatura provincial de tránsito correspondiente y la Comisión de Tránsito del Guayas', 'en los organismos de tránsito correspondientes')
    n.frase('544', r, 54, 'exclusivamente artistas ecuatorianos.', 'exclusivamente artistas ecuatorianos; además, en las presentaciones en vivo de artistas extranjeros.')
    n.nuevo('545', '545.1', r, 55)
    n.todo('563', r, 56)
    n.frase('567', r, 57, 'Las empresas públicas o privadas', 'Las empresas privadas')
    n.cola('577', 'c) ', r, 58)
    n.todo('595', r, 59)
    n.todo('596', r, 60)
    n.titulo('Consejos de Igualdad', 'Consejo Cantonal para la Protección de Derechos')
    n.disp('general', 'Octava', k, *r.saca(62))
    t.disposiciones(n, 'general', r, 63)
    n.disp('transitoria', 'Décima Cuarta', k, *r.saca(64))
    n.disp('transitoria', 'Trigésima Primera', k, *r.saca(65))

    r = suelta('ro2014-249-S', r'Art\. 161\.- Sustituir el artículo 551', 41, 42, r'(?:Art\. 162|SECCI|CAP|T[ÍI]TULO)')
    n.todo('551', r, 0)
    r = suelta('ro2014-283-2S', r'Octava\.- Sustitúyase en el artículo 60', 6)
    for num, veces in (('60', 1), ('90', 2)):
        x, hechas = re.subn(r'(?i)(consejos? cantonal(?:es)?) para la igualdad y equidad', r'\1 para la protección de derechos', n.texto(num))
        assert hechas == veces
        n.poner(num, r.clave, 6, x, True)
    t.exige('ro2014-180-S', 143, 'Deróguense los artículos 477 y 478 del Código Orgánico de Organización Territorial')
    n.quita(['477', '478'], 'ro2014-180-S', 143, 'el Código Orgánico Integral Penal')
    r = suelta('ro2015-418-3S', r'SEGUNDA\.- En el artículo inciso primero del artículo 479', 27, None, 'TERCERA')
    n.frase('479', r, 0, 'instalaciones de servicios públicos.', 'instalaciones de servicios públicos, a excepción del servicio de energía eléctrica.')
    r = suelta('ro2015-520-2S', r'Primera\. Al Código Orgánico de Organización Territorial', 30, None, 'Segunda')
    n.todo('196', r, 0, r'2\. Derógase')
    n.lineas('553', r.clave, 30, 'Para la declaración y pago de este impuesto por parte de los sujetos pasivos que tengan actividades permanentes en la provincia de Galápagos', '')
    n.quita([f'Disposición transitoria {x}' for x in ('Vigésima Sexta', 'Vigésima Séptima', 'Vigésima Octava', 'Vigésima Novena', 'Trigésima')], r.clave, 30, 'la Ley Orgánica de Régimen Especial de la Provincia de Galápagos')


def _507(n, r):
    """Artículo 48, numeral 3 de la reforma de 2014: cambia una frase del segundo inciso de la letra e)."""
    orden_3 = ' '.join(x for _, x in r[48] if x.startswith('3. '))
    viejo, nuevo = re.search(r'que dice “(.*?)”.*?(?:por la siguiente|por)[: ]+“(.*?)”', orden_3).groups()
    n.frase('507', r, 48, viejo.strip(' .,;'), nuevo.strip(' .,;'))


def _hasta_2016(n):
    k = 'ro2016-711-S'
    r = suelta(k, r'PRIMERA\.- El inciso primero del artículo 424', 31, None, 'SEGUNDA')
    n.primero('424', r, 0)
    r = suelta(k, r'SEGUNDA\.- En el artículo 481\.1', 31, None, 'TERCERA')
    n.pasa('481.1', 1, r, 0)
    r = suelta(k, r'TERCERA\.- En el artículo 471', 31, None, 'CUARTA')
    n.frase('471', r, 0, ' o que posean una clara vocación agrícola.', '.')
    # Código Orgánico General de Procesos: rige desde el 22 de mayo de 2016.
    n.en_todas('ro2015-506-S', 62, 'PRIMERA.- En todas las disposiciones legales o reglamentarias vigentes, sustitúyase en lo que diga:', [(r'\bCódigo de Procedimiento Civil\b', 'Código Orgánico General de Procesos')])
    k = 'ro2016-790-S'
    r = suelta(k, r'Primera\.- Refórmese el Código Orgánico de Organización Territorial', 28, 29, 'Segunda')
    n.frase('6', r, 0, 'conforme la ley;', 'conforme la ley, salvo disposición expresa en contrario;')
    n.frase('41', r, 0, 'en el área rural de la provincia;', 'en el área rural de la provincia, respetando el lote mínimo y demás normativa urbanística del Gobierno Autónomo Descentralizado municipal o metropolitano;')
    n.frase('304', r, 0, 'b) Participar en la formulación, ejecución, seguimiento y evaluación de los planes de desarrollo y de ordenamiento territorial;', 'b) Participar en la formulación, ejecución, seguimiento y evaluación de los planes de desarrollo y de ordenamiento territorial y demás instrumentos de planeamiento del suelo y su gestión;')
    n.todo('424', r, 0, r'5\. Sustituir el inciso')
    pagina, x = r.saca(0, r'“El Gobierno Autónomo Descentralizado municipal o metropolitano, en cualquier división', r'6\. Al final')
    n.lineas('470', k, pagina, 0, f'Art. 470.- {x}')
    x = n.texto('557')
    n.poner('557', k, 29, f"{x.rstrip('.')} y concesión onerosa de derechos.", True)
    x, hechas = re.subn(r'[;,] debido a los costos ocasionados a la Municipalidad por la construcción de equipamiento de obras de infraestructura para atender servicios básicos del asentamiento humano', '', n.texto('596'))
    assert hechas == 1
    n.poner('596', k, 29, x, True)
    t.exige(k, 32, 'Primera.- Deróguense los artículos 295, 296, 297, 298, 299, 466, 467, 468 y 469 del Código Orgánico de Organización Territorial')
    n.quita(['295', '296', '297', '298', '299', '466', '467', '468', '469'], k, 32, 'la Ley Orgánica de Ordenamiento Territorial, Uso y Gestión de Suelo')
    k = 'ro2016-802-2S'
    t.exige(k, 10, '1. Deróguese el literal a) del artículo 177.')
    n.lineas('177', k, 10, 'a) El impuesto a la renta', '')
    n.lineas('178', k, 10, 1, '')
    n.cambiar('Disposición transitoria Décima Sexta', k, 10, 'por los impuestos a la renta sobre herencias, legados y donaciones; a la propiedad', 'por los impuestos; a la propiedad')
    k = 'ro2016-804-2S'
    r = suelta(k, r'UNO\. Sustituir el literal g\)', 2, 3, 'DISPOSICI')
    n.pasa('55', 'g) ', r, 0, r'“g\) Planificar', r'DOS\. Sustituir', cierre='')
    n.todo('138', r, 0, r'TRES\. Al final')
    n.cola('219', -1, r, 0, '“Cuando los recursos', r'CUATRO\. Sustituir')
    n.disp('transitoria', 'Tercera', k, *r.saca(0, r'“Tercera\.- Conclusión'))
    k = '899-S'
    t.exige(k, 108, '4.1.- Deróguese el literal f) del artículo 32.')
    n.lineas('32', k, 108, 'f) Determinar las políticas', '')
    n.anotar('42', k, 108, 'El Código Orgánico de la Economía Social de los Conocimientos (disposición reformatoria cuarta, 4.2) mandó agregar aquí, «a continuación del literal m)», que este artículo no tiene, este otro: «n) Determinar las políticas de investigación e innovación del conocimiento, desarrollo y transferencia de tecnologías necesarias para el desarrollo provincial, en el marco de la planificación nacional.»')
    k = 'ro2016-913-6S'
    r = suelta(k, r'TERCERA\. En el Código Orgánico de Ordenamiento', 33)
    n.pasa('144', -1, r, 0, '“Los Gobiernos Autónomos Descentralizados y de Régimen', r'2\. Agréguese')
    n.nuevo('545.1', '545.2', r, 0)
    k = 'ro2016-913-7S'
    r = orden(k, 3, 6, ultima=6, fin='DISPOSICIONES TRANSITORIAS')
    n.cola('197', -1, r, 1)
    n.todo('526', r, 2)
    n.nuevo('526', '526.1', r, 3)
    n.nuevos('561', PLUSVALIA, r, 4, ubicacion=n.parte('561')['ubicacion'].rsplit(' · ', 1)[0] + ' · Sección Décimo Segunda Impuesto sobre el Valor Especulativo del Suelo en la Transferencia de Bienes Inmuebles')
    n.retocar('561.7', r'\(1 \+ i ?\)n', '(1 + i)ⁿ')
    n.retocar('561.13', r'Desde Hasta Tarifa(?s:.*)$', """Desde | Hasta | Tarifa (%)
0 | Veinticuatro (24) salarios básicos unificados para los trabajadores en general. | 0%
Más de veinticuatro (24) salarios básicos unificados para los trabajadores en general. | En adelante | 75%""")
    n.disp('general', 'Décima Séptima', k, *r.saca(5, None, r'(?m)^Artículo 6\.'))


PLUSVALIA = [f'561.{i}' for i in range(1, 19)]


def _de_2017_y_2018(n):
    k = 'ro2017-852-EE'
    suelta(k, r'2\. Declarar la inconstitucionalidad del segundo inciso del artículo 179', 208)
    n.lineas('179', k, 208, 1, '')
    k = '966-2S'
    r = orden(k, 8, 8, primera=15, ultima=19)
    n.pasa('447', -2, r, 15, cuantos=2)
    n.quita(['448', '449', '450', '451', '453', '454', '455', '459', '487'], k, 8, 'la Ley Orgánica para la Eficiencia en la Contratación Pública')
    n.pasa('488', -1, r, 17)
    n.pasa('495', -1, r, 18, modo='despues')
    n.frase('569', r, 19, 'inmuebles urbanas por la construcción de cualquier obra pública.', 'inmuebles por la construcción de cualquier obra pública municipal o metropolitana.')
    # Código de las Entidades de Seguridad Ciudadana: rige desde el 18 de diciembre de 2017.
    k = 'ro2017-19-S'
    r = suelta(k, 'DISPOSICIÓN REFORMATORIA QUINTA', 62, None, 'DISPOSICIÓN REFORMATORIA SEXTA')
    n.pasa('60', 's) ', r, 0, r'“s\) Organización', 'En el Capítulo VII')
    n.frase('597', r, 0, 'Objeto de la policía municipal y metropolitana', 'Objeto de los Agentes de Control Metropolitano o Municipal')
    n.frase('597', r, 0, 'de la policía metropolitana o municipal', 'de los Agentes de Control Metropolitano o Municipal')
    n.titulo('Sección Primera Policías Metropolitanas y Municipales', 'Sección Primera Agentes de Control Metropolitano o Municipal')
    n.pasa('193', -1, suelta('150-2S', r'Artículo 16\.-', 61), 0, 'Los gobiernos autónomos descentralizados parroquiales rurales que', modo='despues')
    n.pasa('333', -1, suelta('ro2018-175-S', 'DÉCIMA PRIMERA', 28), 0, r'“h\) Por el', modo='despues')
    _plusvalia_derogada(n)
    # Código Orgánico del Ambiente: rige desde el 12 de abril de 2018 (disposición final única, página 64).
    k = 'ro2017-983-S'
    pagina, x = suelta(k, r'CUARTA\.- En el Código Orgánico de Organización', 64, None, 'QUINTA|DISPOSICI').saca(0, '“Crear las condiciones')
    n.lineas('54', k, pagina, 'r) ', f"r) {x.rstrip('.')};")
    n.pasa('498', 1, suelta('ro2018-245-S', 'SEGUNDA', 20), 0, modo='despues')
    # Código Orgánico Administrativo: rige desde el 7 de julio de 2018.
    k = '31-2S'
    suelta(k, r'SÉPTIMA\.- Deróganse los artículos 350 a 353 y el Capítulo Siete del Título Ocho', 50)
    n.quita(['350', '351', '352', '353', *(p['num'] for p in n.partes if p['ubicacion'].startswith('TÍTULO VIII ') and ' · Capítulo VII ' in p['ubicacion'] and not p['derogado'])], k, 50, 'el Código Orgánico Administrativo')
    n.primero('324', suelta('ro2018-353-2S', 'Segunda', 14), 0)


def _plusvalia_derogada(n):
    """Ley de marzo de 2018, artículo 1: «Deróguese la Ley Orgánica para Evitar la Especulación sobre el Valor de las Tierras…». Lo que esa ley creó aquí
    cae con ella, y los dos artículos que había tocado vuelven a decir lo de antes."""
    k = 'ro2018-206-2S'
    suelta(k, r'Articulo 1\.- Deróguese la Ley Orgánica para Evitar la', 3)
    por = 'la Ley que derogó en 2018 la Ley Orgánica para Evitar la Especulación sobre el Valor de las Tierras y Fijación de Tributos, que lo había creado'
    n.quita(['526.1', *PLUSVALIA, 'Disposición general Décima Séptima'], k, 3, por)
    for num in ('197', '526'):
        n.poner(num, k, 3, n.parte(num)['versiones'][-2]['texto'], True)
        n.anotar(num, k, 3, 'La Ley Orgánica para Evitar la Especulación sobre el Valor de las Tierras (Séptimo Suplemento del R.O. 913, 30/12/2016) había cambiado este artículo. Esa ley se derogó completa el 22 de marzo de 2018: aquí se muestra el texto anterior a ella.')


def _hasta_2021(n):
    INTERPRETA = 'La Ley de Simplificación y Progresividad Tributaria (artículo 60) interpretó que el domicilio de las personas jurídicas y sociedades es el señalado en la escritura de constitución, sus estatutos o documentos constitutivos, y que establecimientos son los registrados como sucursales, agencias o establecimientos permanentes en el Registro Único de Contribuyentes; en las provincias amazónicas, el que señale la Ley para la Planificación Integral de la Circunscripción Territorial Especial Amazónica.'
    n.anotar('547', 'ro2019-111-S', 25, INTERPRETA + ' Antes, la Ley de Incentivos Tributarios para Varios Sectores Productivos (artículo 5, Segundo Suplemento del R.O. 860, 12/10/2016, página 4) interpretó que los productores agrícolas, pecuarios y acuícolas y las plantaciones forestales no son objeto del impuesto de patente.')
    n.anotar('553', 'ro2019-111-S', 25, INTERPRETA)
    k = 'ro2020-134-S'
    r = suelta(k, r'Artículo 167\.- Refórmese el Código Orgánico de Organización Territorial', 33, 34)
    n.cola('57', 'o) ', r, 0, '“para lo cual se deberá', r'b\. Sustituyese')
    n.todo('66', r, 0, r'c\. En la letra')
    n.frase('67', r, 0, 'las leyes sobre la materia; y,', 'las leyes sobre la materia;')
    n.pasa('67', 'v) Las demás', r, 0, r'“v\) Elegir', 'Sustitúyese la vigente letra')
    n.lineas('67', k, 34, -1, 'w) Las demás previstas en la Ley.', 'despues')
    n.todo('71', r, 0, r'e\. En el artículo')
    n.cola('87', 'n) ', r, 0, '“para lo cual se deberá tener en cuenta los principios de paridad y alternabilidad entre el alcalde o alcaldesa y el vicealcalde o vicealcaldesa”', r'f\. Sustitúyese')
    n.pasa('317', 1, r, 0, '“Los consejos regionales', r'g\. Sustitúyese')
    n.pasa('336', -1, r, 0, '“En caso de remoción o ausencia definitiva', r'(?m)^Artículo 168\.')
    k = 'ro2020-187-S'
    suelta(k, r'PRIMERA\. En el literal e\) del artículo 554 .*agrégase a continuación de cada palabra “agropecuaria” la frase “, acuícola o pesquera”', 88)
    x, = [y for y in n.texto('554').split('\n') if y.startswith('e) ')]
    n.lineas('554', k, 88, 'e) ', re.sub(r'\bagropecuaria\b', 'agropecuaria, acuícola o pesquera', x))
    k = 'ro2020-266-S'
    r = orden(k, 11, 13, primera=11, ultima=17, fin='CAP[ÍI]TULO')
    n.pasa('31', 'i) ', r, 11, cuantos=2)
    n.pasa('41', 'j) ', r, 12, cuantos=2)
    n.pasa('54', 's) ', r, 13, cuantos=2)
    n.pasa('64', 'm) ', r, 14, cuantos=2)
    n.pasa('84', 's) ', r, 15, cuantos=2)
    n.pasa('307', 'g) ', r, 16, cuantos=2)
    n.nuevo('434', '434.1', r, 17)
    n.pasa('431', -1, suelta('ro2020-354-3S', 'Única', 22, 23, 'Disposición final'), 0, modo='despues')
    n.disp('general', 'Décima Octava', 'ro2021-434-S', *suelta('ro2021-434-S', 'QUINTA', 106).saca(0, r'DÉCIMA OCTAVA\.-'))
    n.pasa('200', -1, suelta('ro2021-486-S', r'Artículo 5\.-', 10), 0, modo='despues')
    n.pasa('54', 'u) ', suelta('ro2021-561-5S', 'PRIMERA', 10), 0)
    r = orden('ro2021-602-2S', 28, 28, primera=29, ultima=30)
    n.pasa('41', 'l) ', r, 29)
    n.pasa('55', 'd) ', r, 30, cierre='')


def _de_2023_a_2025(n):
    k = 'ro2023-222-S'
    n.pasa('192', 2, suelta(k, r'Artículo 1\.- Entre el tercer', 30, None, r'Artículo 2\.'), 0, modo='despues')
    n.pasa('194', -1, suelta(k, r'Artículo 2\.- Al final del artículo 194', 30), 0, modo='despues')
    n.pasa('195', -1, suelta(k, r'Artículo 3\.- Al final del artículo 195', 31, 34, 'DISPOSICIONES GENERALES'), 0, modo='despues')
    k = 'ro2023-309-S'
    r = orden(k, 32, 39, ultima=18, fin='DISPOSICIONES REFORMATORIAS')
    n.frase('3', r, 1, 'En este sentido, se podrán acordar mecanismos de cooperación voluntaria para la gestión de sus competencias y el uso eficiente de los recursos.', r.saca(1)[1])
    n.pasa('3', -1, r, 2, modo='despues')
    n.pasa('4', 'd) ', r, 3)
    n.pasa('5', 3, r, 4)
    n.pasa('54', 'n) ', r, 5)
    n.pasa('54', 'r) ', r, 6)
    n.todo('61', r, 7)
    n.pasa('84', 'i) ', r, 8)
    n.pasa('84', 'r) ', r, 9)
    n.pasa('84', 's) ', r, 10)
    n.pasa('84', -1, r, 11, modo='despues')  # deja dos letras u), como salió publicado
    n.pasa('128', -1, r, 12, modo='despues')
    n.pasa('136', -3, r, 13)  # «el antepenúltimo inciso»: es el de las obras que deben obtener licencia ambiental
    n.pasa('136', -1, r, 14, modo='despues')
    n.todo('336', r, 15)
    n.pasa('361', -1, r, 16, modo='despues')
    pagina, x = r.saca(17)
    n._nueva('361.1', 'Art. 361.1', f'Art. 361.1.- {x}', k, pagina, n.parte('361')['ubicacion'], '361')
    n.pasa('439', 'b) ', r, 18)
    k = 'ro2024-488-3S'
    r = suelta(k, 'Disposición Reformatoria Segunda', 94, None, 'Disposición Reformatoria Tercera')
    n.todo('140', r, 0)
    n.nuevo('140', '140.1', suelta(k, 'Disposición Reformatoria Tercera', 94), 0)
    n.pasa('498', -1, suelta('525-S', r'Artículo 22\.', 17, 18), 0, modo='despues')
    k = 'ro2024-584-4S'
    n.pasa('302', 1, suelta(k, 'SEGUNDA', 11), 0)
    r = suelta(k, r'TERCERA\.- En los artículos 316 y 318', 12)
    for num in ('316', '318'):
        n.frase(num, r, 0, 'cuarenta y ocho', 'setenta y dos')
    n.disp('general', 'Décima Octava', 'ro2024-689-5S', *suelta('ro2024-689-5S', 'SEGUNDA', 229).saca(0, '“Décima octava'))
    k = 'ro2025-56-6S'
    n.nuevo('249', '249.1', suelta(k, r'SÉPTIMA\.- Añádase a continuación del artículo 249', 50), 0)
    k = 'ro2025-64-5S'
    n.todo('360', suelta(k, r'Artículo 9\.- Sustitúyase el artículo 360', 13), 0)
    # La Ley de Solidaridad Nacional se declaró inconstitucional completa y con efecto retroactivo.
    k = '96-EC'
    suelta(k, r'1\. Declarar la inconstitucionalidad por la forma de la totalidad de disposiciones de la Ley Orgánica de Solidaridad Nacional, con efecto retroactivo', 50)
    n.deroga('249.1', k, 50, 'Art. 249.1.- Sin vigencia: la Sentencia 51-25-IN/25 declaró inconstitucional, por la forma y con efecto retroactivo a la fecha de su publicación, toda la Ley Orgánica de Solidaridad Nacional, que había agregado este artículo.')


def _de_2026(n):
    k = 'ro2026-229-6S'
    r = orden(k, 13, 18, primera=2, ultima=7, fin='DISPOSICIONES TRANSITORIAS')
    n.frase('168', r, 2, 'a través de documentos físicos y medios digitales', 'a través de documentos físicos o medios digitales')
    n.primero('192', r, 3)
    n.nuevos('198', ['198.1', '198.2', '198.3'], r, 4)
    n.nuevo('198.3', '198.4', r, 5)
    n.nuevo('198.4', '198.5', r, 6)
    n.nuevo('198.5', '198.6', r, 7)
    n.disp('general', 'Décima Novena', 'ro2026-261-2S', *suelta('ro2026-261-2S', r'TERCERA\. - En el Código Orgánico de Organización', 29).saca(0))
    r = orden('ro2026-305-3S', 16, 16, primera=13, ultima=14)
    n.pasa('54', 'w) ', r, 13)
    n.pasa('54', 'w) ', r, 14, modo='despues')
    k = 'ro2026-375-3S'
    n.pasa('41', 'm) ', suelta(k, r'Uno\.', 20), 0)
    n.pasa('54', 'x) ', suelta(k, r'Dos\.', 21, None, r'Tres\.'), 0)
    n.pasa('64', 'o) ', suelta(k, r'Tres\.', 21), 0)
    k = 'ro2026-380-7S'
    n.pasa('55', 'f) ', suelta(k, r'PRIMERA\. - En el artículo 55 del Código', 103, None, 'SEGUNDA'), 0)
    n.pasa('84', 'q) ', suelta(k, r'SEGUNDA\. - En el artículo 84 del Código', 103, 104, 'TERCERA'), 0)
    n.todo('130', suelta(k, r'TERCERA\. - Sustitúyase el artículo 130', 104, 105, r'CUARTA'), 0)
    k = 'ro2026-382-7S'
    r = orden(k, 29, 32, primera=24, ultima=26)
    letras = ('j', 'n', 'q', 't')
    for a, b in zip(letras, (*letras[1:], None)):
        n.pasa('54', f'{a}) ', r, 24, rf'(?m)^“?{a}\) ', rf'(?m)^{b}\) ' if b else None)
    n.nuevo('434.1', '434.2', r, 25)
    n.todo('545.1', r, 26)


def _de_diciembre_de_2026(n):
    k = '425-3S'
    r = orden(k, 8, 48, ultima=45, fin='DISPOSICIONES GENERALES')
    letra = lambda num, o, x, termina=None, **m: n.pasa(num, f'{x}) ', r, o, rf'(?m)^["“]{x}\)', termina, **m)
    for num, o in (('22', 1), ('26', 2), ('52', 10), ('58', 17), ('64', 20), ('88', 26), ('363', 40), ('445', 42), ('498', 43), ('569', 44)):
        n.todo(num, r, o)
    for num, tras, o in (('39.1', '39', 5), ('52.1', '52', 11), ('55.1', '55', 15), ('62.1', '62', 19), ('64.1', '64', 21), ('71.1', '71', 23), ('92.1', '92', 28), ('111.1', '111', 29), ('274.1', '274', 33), ('278.1', '278', 34),
                         ('278.2', '278.1', 35), ('363.1', '363', 41), ('592.1', '592', 45)):
        n.nuevo(tras, num, r, o)
    _gobernanza(n, r)
    n.pasa('33', 1, r, 4)
    letra('41', 6, 'j')
    letra('42', 7, 'b')
    x, = [y for y in n.texto('50').split('\n') if y.startswith('j) ')]
    pagina, frase = r.saca(8)
    n.lineas('50', k, pagina, 'j) ', f"{x.rstrip(' ;')}, {frase}")
    letra('50', 9, 'n')
    letra('54', 12, 'm')
    letra('54', 13, 'n')
    n.pasa('55', 'n) ', r, 14, modo='despues')
    letra('57', 16, 'a', r'2\. Sustitúyase la letra')
    letra('57', 16, 'd', r'3\. Sustitúyase la letra')
    letra('57', 16, 'm', r'4\. Agréguese al final')
    n.pasa('57', -1, r, 16, '["“]En materias relacionadas', modo='despues')
    letra('60', 18, 'g', r'2\. Sustitúyase la letra')
    letra('60', 18, 'q', r'3\. Sustitúyase la letra')
    letra('60', 18, 'w', r'4\. Sustitúyase la letra')
    letra('60', 18, 'y')
    letra('70', 22, 'n')
    letra('84', 24, 'r')
    letra('87', 25, 'a', r'2\. Sustitúyase la letra')
    letra('87', 25, 'l')
    letra('90', 27, 'h', r'2\. Sustitúyase la letra')
    letra('90', 27, 'u', r'3\. Sustitúyase la letra')
    letra('90', 27, 'v', r'4\. Sustitúyase la letra')
    letra('90', 27, 'cc', r'5\. Agréguese a continuación')
    n.pasa('90', 'cc) ', r, 27, r'(?m)^["“]dd\)', modo='despues')
    n.pasa('129', -1, r, 30, modo='despues')
    n.pasa('198.2', 0, r, 31, modo='despues')
    n.pasa('219', 0, r, 32, modo='despues')
    n.pasa('316', -1, r, 36)
    n.pasa('317', 2, r, 37)
    n.pasa('327', -2, r, 38)
    n.pasa('333', 'h) ', r, 39, modo='despues')


def _gobernanza(n, r):
    """Capítulo sin número que la reforma de diciembre de 2026 agrega después del artículo 29."""
    donde = n.parte('29')['ubicacion'] + ' · Capítulo (...) Disposiciones Comunes para la Gobernanza Territorial de la Seguridad y Convivencia Ciudadana'
    tras = '29'
    for i in range(1, 5):
        pagina, x = r.saca(3, rf'(?m)^Artículo \(\.\.\.\)\.{i}\.', rf'(?m)^Artículo \(\.\.\.\)\.{i + 1}\.' if i < 4 else None)
        etiqueta = f'Art. (...).{i} después del 29'
        n._nueva('', etiqueta, re.sub(r'^Artículo \(\.\.\.\)\.\d\. ?-', f'Art. (...).{i}.-', x), r.clave, pagina, donde, tras)
        tras = etiqueta


def cootad():
    c.DOCS.setdefault(_E486, MIOS[_E486])
    n = Cootad('COOTAD', NOMBRE, O, original())
    _hasta_2015(n)
    _hasta_2016(n)
    _de_2017_y_2018(n)
    _hasta_2021(n)
    _de_2023_a_2025(n)
    _de_2026(n)
    _de_diciembre_de_2026(n)
    return n
