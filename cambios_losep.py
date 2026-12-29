"""Ley Orgánica del Servicio Público (Segundo Suplemento del R.O. 294, 06/10/2010), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import consolidar as c
from cambios_losncp import Ley, _flexible
from nucleo import lector

NOMBRE = 'Ley Orgánica del Servicio Público'
CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
R10 = 'ro2010-294-2S'
MIOS = {  # otra ley puede registrar la misma publicación con su propio nombre: aquí se muestra el de esta reforma
    R10: ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),
    'ro2015-483-3S': ('2015-04-20', 'Ley para la Justicia Laboral, Tercer Suplemento del R.O. 483', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmEyNGZkODktNmU5NC00YzUyLTkxZjQtZjY1ZmZjNGZjMWE2LnBkZiJ9'),
    'ro2015-520-2S': ('2015-06-11', 'Ley del Régimen Especial de Galápagos, Segundo Suplemento del R.O. 520', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOWFiZGVkNzItYWQ1Yi00ZWYxLWIyZGEtNjhhMDc4MTYxYWJiLnBkZiJ9'),
    'ro2015-605-S': ('2015-10-12', 'Sentencia 258-15-SEP-CC, Suplemento del R.O. 605', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYThmNzVlODQtYTBkNy00YmFiLTlmYzUtNmViYzY5ZDI2ZTI3LnBkZiJ9'),
    'ro2016-720-S': ('2016-03-28', 'Ley para la Promoción del Trabajo Juvenil, Suplemento del R.O. 720', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiN2RmYjMyMmQtODEzNy00MzY2LWEyODctYTIyMGE5OWQyMTJmLnBkZiJ9'),
    'ro2016-866-3S': ('2016-10-20', 'Sentencia 309-16-SEP-CC, Tercer Suplemento del R.O. 866', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTNlNGU1NDgtMGEzMy00MDJhLWIwZTctNGE4MTJhM2UzYTIwLnBkZiJ9'),
    'ro2016-906-S': ('2016-12-20', 'Ley reformatoria a la LOSEP y al Código del Trabajo, Suplemento del R.O. 906', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjY4NDI5OTEtNmU1Zi00NDNmLWE4OTgtYmU2MWVjNTUyZjRkLnBkZiJ9'),
    'ro2017-2-EC-abr': ('2017-04-06', 'Sentencia 048-17-SEP-CC, Edición Constitucional del R.O. 2', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTI2ZDFlOGQtMGQzZS00NjI4LThmNDctYWVkZDRjYWU1ZTU0LnBkZiJ9'),
    'ro2017-5-EC-abr': ('2017-04-19', 'Sentencia 072-17-SEP-CC, Edición Constitucional del R.O. 5', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTRlNTAyYzUtNTY0Yy00M2JhLWIwNjAtMzViZjJjMzA1YTMxLnBkZiJ9'),
    'ro2017-1008-S': ('2017-05-19', 'Ley reformatoria a las leyes que rigen el sector público, Suplemento del R.O. 1008', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzcyNjI1ZGQtNDFkMy00NmEyLWIzZWEtY2Q3NDVjMDZhYzU4LnBkZiJ9'),
    'ro2017-19-S': ('2017-06-21', 'Código de las Entidades de Seguridad Ciudadana y Orden Público, Suplemento del R.O. 19', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjY4ZTBhYzYtZTg2MS00M2U1LTk0NmYtNzViY2M1MmVhY2Q2LnBkZiJ9'),
    'ro2017-75-S': ('2017-09-08', 'Ley para la aplicación de la consulta popular de 2017, Suplemento del R.O. 75', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMmM4YWI5MDAtZDgxOC00MDg4LWFkMDUtYTRjZjA4NjUwNWI5LnBkZiJ9'),
    'ro2017-78-S': ('2017-09-13', 'Ley reformatoria a la LOSEP, Suplemento del R.O. 78', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjQwNzcwZDktZDZlMi00MWM4LWI2MmUtY2E4NTIwNTBkNDlhLnBkZiJ9'),
    'ro2017-116-S': ('2017-11-09', 'Ley para prevenir el acoso laboral, Suplemento del R.O. 116', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDM1ZDJhZTgtZTYyZC00OTg3LWJlY2YtYjVhY2IwOTA1ZmI0LnBkZiJ9'),
    'ro2018-175-S': ('2018-02-05', 'Ley para erradicar la violencia contra las mujeres, Suplemento del R.O. 175', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWY4OGU1NWYtZGY1YS00NTcyLTgxNzUtNzIzYTVlNmJhZWUyLnBkZiJ9'),
    'ro2018-181-S': ('2018-02-15', 'Referéndum del 4 de febrero de 2018, Suplemento del R.O. 181 (resultados: Suplemento del R.O. 180)', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTdmNjhjY2UtMmZmYy00OTExLWFlZDktMmEyYzZhZGZiMzA3LnBkZiJ9'),
    'ro2018-54-EC': ('2018-07-09', 'Sentencia 223-18-SEP-CC, Edición Constitucional del R.O. 54', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjpudWxsfQ=='),
    'ro2018-297-S': ('2018-08-02', 'Ley reformatoria a la Ley de Educación Superior, Suplemento del R.O. 297', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMmNkMWNhYzEtNzI1ZC00ZWVmLTk4YTAtYTg3NTE5ZDE4MTk4LnBkZiJ9'),
    'ro2018-353-2S': ('2018-10-23', 'Ley de Optimización y Eficiencia de Trámites Administrativos, Segundo Suplemento del R.O. 353', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTczOTI0N2UtNWY2Yi00ZGYyLTk0NTAtNWQ5MThhZTk1NGY4LnBkZiJ9'),
    'ro2019-481-S': ('2019-05-06', 'Ley de la Defensoría del Pueblo, Suplemento del R.O. 481', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2U5ZWJkMTItMGFlYS00YzM3LTkzYzctZjlkNjNjNDYwYWIwLnBkZiJ9'),
    'ro2019-483-S': ('2019-05-08', 'Ley reformatoria a la LOSEP, Suplemento del R.O. 483', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWYzNzAzMjEtM2Y1Ni00Zjc3LTllYmMtYWYxNTU1NmZiYmFlLnBkZiJ9'),
    'ro2019-107-S': ('2019-12-24', 'Ley reformatoria al Código Integral Penal, Suplemento del R.O. 107', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTIwNDJjMmUtYTAwYy00NGI2LTkyYzAtOWU5MTY3ZDlkMGUxLnBkZiJ9'),
    'ro2020-229-S': ('2020-06-22', 'Ley de Apoyo Humanitario, Suplemento del R.O. 229', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiODE0MTc5NWItOTk2My00MTdmLWExMjctMDI1ZWQ3OTY0Njk0LnBkZiJ9'),
    'ro2020-103-EC': ('2020-11-24', 'Sentencia 3-19-JP/20, Edición Constitucional del R.O. 103', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMDExYmRjNDItYmE2ZS00ZDQ4LWEzYjItODI1ZDVjNmFhNTY4LnBkZiJ9'),
    'ro2020-346-S': ('2020-12-09', 'Ley para la protección del empleo en el sector público, Suplemento del R.O. 346', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiM2E1ZWZjNTUtY2VlOC00MTk0LWFjNjktM2E3NmNmNTc0YTE1LnBkZiJ9'),
    'ro2022-26-EC': ('2022-04-05', 'Sentencia 102-21-IN/22, Edición Constitucional del R.O. 26', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzVjYTNkZmMtNzUwMy00ZGIxLTgyMmUtNDhjMjBiZjU5ZWYxLnBkZiJ9'),
    'ro2022-139-S': ('2022-09-01', 'Ley de Carrera Sanitaria, Suplemento del R.O. 139', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmRiYzZkYjgtNzA0MC00Yjk5LTk0OWYtZmQ4ZmE3YmYyYjk0LnBkZiJ9'),
    'ro2023-222-S': ('2023-01-04', 'Ley de las Juventudes, Suplemento del R.O. 222', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDNmOTYyNTItYjQwOS00NWE3LTg3MzMtMGFmMzI2YTFkZjFhLnBkZiJ9'),
    'ro2023-279-S': ('2023-03-29', 'Ley para el fortalecimiento de la seguridad integral, Suplemento del R.O. 279', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzJkNTM5MDEtNDdiNS00ZTMzLTg3ZDctYzI2MmVhZWYwYjYyLnBkZiJ9'),
    'ro2023-309-S': ('2023-05-12', 'Ley del Derecho al Cuidado Humano, Suplemento del R.O. 309', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGJmMWM2MmMtNTViMy00NDA0LTk2ZWYtMjBmNDRmODA1MDU4LnBkZiJ9'),
    'ro2024-559-S': ('2024-05-16', 'Ley para erradicar la violencia y el acoso en el trabajo, Suplemento del R.O. 559', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzVkOWJiMDctZjA0Ni00MjI5LWEzOTYtMzcyNTgzNDhmYTI2LnBkZiJ9'),
    'ro2024-583-2S': ('2024-06-20', 'Resolución 09-2024 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 583', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzhiYjhjYTItZDc1NC00NGQ1LWFkNzctYWNjYTdiYmI3ZDFlLnBkZiJ9'),
    'ro2024-588-3S': ('2024-06-27', 'Ley de reparación a familiares de víctimas de femicidio, Tercer Suplemento del R.O. 588', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjk3NGIxZDMtODkzMS00MTU3LThmYmMtOGQ0MGNiNTA0MDcxLnBkZiJ9'),
    'ro2024-646-S': ('2024-09-18', 'Resolución 14-2024 de la Corte Nacional de Justicia, Suplemento del R.O. 646', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjZhYTMyNmQtM2ZjNi00MDdmLTk2OWYtNzM5MjJmOGEzMTNiLnBkZiJ9'),
    'ro2025-9-EC': ('2025-03-28', 'Sentencia 49-20-IN/25, Edición Constitucional del R.O. 9', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDQzOTg2MDItOWFlYS00OTQ0LThiYzktMWQxYTYxODBjMmRhLnBkZiJ9'),
    'ro2025-64-5S': ('2025-06-20', 'Ley sobre derechos laborales de personas con discapacidad y enfermedades catastróficas, Quinto Suplemento del R.O. 64', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOWMxY2Q4ZjktYTIzOS00Nzc1LTg2YTAtNTJhN2FkMGU0NGFjLnBkZiJ9'),
    'ro2025-80-4S': ('2025-07-14', 'Ley de Áreas Protegidas, Cuarto Suplemento del R.O. 80', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTA4NGIzMmUtODkxZC00NTM4LTljY2ItNzM5ODczZDUxM2ZhLnBkZiJ9'),
    'ro2026-212-EC': ('2026-04-09', 'Sentencia 99-22-IN/26, Edición Constitucional del R.O. 212', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODQ5YjU5ZWYtMDNmZC00OTAyLTg3YzctZTA4M2I4NTcwMjdlLnBkZiJ9'),
}
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})


# ---------- la publicación original ----------

_ITEM = re.compile(r'(?:\d{1,2}(?:\.\d{1,2})*\.?-?|[a-zñ](?:\.\d{1,2})?[.)]-?|[a-z]\.\d{1,2}\.?-?|Art[íi]culo\.? ?\d+\s?\.-) ')


_CABECERA = re.compile(r'(?:.*(?:Registro O\S{1,2} ?cial|REGISTRO OFICIAL|Suplemento N|Edici[oó]n (?:Constitucional|Especial) N).*|(?:\d{1,3} ?[-–—]? ?)?(?:lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo),? \d+º? de \w+ del? \d{4}.*|[-–— ]*\d{1,3}[-–— ]*)$', re.I)
_LEIDOS = {}


def _hoja(pagina):
    """[columnas de filas (y, izquierda, derecha, texto)] de una página, sin encabezado, número ni pedazos repetidos del fondo."""
    ancho, alto = pagina.rect.width, pagina.rect.height
    lineas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).translate(lector.LIGADURAS))
            x0, y0, x1, y1 = l['bbox']
            if abs(l['dir'][0]) < 0.99 or not t.strip() or (y0 < 0.115 * alto or y0 > 0.925 * alto) and _CABECERA.match(t.strip()):
                continue
            lineas.append((x0, y0, x1, y1, t))
    medio = ancho / 2
    cruzan = sum(1 for x0, _, x1, _, t in lineas if x0 < medio - 40 and x1 > medio + 40)
    segunda = min((x[0] for x in lineas if x[0] > medio - 6 and x[2] - x[0] > 90), default=medio) - 3
    columnas = [lineas] if cruzan > 0.25 * max(1, len(lineas)) else [[x for x in lineas if x[0] < segunda], [x for x in lineas if x[0] >= segunda]]
    sale = []
    for columna in columnas:
        filas = []
        for x in sorted(columna, key=lambda x: (x[1] + x[3]) / 2):
            y = (x[1] + x[3]) / 2
            if filas and abs(filas[-1][0] - y) < 4:
                filas[-1][1].append(x)
            else:
                filas.append((y, [x]))
        limpias = []
        for y, f in filas:
            f.sort(key=lambda x: x[0] - x[2])  # primero lo más ancho
            quedan = []
            for x in f:
                tapado = sum(max(0, min(x[2], q[2]) - max(x[0], q[0])) for q in quedan)
                if tapado < 0.5 * (x[2] - x[0]):
                    quedan.append(x)
            quedan.sort()
            limpias.append((y, quedan[0][0], quedan[-1][2], re.sub(r'\s+', ' ', ' '.join(q[4].strip() for q in quedan)).strip()))
        sale.append(limpias)
    return sale


def parrafos(clave, desde=1, hasta=None):
    """[(página, párrafo)] de una publicación con texto digital, a una o dos columnas: un renglón en blanco separa los párrafos."""
    import pymupdf
    sale = []
    archivo = c.FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
    with lector.UNO, pymupdf.open(archivo) as doc:
        for n in range(desde, min(hasta or len(doc), len(doc)) + 1):
            if (clave, n) not in _LEIDOS:
                _LEIDOS[clave, n] = _hoja(doc[n - 1])
            for filas in _LEIDOS[clave, n]:
                saltos = sorted(b[0] - a[0] for a, b in zip(filas, filas[1:]))
                normal = saltos[len(saltos) // 4] if saltos else 12
                borde = max((f[2] for f in filas), default=0)
                for i, (y, x0, x1, t) in enumerate(filas):
                    corto = x1 < borde - 25
                    fin = not sale or re.search(r'(?:[.;:][”"\'’]?|[;,] [yo],?)$', sale[-1][1])
                    if i == 0:  # cambio de columna o de página: manda cómo termina el párrafo anterior
                        nuevo = bool(fin) and (sale == [] or sale[-1][2] or bool(_ITEM.match(t)) or bool(re.match(r'["“]?[A-Z0-9ÁÉÍÓÚÑ]', t)) and not sale[-1][1].endswith(',')) and not re.match(r'[a-záéíóúñ]{2,}[ ,]', t)
                    else:
                        nuevo = y - filas[i - 1][0] > 1.45 * normal or bool(fin) and bool(_ITEM.match(t))
                    if nuevo and sale and not fin and re.match(r'[a-záéíóúñ]{2,}[ ,]', t):
                        nuevo = False
                    if nuevo:
                        sale.append([n, t, corto])
                    else:
                        previo = sale[-1][1] if sale else ''
                        if not sale:
                            sale.append([n, t, corto])
                            continue
                        sale[-1][1] = previo[:-1] + t if re.search(r'[a-záéíóúñ]-$', previo) and t[0].islower() else f'{previo} {t}'
                        sale[-1][2] = corto
    return [(n, re.sub(r'(?<=[A-ZÁÉÍÓÚa-záéíóúñ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], t)) for n, t, _ in sale]


_CLASES = ('LIBRO', 'TITULO', 'CAPITULO', 'SECCION', 'PARAGRAFO')
_TITULO = re.compile(r'(LIBRO|T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N|Secci[oó]n|Par[aá]grafo|PAR[AÁ]GRAFO) (?:[IVXL]+|\d+[aª]?|[A-ZÚÁÉÍÓ]\w+)\b')
_ORDINAL = re.compile(r'((?:PRIMER|SEGUND|TERCER|CUART|QUINT|SEXT|S[EÉ]PTIM|OCTAV|NOVEN|D[EÉ]CIM|UND[EÉ]CIM|DUOD[EÉ]CIM|VIG[EÉ]SIM)A(?: (?:PRIMER|SEGUND|TERCER|CUART|QUINT|SEXT|S[EÉ]PTIM|OCTAV|NOVEN)A)?)\s?(?:\.\s?[-–]|[-–:]|\.)\s*')
_LETRAS = {'SEPTIMA': 'Séptima', 'DECIMA': 'Décima', 'VIGESIMA': 'Vigésima', 'UNDECIMA': 'Undécima', 'DUODECIMA': 'Duodécima'}


def ordinal(t):
    return ' '.join(_LETRAS.get(x, x.capitalize()) if i == 0 else _LETRAS.get(x, x.capitalize()).lower() for i, x in enumerate(t.split()))


ZONAS = {'DISPOSICIONES GENERALES': 'general', 'DISPOSICIONES TRANSITORIAS': 'transitoria', 'DISPOSICIONES FINALES': 'final', 'DEROGATORIAS': 'derogatoria', 'DEROGATORIA': 'derogatoria', 'DISPOSICIONES DEROGATORIAS': 'derogatoria', 'DISPOSICIÓN DEROGATORIA': 'derogatoria'}


def repartir(pares, fin):
    """[(etiqueta, num, ubicación, página, texto)] de una norma, desde sus párrafos."""
    sale, arbol, abierto, zona = [], {}, None, None
    for n, t in pares:
        llano = lector.sin_tildes(t)
        m = _TITULO.match(t)
        if re.match(fin, t):
            break
        if m and not zona and (len(t) < 25 or not t.endswith('.')):
            abierto = _CLASES.index(lector.sin_tildes(m[1]).upper())
            arbol = {k: v for k, v in arbol.items() if k < abierto}
            arbol[abierto] = t
        elif t.strip(' .') in ZONAS:
            zona, arbol, abierto = ZONAS[t.strip(' .')], {}, None
        elif not zona and (m := re.match(r'Art(?:[íi]culo)?\s?\.?\s?-?\s?(\d+)\s?\.\s?[-–]*\s*', t)):
            abierto = None
            sale.append([f'Art. {m[1]}', m[1], ' · '.join(arbol.values()), n, [f'Artículo {m[1]}.- {t[m.end():]}']])
        elif abierto is not None:
            arbol[abierto] += ' ' + t
        elif zona and (m := _ORDINAL.match(t)):
            sale.append([f'Disposición {zona} {ordinal(m[1])}', '', f'Disposiciones {zona}es' if zona in ('general', 'final') else f'Disposiciones {zona}s', n, [t]])
        elif zona and t.startswith('Artículo Final.-'):
            sale.append(['Disposición final', '', 'Disposición final', n, [t]])
        elif zona == 'derogatoria' and not sale[-1][0].startswith('Disposición derogatoria'):
            sale.append(['Disposición derogatoria', '', 'Disposiciones derogatorias', n, [t]])
        elif sale:
            sale[-1][4].append(t)
    return [(e, num, u, n, '\n'.join(t)) for e, num, u, n, t in sale]


def original():
    pares = parrafos(R10, 5, 35)
    return repartir(pares[next(i for i, (_, t) in enumerate(pares) if t.startswith('TÍTULO I')):], r'Dad[ao] y suscrit')


# ---------- piezas ----------

_TRANSCRITOS = {}


def _paginas(clave, desde, hasta):
    """[(página, párrafo)]: de la transcripción hecha a la vista si la publicación es una imagen; si no, de su texto digital."""
    archivo = c.FUENTES / f'transcripcion-{clave}-LOSEP.txt'
    if not archivo.is_file():
        return parrafos(clave, desde, hasta)
    if clave not in _TRANSCRITOS:
        trozos = re.split(r'\[\[p(\d+)\]\]\n', archivo.read_text('utf8'))
        _TRANSCRITOS[clave] = [(int(n), x) for n, h in zip(trozos[1::2], trozos[2::2]) for x in h.strip().split('\n')]
    return [(n, x) for n, x in _TRANSCRITOS[clave] if n >= desde and (hasta is None or n <= hasta)]


def pasaje(clave, empieza, termina=None, desde=1, hasta=None, cual=None):
    """(página, texto) desde `empieza` (incluido) hasta `termina` (sin incluirlo), sin las comillas de afuera."""
    junto, inicio = '', []
    for n, x in _paginas(clave, desde, hasta):
        inicio.append((len(junto), n))
        junto += x + '\n'
    halladas = list(re.finditer(_flexible(empieza), junto))
    if not halladas or len(halladas) != 1 and cual is None:
        raise ValueError(f'{clave}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a, b = halladas[cual or 0].start(), len(junto)
    if termina:
        m = re.compile(_flexible(termina)).search(junto, halladas[cual or 0].end())
        if not m:
            raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
        b = m.start()
    t = re.sub(r'^["“\s]+', '', re.sub(r'\s*["“]\s*$', '', junto[a:b]).strip())
    if t.count('”') > t.count('“') or t.count('"') % 2:
        t = re.sub(r'[”"]\s*([.;,]?)\s*$', r'\1', t)
        t = re.sub(r'([.;,])\.$', r'\1', t)
    return next(n for i, n in reversed(inicio) if i <= a), t.strip()


class Norma(Ley):
    """Norma leída con `parrafos`, con órdenes por inciso y por literal."""

    SIGLA, NOMBRE, ORIGEN, MIOS = 'LOSEP', NOMBRE, R10, MIOS
    # Las que no rigieron desde su publicación, según su disposición final (a los 180 o 365 días). El referéndum rigió desde que se publicaron sus resultados.
    DESDE = {'ro2017-19-S': '2017-12-18', 'ro2018-181-S': '2018-02-14', 'ro2019-107-S': '2020-06-21', 'ro2022-139-S': '2023-09-01'}

    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = self.SIGLA, self.NOMBRE, self.MIOS[self.ORIGEN][0], [self.ORIGEN], []
        for etiqueta, num, donde, pagina, texto in self.leer():
            self._nueva(num, etiqueta, texto, self.ORIGEN, pagina, donde)

    @staticmethod
    def leer():
        return original()

    def _version(self, clave, texto, pagina, manual):
        v = c.Norma._version(clave, texto, pagina, manual)
        if clave in self.MIOS:
            v['fuente']['nombre'] = self.MIOS[clave][1]
        if clave in self.DESDE:
            v = {'desde': self.DESDE[clave], 'publicado': self.MIOS[clave][0], **{k: x for k, x in v.items() if k not in ('desde', 'publicado')}}
        return v

    def guardar(self):
        antes = {k: c.DOCS[k] for k in self.fuentes}
        try:
            for k in antes:
                if k in self.MIOS:
                    dict.__setitem__(c.DOCS, k, self.MIOS[k])
            return super().guardar()
        finally:
            dict.update(c.DOCS, antes)

    def entero(self, num, clave, empieza, termina=None, **k):
        """El artículo se sustituye completo."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        self.poner(num, clave, pagina, self.numerado(num, t))

    @staticmethod
    def numerado(num, t):
        return f'Artículo {num}.- ' + re.sub(r'^(?:Art[íi]culo|Art)\.?\s*[-–]?\s*[\d.]+[A-Z]?\s*\.?\s*[-–]*\s*', '', t, count=1)

    def suma(self, tras, num, clave, empieza, termina=None, ubicacion=None, **k):
        """Artículo nuevo después de otro."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        self._nueva(num, f'Art. {num}', self.numerado(num, t), clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def parrafo(self, num, clave, i, empieza, termina=None, modo='cambia', cuantos=1, **k):
        pagina, t = pasaje(clave, empieza, termina, **k)
        self.lineas(num, clave, pagina, i, t, modo, cuantos)

    def sin_num(self, tras, etiqueta, clave, pagina, texto, ubicacion=None):
        """Parte sin número: artículo innumerado o disposición."""
        self._nueva('', etiqueta, texto, clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)
        if 'innumerado' in etiqueta:
            self.parte(etiqueta)['epigrafe'] = c._titulo('Art. 1.- ' + re.sub(r'^(?:Artículo|Art)\S*\s*[.–-]*\s*', '', texto.split('\n')[0]))

    def en_toda(self, clave, pagina, cambios):
        """Cambio general de nombres: «donde diga X, dirá Y»."""
        for p in [p for p in self.partes if not p['derogado']]:
            viejo = nuevo = p['versiones'][-1]['texto']
            for a, b in cambios:
                nuevo = re.sub(a, b, nuevo)
            if nuevo != viejo:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)

    def anotar(self, num, clave, pagina, texto):
        ya = clave in self.fuentes
        super().anotar(num, clave, pagina, texto)
        if ya:
            self.fuentes.remove(clave)
        if clave in self.MIOS:
            self.parte(num)['nota']['nombre'] = self.MIOS[clave][1]


INN = 'Art. innumerado (después del {}){}'


# ---------- 2015 y 2016 ----------

def _hasta_2016(n):
    k = 'ro2015-483-3S'
    n.entero('97', k, 'Art. 97.- Décima tercera remuneración', 'Artículo 61.- Sustitúyase')
    n.entero('98', k, 'Art. 98.- Décima cuarta remuneración', 'Art. 62.- En el artículo 51')
    n.parrafo('51', k, 'k) ', 'k) Diseñar la política pública de inclusión laboral', 'Artículo 63.- En el primer inciso')
    n.cambiar('129', k, 11, 'del trabajador privado en total', 'del trabajador privado en total ' + pasaje(k, 'a partir del año 2015, de conformidad con el salario básico unificado vigente al 1 de enero del 2015”', 'CAPÍTULO III', cual=0)[1].strip('”.'))
    k = 'ro2015-520-2S'
    n.parrafo('87', k, -1, 'Se exceptúa de lo previsto en el presente artículo', '2. Sustitúyase el primer inciso', 'despues', desde=30)
    pagina, t = pasaje(k, 'Art 98.- Décima cuarta remuneración', '3. Sustitúyase el texto', desde=30)
    n.lineas('98', k, pagina, 0, n.numerado('98', t))
    pagina, t = pasaje(k, 'NOVENA.- Se establece que las remuneraciones', 'DISPOSICIONES DEROGATORIAS', desde=30)
    n.poner('Disposición general Novena', k, pagina, t)
    n.entero('58', 'ro2015-605-S', 'Art. 58.- De los contratos de servicios ocasionales', '5. Conforme la facultad', desde=15)  # se volvió a publicar en el Suplemento del R.O. 629 (17/11/2015)
    k = 'ro2016-720-S'
    n.cambiar('28', k, 7, 'electo por votación popular; y,', 'electo por votación popular;')
    n.cambiar('28', k, 7, 'en caso de ser servidor de carrera de servicio público.', 'en caso de ser servidor de carrera de servicio público; y,')
    n.parrafo('28', k, 'e) ', 'f) Concluida la licencia o permiso por maternidad', 'CAPÍTULO V', 'despues', desde=7)
    n.entero('58', 'ro2016-866-3S', 'Art. 58.- De los contratos de servicios ocasionales', '6. Conforme la facultad', desde=13)
    k = '899-S'
    n.parrafo('28', k, 'b) ', 'b) Con sujeción a las necesidades e intereses institucionales', '8.2.- Agréguese', desde=112)
    n.parrafo('65', k, -1, 'Durante la calificación de los concursos de méritos', '8.3.- Sustitúyase', 'despues', desde=112)
    n.entero('84', k, 'Art. 84.- Carrera Docente', '8.4.- Sustitúyase', desde=112)
    n.parrafo('30', k, -1, 'Para efectuar reuniones, conferencias, pasantías', 'NOVENA.- Refórmese', desde=112)
    k = 'ro2016-906-S'
    n.entero('110', k, 'Artículo 110.- Pago por los días de efectiva', 'Artículo 2.- Refórmase')
    cuarta = 'Disposición general Cuarta'
    n.cambiar(cuarta, k, 3, '2 y 3 de noviembre y 25 de diciembre.\nSerán', '2 y 3 de noviembre, 25 de diciembre y los días lunes y martes de carnaval.\nSerán')
    n.parrafo(cuarta, k, -1, 'Cuando los días feriados de descanso obligatorio establecidos en esta Ley, correspondan al día martes', '3. Añádase')
    n.parrafo(cuarta, k, -1, 'Cuando los días feriados de descanso obligatorio a nivel nacional o local establecidos en esta Ley', 'Artículo 3.- Refórmase', 'despues')


# ---------- 2017 ----------

def _organizacion(n):
    """El título que la ley del 19 de mayo de 2017 agregó después del Título III: derecho de organización y huelga."""
    k, titulo, capitulo, tras, i = 'ro2017-1008-S', 'TÍTULO innumerado DEL DERECHO DE ORGANIZACIÓN Y LA HUELGA', '', '49', 0
    # El Título III termina en el artículo 49: los nuevos van a continuación.
    ps = parrafos(k, 3, 7)
    a = next(j for j, (_, t) in enumerate(ps) if 'DEL DERECHO DE ORGANIZACIÓN Y LA HUELGA' in t)
    b = next(j for j, (_, t) in enumerate(ps) if t.startswith('Art. 12.- Inclúyase'))
    partes = []
    for pagina, t in ps[a:b]:
        cabeza = re.search(r'CAPÍTULO [IVX]+\b.*$', t)
        if cabeza:
            capitulo = cabeza[0]
        elif re.match(r'Art\s?…', t.replace('....', '…').replace('...', '…')):
            partes.append([pagina, f'{titulo} · {capitulo}', [re.sub(r'^Art\s?[….]+\s*[-–]*\s*', 'Art. (...).- ', t)]])
        elif partes and not re.match(r'[A-ZÁÉÍÓÚÑ ,]+$', t):
            partes[-1][2].append(t)
        else:
            capitulo += ' ' + t if capitulo and not t.startswith('DEL DERECHO DE ORGANIZACIÓN Y') else ''
    if len(partes) != 29:
        raise ValueError(f'R.O. 1008: {len(partes)} artículos innumerados después del 49')
    for i, (pagina, donde, t) in enumerate(partes, 1):
        etiqueta = INN.format(49, f', {i}')
        n.sin_num(tras, etiqueta, k, pagina, re.sub(r'”\s*$', '', '\n'.join(t)), donde)
        tras = etiqueta


def _2017(n):
    k = 'ro2017-2-EC-abr'
    n.entero('58', k, 'Art. 58.- De los contratos de servicios ocasionales', 'El artículo 143 del Reglamento')
    pagina, t = pasaje('ro2017-5-EC-abr', 'Para la supresión de puestos no se considerarán', 'Esta adición al artículo 60')
    n.lineas('60', 'ro2017-5-EC-abr', pagina, -1, t)
    k = 'ro2017-1008-S'
    n.lineas('4', k, 2, 1, '')
    _, uno = pasaje(k, 'Protección judicial y administrativa.- Las y los funcionarios', 'Art.…- Aplicación favorable')
    _, dos = pasaje(k, 'Aplicación favorable a la o al servidor público.- En caso de duda', 'Art. 3.- En el artículo 23')
    n.sin_num('4', INN.format(4, ', 1'), k, 2, 'Art. (...).- ' + uno)
    n.sin_num(INN.format(4, ', 1'), INN.format(4, ', 2'), k, 3, 'Art. (...).- ' + dos)
    n.parrafo('23', k, 'f) ', 'f) Organizarse y designar sus directivas;', 'Art. 4.- En el artículo 24')
    n.parrafo('24', k, 'm) ', 'n) Suspender el trabajo, salvo el caso de huelga', 'Art. 5.- En el artículo 33', 'despues')
    n.parrafo('33', k, 3, 'La autoridad nominadora deberá conceder permiso con remuneración a los directivos', 'Art. 6.- A continuación')
    pagina, t = pasaje(k, 'Destino de las multas.- El cien por ciento', 'Art. 7.- Sustitúyase')
    n.sin_num('43', INN.format(43, ''), k, pagina, 'Art. (...).- ' + t)
    n.entero('44', k, 'Art. 44.- Sumario administrativo', 'Art. 8.- En el literal e)')
    n.cambiar('51', k, 3, 'servidoras, servidores, obreras y obreros', 'servidoras y servidores')
    n.cambiar('118', k, 3, 'servidoras, servidores y trabajadores', 'servidoras y servidores')
    n.lineas('Disposición general Décima octava', k, 3, 'Obrera/o.-', '')
    _organizacion(n)
    pagina, t = pasaje(k, 'Las personas que a la presente fecha hayan prestado ininterrumpidamente', 'Art. 13.- En toda parte')
    _transitoria(n, 'Undécima', k, pagina, 'UNDÉCIMA.- ' + t)
    n.en_toda(k, 7, [(r'\bMinisterio de Relaciones Laborales\b', 'Ministerio del Trabajo'), (r'\bMinistro de Relaciones Laborales\b', 'Ministro del Trabajo')])
    k = 'ro2017-75-S'
    n.parrafo('5', k, 'g.3', 'g.4.- Declaración jurada ante notario público', '2. En el artículo 10', 'despues')
    n.parrafo('10', k, -1, 'Estarán prohibidos de ejercer un cargo', '3. En el artículo 24', 'despues')
    n.parrafo('24', k, 'ñ) ', 'o) Tener bienes o capitales', '4. En el artículo 48', 'despues')
    n.parrafo('48', k, 'j) ', 'j) Incumplir los deberes impuestos en el literal f)', 'QUINTA: Refórmese')
    k = 'ro2017-78-S'
    pagina, t = pasaje(k, 'De los contratos de servicios ocasionales.- La suscripción de contratos de servicios ocasionales será autorizada de forma excepcional', 'Artículo 2. Sustitúyase')
    n.poner('58', k, pagina, 'Artículo 58.- ' + t)
    n.parrafo('52', k, 'q) ', 'q) Convocar a Concurso de Mérito y Oposición', 'Artículo 3. Añádase')
    n.parrafo('52', k, 'q) ', 'r) Las demás establecidas en la ley', 'DISPOSICIONES TRANSITORIAS', 'despues')
    for nombre, sigue in (('Duodécima', 'Décima tercera.-'), ('Décima tercera', 'Décima cuarta.-'), ('Décima cuarta', 'Décima quinta.-'), ('Décima quinta', 'DISPOSICIÓN FINAL')):
        pagina, t = pasaje(k, f'{nombre}.-', sigue)
        _transitoria(n, nombre, k, pagina, t)
    k = 'ro2017-116-S'
    pagina, t = pasaje(k, 'Definición de acoso laboral: debe entenderse por acoso laboral', 'Artículo 2. En el artículo 23', cual=0)
    n.sin_num('24', INN.format(24, ''), k, pagina, 'Art. (...).- ' + t)
    n.parte(INN.format(24, ''))['epigrafe'] = 'Definición de acoso laboral'
    n.cambiar('23', k, 4, 'para lo cual las instituciones prestarán las facilidades; y,\nr) Los demás', 'para lo cual las instituciones prestarán las facilidades;\n' + pasaje(k, 'r) No ser sujeto de acoso laboral; y,', 'Artículo 3. En el artículo 48')[1] + '\ns) Los demás')
    n.cambiar('48', k, 4, 'coacción, acoso o agresión; y,', 'coacción, acoso o agresión ' + pasaje(k, 'con inclusión de toda forma de acoso laboral, a una compañera', 'CAPÍTULO II')[1] + ' y,')
    k = 'ro2017-19-S'
    n.parrafo('83', k, 'm) ', 'n) Los servidores de las entidades complementarias de seguridad', 'DISPOSICIÓN REFORMATORIA SEGUNDA', 'despues', desde=62)
    n.entero('115', k, 'Art. 115.- Del pago a las Fuerzas Armadas', 'DISPOSICIÓN REFORMATORIA TERCERA', desde=62)


def _transitoria(n, nombre, clave, pagina, texto):
    tras = [p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Disposición transitoria')][-1]
    n.sin_num(tras, f'Disposición transitoria {nombre}', clave, pagina, texto)


# ---------- 2018 a 2024 ----------

def _hasta_2024(n):
    k = 'ro2018-175-S'
    n.parrafo('33', k, 1, 'La autoridad nominadora o su delegado, deberá conceder a las servidoras públicas', 'TERCERA.- En la letra', 'despues', desde=27)
    n.cambiar('48', k, 27, 'trata, discriminación', 'trata, discriminación, violencia de género')
    k = 'ro2018-181-S'
    pagina, t = pasaje(k, 'Las personas contra quienes exista sentencia condenatoria', 'CÓDIGO ORGÁNICO INTEGRAL PENAL')
    n.lineas('10', k, pagina, 0, n.texto('10').split('Las personas contra quienes')[0] + t.rstrip('.') + '.')
    k = '31-2S'  # rige desde el 7 de julio de 2018
    n.parrafo('48', k, 'c) ', 'c) Haber recibido sentencia condenatoria ejecutoriada', '2. Sustitúyese el artículo 93', desde=48)
    n.entero('93', k, 'Art 93.- Declaración de la prescripción', 'QUINTA.- Refórmase', desde=48)
    n.anotar('48', 'ro2018-54-EC', 1, 'La Corte Constitucional fijó cómo se entiende el literal i): la falta por un nombramiento dado contra la ley se atribuye a quien lo emitió, no a quien lo recibió. '
             'El texto de la sentencia no se incluye porque el enlace del Registro Oficial a esa edición no funciona.')
    k = 'ro2018-297-S'
    n.parrafo('5', k, 'd) ', 'd) Cumplir con los requerimientos de preparación académica; técnica', 'ii) Sustitúyase el artículo 61', desde=36)
    n.entero('61', k, 'Art. 61.- Del Subsistema de clasificación', 'iii) Sustitúyase el artículo 65', desde=36)
    n.entero('65', k, 'Art. 65.- Del ingreso a un puesto público', 'iv) Agréguese', desde=36)
    pagina, t = pasaje(k, 'Décima Sexta: El Ministerio del Trabajo', 'SEGUNDA. Refórmese', desde=36)
    _transitoria(n, 'Décima sexta', k, pagina, t)
    n.cambiar('5', 'ro2018-353-2S', 24, 'Declaración jurada ante notario público de no', 'Declaración jurada de no')
    k = 'ro2019-481-S'
    i = next(a for a, y in enumerate(n.texto('3').split('\n')) if y.startswith('De conformidad con lo establecido en los artículos 160'))
    pagina, t = pasaje(k, 'En razón de la especificidad propia de la naturaleza de la Institución Nacional', 'DISPOSICIONES DEROGATORIAS')
    n.lineas('3', k, pagina, i, re.sub(r'\s*\(…\)["”.]*$', '', t), 'despues')
    k = 'ro2019-483-S'
    n.parrafo('33', k, 1, 'Las y los servidores tendrán derecho a permiso para atención médica por el tiempo que sea necesario', '“Los permisos previstos', cual=0)
    n.parrafo('33', k, -1, 'Los permisos previstos en este artículo se considerarán sin cargo', 'DISPOSICIÓN DEROGATORIA', 'despues', cual=0)
    n.suma('4', '4.1', 'ro2019-107-S', 'Artículo 4.1.- La o el servidor público que denuncie', 'Artículo 123.- Sustitúyese', desde=21, hasta=22)
    k = 'ro2020-229-S'
    pagina, t = pasaje(k, 'Del teletrabajo.- El teletrabajo es una forma de organización laboral', 'Cuarta.- Refórmese', desde=25, cual=0)
    n.sin_num('25', INN.format(25, ''), k, pagina, 'Art. (...).- ' + t)
    _, t = pasaje(k, 'Exceptúase del beneficio establecido en este artículo', 'DISPOSICIONES INTERPRETATIVAS', desde=26)
    n.cambiar('135', k, 26, 'se hayan posesionado en el cargo, se exceptúan', 'se hayan posesionado en el cargo. ' + t.rstrip('.') + ', se exceptúan')
    n.cambiar('58', 'ro2020-103-EC', 228, 'hasta el fin del período fiscal en que concluya su período de lactancia', 'hasta el fin del periodo de lactancia')
    n.entero('9', 'ro2020-346-S', 'Art. 9.- Inhabilidad especial por mora', 'DISPOSICIONES TRANSITORIAS')
    k = 'ro2022-26-EC'
    pagina, t = pasaje(k, 'De conformidad con lo establecido en los artículos 430, 168', None, desde=11, hasta=13, cual=-1)
    n.lineas('3', k, pagina, 'De conformidad con lo establecido en los artículos 160', re.match(r'.*?en lo que fuere aplicable', t, re.S)[0] + '.')
    k = 'ro2023-222-S'
    pagina, t = pasaje(k, 'De los permisos.- La autoridad nominadora concederá permisos', 'SEXTA.- REFORMA')
    n.lineas('33', k, pagina, 0, 'Artículo 33.- ' + t)
    n.parrafo('42', '245-2S', 'b.- ', 'Además se considerará falta grave la denegación', 'TERCERA.- En el artículo 19', 'despues', desde=30)
    pagina, t = pasaje('ro2023-279-S', 'VIGÉSIMA.- Ante el inicio de una indagación previa', 'Capítulo VIII', desde=91)
    n.poner('Disposición general Vigésima', 'ro2023-279-S', pagina, t)
    k = 'ro2023-309-S'
    n.parrafo('23', k, 'p) ', 'p) Mantener a sus hijos e hijas, hasta los cinco', 'SEGUNDA.- En el literal d)', desde=20)
    n.cambiar('27', k, 21, 'plazo de diez días', 'plazo de quince (15) días')
    n.parrafo('27', k, 'g) ', 'g) Los padres adoptivos tendrán derecho', 'CUARTA.- En el literal f)', desde=21)
    n.cambiar('28', k, 21, 'nueve (9) meses', 'doce (12) meses')
    n.cambiar('28', k, 21, 'primeros doce (12) meses de vida', 'primeros quince (15) meses de vida')
    n.cambiar('33', k, 21, 'durante doce meses', 'durante quince (15) meses')
    n.parrafo('3', 'ro2022-139-S', 'En razón de las especificidades propias', 'En razón de las especificidades propias', 'SEGUNDA.- Refórmase')  # rige desde el 1 de septiembre de 2023
    k = 'ro2024-559-S'
    n.parrafo('23', k, 'r) ', 'r) No ser sujeto de violencia y acoso laboral.', 'Artículo 9.- En el artículo 24', cuantos=2)
    n.parrafo('24', k, 'ñ) ', 'ñ) Generar actos de violencia', 'p) Las demás')
    n.parrafo('24', k, -1, 'p) Las demás establecidas por la Constitución', 'Artículo 10.-', 'despues')
    pagina, t = pasaje(k, '24.1.- Violencia y acoso.-', 'Artículo 11.- En la Ley')
    n.poner(INN.format(24, ''), k, pagina, t)
    n.parte(INN.format(24, ''))['epigrafe'] = 'Violencia y acoso'
    n.parrafo('48', k, 'ñ) ', 'ñ) Atentar contra los derechos humanos', 'DISPOSICIONES GENERALES')
    n.anotar('92', 'ro2024-583-2S', 31, 'Precedente obligatorio de la Corte Nacional de Justicia: los noventa días para que prescriba la potestad de sancionar, que prevé el segundo inciso, se cuentan desde que cualquier autoridad de la entidad pública conoció la presunta infracción.')
    n.parrafo('28', 'ro2024-588-3S', -1, 'g) Para realizar diligencias administrativas o judiciales', 'OCTAVA: En el Código', 'despues')
    n.anotar('46', 'ro2024-646-S', 1, 'Precedente obligatorio de la Corte Nacional de Justicia: al declarar la ilegalidad o nulidad de un acto administrativo, los tribunales contencioso administrativos no pueden declarar en ese juicio la responsabilidad personal de los servidores; '
             'la entidad debe iniciar por separado la acción de repetición.')


# ---------- 2025 y 2026 ----------

def _hasta_2026(n):
    n.anotar(INN.format(25, ''), 'ro2025-9-EC', 136, 'La Corte Constitucional condicionó este artículo: el teletrabajo necesita el consentimiento del servidor público, salvo una situación excepcionalísima.')
    n.anotar('135', 'ro2025-9-EC', 136, 'La Corte Constitucional condicionó este artículo: las sentencias por delitos que hacen perder la pensión deben estar ejecutoriadas.')
    k = '38-7S'
    n.parrafo('23', k, 's) ', 's) A que el empleador público no establezca restricciones de edad', 't) A que no se establezcan')
    n.parrafo('23', k, -1, 't) A que no se establezcan límites de edad', 'Artículo 7. - Inclúyase', 'despues')
    n.suma(INN.format(24, ''), '24.1', k, 'Artículo 24.1.- Sanción', 'Artículo 8.- Añádase', n.parte('24')['ubicacion'])
    n.parrafo('81', k, -1, 'Será excepcional la jubilación obligatoria', 'CAPÍTULO III', 'despues')
    k = 'ro2025-64-5S'
    n.parrafo('17', k, -1, 'Los nombramientos provisionales señalados en los literales b.1), b.2) y b.3) podrán ser otorgados', 'Articulo 2.- Sustitúyase')
    pagina, t = pasaje(k, 'p) Atentar contra los derechos de alguna servidora', 'Artículo 3.- Refórmese')
    n.lineas('24', k, pagina, 'p) ', re.sub(r'; y,? \(…\)', '; y,', t))
    n.parrafo('27', k, 'b) ', 'b) El servidor público con discapacidad, enfermedad rara', 'k) Para los servidores')
    n.parrafo('27', k, -1, 'k) Para los servidores públicos con discapacidad que residan en Galápagos', 'Artículo 4.- Sustitúyase', 'despues')
    n.parrafo('58', k, 2, 'Se exceptúa de este porcentaje a las personas con discapacidad, enfermedades raras', 'Capitulo II De las reformas')


def _integridad(n):
    """Ley de Integridad Pública (26/06/2025), que la Corte Constitucional anuló completa el 03/10/2025: ese día vuelve el texto anterior."""
    k, r = '68-3S', {'desde': 66, 'hasta': 84}
    antes = {p['num'] or p['etiqueta']: len(p['versiones']) for p in n.partes}
    n.parrafo('5', k, 'i) ', 'i) Declaración de conflictos de interés', '2. Inclúyase como inciso final', **r)
    n.parrafo('10', k, -1, 'Las prohibiciones establecidas en el presente artículo se extenderán', '3. Sustitúyase el artículo 14', 'despues', **r)
    n.entero('14', k, 'Art. 14.- Condiciones para el reingreso', '4. Sustitúyase el literal b)', **r)
    n.parrafo('17', k, 'b) ', 'b) Provisionales: Aquellos otorgados', '5. Inclúyase', **r)
    n.parrafo('21', k, -1, 'Se faculta a las instituciones comprendidas', '6. Sustitúyase', 'despues', **r)
    n.parrafo('22', k, 'j) ', 'j) Someterse a las pruebas de confianza', '7. Sustitúyase', **r)
    n.parrafo('23', k, 'a) ', 'a) Gozar de la estabilidad laboral que la Ley determine', 'e) Recibir las indemnizaciones', **r)
    n.parrafo('23', k, 'e) ', 'e) Recibir las indemnizaciones', 'h) Ser restituidos', **r)
    n.parrafo('23', k, 'h) ', 'h) Ser restituidos en forma obligatoria', 'j) Recibir la opción', **r)
    n.parrafo('23', k, 'j) ', 'j) Recibir la opción de reingresar', '8. Elimínese', **r)
    n.lineas(INN.format(24, ''), k, 70, 'El cambio de ocupación sin autorización', '')
    n.parrafo(INN.format(25, ''), k, -1, 'Las Unidades Administradoras del Talento Humano de entidades que contraten', '10.Sustitúyase', **r)
    n.parrafo('30', k, 0, 'Art. 30.- De las comisiones de servicio con remuneración', '11.Sustitúyase', **r)
    n.lineas('30', k, 70, 0, n.numerado('30', n.texto('30').split('\n')[0]))
    n.parrafo('31', k, -1, 'La comisión de servicio sin remuneración será concedida', '12.Sustitúyase', **r)
    n.entero('44', k, 'Art. 44.- Sumario administrativo', '13.Sustitúyase', **r)
    n.parrafo('48', k, 'm) ', 'm) Haber obtenido la calificación de insuficiente', '14.En el artículo 51', **r)
    for letra, empieza, termina in (('c) ', 'c) Efectuar el control en la Función Ejecutiva', 'd) Realizar estudios técnicos'), ('d) ', 'd) Realizar estudios técnicos', 'f) Determinar la aplicación'),
                                    ('f) ', 'f) Determinar la aplicación', 'j) Establecer métodos'), ('j) ', 'j) Establecer métodos alternativos', 'l) Aplicar de oficio'), ('l) ', 'l) Aplicar de oficio', '15.Sustitúyase')):
        n.parrafo('51', k, letra, empieza, termina, **r)
    for letra, empieza, termina in (('d) ', 'd) Elaborar y aplicar obligatoriamente los manuales', 'g) Mantener actualizado'), ('g) ', 'g) Mantener actualizado y aplicar', 'j) Realizar la evaluación'),
                                    ('j) ', 'j) Realizar la evaluación del desempeño semestralmente', 'm) Poner en conocimiento'), ('m) ', 'm) Poner en conocimiento del Ministerio', '16.Sustitúyase')):
        n.parrafo('52', k, letra, empieza, termina, **r)
    n.entero('58', k, 'Art. 58.- De los contratos de servicios ocasionales', '17.Sustitúyase', **r)
    n.entero('60', k, 'Art. 60.- De la supresión de puestos', '18.Agréguese', **r)
    n.parrafo('61', k, -1, 'Todas las entidades, organismos e instituciones del sector público están obligadas', '19.Sustitúyase', 'despues', **r)
    n.entero('62', k, 'Art. 62.- Obligatoriedad del subsistema', '20. Sustitúyase', **r)
    n.parrafo('77', k, 1, 'Las evaluaciones a las y los servidores públicos se realizarán conforme', '21.Agréguese', **r)
    n.parrafo('79', k, -1, 'c) Mantener la estabilidad en el sector público', '22.Sustitúyase', 'despues', **r)
    n.entero('80', k, 'Art. 80.- Efectos de la evaluación', '23.Inclúyase', **r)
    n.suma('80', '80.1', k, 'Art. 80.1.- Procedimiento sumario', '24.Sustitúyase', **r)
    n.entero('81', k, 'Art. 81.- Estabilidad de las y los servidores', '25. Sustitúyase', **r)
    n.parrafo('82', k, 1, 'La carrera del servicio público garantizará el ascenso y promoción', '26. Sustitúyase', **r)
    pagina, t = pasaje(k, 'El monto de la indemnización, por supresión de partidas', 'DISPOSICIONES GENERALES', **r)
    n.poner('Disposición general Primera', k, pagina, 'PRIMERA.- ' + t)
    n.deroga('89', k, 160, 'Artículo 89.- Derogado por la Ley de Integridad Pública (R.O. 68, Tercer Suplemento, 26 de junio de 2025).')

    # Entre la ley y la sentencia, otra ley cambió una frase del artículo 81 que la Ley de Integridad había puesto.
    n.cambiar('81', 'ro2025-80-4S', 20, 'a partir de los sesenta y cinco (65) años', 'a partir de los sesenta (60) años')

    for p in n.partes:
        clave = p['num'] or p['etiqueta']
        if clave == '80.1':
            n.deroga(clave, '96-EC', 179, 'Artículo 80.1.- Sin efecto: la Corte Constitucional declaró inconstitucional la ley que lo agregó.')
        elif any(v['fuente']['ro'] == k for v in p['versiones']):
            n.poner(clave, '96-EC', 179, p['versiones'][antes[clave] - 1]['texto'], True)
            p['derogado'] = False
    n.anotar('81', 'ro2025-80-4S', 20, 'La Ley de Áreas Protegidas (14 de julio de 2025) mandó cambiar «a partir de los sesenta y cinco (65) años» por «a partir de los sesenta (60) años» en el segundo inciso. '
             'Esa frase era de la Ley de Integridad Pública, que quedó sin efecto el 3 de octubre de 2025; el texto que volvió a regir no la contiene con esas palabras. No hay publicación que aclare si la edad de 60 años se mantiene.')


def _2026(n):
    k = 'ro2026-212-EC'
    pagina, t = pasaje(k, 'La violencia y el acoso laboral comprende el comportamiento atentatorio a la dignidad de la persona, ejercido por una sola vez', '3. ', desde=18, hasta=18, cual=0)
    n.lineas(INN.format(24, ''), k, pagina, 1, t.split('\n')[0])


def losep():
    n = Norma()
    _hasta_2016(n)
    _2017(n)
    _hasta_2024(n)
    _hasta_2026(n)
    _integridad(n)
    _2026(n)
    return n
