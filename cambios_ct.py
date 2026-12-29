"""Código del Trabajo (codificación, Suplemento del R.O. 167, 16/12/2005), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import consolidar as c
import cambios_losep as base
from cambios_losncp import _flexible
from nucleo import lector

CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
R05 = 'ro2005-167-S'
MIOS = {
    R05: ('2005-12-16', 'Codificación del Código del Trabajo, Suplemento del R.O. 167', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGY1NGIwMzctZDM0NS00YzZlLWE5MzgtYzMzYjU3Mjk2YTFiLnBkZiJ9'),
    'ro2006-198': ('2006-01-30', 'Ley 2006-28, Registro Oficial 198', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjI0NWY4ZmMtNzJkMC00NjI3LTljZjYtYmZjMDc5NWUzM2MzLnBkZiJ9'),
    'ro2006-223': ('2006-03-07', 'Fe de erratas de la Ley 2006-28, Registro Oficial 223', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmU3ODliYTItZjFiZi00NTE5LWE0N2ItMjJhNmMzNGUzNGU1LnBkZiJ9'),
    'ro2006-250': ('2006-04-13', 'Ley 2006-39, Registro Oficial 250', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTQ3NGM4N2EtMmY3NC00NDE1LTg2NjctMTc4ODM4YTA1NjYzLnBkZiJ9'),
    'ro2006-259': ('2006-04-27', 'Ley 2006-40, Registro Oficial 259', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTNlYWM3MTItOTAwMS00MTJhLThlY2MtNjMxNjUzNWZiMjZjLnBkZiJ9'),
    'ro2006-298-S': ('2006-06-23', 'Ley 2006-48 de intermediación laboral y tercerización, Suplemento del R.O. 298', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTQ1ZjUxOTQtNWUwOS00YTcwLWE2NmUtNDEzNTNmOGEwOTYxLnBkZiJ9'),
    'ro2006-340': ('2006-08-23', 'Fe de erratas de la codificación, Registro Oficial 340', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDU4NDlhOTUtMTgxOS00MGZhLWI1ZDctNmYzZmE1YThmMTA0LnBkZiJ9'),
    'ro2006-387-S': ('2006-10-30', 'Ley 2006-60, Suplemento del R.O. 387', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzE2NGM4Y2EtMzkyZS00YmMwLWIzZTYtYzg5NDAwZWE3MmM4LnBkZiJ9'),
    'ro2007-75': ('2007-05-02', 'Ley 2007-77, Registro Oficial 75', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDI3NmE5YmMtNDhlYi00NGM2LTkzMWMtNWU1ZDY1MjE0MzU5LnBkZiJ9'),
    'ro2008-330-S': ('2008-05-06', 'Mandato Constituyente 8, Suplemento del R.O. 330', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiM2FjZTZhMzAtNjEyYi00Y2M0LThmN2QtNmQzOTBkYmFkNTg3LnBkZiJ9'),
    'ro2009-528-S': ('2009-02-13', 'Ley de licencias por maternidad y paternidad, Suplemento del R.O. 528', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2M3NzYwYjItNzFjOC00MjM2LTljMDgtMzY1MmU0MWVkZjM5LnBkZiJ9'),
    'ro2009-644-S': ('2009-07-29', 'Ley para el pago mensual del fondo de reserva, Suplemento del R.O. 644', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTRhMDliZjAtNmFlMy00NGFiLTlmM2UtOTllNWFlOGU3NWVjLnBkZiJ9'),
    'ro2010-294-2S': ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),
    'ro2010-351-S': ('2010-12-29', 'Código de la Producción, Suplemento del R.O. 351', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODk5N2JjYTAtOTQ3MC00NWNlLWFjYjktZTZhN2RmNDRkMzRiLnBkZiJ9'),
    'ro2011-372-S': ('2011-01-27', 'Sentencia 031-10-SCN-CC, Suplemento del R.O. 372', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjRiMjY3ZGQtOTlhNC00NDNhLTg2MzEtYjNhNGIxNDYwMWMxLnBkZiJ9'),
    'ro2011-393': ('2011-02-25', 'Resolución de la Corte Nacional de Justicia, Registro Oficial 393', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjBhOWZkMzktY2Q2Yy00YzYxLTk0YjQtMjcxYzFlMTEwMWY1LnBkZiJ9'),
    'ro2011-597-S': ('2011-12-15', 'Sentencia 012-11-SCN-CC, Suplemento del R.O. 597', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmZiY2I0MjQtOGU4YS00YzhhLWEzNDgtZDRkM2ExZDdjY2M1LnBkZiJ9'),
    'ro2012-797-2S': ('2012-09-26', 'Ley para la Defensa de los Derechos Laborales, Segundo Suplemento del R.O. 797', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTEzMjRiNDYtOTBjNy00NjBlLTg5OTItOTIxMGVmOGI1MzI3LnBkZiJ9'),
    'ro2014-180-S': ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    '332-2S': ('2014-09-12', 'Código Orgánico Monetario y Financiero, Segundo Suplemento del R.O. 332', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDIwM2NhZGUtMzY2Yy00ZWIzLTgzZmQtZDI5Yzg3NGY3ZjU0LnBkZiJ9'),
    'ro2015-483-3S': ('2015-04-20', 'Ley para la Justicia Laboral, Tercer Suplemento del R.O. 483', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmEyNGZkODktNmU5NC00YzUyLTkxZjQtZjY1ZmZjNGZjMWE2LnBkZiJ9'),
    'ro2015-506-S': ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    'ro2016-720-S': ('2016-03-28', 'Ley para la Promoción del Trabajo Juvenil, Suplemento del R.O. 720', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiN2RmYjMyMmQtODEzNy00MzY2LWEyODctYTIyMGE5OWQyMTJmLnBkZiJ9'),
    'ro2016-906-S': ('2016-12-20', 'Ley reformatoria a la LOSEP y al Código del Trabajo, Suplemento del R.O. 906', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjY4NDI5OTEtNmU1Zi00NDNmLWE4OTgtYmU2MWVjNTUyZjRkLnBkZiJ9'),
    'ro2017-1008-S': ('2017-05-19', 'Ley reformatoria a las leyes que rigen el sector público, Suplemento del R.O. 1008', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzcyNjI1ZGQtNDFkMy00NmEyLWIzZWEtY2Q3NDVjMDZhYzU4LnBkZiJ9'),
    'ro2017-116-S': ('2017-11-09', 'Ley para prevenir el acoso laboral, Suplemento del R.O. 116', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDM1ZDJhZTgtZTYyZC00OTg3LWJlY2YtYjVhY2IwOTA1ZmI0LnBkZiJ9'),
    'ro2018-175-S': ('2018-02-05', 'Ley para erradicar la violencia contra las mujeres, Suplemento del R.O. 175', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWY4OGU1NWYtZGY1YS00NTcyLTgxNzUtNzIzYTVlNmJhZWUyLnBkZiJ9'),
    'ro2018-40-EC': ('2018-04-06', 'Sentencia 002-18-SIN-CC, Edición Constitucional del R.O. 40', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDRlZWViMWUtNmJiNy00YjIzLWFhODItYTkyNzM3Y2ZhMzU1LnBkZiJ9'),
    '309-S': ('2018-08-21', 'Ley para el Fomento Productivo, Suplemento del R.O. 309', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDMxY2EwMGItMzllZS00MDdiLWE0MzAtNjk4ZDQzMmM3Yzk5LnBkZiJ9'),
    'ro2019-517-S': ('2019-06-26', 'Ley reformatoria al Código Orgánico General de Procesos, Suplemento del R.O. 517', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDgzM2ZhYzQtYzYwZS00MjEzLWFhY2ItMTUyNWMzMmM5NWFjLnBkZiJ9'),
    'ro2020-229-S': ('2020-06-22', 'Ley de Apoyo Humanitario, Suplemento del R.O. 229', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiODE0MTc5NWItOTk2My00MTdmLWExMjctMDI1ZWQ3OTY0Njk0LnBkZiJ9'),
    'ro2021-502-S': ('2021-07-26', 'Resolución 07-2021 de la Corte Nacional de Justicia, Suplemento del R.O. 502', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWYxZGU0ZmItNzc4NC00MDQ3LThlNTMtN2Q4NWU0N2RhOWQwLnBkZiJ9'),
    'ro2021-231-EC': ('2021-11-04', 'Sentencia 36-19-IN/21, Edición Constitucional del R.O. 231', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDQxMmUwZWMtMDYzNS00NDBiLThmMmUtYjc1ODRhMGE2YmNiLnBkZiJ9'),
    'ro2022-44-2S': ('2022-04-18', 'Resolución 03-2022 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 44', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDVmMWM0MjUtZDc2Mi00MzQzLWJiNDEtNzJkODljZmViNzYyLnBkZiJ9'),
    'ro2023-222-S': ('2023-01-04', 'Ley de las Juventudes, Suplemento del R.O. 222', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDNmOTYyNTItYjQwOS00NWE3LTg3MzMtMGFmMzI2YTFkZjFhLnBkZiJ9'),
    'ro2023-234-S': ('2023-01-20', 'Ley para impulsar la Economía Violeta, Suplemento del R.O. 234', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTkxNjkzYjktN2IwMy00ZGMxLWE3MDctZTg0MWE5ZDAxMDIwLnBkZiJ9'),
    'ro2023-242-S': ('2023-02-01', 'Ley reformatoria al Código del Trabajo, Suplemento del R.O. 242', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzgzM2ViZGEtMjMzZC00NDllLThiYzYtYmQ1N2ViYWViOGE3LnBkZiJ9'),
    'ro2023-309-S': ('2023-05-12', 'Ley del Derecho al Cuidado Humano, Suplemento del R.O. 309', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGJmMWM2MmMtNTViMy00NDA0LTk2ZWYtMjBmNDRmODA1MDU4LnBkZiJ9'),
    'ro2024-543-S': ('2024-04-23', 'Resolución 02-2024 de la Corte Nacional de Justicia, Suplemento del R.O. 543', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjVmMWU4Y2UtZjE0Yy00MWVhLWE3YzItNDI1Yjc5MWJmNzgwLnBkZiJ9'),
    'ro2024-559-S': ('2024-05-16', 'Ley para erradicar la violencia y el acoso en el trabajo, Suplemento del R.O. 559', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzVkOWJiMDctZjA0Ni00MjI5LWEzOTYtMzcyNTgzNDhmYTI2LnBkZiJ9'),
    'ro2024-588-3S': ('2024-06-27', 'Ley de reparación a familiares de víctimas de femicidio, Tercer Suplemento del R.O. 588', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjk3NGIxZDMtODkzMS00MTU3LThmYmMtOGQ0MGNiNTA0MDcxLnBkZiJ9'),
    'ro2024-685-7S': ('2024-11-18', 'Resolución 18-2024 de la Corte Nacional de Justicia, Séptimo Suplemento del R.O. 685', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2M0N2U1ZjUtZmRlMS00MmYyLTg0MDktOWNiMDYxYWNjNWQ5LnBkZiJ9'),
    'ro2024-690-S': ('2024-11-25', 'Resolución 19-2024 de la Corte Nacional de Justicia, Suplemento del R.O. 690', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDQyYmY1YzYtY2QwZC00OWZiLTg3ZTQtMjM3MTljY2FmODQxLnBkZiJ9'),
    'ro2025-745-6S': ('2025-02-17', 'Resolución 02-2025 de la Corte Nacional de Justicia, Sexto Suplemento del R.O. 745', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGFkZGU3ZGMtMTMzMS00YWE5LTk5ZDEtNzQ5MTFjNzAxNWQ0LnBkZiJ9'),
    'ro2025-9-EC': ('2025-03-28', 'Sentencia 49-20-IN/25, Edición Constitucional del R.O. 9', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDQzOTg2MDItOWFlYS00OTQ0LThiYzktMWQxYTYxODBjMmRhLnBkZiJ9'),
    '38-7S': ('2025-05-14', 'Ley sobre discriminación por edad, Séptimo Suplemento del R.O. 38', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjQ4ODM4ZjYtMzMwNi00YWYyLTllZjEtYmZiOTFlYzQxNmY4LnBkZiJ9'),
    'ro2025-64-5S': ('2025-06-20', 'Ley sobre derechos laborales de personas con discapacidad y enfermedades catastróficas, Quinto Suplemento del R.O. 64', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOWMxY2Q4ZjktYTIzOS00Nzc1LTg2YTAtNTJhN2FkMGU0NGFjLnBkZiJ9'),
    'ro2025-94-2S': ('2025-08-01', 'Ley para dignificar el trabajo del hogar, Segundo Suplemento del R.O. 94', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTNmMGZkZGEtYzY2ZC00NzFmLTk1OTMtYmQ2ZmYzMTFkMmUzLnBkZiJ9'),
    'ro2025-159-6S': ('2025-11-07', 'Resolución 16-2025 de la Corte Nacional de Justicia, Sexto Suplemento del R.O. 159', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNThjMTk5NTMtOGUxYS00YWY5LWFlYzEtMDFhYTU5MDdjYWY5LnBkZiJ9'),
    'ro2026-212-EC': ('2026-04-09', 'Sentencia 99-22-IN/26, Edición Constitucional del R.O. 212', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODQ5YjU5ZWYtMDNmZC00OTAyLTg3YzctZTA4M2I4NTcwMjdlLnBkZiJ9'),
    'ro2026-286-S': ('2026-05-18', 'Resolución 04-2026 de la Corte Nacional de Justicia, Suplemento del R.O. 286', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDcyYzQ3YTQtNzE1Mi00MzljLWFmZmYtMTYwYzkxYTcwNWM4LnBkZiJ9'),
}
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})
c.RIGE.setdefault('ro2014-180-S', '2014-08-10')  # ciento ochenta días después de publicarse
c.RIGE.setdefault('ro2015-506-S', '2016-05-22')  # doce meses después de publicarse, salvo el abandono (art. 634)


# ---------- leer párrafos ----------

_LEIDOS = {}
_ITEM = re.compile(r'(?:\d{1,3}(?:\.\d{1,2})*(?:\.-?|\)|a\.) ?|(?:[a-zñ]|ll|[ivx]{2,4})(?:\.\d{1,2})?[.)]-? ?|[-•] |Art[íi]culo\.? ?\d+\s?\.? ?-|Art\. ?\d+)')


def _canal(lineas, ancho):
    """Dónde está el espacio entre las dos columnas; None si la página va a una sola."""
    mejor = None
    for x in range(int(0.40 * ancho), int(0.60 * ancho)):
        n = sum(1 for l in lineas if l[0] < x - 1 and l[2] > x + 1)
        if mejor is None or n < mejor[0]:
            mejor = [n, x, x]
        elif n == mejor[0] and x == mejor[2] + 1:
            mejor[2] = x
    if not mejor or mejor[0] > 0.12 * max(1, len(lineas)):
        return None
    if not any(l[0] > mejor[2] - 3 for l in lineas) or sum(l[0] >= mejor[2] - 2 for l in lineas) < 3:
        return None
    return mejor[2]


def _hoja(pagina, tablas):
    """[columnas de filas (y, izquierda, derecha, texto, es tabla)] de una página, sin encabezado ni número."""
    ancho, alto = pagina.rect.width, pagina.rect.height
    cajas, filas_tabla = [], []
    if tablas:
        for t in pagina.find_tables().tables:
            cajas.append(t.bbox)
            for celdas, r in zip(t.extract(), t.rows):
                celdas = [re.sub(r'\s+', ' ', x.translate(lector.LIGADURAS)).strip() for x in celdas if x and x.strip()]
                if celdas:
                    filas_tabla.append((r.bbox[1], t.bbox[0], t.bbox[2], ' | '.join(celdas), True))
    lineas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).translate(lector.LIGADURAS))
            x0, y0, x1, y1 = l['bbox']
            if abs(l['dir'][0]) < 0.99 or not t.strip() or (y0 < 0.115 * alto or y0 > 0.925 * alto) and base._CABECERA.match(t.strip()):
                continue
            if any(a - 2 <= (x0 + x1) / 2 <= d + 2 and s - 2 <= (y0 + y1) / 2 <= i + 2 for a, s, d, i in cajas):
                continue
            lineas.append((x0, y0, x1, y1, t))
    canal = _canal(lineas, ancho)
    columnas = [lineas] if canal is None else [[x for x in lineas if x[0] < canal - 2], [x for x in lineas if x[0] >= canal - 2]]
    sale = []
    for i, columna in enumerate(columnas):
        filas = []
        for x in sorted(columna, key=lambda x: (x[1] + x[3]) / 2):
            y = (x[1] + x[3]) / 2
            if filas and abs(filas[-1][0] - y) < 4:
                filas[-1][1].append(x)
            else:
                filas.append((y, [x]))
        limpias = []
        for y, f in filas:
            f.sort(key=lambda x: x[0] - x[2])
            quedan = []
            for x in f:
                if sum(max(0, min(x[2], q[2]) - max(x[0], q[0])) for q in quedan) < 0.5 * (x[2] - x[0]):
                    quedan.append(x)
            quedan.sort()
            limpias.append((y, quedan[0][0], quedan[-1][2], re.sub(r'\s+', ' ', ' '.join(q[4].strip() for q in quedan)).strip(), False))
        limpias += [x for x in filas_tabla if canal is None or (x[1] >= canal - 2) == bool(i)]
        sale.append(sorted(limpias))
    return sale


def parrafos(clave, desde=1, hasta=None, tablas=()):
    """[(página, párrafo)] de una publicación con texto digital, a una o dos columnas."""
    import pymupdf
    sale = []  # [página, texto, renglón corto, es tabla]
    archivo = c.FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
    with lector.UNO, pymupdf.open(archivo) as doc:
        for n in range(desde, min(hasta or len(doc), len(doc)) + 1):
            if (clave, n) not in _LEIDOS:
                _LEIDOS[clave, n] = _hoja(doc[n - 1], n in tablas)
            for filas in _LEIDOS[clave, n]:
                saltos = sorted(b[0] - a[0] for a, b in zip(filas, filas[1:]) if not a[4] and not b[4])
                normal = saltos[len(saltos) // 4] if saltos else 12
                borde = max((f[2] for f in filas if not f[4]), default=0)
                for i, (y, x0, x1, t, tabla) in enumerate(filas):
                    corto = x1 < borde - 25
                    if tabla or sale and sale[-1][3] or not sale:
                        sale.append([n, t, corto, tabla])
                        continue
                    previo = sale[-1][1]
                    fin = re.search(r'(?:[.;:][”"\'’]?|[;,] [yo],?)$', previo)
                    item = bool(_ITEM.match(t))
                    if i == 0:  # cambio de columna o de página: manda cómo termina el párrafo anterior
                        nuevo = bool(fin) and (sale[-1][2] or item or bool(re.match(r'["“¿]?[A-Z0-9ÁÉÍÓÚÑ]', t)) and not previo.endswith(',')) and not re.match(r'[a-záéíóúñ]{2,}[ ,]', t)
                    else:
                        nuevo = y - filas[i - 1][0] > 1.45 * normal or bool(fin) and item
                    if nuevo and not fin and re.match(r'[a-záéíóúñ]{2,}[ ,]', t):
                        nuevo = False
                    if re.search(r'\bArts?\.$', previo):  # «el Art.» y su número quedaron en renglones distintos
                        nuevo = False
                    if _CABEZA.fullmatch(t):  # título suelto después de un artículo sin punto final
                        nuevo = True
                    if nuevo:
                        sale.append([n, t, corto, False])
                    else:
                        sale[-1][1] = previo[:-1] + t if re.search(r'[a-záéíóúñ]-$', previo) and t[0].islower() else previo + t if re.search(r'\d-$', previo) and t[0].isdigit() else f'{previo} {t}'
                        sale[-1][2] = corto
    return [(n, re.sub(r'(?<=[A-ZÁÉÍÓÚa-záéíóúñ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], t)) for n, t, _, _ in sale]


# ---------- la publicación original ----------

_CLASES = ('LIBRO', 'TITULO', 'CAPITULO', 'SECCION', 'PARAGRAFO')
_CABEZA = re.compile(r'(LIBRO|T[IÍ]TULO|T[ií]tulo|CAP[IÍ]TULO|Cap[ií]tulo|SECCI[OÓ]N|Secci[oó]n|PAR[AÁ]GRAFO|Par[aá]grafo) (?:[IVXL]+|\d+(?:ro|do|to|mo|vo|no|o)\.?|PRELIMINAR|FINAL|[ÚU]NICO)(?= |$)')
_SUBTITULO = re.compile(r'[IVX]{1,4}$')  # divisiones de un parágrafo
_ARTICULO = re.compile(r'Art(?:[íi]culo)?\s?\.?\s?(\d+)\s?(?:\.\s?[-–]*|-)\s*')


def repartir(pares):
    """[(etiqueta, num, ubicación, página, texto)] de los artículos de un código, desde sus párrafos."""
    sale, arbol, esperado, ultimo = [], {}, 1, ''
    for n, t in pares:
        m = _CABEZA.match(t) or _SUBTITULO.match(t)
        if m:
            t, *resto = re.split(rf' (?=Art\. {esperado}\.-)', t, maxsplit=1)
            nivel = _CLASES.index(lector.sin_tildes(m[1]).upper()) if m.re is _CABEZA else len(_CLASES)
            arbol = {**{k: v for k, v in arbol.items() if k < nivel}, nivel: t}
            if not resto:
                ultimo = t
                continue
            t = resto[0]
        m = _ARTICULO.match(t)
        if m and int(m[1]) == esperado:
            esperado += 1
            sale.append([f'Art. {m[1]}', m[1], ' · '.join(arbol[k] for k in sorted(arbol)), n, [f'Artículo {m[1]}.- {t[m.end():]}']])
        elif not m and (_CABEZA.fullmatch(ultimo) or _SUBTITULO.fullmatch(ultimo)):  # el nombre del capítulo quedó en el renglón siguiente
            arbol[max(arbol)] += f' {t}'
        elif sale:
            sale[-1][4].append(t)
        ultimo = t
    return sale


# Tablas que el lector parte mal: [(cómo sale, cómo está en la página)]. Vistas en las páginas 18, 20, 28, 51 y 52.
TABLAS = {
    '131': [(r'A PARTIR VALOR A REMANENTE[^\n]*', 'A PARTIR DEL 1 DE ENERO | VALOR A INCORPORARSE US$ | REMANENTE DE COMPONENTES SALARIALES EN PROCESO DE INCORPORACIÓN US$\n2001 | 8.00 | 32.00\n2002 | 8.00 | 24.00\n2003 | 8.00 | 16.00\n2004 | 8.00 | 8.00\n2005 | 8.00 | 0.00')],
    '139': [(r'LÍMITES MÁXIMOS DE LIBRAS CARGA[^\n]*', 'LÍMITES MÁXIMOS DE CARGA | LIBRAS\nVarones hasta 16 años | 35\nMujeres hasta 18 años | 20\nVarones de 16 a 18 años | 50\nMujeres de 18 a 21 años | 25\nMujeres de 21 años o más | 50')],
    '218': [(r'EDAD AL DETERMINAR LA RENTA \| COEFICIENTE VALOR\nACTUAL DE LA\nRENTA VITALICIA\nUNITARIA ANUAL', 'EDAD AL DETERMINAR LA RENTA | COEFICIENTE VALOR ACTUAL DE LA RENTA VITALICIA UNITARIA ANUAL')],
    '438': [(r'PARÁLISIS \| %\nCOMPLETAS POR LESIONES DE NERVIOS PERIFÉRICOS', 'PARÁLISIS COMPLETAS POR LESIONES DE NERVIOS PERIFÉRICOS | %'),
            (r'conforme a esta \| 15\ntabla, un', 'conforme a esta tabla, un | 15'),
            (r'íntegro fisiológica y\nanatómicamente', 'íntegro fisiológica y anatómicamente'),
            (r'parálisis, \| 200\nretracciones cicatriciales y rigideces de los dedos medio, anular y meñique, así como en los casos\nde retracciones de la aponeurosis palmar, de la mano, que interese esos mismos dedos, se\naumentará hasta el',
             'parálisis, retracciones cicatriciales y rigideces de los dedos medio, anular y meñique, así como en los casos de retracciones de la aponeurosis palmar, de la mano, que interese esos mismos dedos, se aumentará hasta el | 200'),
            (r'OJOS % 178\. Extracción[^\n]*', 'OJOS | %\n178. Extracción de un ojo | 45\n179. Estrechamiento concéntrico del campo visual, con conservación de treinta grados de un ojo | 10\n180. En los dos ojos, de | 10 a 20\n'
             '181. Estrechamiento concéntrico del campo visual, con visión únicamente de 10 grados o menos, de un ojo, de | 10 a 15\n182. De los dos ojos, de | 50 a 60'),
            (r'DE LA NORMAL 191\.', 'DE LA NORMAL\n191.')],
}


def original():
    pares = parrafos(R05, 2, 73, tablas=(28, 48, 49, 50, 51, 52, 53, 54))
    donde = {x: next(i for i, (_, t) in enumerate(pares) if t.startswith(x)) for x in ('TÍTULO PRELIMINAR', 'DISPOSICIÓN GENERAL.-', 'DISPOSICIONES TRANSITORIAS', 'ARTÍCULO FINAL.-')}
    sale = [(*x[:4], '\n'.join(x[4])) for x in repartir(pares[donde['TÍTULO PRELIMINAR']:donde['DISPOSICIÓN GENERAL.-']])]
    if [x[1] for x in sale] != [str(i) for i in range(1, 638)]:
        raise ValueError('La codificación de 2005 debe tener los artículos 1 a 637')
    n, t = pares[donde['DISPOSICIÓN GENERAL.-']]
    sale.append(('Disposición general', '', 'Disposición general', n, t))
    origen = ''
    for n, t in pares[donde['DISPOSICIONES TRANSITORIAS'] + 1:donde['ARTÍCULO FINAL.-']]:
        m = re.match(r'([A-ZÉ]+)\.- ', t)
        if m:
            sale.append((f'Disposición transitoria {base.ordinal(m[1])}', '', f'Disposiciones transitorias · {origen}', n, t))
        elif t.startswith('De la Ley '):
            origen = t.rstrip(':.')
        else:
            sale[-1] = (*sale[-1][:4], sale[-1][4] + '\n' + t)
    n, t = pares[donde['ARTÍCULO FINAL.-']]
    sale.append(('Artículo final', '', 'Artículo final', n, t))
    return sale


# ---------- piezas ----------

_TRANSCRITOS = {}
INN = 'Art. innumerado (después del {}){}'


def _paginas(clave, desde, hasta):
    """[(página, párrafo)]: de la transcripción hecha a la vista si la publicación es una imagen; si no, de su texto digital."""
    archivo = next((f for f in (c.FUENTES / f'transcripcion-{x}-{clave}.txt' for x in ('ct', 'cc')) if f.is_file()), None)
    if not archivo:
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
    t = re.sub(r'\s*["“]\s*$', '', junto[a:b].strip())
    if t.count('”') > t.count('“') or t.count('"') % 2:
        t = re.sub(r'\s*[”"]\s*[.;,]?\s*$', '', t)
    return next(n for i, n in reversed(inicio) if i <= a), t.replace('\u0301', '').strip()


class Codigo(base.Norma):
    """Código dividido con `repartir`, con las órdenes de `cambios_losep` leídas con `pasaje`."""

    SIGLA, NOMBRE, ORIGEN, MIOS, TABLAS = 'CT', 'Código del Trabajo', R05, MIOS, TABLAS

    @staticmethod
    def leer():
        return original()

    def __init__(self):
        super().__init__()
        for num, arreglos in self.TABLAS.items():
            for patron, bien in arreglos:
                self.retocar(num, patron, bien)

    def entero(self, num, clave, empieza, termina=None, **k):
        """El artículo se sustituye completo."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        self.poner(num, clave, pagina, self.numerado(num, t))

    def suma(self, tras, num, clave, empieza, termina=None, ubicacion=None, **k):
        """Artículo nuevo después de otro."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        self._nueva(num, f'Art. {num}', self.numerado(num, t), clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def suma_inn(self, tras, etiqueta, clave, empieza, termina=None, ubicacion=None, **k):
        """Artículo nuevo sin número."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        self.sin_num(tras, etiqueta, clave, pagina, SIN_NUMERO + _INNUMERADO.sub('', t, count=1), ubicacion)

    def parrafo(self, num, clave, i, empieza, termina=None, modo='cambia', cuantos=1, **k):
        """El inciso `i` (o los `cuantos` desde `i`) cambia por la cita, o la cita entra después."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        self.lineas(num, clave, pagina, i, t, modo, cuantos)

    def quita(self, num, clave, pagina, motivo='Derogado por el {}.'):
        p = self.parte(num)
        rotulo = f'Artículo {num}' if p['num'] else re.sub(r'^Art\. ', 'Artículo ', p['etiqueta'])
        fecha = MESES.fecha(self.MIOS[clave][0])
        self.deroga(num, clave, pagina, f'{rotulo}.- ' + motivo.format(f'{self.MIOS[clave][1]}, {fecha}'))
        p['epigrafe'] = 'Sin vigencia'

    def vuelve(self, num, clave, pagina, texto):
        """Un artículo derogado que otra ley repone."""
        self.poner(num, clave, pagina, texto)
        self.parte(num)['derogado'] = False

    # Estas publicaciones ponen el punto final después de cerrar las comillas (”.): el punto es del artículo.
    PUNTO = ('ro2006-250', 'ro2017-116-S', 'ro2015-506-S', 'ro2015-526-2S')

    def poner(self, num, clave, pagina, texto, *resto, **mas):
        if clave in self.PUNTO:
            antes = set(self.texto(num).split('\n')) if any(p['num'] == num for p in self.partes) else set()
            texto = '\n'.join(x + '.' if x not in antes and '|' not in x and re.search(r'[a-záéíóúñ0-9]$', x) else x for x in texto.split('\n'))
        return super().poner(num, clave, pagina, texto, *resto, **mas)

    def desde(self, num, dia):
        """Esta versión rige desde un día propio, distinto del resto de su publicación."""
        v = self.parte(num)['versiones'][-1]
        publicada = c.DOCS[v['fuente']['ro']][0]
        v['desde'] = dia
        v.pop('publicado', None)
        if dia != publicada:
            v['publicado'] = publicada

    def titulo(self, viejo, nuevo):
        """Una ley cambió el nombre de un capítulo: la ubicación muestra el vigente."""
        hallados = [p for p in self.partes if viejo in p['ubicacion']]
        if not hallados:
            raise ValueError(f'Ningún título dice «{viejo}»')
        for p in hallados:
            p['ubicacion'] = p['ubicacion'].replace(viejo, nuevo)


class MESES:
    NOMBRES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()

    @classmethod
    def fecha(cls, iso):
        a, m, d = iso.split('-')
        return f'{int(d)} de {cls.NOMBRES[int(m) - 1]} de {a}'


SIN_NUMERO = 'Art. (...).- '
_INNUMERADO = re.compile(r'^(?:Art[íi]culo|Art)\s?\.?\s?(?:\(?[.…\s]+\)?)\s?\.?\s?[-–]*\s*')


# ---------- 2006 a 2012 ----------

def _2006(n):
    k = 'ro2006-198'
    n.parrafo('42', k, '2. ', '2.- Instalar las fábricas', '2. Sustitúyase el numeral 33')
    n.parrafo('42', k, '33. ', '33.- El empleador público o privado', '3. Sustitúyase el numeral 35')
    n.parrafo('42', k, -1, '35.- Las empresas e instituciones', 'Art. 2.- A continuación', 'despues')
    # La ley cita los artículos 352 y 409 con la numeración anterior; la fe de erratas (R.O. 223) aclara que son el 346 y el 403, y que el numeral 35 se agrega.
    donde = n.parte('346')['ubicacion'].split(' · ')[0].replace('TÍTULO III DE LAS MODALIDADES DEL TRABAJO', 'TÍTULO innumerado DEL TRABAJO PARA PERSONAS CON DISCAPACIDAD')
    d1, d2, d3 = (INN.format(346, f', discapacidad {i}') for i in (1, 2, 3))
    n.suma_inn('346', d1, k, 'Art.… El Estado garantizará la inclusión', 'Art.… De la prevención', donde)
    n.suma_inn(d1, d2, k, 'Art.… De la prevención', 'Art.… La contratación, el desempeño', donde)
    n.suma_inn(d2, d3, k, 'Art.… La contratación, el desempeño', 'Art. 3.- Sustitúyase', donde)
    pagina, t = pasaje(k, 'Art. 409.- Prescripción de las acciones', 'DISPOSICION TRANSITORIA')
    n.poner('403', k, pagina, n.numerado('403', t))
    n.anotar('403', 'ro2006-223', 39, 'La Ley 2006-28 lo llamó «artículo 409», con la numeración anterior a la codificación de 2005; la fe de erratas aclaró que es el 403.')

    k = 'ro2006-250'
    n.lineas('19', k, 10, 'k) ', 'k) Los que se celebren con adolescentes que han cumplido quince años, incluidos los de aprendizaje; y,\nl) En general, los demás que se determine en la ley.')
    if pasaje(k, 'k) Los que se celebren', 'El actual literal k)')[1] not in n.texto('19'):
        raise ValueError('R.O. 250: el literal k) no es igual al publicado')
    n.lineas('19', k, 10, 'j) ', 'j) Los que se pacten por horas;')
    n.parrafo('20', k, -1, 'En el caso que el empleador no cumpliere', 'Art. 3.- Sustitúyese', 'despues')
    n.entero('35', k, 'Art. 35.- Quienes pueden contratar', 'Art. 4.- Sustitúyese')
    n.entero('134', k, 'Art. 134.- Prohibición del trabajo', 'Art. 5.- En el artículo 135')
    n.cambiar('135', k, 10, 'que contrataren menores', 'que contrataren mayores de quince años y menores')
    n.cambiar('135', k, 10, 'instrucción primaria', 'instrucción básica')
    n.parrafo('135', k, -1, 'Ningún menor dejará de concurrir', 'Art. 6.- Sustitúyese', 'despues')
    n.entero('136', k, 'Art. 136.- Límite de la jornada', 'Art. 7.- Sustitúyese')
    n.entero('138', k, 'Art. 138.- Trabajos prohibidos a menores', 'Art. 8.- En el artículo 139')
    n.cambiar('139', k, 11, 'menores', 'adolescentes de quince años', 2)
    i = n.texto('139').split('\n').index('LÍMITES MÁXIMOS DE CARGA | LIBRAS')
    n.lineas('139', k, 11, i + 1, 'Varones de 15 a 18 años | 25 libras\nMujeres de 15 a 18 años | 20 libras\nMujeres de 21 años o más | 25 libras', cuantos=5)
    n.cambiar('141', k, 11, 'empleen trabajadores menores', 'empleen trabajadores mayores de dieciocho años y menores')
    n.cambiar('144', k, 11, 'las personas menores', 'las personas mayores de dieciocho años y menores')
    n.quita('146', k, 11, 'Derogado por la {}.')
    n.entero('147', k, 'Art. 147.- Registro especial', 'Art. 13.- En el artículo 148')
    n.parrafo('148', k, -1, 'Sin perjuicio de las sanciones previstas', 'Art. 14.- En el título', 'despues')
    n.cambiar('149', k, 12, 'enfermedades de menores', 'enfermedades de adolescentes')
    n.cambiar('149', k, 12, 'del reglamento aprobado,', 'del reglamento aprobado o lo prescrito en el TITULO V del LIBRO I del Código de la Niñez y Adolescencia,')
    n.cambiar('151', k, 12, 'el Consejo Nacional de la Niñez y Adolescencia,', 'los jueces de la niñez y adolescencia y las juntas cantonales de protección de derechos,')
    n.cambiar('151', k, 12, 'menores de edad', 'adolescentes menores de quince años')
    n.parrafo('151', k, -1, 'El Comité Nacional para la Erradicación Progresiva del Trabajo Infantil (CONEPTI) se encargará', 'Art. 16.- Sustitúyese', 'despues')
    pagina, t = pasaje(k, 'Art. 156.- Otras sanciones', 'Art. 17.- En el artículo 158')
    n.lineas('156', k, pagina, 0, n.numerado('156', t))
    n.cambiar('158', k, 12, ', al adolescente;', ', al adolescente y los mecanismos de transferencia de los conocimientos al aprendiz;')
    pagina, t = pasaje(k, '4. La declaración del empleador', 'Art. 18.- Sustitúyese')
    n.lineas('158', k, pagina, -1, t, 'despues')
    n.anotar('158', k, 12, 'La ley manda agregar este texto «como numeral 4», aunque el artículo ya tenía un numeral 4 y no ordena renumerarlo: por eso hay dos.')
    n.entero('168', k, 'Art. 168.- Aprendizaje y remuneración', 'Art. 19.- Al artículo 262')
    n.parrafo('262', k, 1, 'La edad mínima para el trabajo doméstico', 'Art. 20.- En el artículo 268', 'despues')
    n.cambiar('268', k, 12, 'Si es menor impúber estará el empleador obligado a darle instrucción primaria.', pasaje(k, 'Si es adolescente que ha cumplido quince años, el empleador', 'Art. 21.- En el artículo 616')[1])
    n.parrafo('616', k, 1, 'El adolescente mayor de quince años y menor de dieciocho', 'b) Añádese como inciso final', cuantos=2)
    n.parrafo('616', k, -1, 'En la fase de ejecución de una sentencia definitiva', 'Art. 22.- En el artículo 381', 'despues')
    n.cambiar('381', k, 13, 'menores de edad', 'menores de quince años', 2)
    n.anotar('381', k, 13, 'La Ley 2006-39 también mandó cambiar en los artículos 381 y 402 «Tribunal de Menores» por «Juez de la Niñez y Adolescencia». La codificación de 2005 ya no decía «Tribunal de Menores» en ninguno de los dos, '
             'así que esa orden no cambió ninguna palabra.')

    k, tras = 'ro2006-259', '156'
    marcas = ['Art. .... Para los efectos del examen médico', 'Art. ... Todos los menores que laboren', 'Art. ... Previo a la incorporación', 'Art. ... Una vez practicado', 'Art. ... Los trabajadores en general', 'Art. 2.- El numeral 10']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.suma_inn(tras, INN.format(156, f', {i}'), k, a, b, desde=3, hasta=4)
        tras = INN.format(156, f', {i}')
    pagina, t = pasaje(k, '10. Disponer a los inspectores', 'Dada, en la ciudad', desde=3, hasta=4)
    n.lineas('542', k, pagina, '10. ', t + '\n11. Las demás atribuciones determinadas por la ley.')

    _intermediacion(n)
    n.cambiar('216', 'ro2006-340', 40, 'remuneración básica mínima unificada medio', 'remuneración básica unificada media')
    n.suma_inn('304', INN.format(304, ''), 'ro2006-387-S', 'Art. … El Estado Ecuatoriano garantizará la protección social', 'Dada, en la ciudad')
    pagina, t = pasaje('ro2007-75', 'Art. 113.- Derecho a la decimocuarta remuneración', 'Art. 2.- La presente Ley')
    n.lineas('113', 'ro2007-75', pagina, 0, n.numerado('113', t))


def _intermediacion(n):
    """La ley de junio de 2006 agregó un capítulo al final del Título III y un artículo después del 557; el Mandato 8 derogó todo."""
    k = 'ro2006-298-S'
    donde = 'TÍTULO III DE LAS MODALIDADES DEL TRABAJO · CAPÍTULO innumerado DE LA INTERMEDIACION LABORAL Y DE LA TERCERIZACION DE SERVICIOS COMPLEMENTARIOS'
    ps = parrafos(k, 2, 8)
    a = next(i for i, (_, t) in enumerate(ps) if t.startswith('Art. ...- Definiciones'))
    b = next(i for i, (_, t) in enumerate(ps) if t.startswith('Art. 2.- A continuación del artículo 557'))
    partes = []
    for pagina, t in ps[a:b]:
        if t.startswith('Art. ...- '):
            partes.append([pagina, [SIN_NUMERO + t[10:]]])
        else:
            partes[-1][1].append(t)
    if len(partes) != 21:
        raise ValueError(f'R.O. 298: {len(partes)} artículos en el capítulo de intermediación')
    tras = '346'
    for i, (pagina, t) in enumerate(partes, 1):
        etiqueta = INN.format(346, f', intermediación {i}')
        n.sin_num(tras, etiqueta, k, pagina, re.sub(r'”\.?$', '', '\n'.join(t)), donde)
        tras = etiqueta
    n.suma_inn('557', INN.format(557, ''), k, 'Art. … Del servicio de colocación de empleo', 'DISPOSICIONES GENERALES')


def _hasta_2012(n):
    k, motivo = 'ro2008-330-S', 'Derogado por el {}.'
    for p in [p['etiqueta'] for p in n.partes if ', intermediación ' in p['etiqueta']] + [INN.format(557, '')]:
        n.quita(p, k, 7, motivo)
    pasaje(k, 'los artículos 11 literal h), 14 literal g), 17 la frase: “por horas” incisos sexto al décimotercero, 19 literal j), 41 inciso 2º', 'SEGUNDA:')  # la orden
    for num, literal in (('11', 'h) '), ('14', 'g) '), ('19', 'j) ')):
        n.lineas(num, k, 7, literal, '')
    n.cambiar('17', k, 7, 'de temporada y por horas.-', 'de temporada.-')
    if not n.texto('17').split('\n')[5].startswith('Son contratos por hora') or len(n.texto('17').split('\n')) != 13:
        raise ValueError('Artículo 17: los incisos sexto a décimotercero no están donde deben')
    n.lineas('17', k, 7, 5, '', cuantos=8)
    n.lineas('41', k, 7, 1, '')
    n.cambiar('100', k, 7, ' o intermediarios', '', n.texto('100').count(' o intermediarios'))

    k = 'ro2009-528-S'
    pagina, t = pasaje(k, 'Toda mujer trabajadora tiene derecho a una licencia', 'Art. 5.- A continuación del artículo 152')
    n.poner('152', k, pagina, 'Artículo 152.- ' + t)
    n.parte('152')['epigrafe'] = ''  # la ley lo sustituyó por un texto sin título
    n._nueva('152.2', 'Art. 152.2', SIN_NUMERO + _INNUMERADO.sub('', pasaje(k, 'Art… Licencia por Adopción.-', 'Art… Licencia con sueldo')[1]), k, 5, n.parte('152')['ubicacion'], '152')
    n.parte('152.2')['epigrafe'] = 'Licencia por Adopción'
    n.suma_inn('152.2', INN.format(152, ''), k, 'Art… Licencia con sueldo a las trabajadoras', 'DISPOSICION GENERAL UNICA')

    k = 'ro2009-644-S'
    pasaje(k, '1.- En el artículo 95, luego de la palabra “utilidades” inclúyase las palabras “el pago mensual del fondo de reserva,”', 'DISPOSICION GENERAL')
    n.cambiar('95', k, 5, 'el porcentaje legal de utilidades, los viáticos', 'el porcentaje legal de utilidades, el pago mensual del fondo de reserva, los viáticos')
    n.cambiar('95', k, 5, 'la decimotercera, decimocuarta remuneraciones, decimoquinto y decimosexto sueldos, componentes', 'la decimotercera y decimocuarta remuneraciones, componentes')
    n.cambiar('201', k, 5, 'mensual o anualmente', 'mensual')
    n.anotar('201', k, 5, 'La ley ordena eliminar «o anualmente»; el texto queda «serán depositadas mensual en el Instituto», como resulta de aplicar la orden.')
    n.cambiar('201', k, 5, 'afiliado a dicho Instituto.', 'afiliado a dicho Instituto ' + pasaje(k, 'y en el caso de que el trabajador haya decidido no recibirla', 'DISPOSICION GENERAL')[1])

    k = 'ro2010-294-2S'  # disposiciones finales Tercera y Cuarta: «en todas las disposiciones legales»
    senres = r'Secretaría Nacional Técnica de Desarrollo de Recursos Humanos y Remuneraciones del Sector Público -SENRES-'
    n.en_toda(k, 35, [(r'\ba la ' + senres, 'al Ministerio de Relaciones Laborales'), (r'\bla ' + senres, 'el Ministerio de Relaciones Laborales'),
                      (r'Constitución Política de la República', 'Constitución de la República'), (r'\bde los servidores públicos\b', 'de las servidoras y servidores públicos'),
                      (r'Ley Orgánica de Servicio Civil y Carrera Administrativa y de Unificación y Homologación de las Remuneraciones del Sector Público', 'Ley Orgánica de Servicio Público')])

    k = 'ro2010-351-S'
    n.parrafo('81', k, -1, 'Se entiende por Salario Básico la retribución', '2. A continuación del Art. 105', 'despues', desde=48)
    n.suma('105', '105.1', k, 'Art. 105.1.- Previo acuerdo', '3. En el segundo inciso', desde=48)
    n.cambiar('17', k, 48, 'ciento ochenta días continuos dentro', 'ciento ochenta días continuos o discontinuos dentro')
    x = n.texto('17').split('\n')
    n.lineas('17', k, 48, 1, x[1] + ' ' + pasaje(k, 'El sueldo o salario que se pague en los contratos eventuales', 'Al final del tercer inciso', desde=48)[1])
    n.lineas('17', k, 48, 2, x[2] + ' ' + pasaje(k, 'El sueldo o salario que se pague en los contratos ocasionales', '4. A continuación', desde=48)[1])
    n.suma('23', '23.1', k, 'Art. 23.1.- El Ministerio del ramo', '5. En el segundo inciso', desde=48)
    n.cambiar('95', k, 48, 'la decimotercera y decimocuarta remuneraciones,', 'la decimotercera y decimocuarta remuneraciones, la compensación económica para el salario digno,')

    x = n.texto('581').split('\n')  # inconstitucionalidad del inciso segundo
    i = next(i for i, y in enumerate(x) if y.startswith('Si una de las partes ha obtenido directamente documentos'))
    if pasaje('ro2011-372-S', 'Si una de las partes ha obtenido directamente', '”, contraviene', desde=35, cual=-1)[1] not in x[i]:
        raise ValueError('Artículo 581: el inciso no es el que cita la sentencia')
    n.lineas('581', 'ro2011-372-S', 35, i, '')
    k = 'ro2012-797-2S'
    n.parrafo('104', k, -1, 'En todos los procesos que siga el Servicio de Rentas Internas', 'Artículo 4.- Sustitúyase', 'despues')
    n.parrafo('155', k, 2, 'Durante los doce (12) meses posteriores al parto', 'Artículo 5.- Derógase')
    n.quita('269', k, 6, 'Derogado por la {}.')
    n.suma_inn('268', INN.format(268, ''), k, 'Art. … .- A los empleados y trabajadores domésticos', 'Artículo 7.- Añádase')


# ---------- 2014 a 2018 ----------

def _justicia_laboral(n):
    k = 'ro2015-483-3S'
    n.entero('11', k, 'Art. 11.- Clasificación', 'Artículo 2.- Sustitúyase')
    n.entero('14', k, 'Art. 14.- Contrato tipo', 'Artículo 3.- Sustitúyase')
    n.entero('15', k, 'Art. 15.- Período de prueba', 'Artículo 4.- A continuación')
    n.suma('16', '16.1', k, 'Art. 16.1.- Del contrato por obra', 'Artículo 5.- Sustitúyase')
    n.entero('19', k, 'Art. 19.- Contrato escrito obligatorio', 'Artículo 6.- Sustitúyanse')
    pagina, t = pasaje(k, 'Art. 20.- Cruce de información', 'Artículo 7.- En el título')
    n.lineas('20', k, pagina, 0, n.numerado('20', t), cuantos=2)
    n.titulo('Parágrafo 2do. De los contratos de enganche, de grupo y de equipo', 'Parágrafo 2do. De los contratos de grupo y de equipo')
    for num in ('24', '25', '26', '27', '28', '29', '30'):
        n.quita(num, k, 4, 'Derogado por la {}.')
    n.parrafo('42', k, '7. ', '7. Llevar un registro de trabajadores', '2. En numeral 33')
    n.cambiar('42', k, 4, pasaje(k, 'El contrato laboral deberá ser escrito e inscrito en la Inspección', 'Artículo 10.- En el párrafo 4')[1] + ' ', '')
    n.titulo('Parágrafo 4to. De la política de salarios', 'Parágrafo 4to. De las políticas de trabajo y salarios')
    n.entero('118', k, 'Art. 118.- Consejo Nacional de Trabajo', 'Artículo 12.- Sustitúyase')
    n.entero('119', k, 'Art. 119.- Atribuciones', 'Artículo 13.– En los artículos')
    for num in ('81', '117', '120', '121', '122', '123', '124', '125', '126', '127'):
        t = n.texto(num)
        if 'Consejo Nacional de Salarios' in t:
            n.poner(num, k, 5, t.replace('Consejo Nacional de Salarios', 'Consejo Nacional de Trabajo y Salarios'), True)
    n.parrafo('32', k, 1, 'En consecuencia, el empleador no podrá despedir', 'Artículo 15.- A continuación')
    n.suma('97', '97.1', k, 'Art. 97.1.- Límite en la distribución', 'Artículo 16.- Sustitúyase')
    n.entero('100', k, 'Art. 100.- Utilidades para las personas', 'Artículo 17.- Sustitúyase')
    n.entero('103', k, 'Art. 103.- Unificación de utilidades', 'Artículo 18.- A continuación')
    n.suma('103', '103.1', k, 'Art. 103.1.- Empresas Vinculadas', 'Artículo 19.- Sustitúyase')
    n.entero('104', k, 'Art. 104.- Determinación de utilidades', 'Artículo 20.- Sustitúyase')
    n.entero('106', k, 'Art. 106.- Utilidades no cobradas', 'Artículo 21.- Sustitúyase')
    n.entero('111', k, 'Art. 111.- Derecho a la décima tercera', 'Artículo 22.- Sustitúyase')
    n.entero('113', k, 'Art. 113.- Derecho a la decimocuarta', 'Artículo 23. - A continuación')
    n.suma('133', '133.1', k, 'Art. 133.1.- Límites a Brechas', 'Artículo 24.- En el artículo 154')
    n.cambiar('154', k, 7, ' ni de desahucio,', ',')
    n.lineas('154', k, 7, -1, '')
    cuarto = INN.format(156, ', 4')
    n.cambiar(cuarto, k, 7, ' ' + pasaje(k, 'Este certificado deberá acompañarse al contrato', 'Artículo 26.- Sustitúyase')[1], '')
    n.parrafo('169', k, '9. ', '9. Por desahucio presentado', 'Artículo 27.- Al final')
    n.cambiar('173', k, 7, 'ascendientes o descendientes;', 'ascendientes o descendientes. ' + pasaje(k, 'En caso de que las injurias sean discriminatorias', 'Artículo 28.- En el artículo 175')[1])
    n.cambiar('175', k, 7, 'desahuciar ni ', '')
    n.quita('181', k, 7, 'Derogado por la {}.')
    pagina, t = pasaje(k, 'Art. 184.- Desahucio.- Es el aviso', '2. Sustitúyase el segundo inciso')
    n.lineas('184', k, pagina, 0, n.numerado('184', t))
    n.parrafo('184', k, 1, 'También se pagará la bonificación de desahucio', 'Artículo 31.- Sustitúyase')
    n.entero('185', k, 'Art. 185.- Bonificaciones por desahucio', 'Artículo 32.- Deróguese')
    n.quita('186', k, 8, 'Derogado por la {}.')
    n.entero('187', k, 'Art. 187.- Garantías para dirigentes', 'Artículo 34.- Deróguese')
    n.quita('189', k, 8, 'Derogado por la {}.')
    n.suma('195', '195.1', k, 'Art. 195.1.- Prohibición de despido', 'Art. 195.2.- Acción')
    n.suma('195.1', '195.2', k, 'Art. 195.2.- Acción', 'Art. 195.3.- Efectos')
    n.suma('195.2', '195.3', k, 'Art. 195.3.- Efectos', 'Artículo 36.- Agréguese')
    n.parrafo('220', k, -1, 'El contrato colectivo ampara a todos', 'Artículo 37.- En el título', 'despues')
    n.cambiar('233', k, 9, 'Prohibición de despido y desahucio de', 'Prohibición de despido de')
    n.cambiar('233', k, 9, 'desahuciar ni despedir', 'despedir')
    n.quita('264', k, 9, 'Derogado por la {}.')
    n.entero('265', k, 'Art. 265.- Modalidad contractual', 'Artículo 40.- Deróguese')
    n.quita('266', k, 9, 'Derogado por la {}.')
    n.cambiar('275', k, 9, ' Una copia del registro se enviará a la Dirección de Empleo y Recursos Humanos.', '')
    n.quita('277', k, 9, 'Derogado por la {}.')
    n.cambiar('283', k, 9, pasaje(k, 'que los empleadores se hayan inscrito en el registro', 'Artículo 44.- En el párrafo')[1].rstrip('”. ') + ' ', '')
    n.cambiar('285', k, 9, ', debidamente registrado en el Ministerio de Trabajo y Empleo,', ',')
    n.entero('310', k, 'Art. 310.- Causas para la terminación', 'Artículo 46.- Deróguense')
    for num in ('311', '312'):
        n.quita(num, k, 9, 'Derogado por la {}.')
    n.entero('452', k, 'Art. 452.- Prohibición de despido', 'Artículo 48.- Sustitúyase')
    n.entero('455', k, 'Art. 455.- Indemnización por despido ilegal', 'Artículo 49.- En el artículo 459')
    n.parrafo('459', k, '3. ', '3. La directiva del comité de empresa', '2. Sustitúyase el número 4')
    n.parrafo('459', k, '4. ', '4. La directiva del Comité de Empresa', 'Artículo 50.- Sustitúyase')
    n.parrafo('462', k, '5. ', '5. Responder y rendir cuentas', 'Artículo 51.- En el número 2')
    n.cambiar('497', k, 9, 'despidiere o desahuciare a', 'despidiere a')
    n.parrafo('539', k, 0, 'El Ministerio rector del trabajo ejercerá la rectoría', 'Artículo 53.- En el número 5', 'despues')
    n.cambiar('545', k, 9, ', y notificar los desahucios, de acuerdo', ', de acuerdo')
    n.quita('560', k, 9, 'Derogado por la {}.')
    for num in ('562', '563'):
        n.quita(num, k, 10, 'Derogado por la {}.')
    n.entero('624', k, 'Art. 624.- Trámite de desahucio', 'Artículo 57.- Sustitúyase')
    n.entero('566', k, 'Art. 566.- Competencia de la Corte Nacional', 'Artículo 58.- En el primer inciso')
    n.cambiar('630', k, 10, 'Para la recaudación de las multas se', 'Para la recaudación de las multas y de las utilidades a favor de personas trabajadoras y ex trabajadoras señaladas en el artículo 104 de este Código se')
    n.parrafo('224', k, -1, 'Los contratos colectivos de trabajo que se celebren en el sector público', 'CAPÍTULO II', 'despues', desde=10)


DEROGA_COGEP = (568, 570, 574, 576, *range(578, 588), 590, 591, 592, 593, *range(596, 606), *range(607, 615), 616, 618, 619, 620)


def _cogep(n):
    """El Código Orgánico General de Procesos rige desde el 22 de mayo de 2016."""
    k = 'ro2015-506-S'
    pagina, t = pasaje(k, 'OCTAVA.- Deróguense los artículos 568', 'del Código del Trabajo, codificación', desde=70)
    if tuple(map(int, re.findall(r'\d+', t))) != DEROGA_COGEP:
        raise ValueError('La lista de artículos que deroga el COGEP no es la publicada')
    n.entero('6', k, 'Art. 6.- Leyes supletorias', '2. Agréguese en el artículo 153', desde=66)
    n.parrafo('153', k, -1, 'La o el juzgador dispondrá el reintegro', '3. Sustitúyase el artículo 491', 'despues', desde=66)
    n.entero('491', k, 'Art. 491.- Atribuciones del Ministerio', '4. Añádase', desde=66)
    n.cambiar('571', k, 67, 'sólo como excepción.', 'sólo como excepción previa.')
    n.entero('572', k, 'Art. 572.- Trámite de excusa', '6. Sustitúyase', desde=66)
    n.entero('575', k, 'Art. 575.- Trámite de las controversias', '7. Sustitúyase', desde=66)
    n.entero('577', k, 'Art. 577.- Solicitud y práctica', '8. Sustitúyase', desde=66)
    n.parrafo('606', k, 1, 'En tal caso, una vez consignado', '9. Sustitúyase', desde=66)
    for num in DEROGA_COGEP:
        n.quita(str(num), k, pagina)
    n.en_toda(k, 62, [(r'\bdel Código de Procedimiento Civil\b', 'del Código Orgánico General de Procesos'), (r'\bCódigo de Procedimiento Civil\b', 'Código Orgánico General de Procesos'),
                      (r'\bjuicio verbal sumario\b', 'procedimiento sumario')])


def _hasta_2018(n):
    n.en_toda('ro2014-180-S', 121, [(r'\bCódigo Penal\b', 'Código Orgánico Integral Penal')])
    n.parrafo('36', '332-2S', -1, 'Exceptúase de la solidaridad señalada en el inciso anterior', 'Séptima.-', 'despues', desde=85, hasta=86)
    _justicia_laboral(n)
    # Las normas del COGEP sobre el abandono rigieron desde su publicación (disposición final segunda).
    n.entero('634', 'ro2015-506-S', 'Art. 634.- Término para la declaratoria', 'SÉPTIMA.- Sustitúyase', desde=66)
    n.desde('634', '2015-05-22')
    k = 'ro2016-720-S'
    donde = n.parte('34')['ubicacion'].rsplit(' · ', 1)[0] + ' · Parágrafo 3o Del contrato de trabajo juvenil'
    n.suma('34', '34.1', k, 'Art. 34.1.- Trabajo Juvenil', 'Art. 34.2.-', donde)
    n.suma('34.1', '34.2', k, 'Art. 34.2.- Condiciones', 'Art. 34.3.-', donde)
    n.suma('34.2', '34.3', k, 'Art. 34.3.- Aporte', 'Art. 34.4.-', donde)
    n.suma('34.3', '34.4', k, 'Art. 34.4.- Verificación', 'Artículo 4.- A continuación', donde)
    n.suma('47', '47.1', k, 'Art. 47.1.- En casos excepcionales', 'Art. 47.2.-')
    n.suma('47.1', '47.2', k, 'Art. 47.2.- Jornada prolongada', 'Artículo 5.- A continuación')
    pagina, t = pasaje(k, 'Artículo … .- Licencia o permiso sin remuneración para el cuidado', 'CAPÍTULO III')
    n._nueva('152.1', 'Art. 152.1', SIN_NUMERO + _INNUMERADO.sub('', t), k, pagina, n.parte('152')['ubicacion'], '152')
    n.parte('152.1')['epigrafe'] = 'Licencia o permiso sin remuneración para el cuidado de los hijos'
    _cogep(n)
    k = 'ro2016-906-S'
    n.cambiar('65', k, 3, '2 y 3 de noviembre y 25 de diciembre.', '2 y 3 de noviembre, 25 de diciembre y los días lunes y martes de carnaval.')
    n.parrafo('65', k, -1, 'Cuando los días feriados de descanso obligatorio establecidos en este Código', 'DISPOSICIONES GENERALES', 'despues')
    n.suma_inn('247', INN.format(247, ''), 'ro2017-1008-S', 'Art….- La negociación y contratación colectiva en el sector público', 'DISPOSICIONES GENERALES', desde=8)

    k = 'ro2017-116-S'
    pagina, t = pasaje(k, 'Definición de acoso laboral: debe entenderse', 'Artículo 5: En el artículo 42', cual=-1)
    n._nueva('46.1', 'Art. 46.1', SIN_NUMERO + t.rstrip('.') + '.', k, pagina, n.parte('46')['ubicacion'], '46')
    n.parte('46.1')['epigrafe'] = 'Definición de acoso laboral'
    n.lineas('42', k, 4, -1, '36. ' + pasaje(k, 'Implementar programas de capacitación y políticas', 'Artículo 6. En el artículo 44')[1] + '.', 'despues')
    n.lineas('44', k, 4, -1, 'm) ' + pasaje(k, 'El cometimiento de actos de acoso laboral o la autorización', 'Artículo 7. En el artículo 46')[1] + '.', 'despues')
    n.lineas('46', k, 4, -1, 'j) ' + pasaje(k, 'El cometimiento de actos de acoso laboral hacia un compañero', 'Artículo 8. En el artículo 172')[1] + '.', 'despues')
    n.cambiar('172', k, 4, 'en trabajos permanentes; y,', 'en trabajos permanentes;')
    n.cambiar('172', k, 4, 'dictámenes médicos.', 'dictámenes médicos; y,')
    n.lineas('172', k, 4, -1, '8. ' + pasaje(k, 'Por el cometimiento de acoso laboral, ya sea', 'Artículo 9. En el artículo 173')[1] + '.', 'despues')
    n.cambiar('173', k, 4, 'remuneración pactada; y,', 'remuneración pactada;')
    n.cambiar('173', k, 4, 'en el contrato o convenio.', 'en el contrato o convenio y,')
    n.lineas('173', k, 4, -1, '4. ' + pasaje(k, 'En casos de sufrir acoso laboral, cometido', 'Artículo 10.- En el artículo 545')[1] + '.', 'despues')
    n.cambiar('545', k, 5, 'normas de este Código; y,\n8. Las demás', 'normas de este Código;\n8. ' + pasaje(k, 'En los casos de acoso laboral, podrá disponer', 'DISPOSICIÓN FINAL')[1].split('”')[0] + '; y,\n9. Las demás')

    n.parrafo('42', 'ro2018-175-S', '9. ', '10. Conceder a las trabajadoras víctimas de violencia', 'SEGUNDA.- Después del segundo inciso', 'despues', desde=27)
    n.anotar('42', 'ro2018-175-S', 27, 'La ley de 2018 puso el número 10 al numeral que agregó después del 9, sin renumerar los siguientes: por eso hay dos numerales 10.')
    k = 'ro2018-40-EC'
    n.quita('97.1', k, 103, 'Sin efecto: la Corte Constitucional declaró inconstitucional el artículo que lo agregó ({}), con efectos desde el período fiscal 2017.')
    n.entero('459', k, 'Art. 459.- Constitución del comité de empresa', '5.3. La modulación')
    n.entero('112', '309-S', 'Art. 112. Exclusión de la decimotercera', 'SECCIÓN DÉCIMO SÉPTIMA', desde=25, hasta=25)


# ---------- 2019 a 2026 ----------

def _hasta_2026(n):
    n.entero('195.2', 'ro2019-517-S', 'Art. 195.2.- Acción de despido ineficaz', 'SEGUNDA: Agregase')
    k = 'ro2020-229-S'
    n.suma_inn('16', INN.format(16, ''), k, 'Artículo (…).- Del teletrabajo.-', 'Segunda.- Añádase', desde=24, cual=0)
    n.parrafo('363', k, -1, '4. Síndromes respiratorios agudos', 'Tercera.- Agréguese', 'despues', desde=24)
    n.cambiar('155', 'ro2021-231-EC', 68, 'posteriores al parto, la jornada', pasaje('ro2021-231-EC', 'a partir de que haya concluido su licencia por maternidad', ', la jornada de la madre lactante', desde=68, hasta=68)[1] + ', la jornada')
    k = 'ro2023-222-S'
    pagina, t = pasaje(k, 'Trabajo Juvenil.- El contrato de trabajo juvenil', '2. Agréguese los siguientes incisos')
    n.poner('34.1', k, pagina, 'Artículo 34.1.- ' + t)
    n.parrafo('42', k, 'El becario, al regresar al país', 'Los permisos por estudios se otorgarán hasta tres horas', 'SEGUNDA.- REFORMA A LA LEY', 'despues', desde=22)
    k = 'ro2023-234-S'
    n.suma('42', '42.1', k, 'Art. 42.1.- Prácticas prohibidas', 'Artículo 23.- Sustitúyase')
    n.entero('79', k, 'Artículo 79.- Igualdad de remuneración', 'Artículo 24.- Luego')
    antes = n.texto('152')
    n.parrafo('152', k, 0, 'No obstante la madre podrá, de común acuerdo', 'Artículo 25.- A continuación', 'despues')
    n.suma_inn('154', INN.format(154, ''), k, 'Art. (...).- Licencia con remuneración por el período de lactancia', 'Sección III')
    k = 'ro2023-242-S'
    n.parrafo('42', k, '25. ', '25. Pagar al trabajador reemplazante', 'Artículo 2.- Sustitúyase')
    n.entero('57', k, 'Art. 57.- División de la jornada', 'Artículo 3.- Añádase')
    n.parrafo('58', k, -1, 'La autoridad judicial establecerá la legalidad', 'DISPOSICIÓN TRANSITORIA', 'despues')

    k = 'ro2023-309-S'  # deroga los artículos 24 y 25 de la Ley de Economía Violeta, que habían cambiado el 152 y agregado uno después del 154
    pasaje(k, 'PRIMERA.- Deróguese el artículo 24 incorporado en la Ley Orgánica para impulsar la Economía Violeta', 'SEGUNDA.- Deróguese el artículo 25')
    n.poner('152', k, 22, antes, True)
    n.cambiar('152', k, 21, 'con remuneración por diez días por el nacimiento', 'con remuneración por quince (15) días por el nacimiento')
    n.anotar('152', k, 21, 'La ley manda cambiar en el segundo párrafo «plazo de diez días» por «plazo de quince (15) días»; el párrafo decía «por diez días», sin la palabra «plazo».')
    n.quita(INN.format(154, ''), k, 23, 'Sin efecto: la {}, derogó el artículo 25 de la Ley para impulsar la Economía Violeta, que lo había agregado.')
    n.entero('152.1', k, 'Art. 152.1.- Licencia o permiso sin remuneración', 'TERCERA.- En el tercer párrafo')
    n.cambiar('155', k, 22, 'Durante los doce (12) meses', 'Durante los quince (15) meses')
    n.entero('152.2', k, 'Art. 155.2.- Licencia por Adopción', 'CAPÍTULO III')
    n.anotar('152.2', k, 22, 'El Registro Oficial le puso el número 155.2, pero la orden es sustituir el segundo artículo agregado después del 152. En 2024 otra ley ya lo cita como 152.2.')

    k = 'ro2024-559-S'
    pagina, t = pasaje(k, 'Art. 42, núm. 26.- Acordar con los trabajadores', 'Artículo 2.- En el Código')
    n.lineas('42', k, pagina, '26. ', t.replace('Art. 42, núm. 26.- ', '26. '))
    n.cambiar('42', k, 15, 'modalidades del acoso laboral', 'modalidades de Violencia y Acoso Laboral')
    n.cambiar('44', k, 15, 'actos de acoso laboral', 'actos de Violencia y Acoso Laboral')
    pagina, t = pasaje(k, 'Art. 46.1. Violencia y acoso.-', 'Artículo 3.- En el Código')
    n.poner('46.1', k, pagina, 'Artículo 46.1.- ' + t[len('Art. 46.1. '):])
    n.cambiar('172', k, 16, 'cometimiento de acoso laboral', 'cometimiento de Violencia y Acoso laboral')
    n.cambiar('173', k, 16, 'En casos de sufrir acoso laboral', 'En casos de sufrir Violencia y Acoso Laboral')
    n.cambiar('173', k, 16, 'haber sufrido acoso laboral', 'haber sufrido Violencia y Acoso Laboral')
    n.parrafo('545', k, '8. ', '8. En los casos de violencia y acoso laboral comprobados', 'CAPÍTULO II', cuantos=2)
    pagina, t = pasaje('ro2024-588-3S', 'Art. 152.3.- Licencia o permiso sin remuneración', 'DISPOSICIÓN FINAL')
    n._nueva('152.3', 'Art. 152.3', 'Artículo 152.3.- ' + t[len('Art. 152.3.- '):], 'ro2024-588-3S', pagina, n.parte('152')['ubicacion'], '152.2')

    k = '38-7S'
    n.suma('42.1', '42.2', k, 'Art. 42.2.- Reglas', 'Artículo 2.- Inclúyase')
    n.suma('42.2', '42.3', k, 'Artículo 42.3.- Obligación', 'Artículo 3.- Inclúyase')
    n.suma('42.3', '42.4', k, 'Artículo 42.4.- Sanción', 'Artículo 4.- Inclúyase')
    n.parrafo('44', k, -1, 'n) Prohíbase establecer restricciones', 'Artículo 5.- Inclúyase', 'despues')
    n.parrafo('46', k, -1, 'El postulante o trabajador que se sienta vulnerado', 'CAPÍTULO II', 'despues')
    k = 'ro2025-64-5S'
    n.parrafo('42', k, -1, '37. Adaptación del Puesto de Trabajo', 'Artículo 11.- Agréguese', 'despues')
    n.suma('152.3', '152.4', k, 'Artículo 152.4 Incentivos no Económicos', 'DISPOSICIÓN GENERAL')
    k = 'ro2025-94-2S'
    n.titulo('Capítulo I Del servicio doméstico', 'Capítulo I Trabajo remunerado del Hogar')
    n.entero('262', k, 'Artículo 262.- Definición', 'Artículo 3.- Agréguese')
    n.suma('262', '262.1', k, 'Artículo 262.1.- Garantía de cuidado', 'Artículo 4.- Sustitúyase')
    n.entero('263', k, 'Artículo 263.- Exclusión', 'Artículo 5.- Agréguese')
    pagina, t = pasaje(k, 'Artículo 266.- Recepción temprana', 'DISPOSICIONES TRANSITORIAS')
    n.vuelve('266', k, pagina, t)
    k = 'ro2026-212-EC'
    pagina, t = pasaje(k, 'La violencia y el acoso laboral comprende el comportamiento atentatorio a la dignidad de la persona, ejercido por una sola vez', '2. Declarar la inconstitucionalidad', desde=17, hasta=18, cual=0)
    n.lineas('46.1', k, pagina, 1, t.split('\n')[0])


def _avisos(n):
    """Sentencias y precedentes obligatorios que fijan cómo se entiende un artículo sin cambiar sus palabras."""
    corte, nota = 'Precedente obligatorio de la Corte Nacional de Justicia: ', n.anotar
    nota('95', 'ro2011-393', 31, corte + 'para el pago de indemnizaciones, los bonos o subsidios de comisariato y de transporte que se paguen cada mes forman parte de la remuneración.')
    nota('440', 'ro2011-597-S', 38, 'La Corte Constitucional declaró que la última parte del inciso cuarto no es contraria a la Constitución, siempre que se lea en su tenor literal: los empleadores no pueden pedir la suspensión o disolución de una asociación de trabajadores.')
    nota('452', 'ro2022-44-2S', 8, corte + 'la protección contra el despido empieza con la notificación al inspector del trabajo; la notificación al empleador es solo informativa.')
    nota('595', 'ro2024-685-7S', 22, corte + 'si la demanda cuestiona el contenido del acta de finiquito, el juez debe revisarla aunque el trabajador no la impugne de forma expresa.')
    nota('188', 'ro2025-745-6S', 7, corte + 'la indemnización por despido intempestivo se calcula con la última remuneración percibida, siempre que sea la más favorable: puede ser la del mes anterior o la del mismo mes del despido.')
    nota('184', 'ro2025-745-6S', 14, 'Resolución 03-2025 de la Corte Nacional de Justicia: el trabajador que decide terminar la relación laboral por separación o retiro voluntario no puede cobrar, además, la bonificación por desahucio del inciso segundo.')
    nota('169', 'ro2020-229-S', 26, 'La Ley de Apoyo Humanitario interpretó el numeral 6: el caso fortuito o la fuerza mayor deben estar ligados al cese total y definitivo de la actividad económica del empleador, y hay imposibilidad solo cuando el trabajo no puede hacerse ni por medios físicos '
         'ni por medios alternativos o telemáticos. La Corte Constitucional (Sentencia 49-20-IN/25, Edición Constitucional del R.O. 9, 28 de marzo de 2025) precisó que esa interpretación no impide al empleador realizar después cualquier actividad económica, la misma u otra.')
    nota('201', 'ro2024-543-S', 33, corte + 'si el trabajador cobraba el fondo de reserva cada mes, lo reclama en juicio laboral contra el empleador; si lo acumulaba en el IESS, lo reclama ante el IESS. '
         'Además, la reforma de 2009 mandó eliminar «o anualmente»: por eso el texto dice «serán depositadas mensual en el Instituto».')
    nota('216', 'ro2025-159-6S', 12, 'Precedentes obligatorios de la Corte Nacional de Justicia: 1) la pensión no puede ser mayor que la remuneración mensual promedio que ganó el trabajador en el último año, no que el salario básico general (Resolución 07-2021, Suplemento del R.O. 502, 26 de julio de 2021); '
         '2) los gobiernos autónomos provinciales y municipales aplican todas las reglas de este artículo y solo regulan por ordenanza el contenido de la regla 2, dentro de sus límites (Resolución 19-2024, Suplemento del R.O. 690, 25 de noviembre de 2024); '
         '3) el fondo de reserva cuenta siempre en el haber individual de jubilación, y de ese fondo se rebaja lo que el empleador depositó en el IESS o entregó al trabajador por fondo de reserva (Resolución 16-2025).')
    nota('218', 'ro2026-286-S', 56, 'Resolución 04-2026 de la Corte Nacional de Justicia: el fondo global de jubilación patronal, cuando hay acuerdo de las partes, se calcula con los acuerdos ministeriales vigentes al terminar la relación laboral; si terminó antes de que existieran, '
         'con las pensiones proyectadas hasta los 89 años según esta tabla, más el año adicional del artículo 217.')
    nota('628', 'ro2008-330-S', 5, 'El artículo 7 del Mandato Constituyente 8 fija otras multas para las violaciones de ese Mandato y de este Código que no tengan sanción especial: de tres a veinte sueldos o salarios básicos unificados, impuestas por el Director Regional del Trabajo.')


def ct():
    n = Codigo()
    _2006(n)
    _hasta_2012(n)
    _hasta_2018(n)
    _hasta_2026(n)
    _avisos(n)
    return n
