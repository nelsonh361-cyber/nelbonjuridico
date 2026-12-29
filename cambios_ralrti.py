"""Reglamento para la aplicación de la Ley de Régimen Tributario Interno (Decreto Ejecutivo 374, Suplemento del R.O. 209, 08/06/2010), con todas sus versiones por fecha.
"""
import re
import unicodedata

import cambios_erjafe as e
import consolidar as c

NOMBRE = 'Reglamento para la aplicación de la Ley de Régimen Tributario Interno'
_SITIO = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
MIOS = {
    'ro2010-209-S': ('2010-06-08', 'Decreto Ejecutivo 374, Suplemento del R.O. 209', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWUwZmFkNjAtNzdhMi00ODk5LTg2YzUtYzc0ZjgzNzdlOTZjLnBkZiJ9'),
    'ro2011-608-4S': ('2011-12-30', 'Decreto Ejecutivo 987, Cuarto Suplemento del R.O. 608 (ejemplar conservado por la FAO)', 'https://faolex.fao.org/docs/pdf/ecu111961.pdf'),
    'ro2012-648-S': ('2012-02-27', 'Decreto Ejecutivo 1061, Suplemento del R.O. 648 (transcripción del día, conservada por el Congreso del Perú)', 'https://www2.congreso.gob.pe/sicr/cendocbib/con4_uibd.nsf/05433052F8702FBD05257B5C0074D8F8/$FILE/2-REGLAMENTO-A-LA-LEY-DE-ECONOMIA-POPULAR-Y-SOLIDARIA.pdf'),
    'ro2011-434': ('2011-04-26', 'Decreto Ejecutivo 732, R.O. 434', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzQzY2I3MjItODZjNi00YzhmLWJmOGEtM2RhYjBmY2M2MDg1LnBkZiJ9'),
    'ro2011-498': ('2011-07-25', 'Decreto Ejecutivo 825, R.O. 498', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjI0YmI3NzAtNTUzMS00NDIzLTgzODgtMmQ2YjJjYzBmZGEzLnBkZiJ9'),
    'ro2012-618': ('2012-01-13', 'Decreto Ejecutivo 986, R.O. 618', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWQ0NzZmYTQtZDQ5Ny00MTg1LWFmYWQtZmRmYTc4YWE3YjhlLnBkZiJ9'),
    'ro2012-647-S': ('2012-02-25', 'Decreto Ejecutivo 1062, Suplemento del R.O. 647', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDk5NzY1ZjctMWQ2ZS00NDk3LTg0NjEtOWUzNWUxMGNjMTFiLnBkZiJ9'),
    'ro2012-727': ('2012-06-19', 'Decreto Ejecutivo 1180, R.O. 727', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODMwNzI3NTEtZmVhMS00OGE4LTg5NDYtMTM1MTc3MWM1Njc0LnBkZiJ9'),
    'ro2013-877': ('2013-01-23', 'Decreto Ejecutivo 1414, R.O. 877', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjQ0YjJmODUtMWE1My00NjEzLTkyZDQtMTQ4ZWZhOTI0ZWJmLnBkZiJ9'),
    'ro2013-145-2S': ('2013-12-17', 'Decreto Ejecutivo 171, Segundo Suplemento del R.O. 145', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzY3NTNlNjItZmRiZS00NDIyLWExNjctMGVmYmU2ZDI1ODk1LnBkZiJ9'),
    'ro2014-407-3S': ('2014-12-31', 'Decreto Ejecutivo 539, Tercer Suplemento del R.O. 407', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWZhZDcxZjctZDBjNy00MzBlLWFlOWQtNGQ5MjM2MmQwOTQ4LnBkZiJ9'),
    'ro2015-448': ('2015-02-28', 'Decreto Ejecutivo 580, R.O. 448', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWM4NTAzYjUtMmRiMC00YjhhLWE3MzUtYzZiYjJkM2VjZTU3LnBkZiJ9'),
    'ro2015-647-S': ('2015-12-11', 'Decreto Ejecutivo 844, Suplemento del R.O. 647', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDc4YTZjYTItOGU1OS00YmNkLWExNDQtMmU0N2Y1ZWQwNzA0LnBkZiJ9'),
    'ro2015-660-2S': ('2015-12-31', 'Decretos Ejecutivos 866 y 869, Segundo Suplemento del R.O. 660', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDNhNjk4NDEtMTA4Yi00MTViLTk2YzItMjc0NThhNDk5Y2FlLnBkZiJ9'),
    'ro2016-665': ('2016-01-08', 'Fe de erratas, R.O. 665', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDVjNWY5NjctZWU2Yi00MmI1LWJjMDUtZjA2ZDg1MWFjZWExLnBkZiJ9'),
    'ro2016-736-S': ('2016-04-19', 'Decreto Ejecutivo 973, Suplemento del R.O. 736', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTdhMzNiNjMtNjQ2ZS00N2QwLTg1NGMtYThmMjI5ZTZiNmJiLnBkZiJ9'),
    'ro2016-771-S': ('2016-06-08', 'Decreto Ejecutivo 1064, Suplemento del R.O. 771', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOWQxMTAzZjMtYjE3Yi00MzI5LWI5YWQtZDEyNThjMWRjZTk4LnBkZiJ9'),
    'ro2016-774-2S': ('2016-06-13', 'Decreto Ejecutivo 1073, Segundo Suplemento del R.O. 774', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzU2ZTlhY2EtZmM0My00MWI5LTg3OTMtN2RlMTQ2ZWYwMzEzLnBkZiJ9'),
    'ro2017-918-S': ('2017-01-09', 'Decreto Ejecutivo 1287, Suplemento del R.O. 918', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTRmMGI0ZjEtMTA2YS00ZDY5LWFmODYtZjM2Zjc3YzJmMDc5LnBkZiJ9'),
    'ro2017-971-S': ('2017-03-27', 'Decreto Ejecutivo 1343, Suplemento del R.O. 971', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmRjMmJjZTgtNDdhOS00OWFiLTkxNmItZTFiOWJlYmVlZjYzLnBkZiJ9'),
    'ro2018-230-2S': ('2018-04-26', 'Decreto Ejecutivo 377, Segundo Suplemento del R.O. 230', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWZhZWRmNjUtMTI4NC00NGFhLTljMzYtM2I1NDNkYWQ1NWM1LnBkZiJ9'),
    'ro2018-312-S': ('2018-08-24', 'Decreto Ejecutivo 476, Suplemento del R.O. 312', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDc4MTM0MTgtNGRlOS00NGFhLWJhZGQtYWRlMGM0MTU2NWNmLnBkZiJ9'),
    'ro2018-336-S': ('2018-09-27', 'Decreto Ejecutivo 499, Suplemento del R.O. 336', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjcwMGM2YWEtYjkyMC00OTRmLWJhNWQtNmJjYjJhOWZhY2UzLnBkZiJ9'),
    'ro2018-392-S': ('2018-12-20', 'Decreto Ejecutivo 617, Suplemento del R.O. 392', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjE1ZWY2MzMtNGFkYS00YzU0LThjZDItYmFmZjY3MjE5OTA4LnBkZiJ9'),
    'ro2019-524-S': ('2019-07-05', 'Decreto Ejecutivo 806, Suplemento del R.O. 524', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTFlZTVjOGEtNjY4OS00MjI3LWE3ZjUtOTIxMGYxMjAwNDY5LnBkZiJ9'),
    'ro2020-173-S': ('2020-03-31', 'Decreto Ejecutivo 1021, Suplemento del R.O. 173', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiNWY0ZjZjNDctZjEzMy00NzAyLTkwMWUtZjg4NThmN2Y5Y2U0LnBkZiJ9'),
    'ro2020-260-2S': ('2020-08-04', 'Decreto Ejecutivo 1114, Segundo Suplemento del R.O. 260', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiYWExYjU0NGItNjM3ZS00ZDYwLWJiNDUtOGIyZGQzMzhiZDFiLnBkZiJ9'),
    'ro2020-303-S': ('2020-10-05', 'Decreto Ejecutivo 1165, Suplemento del R.O. 303', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiYTVkOTRmNTgtZDg4MS00NDUyLWFmNTAtZjVjZWQ0MjM2NWYwLnBkZiJ9'),
    'ro2021-395-3S': ('2021-02-22', 'Decreto Ejecutivo 1240, Tercer Suplemento del R.O. 395', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiNTYzODBhNjAtYTZkOC00ZTQ4LWFiZjgtZmY2NmJiYTRlMTc0LnBkZiJ9'),
    'ro2021-438-S': ('2021-04-23', 'Decreto Ejecutivo 1292, Suplemento del R.O. 438', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDE0ZjU3MGEtMzkzNi00ZGM1LThjNjUtYzRjNTNhZmQ3NGM0LnBkZiJ9'),
    'ro2021-608-2S': ('2021-12-30', 'Decreto Ejecutivo 304, Segundo Suplemento del R.O. 608', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWEyZjY1ZDQtYjU0Mi00NmFiLWJhODItZDQ3YjQwZGUyNTAxLnBkZiJ9'),
    'ro2022-40-EJ': ('2022-12-23', 'Sentencia 17751-2021-00004 de la Corte Nacional de Justicia, Edición Jurídica del R.O. 40', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTE5OTNlNWItMzNjMC00M2MyLWEyYmMtZWMxZTE4YTkwNDg1LnBkZiJ9'),
    'ro2023-350-2S': ('2023-07-11', 'Decreto Ejecutivo 813, Segundo Suplemento del R.O. 350', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjBmYTVhYzQtMTg4Yi00M2JmLTkyODItMjA4MDdiNDNhNDQ5LnBkZiJ9'),
    'ro2023-401-4S': ('2023-09-21', 'Decreto Ejecutivo 876, Cuarto Suplemento del R.O. 401', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDU4MDI4ZTgtZmI3NC00MzZjLWE2NDctMWRkNWZhNmEyNmVmLnBkZiJ9'),
    'ro2023-444-2S': ('2023-11-24', 'Decreto Ejecutivo 929, Segundo Suplemento del R.O. 444', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzgwNGNjYTktYjY5OS00MDM1LTgzM2ItYTc0NTM4OTkzMjcxLnBkZiJ9'),
    'ro2023-467-2S': ('2023-12-29', 'Decreto Ejecutivo 99, Segundo Suplemento del R.O. 467', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMmFiZTJkMjUtNjU5OS00MzU5LWEwYzgtZjFhMTk3YzI1YjdlLnBkZiJ9'),
    'ro2024-496-3S': ('2024-02-09', 'Decreto Ejecutivo 157, Tercer Suplemento del R.O. 496', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjYzMmY1YWQtZjQxNy00MmI3LTk5MTItZmY5NmE5MWFmZGRmLnBkZiJ9'),
    'ro2024-507-S': ('2024-02-28', 'Decreto Ejecutivo 176, Suplemento del R.O. 507', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDI5MWM2Y2EtZGE5MS00ZDk5LWFiMWYtM2NjYmMyNDI0MjJjLnBkZiJ9'),
    'ro2024-529-2S': ('2024-04-01', 'Decreto Ejecutivo 211, Segundo Suplemento del R.O. 529', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTFkYTRlNDUtZGNkYi00NTE5LWI2ODEtYzFhNTYzOTBkMzA1LnBkZiJ9'),
    'ro2024-589-2S': ('2024-06-28', 'Decreto Ejecutivo 313, Segundo Suplemento del R.O. 589', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWRiZTA3OGItYjQ5ZC00N2ExLThiMGEtOWNjZDkxZTE5ZDAzLnBkZiJ9'),
    'ro2024-628-2S': ('2024-08-23', 'Decreto Ejecutivo 366, Segundo Suplemento del R.O. 628', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTNjYWQxYWUtNjA0ZC00ZWE4LWFhOTQtOWRkM2IwYWU2YjVjLnBkZiJ9'),
    'ro2024-658-4S': ('2024-10-04', 'Decreto Ejecutivo 411, Cuarto Suplemento del R.O. 658', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODcxZjkwOWItMzBkNi00NDk5LTliZTYtODU3N2YyODJlMmQ5LnBkZiJ9'),
    'ro2024-709-2S': ('2024-12-23', 'Decreto Ejecutivo 487, Segundo Suplemento del R.O. 709', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmM5NjE5ODQtM2NmNS00OWRiLTlhYWMtMDA2Y2JiYjJiNDU1LnBkZiJ9'),
    'ro2025-734-4S': ('2025-01-31', 'Decreto Ejecutivo 516, Cuarto Suplemento del R.O. 734', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTJkNzkyOTQtNTEyMi00MTFiLWFjZmMtMzExNzA3YzU0MzI5LnBkZiJ9'),
    'ro2025-755-4S': ('2025-03-05', 'Decreto Ejecutivo 551, Cuarto Suplemento del R.O. 755', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWU1NjkyNDMtMzE5NC00NDM2LWJkMjctZTcyZTU5OGE5YTI0LnBkZiJ9'),
    'ro2025-81-5S': ('2025-07-15', 'Decreto Ejecutivo 54, Quinto Suplemento del R.O. 81', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNGYwYzM3YzctN2JjNy00MWZkLThmYTEtODUzYzljMWQwM2JjLnBkZiJ9'),
    'ro2025-153-8S': ('2025-10-28', 'Decreto Ejecutivo 191, Octavo Suplemento del R.O. 153', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTRmZTQzMDItMjc2Ni00MzBmLWIyYmEtMTkwM2EwNTAxOTllLnBkZiJ9'),
    'ro2025-166-6S': ('2025-11-18', 'Decreto Ejecutivo 213, Sexto Suplemento del R.O. 166', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjFjNjIzMDktZmUxYi00OWE1LWIzZDgtOTM0ZWNmNzNhYTY0LnBkZiJ9'),
    'ro2026-290-7S': ('2026-05-22', 'Decreto Ejecutivo 389, Séptimo Suplemento del R.O. 290', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYThjNTQ3NjAtOGMwMi00ZGFiLTlmZmUtZWFkYzAwNzExYzIwLnBkZiJ9'),
    'ro2026-300-4S': ('2026-06-08', 'Decreto Ejecutivo 398, Cuarto Suplemento del R.O. 300', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGZkOTMwZTMtNWVmYi00YTc3LWE4ZjMtZjZmZTI0MzQxMzgzLnBkZiJ9'),
    'ro2026-305-5S': ('2026-06-15', 'Decreto Ejecutivo 422, Quinto Suplemento del R.O. 305', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDdjOGU5ODUtYzNkMi00ZGVmLTk5ZWMtZWEwOTM1MDczZjY5LnBkZiJ9'),
    'ro2026-407-5S': ('2026-11-11', 'Decreto Ejecutivo 530, Quinto Suplemento del R.O. 407', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzAyZGM4NjItYzJiYS00MTU4LTgzN2YtZjdhN2MwNGI3MjkyLnBkZiJ9'),
    '186-3S': ('2022-11-10', 'Decreto Ejecutivo 586, Tercer Suplemento del R.O. 186', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjkwMmIzYjItZTJkNS00ODFkLTlkNmItZGMwYTY2YzZkYTAzLnBkZiJ9'),
    '600-3S': ('2024-07-15', 'Decreto Ejecutivo 333, Tercer Suplemento del R.O. 600', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDkzMzc4ZmMtYWU3NC00NjI2LWJjZDctYjBhMzc2NzUwNTgyLnBkZiJ9'),
    '96-EC': ('2025-10-03', 'Sentencia 51-25-IN/25, Edición Constitucional del R.O. 96', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjk4MGI1YmMtMjM3MS00YmNlLThhZGUtZDEwZTllMzUxMzI0LnBkZiJ9'),
}
DESDE = {  # cuándo empezó a regir, si no fue el día en que se publicó
    'ro2015-647-S': '2015-12-10', 'ro2015-660-2S': '2016-01-01', 'ro2024-589-2S': '2024-07-01', 'ro2026-290-7S': '2026-05-20',
}
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})


# ---------- los decretos de reforma, orden por orden ----------

class Orden:
    """Una orden del decreto: `manda` es la frase que ordena y `texto` lo que va entre comillas debajo."""

    def __init__(self, clave, pagina, manda):
        self.clave, self.pagina, self.manda, self.renglones = clave, pagina, manda, []

    def cuerpo(self, desde=0, hasta=None):
        t = '\n'.join(x for _, x in self.renglones[desde:hasta])
        if not t:  # lo nuevo viene en la misma frase
            t = re.search(r':\s*["“](.*)', self.manda, re.S)[1]
        return limpio(t)

    def donde(self, i):
        return self.renglones[i][0] if self.renglones else self.pagina

    def linea(self, j):
        return self.renglones[j][1]

    def citas(self, j=None):
        """Lo que la frase (o el renglón `j`) pone entre comillas, en orden."""
        t = self.manda if j is None else self.linea(j)
        trozos = re.split('[“”]' if (curvas := len(re.findall('[“”]', t))) and curvas % 2 == 0 else '[“”"]', t)[1::2]  # a veces la publicación cierra con la comilla de abrir
        return [x if x[:1] == ',' else x.strip() for x in trozos]


def limpio(t):
    t = re.sub(r'\bcorno\b', 'como', t.strip())  # rn por m, mal digitalizada
    t = re.sub(r'^["“”]\s*', '', t)
    abre, cierra = t.count('“'), t.count('”')
    if cierra > abre or t.count('"') % 2:
        t = re.sub(r'\s*["”]\s*([.;,]?)\s*$', lambda m: '.' if m[1] == '.' and t[m.start() - 1] not in '.;:,' else '', t)
    return re.sub(r'(?m)^["“](?=(?:Art|\d+\.|[a-z]\)))', '', t).strip()


_CORRIDO = re.compile(r'\s*(?:Registro Oficial N\S{0,2} ?\d+ ?[–-] ?(?:\w+ )?Suplemento|(?:\w+ )?Suplemento ?[–-] ?Registro Oficial N\S{0,2} ?\d+)\s*(?:$|(?=[a-záéíóú]))')  # encabezado de página metido entre renglones


_FOLIO = re.compile(r'(?:(?:\w+ )?Suplemento N\S{0,2} ?\d+ ?- ?)?Registro Oficial(?: ?- ?(?:\w+ )?Suplemento N\S{0,2} ?\d+)?|(?:Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo) \d+ de \w+ de \d{4}', re.I)


def ordenes(clave, desde, hasta, empieza, termina, cabeza=r'(?:Artículo|Art\.) (\d+)\s?\.\s?-', inicio=1):
    """{número: Orden} de un decreto. `cabeza` reconoce cómo empieza cada orden; el número tiene que ser el que sigue."""
    sale, dentro, actual = {}, False, None
    for pagina, t, _ in e.parrafos(clave, desde, hasta):
        numero = re.search(r'-(\d+)', clave.replace('ro-', ''))
        if numero:
            t = re.sub(rf'\s*(?:(?:\w+ )?Suplemento Nº {numero[1]} - Registro Oficial|Registro Oficial - (?:\w+ )?Suplemento Nº {numero[1]})\s*', ' ', t)
        t = re.sub(r'^(?:Registro Oficial N\S{0,2} ?\d+ ?[–-] ?(?:\w+ )?Suplemento|(?:\w+ )?Suplemento ?[–-] ?Registro Oficial N\S{0,2} ?\d+) ', '', _CORRIDO.sub(' ', t).strip())
        if not t or _FOLIO.fullmatch(t):
            continue
        if not dentro:
            dentro = bool(re.match(e.g.l._flexible(empieza), t))
            if not dentro:
                continue
        if re.match(e.g.l._flexible(termina), t):
            return sale
        m = re.match(cabeza, t)
        if m and int(m[1]) == len(sale) + inicio:
            actual = sale[len(sale) + inicio] = Orden(clave, pagina, t[m.end():].strip())
        elif actual:
            r = actual.renglones
            if r and (re.match(r'["“]?\s?(?:Art|Disp)', r[-1][1]) and not re.search(r'[.:;,”"]$', r[-1][1])):  # el epígrafe quedó partido en dos renglones
                r[-1] = (r[-1][0], f'{r[-1][1]} {t}')
            elif r and t[0].islower() and not _MARCA.match(t) and not re.search(r'[.:;”"]$', r[-1][1]):  # párrafo partido por el salto de página
                r[-1] = (r[-1][0], f'{r[-1][1]} {t}')
            else:
                r.append((pagina, t))
    raise ValueError(f'{clave}: no se halló el cierre «{termina}»')


def suelta(clave, empieza, termina, desde, hasta=None):
    """Una sola orden: el párrafo que empieza con esa marca y los que siguen hasta la otra."""
    o = None
    for pagina, t, _ in e.parrafos(clave, desde, hasta or desde):
        if o and re.match(e.g.l._flexible(termina), t):
            return o
        if o:
            o.renglones.append((pagina, t))
        elif re.match(e.g.l._flexible(empieza), t):
            o = Orden(clave, pagina, t)
            if termina is None:
                return o
    raise ValueError(f'{clave}: no se halló «{termina if o else empieza}»')


_MARCA = re.compile(r'^(?:(\d{1,2})[.)-]|(\d{1,2}\.\d+)\.?-?|\(?([IVX]+)\)|([a-zñ]{1,2})\s?[.)]|[-•o] )')


def _nivel(t):
    m = _MARCA.match(t)
    return None if not m else 'n' if m[1] else 'nn' if m[2] else 'R' if m[3] else 'l' if m[4] else '-'


class Reglamento(e.Estatuto):
    MIOS, DESDE = MIOS, DESDE

    def poner(self, num, clave, pagina, texto, manual=False):
        super().poner(num, clave, pagina, re.sub(r'(?<![.\d(])\.\.(?=\s|$)', '.', re.sub(r',\s*,', ',', texto)), manual)  # signos que quedan dobles al empalmar

    def fila(self, num, *camino):
        """Índice del renglón que empieza con cada marca, buscando una dentro de otra: fila('28', '1.', 'a)')."""
        x, i = self.texto(num).split('\n'), 0
        for marca in camino:
            j = next((j for j in range(i + (i > 0), len(x)) if x[j].startswith(marca)), None)
            if j is None:
                raise ValueError(f'{self.sigla} {num}: no hay «{marca}» en {camino}')
            i = j
        return i

    def bloque(self, num, *camino):
        """(primer renglón, cuántos) de un numeral o letra con todo lo que cuelga de él."""
        x, i = self.texto(num).split('\n'), self.fila(num, *camino)
        nivel, orden = _nivel(x[i]), {'R': 0 if num == '30' else 4, 'n': 1, 'nn': 1, 'l': 2, '-': 3, None: 9}
        for j in range(i + 1, len(x)):
            if _nivel(x[j]) and orden[_nivel(x[j])] <= orden[nivel]:
                return i, j - i
        return i, len(x) - i

    def renglon(self, num, o, i, texto, modo='cambia', cuantos=1):
        """Cambia, agrega ('despues', 'antes') o quita (texto vacío) renglones de un artículo."""
        x = self.texto(num).split('\n')
        i = i + len(x) if i < 0 else i
        nuevo = texto.split('\n') if texto else []
        x[i + (modo == 'despues'):i + (cuantos if modo == 'cambia' else modo == 'despues')] = nuevo
        self.poner(num, o.clave, o.pagina, '\n'.join(x), True)

    def pone_bloque(self, num, o, camino, texto, todo=False):
        i, cuantos = self.bloque(num, *camino)
        sueltos = [x[:60] for x in self.texto(num).split('\n')[i + 1:i + cuantos] if not _nivel(x)]
        if sueltos and not todo:  # hay párrafos sin marca: puede que ya no sean de ese numeral
            raise ValueError(f'{o.clave} {num} {camino}: el bloque arrastra {sueltos}')
        self.renglon(num, o, i, texto, 'cambia', cuantos)

    def tras_bloque(self, num, o, camino, texto):
        i, cuantos = self.bloque(num, *camino)
        self.renglon(num, o, i + cuantos - 1, texto, 'despues')

    def palabras(self, num, o, *pares, en=None, veces=1):
        """Cambia palabras. Sin pares, usa las dos citas de la orden. `en` es el camino del numeral o el índice del inciso donde está."""
        if not pares:
            citas = o.citas()
            if len(citas) != 2:
                raise ValueError(f'{o.clave}: la orden trae {len(citas)} citas: {o.manda[:90]}')
            pares = [tuple(citas)]
        x = self.texto(num).split('\n')
        i, cuantos = (0, len(x)) if en is None else (en, 1) if isinstance(en, int) else self.bloque(num, *en)
        t = '\n'.join(x[i:i + cuantos] if i >= 0 else x[i:])
        for viejo, nuevo in pares:
            if not t.count(viejo):  # la orden a veces cita con otra mayúscula o tilde
                sin = lambda z: ''.join(q for q in unicodedata.normalize('NFD', z) if not unicodedata.combining(q)).lower()
                plano = sin(t)
                if len(plano) == len(t) and plano.count(sin(viejo)) == veces == 1:
                    a = plano.index(sin(viejo))
                    if nuevo.startswith(viejo):
                        nuevo = t[a:a + len(viejo)] + nuevo[len(viejo):]
                    viejo = t[a:a + len(viejo)]
            if t.count(viejo) != veces:
                raise ValueError(f'{o.clave} {num}: «{viejo[:70]}» aparece {t.count(viejo)} veces')
            t = t.replace(viejo, nuevo)
        x[i:i + cuantos if i >= 0 else None] = t.split('\n')
        self.poner(num, o.clave, o.pagina, '\n'.join(x), True)

    def sigue(self, num, o, x=None, y=None, en=None, veces=1):
        """«A continuación de la frase X agréguese Y». Sin X ni Y, son las dos citas de la orden."""
        if x is None:
            x, y = o.citas()
        self.palabras(num, o, (x, x + ('' if re.match(r'[,.;:]', y) else ' ') + y), en=en, veces=veces)

    def al_final(self, num, o, i, texto):
        """Agrega una frase al final de un inciso (índice o camino); si trae más párrafos, siguen debajo."""
        i = i if isinstance(i, int) else self.fila(num, *i)
        x = self.texto(num).split('\n')
        self.renglon(num, o, i, x[i].rstrip() + ' ' + texto)

    def articulo(self, num, o, desde=0, hasta=None):
        """Cambia un artículo entero."""
        t = calendario(o.cuerpo(desde, hasta))
        t, veces = re.subn(r'^["“]?(?:Art[íi]culo|Art)\.?\s*(?:\d+(?:\.\d+)?(?:-[A-Z]| \(\d\))?|\(?\s?(?:\.\.\.|…)\s?\)?|innumerado)?\s*\.?\s?[-–]*\s*', f"Art. {num if self.parte(num)['num'] else '(...)'}.- ", t, count=1)
        self.poner(num, o.clave, o.donde(desde), t if veces else f'Art. {num}.- {t}')

    def nuevos(self, tras, o, etiquetas, desde=0, hasta=None, ubicacion=None, propio=False):
        """Agrega artículos. `etiquetas`: número ('25.1') o cómo se nombra el que no tiene número."""
        trozos, lugar, titulo = [], ubicacion or self.parte(tras)['ubicacion'], False
        for pagina, t in o.renglones[desde:hasta]:
            m = re.match(r'["“]?((?:Título|Capítulo|Sección|Parágrafo)\b.{0,8})$', t, re.I)
            if m:  # título, capítulo o sección nueva
                nivel = m[1].split()[0].capitalize()
                partes = [x for x in lugar.split(' · ') if ['Título', 'Capítulo', 'Sección', 'Parágrafo'].index(x.split()[0].capitalize()) < ['Título', 'Capítulo', 'Sección', 'Parágrafo'].index(nivel)]
                lugar, titulo = ' · '.join([*partes, m[1].capitalize().replace('…', '...')[:len(nivel)] + m[1][len(nivel):].replace('…', '...')]), True
            elif m := re.match(r'["“]?(Título|Capítulo|Sección|Parágrafo) ([IVXL]+(?:-[A-Z]|\.[IVX]+)?|\(\.\.\.\)) ([^.:;]{4,140})$', t, re.I):  # con su nombre en el mismo renglón
                nivel = m[1].capitalize()
                partes = [x for x in lugar.split(' · ') if ['Título', 'Capítulo', 'Sección', 'Parágrafo'].index(x.split()[0].capitalize()) < ['Título', 'Capítulo', 'Sección', 'Parágrafo'].index(nivel)]
                lugar, titulo = ' · '.join([*partes, f'{nivel} {m[2]} {m[3].upper()}']), False
            elif titulo and t == t.upper():
                lugar += ' ' + t.strip('”". ')
            elif re.match(r'["“]?\s?(?:Art[íi]culo|Art)\.?\s?[-–]?\s*(?:\(|…|\.\.|\d|innum|x\w?\b|[-–])', t):
                titulo = False
                trozos.append((pagina, [t], lugar))
            elif trozos:
                titulo = False
                trozos[-1][1].append(t)
            else:
                raise ValueError(f'{o.clave}: el texto nuevo no empieza con un artículo: {t[:80]}')
        if len(trozos) != len(etiquetas):
            raise ValueError(f'{o.clave}: hay {len(trozos)} artículos nuevos y {len(etiquetas)} nombres')
        for (pagina, x, lugar), etiqueta in zip(trozos, etiquetas):
            num = etiqueta if re.fullmatch(r'\d+(?:\.\d+)?(?:-[A-Z]| \(\d\)|[a-z])?', etiqueta) else ''
            t = re.sub(r'^["“]?\s?(?:Art[íi]culo|Art)\.?\s?[-–]?\s*(?:\(?\s?(?:\.\s?\.+(?:\s?\.)?|…)\s?\)?|\d+(?:[.-]\d+)?(?:-[A-Z]| \(\d\)|[a-z])?|innumerado|xx)?\s*\.?\s?[-–]*\s*', f"Art. {num or '(...)'}.- ", limpio('\n'.join(x)), count=1) if not propio else re.sub(r'^Art[íi]culo', 'Art.', limpio('\n'.join(x)))
            self._nueva(num, f'Art. {num}' if num else etiqueta, calendario(t), o.clave, pagina, lugar, tras)
            tras = num or etiqueta

    def disposiciones(self, tras, o, clase, nombres, desde=0, hasta=None):
        """Agrega disposiciones generales o transitorias."""
        trozos = []
        for pagina, t in o.renglones[desde:hasta]:
            if re.match(r'["“]?\s?(?:(?:DÉCIMA|DECIMA|Décima|Décimo|VIG[ÉE]SIMA|Vig[ée]sima|TRIG[ÉE]SIMA|Trig[ée]sima)\s?)?(?:PRIMER|SEGUND|TERCER|CUART|QUINT|SEXT|S[ÉE]PTIM|OCTAV|NOVEN|D[ÉE]CIM|[ÚU]NIC|VIG[ÉE]SIM|TRIG[ÉE]SIM|CUADRAG[ÉE]SIM)[OA]\s?\.?\s?[-–:]', t, re.I) or re.match(r'["“]?DISPOSICI[ÓO]N (?:GENERAL|TRANSITORIA)', t, re.I):
                trozos.append((pagina, [t]))
            elif trozos:
                trozos[-1][1].append(t)
            else:
                raise ValueError(f'{o.clave}: no empieza con una disposición: {t[:80]}')
        if len(trozos) != len(nombres):
            raise ValueError(f'{o.clave}: hay {len(trozos)} disposiciones y {len(nombres)} nombres: {[x[1][0][:30] for x in trozos]}')
        for (pagina, x), nombre in zip(trozos, nombres):
            etiqueta = f'Disposición {clase} {nombre}'
            self._nueva('', etiqueta, limpio('\n'.join(x)), o.clave, pagina, 'Disposiciones generales' if clase == 'general' else 'Disposiciones transitorias', tras)
            tras = etiqueta

    def fuera(self, num, o, decreto):
        self.deroga(num, o.clave, o.pagina, f"Art. {num if self.parte(num)['num'] else '(...)'}.- Derogado por el {decreto}." if not self.parte(num)['etiqueta'].startswith('Disp') else f"{num}.- Derogada por el {decreto}.")

    def titulo(self, nums, viejo, nuevo):
        """Cambia el título del capítulo o sección donde están esos artículos."""
        for num in nums:
            p = self.parte(num)
            if viejo not in p['ubicacion']:
                raise ValueError(f"RALRTI {num}: su título es {p['ubicacion']}")
            p['ubicacion'] = p['ubicacion'].replace(viejo, nuevo)

    def numera(self, viejo, nuevo):
        """Un artículo que no tenía número recibe uno; conserva sus textos anteriores."""
        p = self.parte(viejo)
        p['num'], p['etiqueta'] = nuevo, f'Art. {nuevo}'

    def primero(self, num, o, desde=0, hasta=None, cuantos=1):
        """Cambia el primer inciso (con su epígrafe)."""
        t, veces = re.subn(r'^["“]?(?:Art[íi]culo|Art)\.?\s*(?:\d+(?:\.\d+)?|\(?\s?(?:\.\.\.|…)\s?\)?)?\s*\.?\s?[-–]?\s*', f"Art. {num if self.parte(num)['num'] else '(...)'}.- ", o.cuerpo(desde, hasta), count=1)
        self.renglon(num, o, 0, t if veces else f'Art. {num}.- {t}', 'cambia', cuantos)

    def punto(self, num, o, i, texto):
        """Agrega palabras al final de un inciso, antes del punto."""
        i = i if isinstance(i, int) else self.fila(num, *i)
        x = self.texto(num).split('\n')[i].rstrip()
        self.renglon(num, o, i, x.rstrip(' .;') + ('' if re.match(r'[,.;:]', texto) else ' ') + texto.strip(' ."”\'') + (x[-1] if x[-1] in '.;' else '.'))

    def tramo(self, num, o, desde, hasta, texto):
        """Cambia los renglones que van desde un camino hasta otro (sin incluirlo); None = hasta el final."""
        a = desde if isinstance(desde, int) else self.fila(num, *desde)
        x = self.texto(num).split('\n')
        b = len(x) if hasta is None else hasta if isinstance(hasta, int) else self.fila(num, *hasta)
        if b <= a:
            raise ValueError(f'{o.clave} {num}: tramo {desde}–{hasta} al revés')
        self.renglon(num, o, a, texto, 'cambia', b - a)

    def capitulos(self, o, tras=None, desde=0, hasta=None):
        """Un título entero que se sustituye: cada artículo toma su texto y su capítulo nuevos; los que no existían se agregan."""
        lugar, titulo, trozos = '', False, []
        for pagina, t in o.renglones[desde:hasta]:
            m = re.match(r'["“]?(Título|Capítulo) (\S+)\s*(.*)$', t)
            if m and (not m[3] or m[3] == m[3].upper()):
                lugar = f'{m[1]} {m[2]} {m[3]}'.strip() if m[1] == 'Título' else lugar.split(' · ')[0] + f' · {m[1]} {m[2]} {m[3]}'.rstrip()
                titulo = not m[3]
            elif titulo and t == t.upper():
                lugar, titulo = f'{lugar} {t}', False
            elif (m := re.match(r'["“]?Art(?:[íi]culo|\.)?\s*(\d+(?:\.\d+)?)\s*\.?\s?[-–]', t)):
                trozos.append((m[1], pagina, [t], lugar))
            else:
                trozos[-1][2].append(t)
        for num, pagina, x, lugar in trozos:
            t = re.sub(r'^["“]?Art(?:[íi]culo|\.)?\s*\d+(?:\.\d+)?\s*\.?\s?[-–]*\s*', f'Art. {num}.- ', limpio('\n'.join(x)))
            if any(p['num'] == num for p in self.partes):
                self.poner(num, o.clave, pagina, calendario(t))
                self.parte(num)['ubicacion'] = lugar
            else:
                self._nueva(num, f'Art. {num}', calendario(t), o.clave, pagina, lugar, tras)
            tras = num
        return [x[0] for x in trozos]


# ---------- lectura ----------

_NIVEL = re.compile(r'^(Título|Capítulo|Sección|Parágrafo) [IVXLU]\w*$', re.I)
_DIA = r'\d\d de(?:l mes siguiente| [a-z]+)'
_CABEZA_TABLA = r'Si el noveno dígito es (?:Fecha de )?[Vv]encimiento \(hasta(?: el día)?\)'


def calendario(t):
    """Los cuadros de vencimientos por noveno dígito, con un renglón por dígito (en el PDF la numeración se parte entre columnas)."""
    def filas(m):
        dias = re.findall(_DIA, m[0])
        if len(dias) != 10:
            raise ValueError(f'calendario con {len(dias)} fechas: {m[0][:200]}')
        return '\n' + '\n'.join(f'{d}: {x}' for d, x in zip('1234567890', dias)) + '\n'
    t = re.sub(rf'(?:\s*(?:\d )?{_DIA}(?:\s+{_CABEZA_TABLA})?){{8,}}\s*', filas, t)
    return t.strip()


def _cuentas(t):
    """Los ejemplos numéricos del artículo 137: cada concepto con su valor."""
    t = re.sub(r':\n(?=(?:USD:? )?\d[\d. ]*)', ': ', t)
    t = re.sub(r'(?<=[\d%)]) (?=\([-+=]\)|\(=\)|Impuesto a la Renta Causado:|Para efectuar lo anterior|Impuesto fracción básica:|Fracción Excedente:|Tarifa sobre|Cálculo del impuesto:|Impuesto:|2\) Al impuesto|Con lo anterior|(?<!\(\+\) )Dividendos [\d.]+,|TOTAL|1\) La retención)', '\n', t)
    return re.sub(r'(?<=RETENCION) (?=Relación)|(?<=000,00) (?=2\.- |3\.- )|(?<=menor) (?=2\.- |3\.- )', '\n', t)


def _original():
    k = 'ro2010-209-S'
    n = Reglamento('RALRTI', NOMBRE, k)
    donde, sobre, antes, abierto = {}, False, None, None
    orden = ['título', 'capítulo', 'sección', 'parágrafo']
    trozos, nivel = [], None
    for pagina, bloque, _ in e.parrafos(k, 3, 71):
        for t in re.split(r'\s(?=Art\. \d+\.- [A-ZÁÉÍÓÚÑ])', bloque):
            if not trozos and not t.startswith('Título I'):
                continue
            if t in ('DISPOSICIONES TRANSITORIAS', 'DISPOSICIONES FINALES'):
                donde, nivel = {'título': t.capitalize()}, None
                continue
            m = _NIVEL.match(t)
            if m:
                nivel = m[1].lower()
                donde = {x: y for x, y in donde.items() if orden.index(x) < orden.index('sección' if nivel == 'parágrafo' else nivel)}
                donde[nivel] = t
                trozos.append(None)
                continue
            if nivel and t == t.upper():
                donde[nivel] += ' ' + t.replace('PETROECUADORCONTRATOS', 'PETROECUADOR CONTRATOS').replace('YEXPLOTACION', 'Y EXPLOTACION')
                continue
            nivel = None
            m = re.match(r'(?:Art\.|Artículo) (\d+)\s?\.\s?-?\s*', t)
            d = re.match(r'(Primera|Segunda|Tercera|Cuarta|Quinta|Sexta|Séptima|Octava|Novena)\.- ', t) if 'título' in donde and donde['título'].startswith('Disposiciones') else None
            if m or d:
                trozos.append({'num': m[1] if m else '', 'etiqueta': f'Art. {m[1]}' if m else f"Disposición {'transitoria' if 'transitorias' in donde['título'] else 'final'} {d[1]}",
                               'texto': f'Art. {m[1]}.- ' + t[m.end():] if m else t, 'pagina': pagina, 'ubicacion': ' · '.join(donde[x] for x in orden if x in donde)})
            else:
                trozos[-1]['texto'] += '\n' + t
    trozos = [x for x in trozos if x]
    if [x['num'] for x in trozos if x['num']] != [str(i) for i in range(1, 280)]:
        raise ValueError('RALRTI: falta algún artículo del original')
    for x in trozos:
        t = calendario(x['texto'])
        if x['num'] in ('79', '137'):
            t = _cuentas(t)
        if x['num'] == '79':  # cuadro final de los tres casos
            t = re.sub(r' (?=(?:RETENCIONES 20|ANTICIPO CALCULADO 1|VALOR DEL ANTICIPO QUE EXCEDE LAS RETENCIONES 3|VALORES DEL|CUOTA SEP|SALDO DECL|IMP\. RENTA|LIQUIDACION EN|\(B\)|IMPUESTO A LA RENTA MAYOR ENTRE|CUOTAS DEL ANT|SALDO DEL ANTICIPO 7|RETENCIONES QUE LE HAN EFECTUADO 5|IMPUESTO A PAGAR|SALDO A FAVOR 1))', '\n', t).replace('(A)\n', '(A) ').replace('(B)\n', '(B) ').replace('FUENTEPF', 'FUENTE PF')
            t = re.sub(r'(?<=000) (?=\([-=]\))', '\n', t)
        if x['num'] == '15':
            t = t.replace('Fracción básica Exceso hasta Retención fracción básica Porcentaje de Retención sobre la fracción excedente - 100.000 0 1% 100.000 200.000 1.000 5% 200.000 En adelante 6.000 10% ',
                          'Fracción básica | Exceso hasta | Retención fracción básica | Porcentaje de Retención sobre la fracción excedente\n- | 100.000 | 0 | 1%\n100.000 | 200.000 | 1.000 | 5%\n200.000 | En adelante | 6.000 | 10%\n')
        if x['num'] == '19':
            t = t.replace('INGRESOS ANUALES EN DÓLARES % INGRESOS POR DONACIONES Y APORTES SOBRE INGRESOS De 0 a 50.000 5% De 50.001 a 500.000 10% De 500,001 en adelante 15%',
                          'INGRESOS ANUALES EN DÓLARES | % INGRESOS POR DONACIONES Y APORTES SOBRE INGRESOS\nDe 0 a 50.000 | 5%\nDe 50.001 a 500.000 | 10%\nDe 500,001 en adelante | 15%')
        if x['num'] == '158':
            t = t.replace('Enero a Junio Julio Julio a Diciembre Enero', 'Enero a Junio: Julio\nJulio a Diciembre: Enero')
        n._nueva(x['num'], x['etiqueta'], t, k, x['pagina'], x['ubicacion'])
    return n


# ---------- 2011 a 2013 ----------

def IN(base, i=1):
    """Nombre de trabajo de los artículos sin número; al final `_renumera` les pone el orden en que quedan."""
    return f'Art. innumerado después del {base} ({i})'


_T, _T1, _T4, _T5 = 'Título I DEL IMPUESTO A LA RENTA', 'Título II APLICACIÓN DEL IMPUESTO AL VALOR AGREGADO', 'Título IV RÉGIMEN IMPOSITIVO SIMPLIFICADO', 'Título V RÉGIMEN TRIBUTARIO DE LAS EMPRESAS PETROLERAS'
_MIN = 'Título (...) RÉGIMEN TRIBUTARIO DE LAS EMPRESAS MINERAS'
_AMB = 'Título (...) IMPUESTOS AMBIENTALES · Capítulo '


def _d732(n):
    k = 'ro2011-434'
    o = ordenes(k, 3, 14, 'REFORMAS AL REGLAMENTO PARA LA APLICACIÓN DEL', 'Dado en')
    n.palabras('13', o[1], en=0)
    n.renglon('15', o[2], n.fila('15', 'Cuando los dividendos o utilidades'), o[2].cuerpo())
    n.nuevos('23', o[3], [IN(23, i) for i in (1, 2, 3)])
    n.sigue('28', o[4], en=('1.', 'a)'))
    n.pone_bloque('29', o[5], ('3.',), '')
    n.al_final('30', o[6], n.fila('30', '(III)') - 1, o[6].citas()[0])
    n.pone_bloque('30', o[7], ('(IV)', '8.'), '8. ' + o[7].cuerpo() + '\n' + n.texto('30').split('\n')[-1], todo=True)
    n.tras_bloque('46', o[8], ('9.',), o[8].cuerpo())
    n.renglon('46', o[9], n.fila('46', '11.'), re.sub(r'(?m)[”"]$', '', o[9].cuerpo()), 'despues')
    n.articulo('51', o[10])
    n.poner('51', k, 5, n.texto('51').replace('reinvertido; y,”.', 'reinvertido; y,'), True)
    n.nuevos('51', o[11], [IN(51)])
    n.articulo('68', o[12])
    n.nuevos('72', o[13], [IN(72)])
    n.renglon('76', o[14], n.fila('76', 'Las sociedades recién constituidas'), o[14].cuerpo(2))
    n.renglon('76', o[15], n.fila('76', 'Los derechos fiduciarios registrados'), o[15].cuerpo(), 'despues')
    n.renglon('76', o[16], n.fila('76', 'Los fideicomisos cuyo objeto'), '')
    n.articulo('125', o[17])
    n.renglon('136', o[18], n.fila('136', 'c)'), o[18].cuerpo())
    n.al_final('137', o[19], ('d)',), o[19].citas()[0])
    n.nuevos('154', o[20], [IN(154, 2), IN(154, 3)])
    x, y = o[21].citas()
    n.palabras('157', o[21], (x + '.', f'{x} {y}'), en=('3.',))
    n.renglon('159', o[22], 0, o[22].cuerpo())
    for num in ('143', '172'):
        n.palabras(num, o[23], veces=n.texto(num).count(o[23].citas()[0]) or 1)
    n.nuevos('182', o[24], [IN(182, 1), IN(182, 2)])
    n.disposiciones('279', o[25], 'general', ['Primera', 'Segunda'])


def _d825(n):
    k = 'ro2011-498'
    o = ordenes(k, 4, 7, 'REFORMAS AL REGLAMENTO PARA LA APLICACIÓN DEL', 'Disposición Final')
    n.articulo('152', o[1])
    n.articulo('239', o[2], 1)
    for num, i, desde in (('240', 4, 0), ('243', 6, 0), ('244', 7, 0), ('245', 8, 1), ('246', 9, 1), ('250', 10, 0), ('251', 11, 0), ('253', 12, 0)):
        n.articulo(num, o[i], desde)
    n.nuevos('239', o[3], [IN(239)])
    n.nuevos('240', o[5], [IN(240, i) for i in (1, 2, 3, 4)])
    n.nuevos('279', o[13], [IN(279, i) for i in (1, 2, 3)], 1, None, _MIN)
    viejo = 'TRIBUTACION DE LAS EMPRESAS QUE HAYAN SUSCRITO CON PETROECUADOR CONTRATOS DE PRESTACION DE SERVICIOS PARA LA EXPLORACION Y EXPLOTACION DE HIDROCARBUROS'
    for p in n.partes:
        p['ubicacion'] = p['ubicacion'].replace(viejo, limpio(o[2].linea(0)).split(' ', 2)[2]).replace('Sección II DE LA PARTICIPACIÓN LABORAL Y LA CONTRIBUCIÓN PARA INVESTIGACIÓN TECNOLÓGICA', limpio(o[8].linea(0))).replace('Sección III DEL GRAVAMEN A LA ACTIVIDAD PETROLERA', limpio(o[9].linea(0)))


def _hasta_2013(n):
    k = 'ro2011-608-4S'
    o = ordenes(k, 2, 5, 'REFORMAS AL REGLAMENTO PARA LA APLICACIÓN DE LA LEY DE R', 'REFORMAS AL REGLAMENTO PARA LA APLICACIÓN DEL IMPUESTO A LAS TIERRAS')
    n.nuevos('13', o[1], [IN(13)])
    n.palabras('34', o[2], veces=4)
    n.al_final('172', o[3], 2, o[3].cuerpo())
    n.articulo('174', o[5])
    for num in ('175', '176'):
        n.fuera(num, o[4], 'Decreto Ejecutivo 987')
    n.nuevos('199', o[6], [IN(199)])
    n.renglon('211', o[7], -1, o[7].cuerpo(), 'despues')
    n.nuevos('214', o[8], [IN('214', f'a{i}') for i in (1, 2, 3, 4)], 4, 8, _AMB + 'I IMPUESTO AMBIENTAL A LA CONTAMINACIÓN VEHICULAR')
    n.nuevos(IN('214', 'a4'), o[8], [IN('214', f'b{i}') for i in (1, 2, 3, 4, 5)], 10, None, _AMB + 'II IMPUESTO REDIMIBLE A LAS BOTELLAS PLÁSTICAS NO RETORNABLES')
    n.disposiciones('Disposición transitoria Novena', o[9], 'transitoria', ['Décima', 'Décima Primera', 'Décima Segunda'], 0, 3)

    o = suelta('ro2012-618', 'Artículo Único.- Agréguese a continuación del artículo 253', 'Disposición Final', 5, 7)
    n.nuevos('253', o, [IN(253)])
    o = suelta('ro2012-647-S', 'Artículo Único.- En el primer artículo innumerado', 'Disposición final', 2)
    x, y = o.citas(0)
    n.palabras(IN(279), o, (x + '.', f'{x}, {y}'))
    o = suelta('ro2012-648-S', 'PRIMERA.- A continuación del tercer', 'SEGUNDA', 25, 26)
    n.nuevos(IN(23, 3), o, [IN(23, 4), IN(23, 5)])
    n.nuevos('219', suelta('ro2012-648-S', 'SEGUNDA.- A continuación del artículo 219', 'DISPOSICIÓN FINAL', 26), [IN(219)])
    n.pone_bloque('28', suelta('ro2012-727', 'Artículo 3.- Suprímase la letra f) del número 6 del Artículo 28', 'DISPOSICIÓN TRANS', 6), ('6.', 'f)'), '')

    k = 'ro2013-877'
    o = ordenes(k, 15, 16, 'REFORMAS AL REGLAMENTO PARA LA APLICACIÓN DE LA LEY DE R', 'REFORMAS AL REGLAMENTO PARA LA APLICACIÓN DEL IMPUESTO A LA SALIDA')
    n.palabras('13', o[1], (o[1].citas(0)[0].rstrip(), ''), en=0)
    n.palabras('13', o[1], (', ' + o[1].citas(1)[0].rstrip(' ,') + ',', ''), en=1) if ', en dinero, especies o servicios,' in n.texto('13').split('\n')[1] else n.palabras('13', o[1], ('en dinero, especies o servicios, ', ''), en=1)
    n.palabras('13', o[1], ('20', '10'), en=2)
    n.palabras('51', o[2])
    n.palabras('76', o[3], tuple(o[3].citas(0)))
    n.renglon('76', o[3], n.fila('76', 'De conformidad con lo señalado en la Ley de'), limpio(o[3].linea(2)), 'despues')
    n.palabras('81', o[4], (o[4].citas()[0] + ', ', o[4].citas()[0] + '. ' + o[4].citas()[-1].rstrip() + ' '), en=1)
    n.articulo('139', o[5])
    n.nuevos('141', o[6], [IN(141, 1), IN(141, 2)])
    n.nuevos('154', o[7], [IN(154, 1)])
    n.articulo('186', o[8])
    n.fuera('Disposición transitoria Novena', o[9], 'Decreto Ejecutivo 1414')

    k = 'ro2013-145-2S'
    o = ordenes(k, 10, 11, 'PRIMERA.- Reformase el Reglamento para la Aplicación de la Ley de R', 'SEGUNDA.- Refórmase', r'(\d+)\. ')
    n.pone_bloque('46', o[1], ('10.',), o[1].cuerpo(), todo=True)
    n.articulo('50', o[2])
    n.articulo('177', o[3])


def _d539(n):
    k = 'ro2014-407-3S'
    o = ordenes(k, 2, 15, 'REFORMAS AL REGLAMENTO PARA LA APLICA', 'SEGUNDA PARTE')
    n.sigue('4', o[1], en=('4.',))
    n.articulo('7', o[2])
    n.nuevos('7', o[3], [IN(7, i) for i in (1, 2, 3)])
    n.renglon('8', o[4], -1, '')
    n.sigue('13', o[5], *o[5].citas(0), en=0)
    n.al_final('13', o[5], 0, o[5].cuerpo(2))
    n.articulo(IN(13), o[6])
    n.al_final('15', o[7], 0, o[7].cuerpo(1, 3))
    n.sigue('15', o[7], *o[7].citas(3), en=n.fila('15', 'Los dividendos o utilidades distribuidos'))
    n.al_final('15', o[7], n.fila('15', 'Los dividendos o utilidades distribuidos'), o[7].citas(4)[0])
    i = n.fila('15', 'Los porcentajes de retención se aplicarán')
    n.renglon('15', o[7], i, '', 'cambia', 5)
    n.renglon('15', o[7], i, o[7].citas(6)[0])
    n.renglon('15', o[7], i + 1, '')
    n.al_final('15', o[7], -1 + len(n.texto('15').split('\n')), o[7].cuerpo(9, 10))
    n.renglon('19', o[8], 1, '', 'cambia', 4)
    n.palabras('19', o[8], tuple(o[8].citas(0)), en=0)
    n.al_final('19', o[8], n.fila('19', 'Las únicas cooperativas'), o[8].citas(1)[0])
    # artículo 28
    x = o[9]
    n.tras_bloque('28', x, ('1.',), x.cuerpo(1, 2))
    n.renglon('28', x, n.fila('28', '3.') + 1, x.cuerpo(3, 4) + '\n' + x.cuerpo(5, 12))
    n.palabras('28', x, tuple(x.citas(12)), en=('3.',), veces=n.texto('28').count(x.citas(12)[0]))
    n.palabras('28', x, tuple(x.citas(13)), en=('3.',))
    n.palabras('28', x, tuple(x.citas(14)), en=n.fila('28', '4.') - 1)
    n.palabras('28', x, tuple(x.citas(15)[:2]), (x.citas(15)[2], ''), en=('6.', 'c)'))
    n.tras_bloque('28', x, ('6.', 'e)'), x.cuerpo(17, 18))
    i, cuantos = n.bloque('28', '7.', 'b)')
    n.renglon('28', x, n.fila('28', '7.'), '7. ' + limpio(x.linea(19)) + '\n' + x.cuerpo(20, 22) + '\n' + x.cuerpo(23, 24), 'cambia', i + cuantos - n.fila('28', '7.'))
    n.palabras('28', x, (x.citas(24)[0], '.'), en=('8.', 'd)'))
    n.pone_bloque('28', x, ('11.',), x.cuerpo(26, 34), todo=True)
    n.pone_bloque('28', x, ('15.',), x.cuerpo(35, 39), todo=True)
    n.renglon('28', x, -1, x.cuerpo(40, 47), 'despues')
    n.nuevos('28', o[10], [IN(28)])
    # artículo 30
    x = o[11]
    n.al_final('30', x, n.fila('30', '(II)') - 1, x.cuerpo(1, 3))
    a, b, c_ = x.citas(3)
    i = n.fila('30', '(IV)', '1.')
    n.sigue('30', x, a, b, en=i)
    n.renglon('30', x, i, n.texto('30').split('\n')[i].rstrip('.') + ', ' + c_)
    n.pone_bloque('30', x, ('(IV)', '7.'), x.cuerpo(5, 6))
    c37 = o[12].citas(0)
    n.palabras('37', o[12], *zip(c37[::2], c37[1::2]), en=1)
    n.al_final('37', o[12], 1, o[12].citas(1)[0])
    n.renglon('37', o[12], 2, '')
    n.nuevos('38', o[13], [IN(38)])
    x = o[14]
    n.palabras('39', x, tuple(x.citas(6)), en=5)
    n.palabras('39', x, tuple(x.citas(7)), en=6)
    n.renglon('39', x, 1, x.cuerpo(4, 5), 'cambia', 2)
    n.palabras('39', x, ('Art. 39.- Principios generales.- ', 'Art. 39.- Principios generales.- ' + x.cuerpo(1, 3) + '\n'))
    n.pone_bloque('46', o[15], ('10.',), o[15].cuerpo(), todo=True)
    n.nuevos('47', o[16], [IN(47)])
    x = o[17]
    n.al_final('51', x, 0, x.cuerpo(7, 8))
    n.palabras('51', x, ('permanentes.- Las', 'permanentes.- ' + x.cuerpo(1, 6) + '\nLas'))
    n.nuevos(IN(51), o[18], [IN(51, 2)])
    n.palabras('52', o[19], tuple(o[19].citas(0)), en=0)
    n.sigue('52', o[19], *o[19].citas(1), en=0)
    x = o[20]
    n.nuevos('67', x, [IN(67, i) for i in (1, 2, 3)], 2, 10, f'{_T} · Capítulo VII TARIFAS · Sección (...) IMPUESTO A LA RENTA SOBRE LA UTILIDAD EN LA ENAJENACIÓN DE DERECHOS REPRESENTATIVOS DE CAPITAL U OTROS DERECHOS')
    n.nuevos(IN(67, 3), x, [IN(67, f'p{i}') for i in (1, 2, 3, 4, 5)], 11, None, f'{_T} · Capítulo VII TARIFAS · Sección (...) INCREMENTO PATRIMONIAL NO JUSTIFICADO')
    n.sigue('68', o[21], *o[21].citas(0), en=1)
    n.palabras('68', o[21], tuple(o[21].citas(1)), en=1)
    a, b, c_, d = o[22].citas()
    n.palabras('69', o[22], (a, c_), (b, d))
    n.al_final('72', o[23], len(n.texto('72').split('\n')) - 2, o[23].cuerpo())
    x = o[24]
    n.sigue('76', x, *x.citas(0), en=0)
    n.palabras('76', x, (';', x.citas(1)[1]), en=2)
    n.renglon('76', x, n.fila('76', 'De conformidad con lo señalado en la Ley de'), limpio(re.split(r'por el siguiente:\s*', x.linea(2))[1]) + '\n' + x.cuerpo(3))
    n.sigue('77', o[25], en=('b)',))
    x = o[26]
    n.palabras('109', x, (x.citas(0)[1], ''), en=1)
    n.palabras('109', x, ('naturales ' + x.citas(1)[1], 'naturales'), en=1)
    n.renglon('109', x, -1, x.cuerpo(3), 'despues')
    x = o[27]
    n.palabras('125', x, tuple(x.citas(0)[:2]), (' ' + x.citas(0)[2], ''), en=2)
    n.renglon('125', x, -1, '')
    n.palabras('126', o[28])
    n.palabras('129', o[29], veces=n.texto('129').count('25%'))
    x = o[30]
    n.renglon('131', x, 0, x.cuerpo(1, 2))
    n.palabras('131', x, tuple(x.citas(2)), en=1)
    n.palabras('131', x, (' ' + x.citas(3)[1], ''), en=1)
    n.palabras('131', x, tuple(x.citas(4)), en=2)
    n.renglon('131', x, -1, x.cuerpo(6))
    n.articulo('132', o[31])
    n.articulo('134', o[32])
    x = o[33]
    n.palabras('136', x, (' ' + x.citas(0)[0], ''), en=n.fila('136', 'c)'))
    n.palabras('136', x, tuple(x.citas(1)), en=n.fila('136', 'c)'))
    n.sigue('136', x, *x.citas(2), en=n.fila('136', 'No obstante lo anterior'))
    x = o[34]
    n.sigue('137', x, *x.citas(0), en=('a)',))
    n.renglon('137', x, n.fila('137', 'b)', 'ii)'), x.cuerpo(2, 3))
    n.renglon('137', x, -1, x.cuerpo(4), 'despues')
    n.renglon('148', o[35], 1, o[35].cuerpo(), 'despues')
    n.renglon(IN(154, 1), o[36], -1, o[36].cuerpo(), 'despues')
    n.renglon('172', o[37], -1, o[37].cuerpo(), 'despues')
    n.nuevos('172', o[38], [IN(172)])
    n.articulo('177', o[39])
    n.articulo('181', o[40])
    n.nuevos('181', o[41], [IN(181)])
    x = o[42]
    n.pone_bloque('197', x, ('2.',), '', todo=True)
    n.tras_bloque('197', x, ('1.',), x.cuerpo(2, 4))
    viejo, nuevo = x.citas(4)
    n.palabras('197', x, (viejo, nuevo), en=('3.',), veces=n.texto('197').count(viejo))
    n.pone_bloque('197', x, ('4.',), x.cuerpo(6, 11), todo=True)
    n.pone_bloque('197', x, ('5.',), x.cuerpo(12), todo=True)
    n.articulo('203', o[43])
    n.sigue('208', o[44], *o[44].citas(0), en=1)
    n.renglon('208', o[44], -1, o[44].cuerpo(2), 'despues')
    n.sigue('211', o[45], en=('1.',))
    n.articulo('212', o[46])
    n.nuevos('214', o[47], [IN(214, f'm{i}') for i in (1, 2, 3, 4, 5)], 1, None, 'Título III APLICACION DEL IMPUESTO A LOS CONSUMOS ESPECIALES · Capítulo III MECANISMO DE CONTROL')
    x = o[48]
    n.nuevos(IN(279, 1), x, [IN(279, '1a'), IN(279, '1b')], 1, 3, _MIN)
    n.nuevos(IN(279, 3), x, [IN(279, 4), IN(279, 5), IN(279, 6)], 4, None, _MIN)
    n.disposiciones('Disposición general Segunda', o[49], 'general', ['Tercera'])
    n.disposiciones('Disposición transitoria Décima Segunda', o[50], 'transitoria', ['Décima Tercera', 'Décima Cuarta', 'Décima Quinta', 'Décima Sexta', 'Décima Séptima', 'Décima Octava', 'Décima Novena', 'Vigésima', 'Vigésima Primera'])


# ---------- 2015 a 2018 ----------

_ENA = f'{_T} · Capítulo VII TARIFAS · Sección (...) IMPUESTO A LA RENTA SOBRE LA UTILIDAD EN LA ENAJENACIÓN DE DERECHOS REPRESENTATIVOS DE CAPITAL U OTROS DERECHOS'


def _d580(n):
    o = ordenes('ro2015-448', 11, 13, 'REFORMAS AL REGLAMENTO', 'SEGUNDA PARTE')
    n.nuevos('4', o[1], [IN(4)])
    for i in (2, 3):
        n.palabras('15', o[2], ('distribuidos', 'repartidos'), en=i)
    n.renglon('27', o[3], n.fila('27', '5.'), o[3].cuerpo(), 'despues')
    n.renglon('28', o[4], n.fila('28', '11.', 'd.'), o[4].cuerpo(1, 2), 'despues')
    n.palabras('28', o[4], ('15. Gastos de instalación', '17. Gastos de instalación'))
    n.pone_bloque(IN(28), o[5], ('3.',), o[5].cuerpo(1, 2))
    n.pone_bloque(IN(28), o[5], ('6.',), o[5].cuerpo(3))
    n.renglon(IN(67, 1), o[6], n.fila(IN(67, 1), 'b.'), o[6].cuerpo(), 'despues')
    n.nuevos(IN(67, 1), o[7], [IN(67, '1b')])
    n.renglon(IN(67, 2), o[8], 0, 'Art. (...).- Formas de determinar la utilidad.- ' + o[8].cuerpo(), 'cambia', 2)
    n.nuevos(IN(67, 2), o[9], [IN(67, '2b')])
    n.nuevos(IN(67, 3), o[10], [IN(67, '3b')])
    n.renglon('88', o[11], -2, o[11].cuerpo())
    # la orden 12 quita un punto repetido del artículo 137, que aquí ya no estaba
    n.nuevos('141', o[13], [IN(141, 0)])
    n.renglon('148', o[14], 2, o[14].cuerpo(), 'despues')
    n.renglon('153', o[15], -1, o[15].cuerpo(), 'despues')
    n.renglon(IN(154, 1), o[16], -1, '')
    n.poner('Disposición transitoria Vigésima Primera', o[17].clave, o[17].pagina, n.texto('Disposición transitoria Vigésima Primera') + '.', True)


def _d2015(n):
    o = ordenes('ro2015-647-S', 3, 4, 'EXPEDIR LAS SIGUIENTES REFORMAS', 'Artículo Final')
    n.al_final('28', o[1], n.fila('28', '16.') + 3, o[1].cuerpo())
    n.tras_bloque(IN(28), o[2], ('9.',), o[2].cuerpo())
    n.tras_bloque(IN(253), o[3], ('1.',), o[3].cuerpo())
    k = 'ro2015-660-2S'
    o = ordenes(k, 3, 5, 'Decreta', 'DISPOSICIÓN GENERAL')
    for i in (4, 5):
        n.fuera(IN(23, i), o[1], 'Decreto Ejecutivo 866')
    n.nuevos('238', _titulo_eps(k), [f'Art. {i} del Título (...) de las organizaciones de la economía popular y solidaria' for i in range(1, 8)], propio=True)
    k = 'ro2015-660-2S'
    o = suelta(k, 'Artículo 2. Reformas al Reglamento para la Aplicación', 'Disposición derogatoria', 6, 7)
    n.renglon(IN(13), o, 0, re.sub(r'(?m)^(De [\d.]+ (?:a [\d.]+|en adelante)) (\d[\d,]*%)$', r'\1: \2', o.cuerpo()), 'despues')
    o = suelta(k, 'Disposición derogatoria única.- Deróguese la Disposición Transitoria Décima Cuarta', 'Disposición final', 7)
    n.fuera('Disposición transitoria Décima Cuarta', o, 'Decreto Ejecutivo 869')
    o = suelta('ro2016-665', 'PRESIDENCIA DE LA REPÚBLICA', 'CONSEJO DE LA JUDICATURA', 47)
    n.palabras('28', o, (' En caso de operaciones con partes relacionadas locales', '\nEn caso de operaciones con partes relacionadas locales'))


def _titulo_eps(k):
    """El título que el Decreto 866 agrega después del artículo 238: siete artículos con numeración propia."""
    o = Orden(k, 3, 'A continuación del artículo 238 agréguese el siguiente Título:')
    dentro = False
    for pagina, t, _ in e.parrafos(k, 3, 5):
        t = _CORRIDO.sub(' ', t).strip()
        if t.startswith('DISPOSICIÓN GENERAL'):
            return o
        dentro = dentro or t.startswith('“Título (')
        if dentro and t:
            o.renglones.append((pagina, t))


def _d973(n):
    o = ordenes('ro2016-736-S', 2, 8, 'Artículo 2.- En el Reglamento para la Aplicación de la Ley de R', 'Artículo 3.- En el', r'(\d+)\.')
    n.nuevos('7', o[1], [IN(7, 0)])
    n.nuevos('15', o[2], [IN(15)])
    n.renglon('28', o[3], n.fila('28', '11.', 'e.'), o[3].cuerpo(), 'despues')
    n.renglon('28', o[4], n.fila('28', '12.') + 1, o[4].cuerpo(), 'despues')
    n.sigue('28', o[5], en=('16.',))
    n.renglon('30', o[6], n.fila('30', '(III)') - 2, o[6].cuerpo(), 'cambia', 2)
    n.renglon('30', o[7], n.fila('30', '(IV)', '8.'), o[7].cuerpo())
    n.palabras('31', o[8], en=0)
    n.renglon('31', o[9], n.fila('31', 'g)'), o[9].cuerpo())
    i = n.fila(IN(67, 1), 'Cuando se enajenan')
    n.renglon(IN(67, 1), o[10], i, o[10].cuerpo(), 'cambia', 3)
    n.articulo(IN(67, 2), o[11])
    n.nuevos(IN(67, '3b'), o[12], [IN(67, f's{i}') for i in (1, 2, 3, 4)])
    n.sigue('73', o[13])
    n.sigue('76', o[14])
    n.articulo('85', o[15], 0, 7)
    n.articulo('86', o[15], 7)
    a, b, c_, d = o[16].citas()
    n.palabras('89', o[16], (a, b), (' ' + c_, d))
    n.renglon('109', o[17], 1, o[17].cuerpo(), 'cambia', 2)
    n.sigue(IN(141, 0), o[18], *o[18].citas()[1:], en=0)
    n.renglon('148', o[19], 1, o[19].cuerpo())
    n.renglon('148', o[20], 4, o[20].cuerpo())
    n.renglon('158', o[21], n.fila('158', 'Julio a Diciembre'), o[21].cuerpo(), 'despues')
    n.renglon('173', o[22], -1, o[22].cuerpo().replace('Para, efectos', 'Para efectos'), 'despues')
    n.articulo(IN(214, 'b3'), o[23])
    n.articulo(IN(214, 'b4'), o[24])
    n.sigue('218', o[25], en=0)
    n.sigue('262', o[26], en=17)
    a, b, c_, d = o[27].citas()
    n.palabras('262', o[27], (a, b), (c_, d), en=19)
    n.renglon('262', o[28], 20, o[28].cuerpo(), 'despues')
    n.poner('275', o[29].clave, o[29].pagina, n.texto('275').rstrip('.') + '. ' + o[29].citas()[0] + '.', True)
    n.palabras('279', o[30], (o[30].citas()[0], ''), en=0)
    n.palabras('279', o[31], ('normas de auditoría de general aceptación', 'normas internacionales de auditoría'), en=1)
    n.renglon('279', o[32], 2, o[32].cuerpo(), 'despues')
    n.disposiciones('Disposición general Tercera', o[33], 'general', ['Cuarta'])
    for x in ('Primera', 'Sexta'):
        n.fuera(f'Disposición transitoria {x}', o[34], 'Decreto Ejecutivo 973')


def _d1064(n):
    o = ordenes('ro2016-771-S', 2, 5, 'Artículo 1.- En el Reglamento para la aplicación de la Ley de R', 'Artículo 2.- En el', r'(\d+)\.')
    n.nuevos('183', o[1], [IN(183, i) for i in range(1, 9)])
    n.palabras('30', o[2])
    n.palabras('31', o[3], (o[3].citas()[0], ''))
    n.pone_bloque('34', o[4], ('d)', '2.'), '')
    n.renglon('34', o[4], -1, o[4].cuerpo(2), 'despues')
    n.articulo('49', o[5])
    n.palabras('49', o[5], ('Art. 49.- : ', 'Art. 49.- '))
    n.palabras('50', o[6])
    n.palabras('60', o[7])
    n.palabras('73', o[8])
    n.sigue('76', o[9], en=('a)',))
    n.articulo('177', o[10])
    n.palabras('181', o[11])
    n.nuevos(IN(181), o[12], [IN(181, 2)])
    x = o[13]
    n.tras_bloque('197', x, ('3.',), x.cuerpo(1, 2).replace('(3.1.)', '3.1.'))
    n.palabras('197', x, ('incluida la cerveza.', 'incluida la cerveza industrial y artesanal.'), en=n.fila('197', '5.'))
    n.renglon('197', x, -1, x.cuerpo(4), 'despues')
    n.renglon('198', o[14], n.fila('198', '1.') + 1, o[14].cuerpo(), 'despues')
    n.renglon('211', o[15], n.fila('211', '6.'), o[15].cuerpo(), 'despues')
    n.renglon('212', o[16], -1, o[16].cuerpo(), 'despues')
    n.palabras('262', o[17], en=19)
    n.nuevos(IN(279, 6), o[18], [IN(279, 7)])
    n.disposiciones('Disposición general Cuarta', o[19], 'general', ['Quinta'])
    n.disposiciones('Disposición transitoria Vigésima Primera', o[20], 'transitoria', ['Vigésima Segunda', 'Vigésima Tercera', 'Vigésima Cuarta'])


def _hasta_2018(n):
    o = suelta('ro2016-774-2S', 'PRIMERA.- A continuación de la Disposición General Quinta', 'SEGUNDA.- En el', 7)
    n.disposiciones('Disposición general Quinta', o, 'general', ['Sexta'])
    o = ordenes('ro2017-918-S', 2, 4, 'Artículo 1.- En el Reglamento para la aplicación de la Ley de R', 'Artículo 2.- En el', r'(\d+)\.')
    n.palabras('28', o[1], (' ' + o[1].citas()[0], ''), en=('11.', 'f.'))
    n.renglon('46', o[2], n.fila('46', 'Empleados nuevos:'), o[2].cuerpo(1, 3), 'despues')
    n.renglon('46', o[2], -1, o[2].cuerpo(4), 'despues')
    n.sigue('76', o[3], en=1)
    n.articulo('78', o[4])
    n.nuevos('114', o[5], [IN(114)])
    n.renglon('128', o[6], 1, '')
    n.articulo('189', o[7])
    n.pone_bloque('197', o[8], ('5.',), o[8].cuerpo(), todo=True)
    n.nuevos('232', o[9], [IN(232)])
    o = suelta('ro2017-971-S', 'SEGUNDA: Elimínese del artículo 61', 'DISPOSICIÓN FINAL', 6)
    n.palabras('61', o, (' ' + o.citas()[0], ''))
    o = suelta('ro2018-230-2S', 'Artículo 1.- En los artículos 72, 77, 81, 102 y 158', 'Artículo 2', 3)
    for num in ('72', '77', '81', '102', '158'):
        n.palabras(num, o)


# ---------- decretos 476 y 617 (2018) ----------

def EPS(i):
    return f'Art. {i} del Título (...) de las organizaciones de la economía popular y solidaria'


def _d476(n):
    o = ordenes('ro2018-312-S', 2, 14, 'Artículo 1.- Realícense', 'CAPÍTULO II', r'(\d+)\.')
    n.articulo(IN(4), o[1])
    n.nuevos(IN(7, 3), o[2], [IN(7, i) for i in (4, 5, 6, 7)])
    n.palabras('15', o[3], ('25%', '28%'), en=-1) if '25%' in n.texto('15').split('\n')[-1] else None
    n.palabras('15', o[3], ('22%', '25%'), en=-1, veces=n.texto('15').split('\n')[-1].count('22%'))
    n.nuevos(IN(23, 3), o[4], [IN(23, 'n4')])
    n.renglon('25', o[5], 1, '')
    n.nuevos('25', o[6], ['25.1', '25.2'])
    n.articulo('26', o[7])
    n.palabras('27', o[8], en=-1)
    x = o[9]
    n.pone_bloque('28', x, ('1.', 'f)'), x.cuerpo(1, 2))
    n.pone_bloque('28', x, ('1.', 'g)'), '')
    n.renglon('28', x, n.fila('28', '11.', 'f.'), '')
    cuadro = x.cuerpo(8).rstrip(' .').replace('microempresas Límite', 'microempresas | Límite').replace(' Hasta 5% 6% Desde 5,01% hasta 10% 8% Desde 10,01% en adelante 10%', '\nHasta 5% | 6%\nDesde 5,01% hasta 10% | 8%\nDesde 10,01% en adelante | 10%')
    n.tras_bloque('28', x, ('17.',), x.cuerpo(5, 8) + '\n' + cuadro)
    x = o[10]
    n.palabras(IN(28), x, (x.citas(0)[0] + ' ', ''), en=0)
    n.palabras(IN(28), x, tuple(x.citas(1)), en=('5.',))
    n.tras_bloque(IN(28), x, ('10.',), x.cuerpo(3))
    n.articulo('34', o[11])
    n.palabras('34', o[11], ('Vivienda: 0,325 veces Educación, incluido arte y cultura: 0,325 veces Alimentación: 0,325 veces Vestimenta: 0,325 veces Salud: 1,3 veces',
                              'Vivienda: 0,325 veces\nEducación, incluido arte y cultura: 0,325 veces\nAlimentación: 0,325 veces\nVestimenta: 0,325 veces\nSalud: 1,3 veces'))
    n.renglon('37', o[12], 1, o[12].cuerpo())
    n.renglon('38', o[13], 0, o[13].cuerpo())
    n.renglon('46', o[14], n.fila('46', '11.'), '')
    n.renglon('46', o[14], -1, o[14].cuerpo(2), 'despues')
    x = o[15]
    n.renglon('51', x, n.fila('51', 'Para que las sociedades puedan obtener la reducción'), x.cuerpo(1, 2))
    n.renglon('51', x, n.fila('51', 'Las sociedades deberán destinar el valor'), x.cuerpo(3, 4))
    n.renglon('51', x, n.fila('51', 'Cuando la reinversión se destine a maquinaria'), x.cuerpo(5, 6), 'despues')
    n.renglon('51', x, n.fila('51', 'Para poder beneficiarse de la reducción'), x.cuerpo(7, 8))
    i = n.fila('51', 'En el caso de organizaciones del sector financiero')
    if _plano('\n'.join(n.texto('51').split('\n')[i:i + 6])) != _plano(x.cuerpo(9)):
        raise ValueError('D.476: los incisos que elimina del artículo 51 no son los que se quitan')
    n.renglon('51', x, i, '', 'cambia', 6)
    n.renglon(IN(51, 2), o[16], 1, o[16].cuerpo())
    n.articulo(IN(67, 'p2'), o[17])
    x = o[18]
    n.renglon('76', x, n.fila('76', 'a)'), x.cuerpo(1, 2))
    n.renglon('76', x, n.fila('76', 'b)'), x.cuerpo(3, 4))
    n.renglon('76', x, n.fila('76', '• El cero punto cuatro por ciento (0.4%) del total de ingresos'), x.cuerpo(5, 8), 'despues')
    n.renglon('76', x, n.fila('76', 'Las sociedades, las sucesiones indivisas obligadas'), x.cuerpo(9, 10))
    n.renglon('76', x, n.fila('76', 'Para efecto del cálculo del anticipo del impuesto a la renta, se excluirá'), x.cuerpo(13, 14))
    n.articulo('78', o[19])
    n.palabras('81', o[20], en=1)
    x = o[21]
    a, b, c_, d = x.citas(0)
    n.palabras('126', x, (a.replace('general de impuesto', 'general del impuesto'), b), (c_, d), en=0)
    n.al_final('126', x, 0, x.citas(1)[0])
    n.palabras('129', o[22], veces=n.texto('129').count('22%'))
    n.renglon('131', o[23], 0, o[23].cuerpo(), 'despues')
    a, b, c_, d = o[24].citas()
    n.palabras('137', o[24], (c_, d), (a, b), en=n.fila('137', 'b)', 'ii)'))
    n.al_final('137', o[25], ('d)',), o[25].citas()[0])
    n.renglon('148', o[26], n.fila('148', 'Se entenderá, para efectos tributarios, como exportador habitual'), '', 'cambia', 3)
    x = o[27]
    n.renglon('153', x, n.fila('153', 'a)', '4.'), x.cuerpo(1, 2), 'despues')
    n.renglon('153', x, n.fila('153', 'b)') + 2, x.cuerpo(3, 4))
    n.palabras('157', o[28], en=('4.',))
    n.renglon('173', o[29], 1, o[29].cuerpo())
    n.articulo('185', o[30])
    x = o[31]
    n.tras_bloque('197', x, ('4.',), x.cuerpo(1, 2))
    n.pone_bloque('197', x, ('5.',), _filas(x.cuerpo(3).replace('Participación Rebaja', 'Participación | Rebaja').replace('DESDE HASTA %', 'DESDE | HASTA | %')), todo=True)
    n.articulo('202', o[32])
    n.renglon('211', o[33], -1, o[33].cuerpo().replace('ingesta humana.”', 'ingesta humana.'), 'despues')
    n.palabras(IN(214, 'm1'), o[34], ('fabricante', 'fabricante ' + o[34].citas(0)[0]))
    n.sigue(IN(214, 'm3'), o[34], *o[34].citas(1))
    n.fuera(IN(232), o[35], 'Decreto Ejecutivo 476')
    x = o[36]
    n.renglon(EPS(1), x, -1, x.cuerpo(1, 3))
    n.poner(EPS(3), x.clave, x.donde(4), x.cuerpo(4, 6))
    n.renglon(EPS(4), x, 2, x.cuerpo(7, 10), 'cambia', 3)
    n.palabras(EPS(5), x, (x.cuerpo(11, 12).rstrip('.'), x.cuerpo(13, 14).rstrip('.')))
    n.poner(EPS(6), x.clave, x.donde(15), x.cuerpo(15, 16))
    n.poner(EPS(7), x.clave, x.donde(17), x.cuerpo(17))
    n.renglon('262', o[37], -1, o[37].cuerpo(), 'despues')
    n.renglon('276', o[38], -1, o[38].cuerpo(), 'despues')
    n.nuevos('276', o[39], [IN(276)])
    n.renglon('279', o[40], 0, o[40].cuerpo(), 'cambia', 2)
    n.palabras('279', o[41], en=2)
    a, b, c_, d = o[42].citas()[1:]
    n.palabras('Disposición general Tercera', o[42], (c_, d), (a, b))
    o = suelta('ro2018-336-S', 'Artículo Único.- En el segundo inciso del artículo 131', None, 5)
    x, y = o.citas(None)
    t = n.texto('131').split('\n')
    n.renglon('131', o, 1, t[1].replace(x, x + y).rstrip('.') + '.')
    if y not in n.texto('131'):
        raise ValueError('D.499: no entró en el artículo 131')


def _plano(t):
    return re.sub(r'\W+', ' ', ''.join(x for x in unicodedata.normalize('NFD', t) if not unicodedata.combining(x))).lower().strip()


def _filas(t):
    """Cuadros de porcentajes DESDE - HASTA - %: un renglón por tramo."""
    return re.sub(r'\s*(\d+,\d\d%) (\d+,\d\d%) (\d+(?:,\d+)?%)', r'\n\1 | \2 | \3', t)


def _d617(n):
    o = ordenes('ro2018-392-S', 5, 18, 'Artículo 11.- Realícense', 'CAPÍTULO V REF', r'(\d+)\.')
    n.palabras('3', o[1])
    n.palabras('5', o[2], en=0)
    n.palabras('7', o[3], en=('3.',))
    n.nuevos(IN(7, 1), o[4], [IN(7, '1p')])
    n.nuevos(IN(7, 2), o[5], [IN(7, '2d')])
    n.articulo('15', o[6])
    n.nuevos('15', o[7], [IN(15, 0)])
    n.nuevos(IN(23, 'n4'), o[8], [IN(23, 'n5'), IN(23, 'n6')])
    n.renglon(IN(23, 1), o[9], -2, o[9].cuerpo(2))
    n.renglon(IN(23, 1), o[9], 1, '', 'cambia', 2)
    x = o[10]
    n.pone_bloque('28', x, ('16.',), x.cuerpo(15, 26), todo=True)
    n.tras_bloque('28', x, ('17.',), x.cuerpo(27))
    n.tras_bloque('28', x, ('11.',), x.cuerpo(5, 14))
    n.palabras('28', x, tuple(x.citas(0)), en=n.fila('28', '11.') + 1)
    n.renglon('28', x, n.fila('28', '11.', 'e.'), x.cuerpo(2, 4), 'despues')
    x = o[11]
    n.palabras(IN(28), x, (' parcial', ''), (x.citas(0)[1], x.citas(0)[1] + ', baja'), en=('1.',))
    n.pone_bloque(IN(28), x, ('3.',), '3. ' + x.citas(1)[0])
    a, b, c_, d = x.citas(2)
    n.palabras(IN(28), x, (a, b), (c_, c_ + d), en=('4.',))
    n.pone_bloque(IN(28), x, ('5.',), '5. ' + x.citas(3)[0])
    n.renglon(IN(28), x, n.fila(IN(28), '7.'), '7. ' + x.cuerpo(5, 7), 'cambia', 2)
    n.tras_bloque(IN(28), x, ('11.',), x.cuerpo(8))
    x = o[12]
    n.sigue('37', x, *x.citas(3), en=n.fila('37', 'Las personas naturales que, de acuerdo'))
    n.sigue('37', x, *x.citas(0), en=1)
    n.renglon('37', x, 1, x.cuerpo(2, 3), 'despues')
    x = o[13]
    if _plano('\n'.join(n.texto('51').split('\n')[:6])).split('permanentes ', 1)[1] != _plano(x.cuerpo(1, 7)):
        raise ValueError('D.617: los incisos que cambia del artículo 51 no son los que rigen')
    n.renglon('51', x, 0, 'Art. 51.- Tarifa para sociedades y establecimientos permanentes.- ' + x.cuerpo(8, 19), 'cambia', 6)
    n.palabras('51', x, tuple(x.citas(19)))
    n.palabras('51', x, tuple(x.citas(20)))
    n.articulo(IN(51), o[14])
    n.renglon(IN(51, 2), o[15], 1, o[15].cuerpo())
    n.nuevos(IN(51, 2), o[16], [IN(51, 3)])
    n.articulo(IN(67, 2), o[17])
    n.articulo(IN(67, 3), o[18])
    a, b = o[19].citas()[1:]
    n.palabras(IN(67, 's3'), o[19], (a + '.', a + b))
    n.palabras(IN(72), o[20], (' ' + o[20].citas()[0], '.'), en=4)
    n.renglon('77', o[21], n.fila('77', 'El saldo del anticipo pagado, se liquidará'), '')
    n.articulo('78', o[22])
    n.articulo('79', o[23])
    n.fuera('80', o[24], 'Decreto Ejecutivo 617')
    n.renglon('125', o[25], 2, o[25].cuerpo())
    n.nuevos('125', o[26], [IN(125)])
    x = o[27]
    n.palabras('126', x, (x.citas(0)[0], x.citas(0)[1].rstrip('.')), en=0)
    n.palabras('126', x, (' ' + x.citas(1)[0], ''), en=0)
    x = o[28]
    a, b, c_ = x.citas(0)
    n.palabras('131', x, (a, ''), (b, c_), en=3)
    n.renglon('131', x, 4, '')
    n.renglon('131', x, 1, '')
    x = o[29]
    i = n.fila('136', 'b)')
    n.renglon('136', x, i, n.texto('136').split('\n')[i].rstrip(' .;') + x.citas(0)[0] + '.')
    n.renglon('136', x, n.fila('136', 'c)'), '')
    n.renglon('136', x, n.fila('136', 'No obstante lo anterior, dicha retención'), x.cuerpo(5), 'cambia', 2)
    i = n.fila('137', 'Para la aplicación del presente artículo se tendrán en cuenta')
    n.poner('137', o[30].clave, o[30].pagina, '\n'.join(n.texto('137').split('\n')[:i]), True)
    n.palabras('138', o[31])
    for i, frase in ((4, 'exportador habitual de bienes'), (5, 'exportadores habituales de bienes')):
        n.palabras('148', o[32], (frase, frase + ' y servicios'), en=i, veces=n.texto('148').split('\n')[i].count(frase))
    n.renglon('148', o[32], -1, '')
    n.renglon('153', o[33], -1, o[33].cuerpo(), 'despues')
    n.renglon('172', o[34], -1, o[34].cuerpo(), 'despues')
    n.nuevos('172', o[35], [IN(172, 0)])
    n.nuevos('173', o[36], [IN(173, i) for i in (1, 2, 3)])
    n.articulo('180', o[37])
    for i in range(1, 9):
        n.fuera(IN(183, i), o[38], 'Decreto Ejecutivo 617')
    n.articulo('185', o[39])
    n.articulo('195', o[40])
    n.nuevos('195', o[41], [IN(195, 1), IN(195, 2)])
    x = o[42]
    i = n.fila('197', '5.')
    n.renglon('197', x, i + 2, x.cuerpo(1, 4), 'despues')
    n.renglon('197', x, n.fila('197', 'El ámbito artesanal que establece'), x.cuerpo(5))
    n.nuevos('199', o[43], [IN(199, 0)])
    n.sigue('204', o[44])
    n.sigue('205', o[45], en=1)
    n.pone_bloque('211', o[46], ('7.',), o[46].cuerpo())
    n.sigue('214', o[47])
    n.nuevos(IN(214, 'a4'), o[48], [IN(214, 'a5'), IN(214, 'a6')])
    n.renglon('224', o[49], n.fila('224', 'Las notas de venta y documentos complementarios no generarán'), o[49].cuerpo())
    n.articulo('228', o[50])
    n.renglon('240', o[51], 1, o[51].cuerpo(), 'cambia', 2)
    n.renglon('262', o[52], -2, '')
    # la orden 53 agrega un inciso a una disposición general «Primera» sobre la prelación de los créditos tributarios: ver los avisos
    x = o[54]
    x.renglones[0] = (x.renglones[0][0], '(...).- ' + limpio(x.linea(0)).split('.- ', 1)[1]) if x.renglones else None
    n._nueva('', 'Disposición general innumerada', '\n'.join(limpio(t) for _, t in x.renglones), x.clave, x.donde(0), 'Disposiciones generales', 'Disposición general Sexta')


# ---------- 2019 y 2020 ----------

def _i(o, marca, desde=0):
    """Número del renglón de la orden que empieza así."""
    j = next((j for j in range(desde, len(o.renglones)) if re.match(r'["“\']?' + e.g.l._flexible(marca), o.linea(j))), None)
    if j is None:
        raise ValueError(f'{o.clave}: la orden no trae «{marca}»')
    return j


def _noveno(dias):
    return '\n'.join(f'{d}: {x}' for d, x in zip('1234567890', dias))


def _d2019(n):
    o = suelta('ro2019-524-S', 'Artículo Único.- Sustituir el inciso que se encuentra', 'DISPOSICIÓN FINAL', 2)
    dias = re.findall(r'\b(\d\d d(?:el|e!)) mes correspondiente', o.linea(2))
    if len(dias) != 10:
        raise ValueError('D.806: el calendario no trae diez fechas')
    a, b = n.fila('77', 'El valor resultante deberá'), n.fila('77', 'Cuando una fecha de vencimiento')
    n.renglon('77', o, a, o.cuerpo(0, 1) + '\n' + 'Si el noveno dígito es Fecha máxima de presentación\n' + _noveno(f'{x[:2]} del mes correspondiente' for x in dias), 'cambia', b - a)
    o = ordenes('ro2020-173-S', 3, 4, 'Art. 1.-', 'Art. 2.-', r'Art\. (\d)\.-')
    n.nuevos('92', o[1], ['92.1'])


def _d1114(n):
    o = ordenes('ro2020-260-2S', 2, 104, 'Artículo 1.', 'b) Afectación en act', r'(?:Artículo|Articulo|Art\.) (\d+)\s?\.?-?')
    n.renglon('2', o[1], 1, o[1].cuerpo())
    n.punto('3', o[2], -1, o[2].citas()[0])
    n.articulo(IN(7, '2d'), o[3])
    n.nuevos(IN(7, 4), o[4], [IN(7, '4o')])
    n.articulo(IN(7, 5), o[5])
    n.numera(IN(13), '13.1')
    n.articulo('13.1', o[6], 0, _i(o[6], 'Art. 13.2'))
    n.nuevos('13.1', o[6], ['13.2'], _i(o[6], 'Art. 13.2'))
    n.articulo('15', o[7])
    n.numera(IN(15, 0), '15.1')
    n.articulo('15.1', o[8])
    n.pone_bloque('20', o[9], ('e)',), o[9].cuerpo().rstrip(' .'))
    n.primero(IN(23, 'n5'), o[10])
    n.palabras(IN(23, 'n6'), o[11], (' ' + o[11].citas()[0], ''), en=0)
    n.nuevos(IN(23, 'n6'), o[12], [IN(23, 'n7'), IN(23, 'n8')])
    x = o[13]
    a, b = _i(x, 'f) Las provisiones'), _i(x, '2. En el número 11')
    n.pone_bloque('28', x, ('1.', 'f)'), x.cuerpo(a, b))
    a, b = _i(x, '20. Los recursos'), len(x.renglones)
    n.renglon('28', x, -1, x.cuerpo(a, b), 'despues')
    f = n.fila('28', '11. Promoción')
    n.palabras('28', x, tuple(x.citas(_i(x, 'a) Sustitúyase el texto'))), en=f)
    n.renglon('28', x, n.fila('28', '12. Mermas') - 1, x.cuerpo(_i(x, 'h. Los gastos'), _i(x, '3. Al final del artículo 28')), 'despues')
    n.renglon('28', x, n.fila('28', '11. Promoción', 'e.'), x.cuerpo(_i(x, 'e. Se podrá deducir'), _i(x, 'd) Al final')), 'cambia', 3)
    n.renglon('28', x, f + 1, x.cuerpo(_i(x, 'Para la deducibilidad de costos'), _i(x, 'c) Sustitúyase el literal e)')))
    x = o[14]
    n.renglon(IN(28), x, -1, x.cuerpo(_i(x, '13. Por la diferencia')), 'despues')
    # la sustitución del número 11 rige desde el ejercicio fiscal 2021 (disposición transitoria Quinta del decreto, página 105)
    t = n.texto(IN(28)).split('\n')
    a = n.fila(IN(28), '11. Las provisiones')
    t[a:a + 1] = x.cuerpo(1, _i(x, '2. Agréguese al final')).split('\n')
    n.desde_dia(IN(28), x.clave, x.pagina, '\n'.join(t), '2021-01-01')
    n.renglon('29', o[15], n.fila('29', '2.'), o[15].cuerpo(), 'despues')
    a = n.fila('30', '(II)')
    n.renglon('30', o[16], a, o[16].cuerpo(), 'cambia', n.fila('30', '(III)') - a)
    n.articulo('34', o[17])
    n.palabras('34', o[17], ('Vivienda: 0,325 veces Educación, incluido arte y cultura: 0,325 veces Alimentación: 0,325 veces Vestimenta: 0,325 veces Salud: 1,3 veces',
                              'Vivienda: 0,325 veces\nEducación, incluido arte y cultura: 0,325 veces\nAlimentación: 0,325 veces\nVestimenta: 0,325 veces\nSalud: 1,3 veces'))
    n.renglon('46', o[18], -1, o[18].cuerpo(), 'despues')
    n.renglon('72', o[19], n.fila('72', 'Las mismas sanciones'), o[19].cuerpo(3))
    n.renglon('72', o[19], n.fila('72', 'Cuando una fecha de vencimiento') - 1, o[19].cuerpo(1, 2), 'despues')
    n.renglon(IN(72), o[20], n.fila(IN(72), 'Para el caso del diferimiento del pago del anticipo'), '')
    n.renglon(IN(72), o[20], 2, o[20].cuerpo(1, 2))
    for num, i in (('73', 21), ('76', 22), ('77', 23), ('79', 25)):
        n.articulo(num, o[i])
    n.fuera('78', o[24], 'Decreto Ejecutivo 1114')
    n.primero('81', o[26])
    n.punto('82', o[27], ('2.',), ', ' + o[27].manda.split('inclúyase:')[1].strip(' ".'))
    n.articulo('92', o[28])
    n.renglon('102', o[29], -1, o[29].cuerpo(), 'despues')
    n.palabras('103', o[30], en=0)
    n.renglon('109', o[31], 1, o[31].cuerpo(), 'cambia', 2)
    n.palabras('116', o[32], (o[32].citas(0)[0], o[32].citas(1)[0]))
    n.primero('117', o[33])
    n.renglon('122', o[34], -1, o[34].cuerpo(), 'despues')
    n.articulo('125', o[35])
    n.fuera(IN(125), o[36], 'Decreto Ejecutivo 1114')
    n.articulo('126', o[37])
    n.palabras('128', o[38], en=1)
    n.renglon('131', o[39], 2, '')
    n.renglon('136', o[40], n.fila('136', 'La retención de impuesto a la renta sobre dividendos'), '', 'cambia', 2)
    n.renglon('136', o[40], n.fila('136', 'a)'), o[40].cuerpo(1, 2), 'despues')
    n.fuera('137', o[41], 'Decreto Ejecutivo 1114')
    n.palabras('138', o[42], tuple(z.rstrip(' .-') for z in o[42].citas()[:2]), en=0)
    n.renglon('140', o[43], -1, o[43].cuerpo(), 'despues')
    n.nuevos('140', o[44], ['140.1'])
    n.nuevos('146', o[45], ['146.1'])
    n.articulo('147', o[46])
    n.nuevos('147', o[47], ['147.1', '147.2'])
    n.renglon('148', o[48], 4, '', 'cambia', 2)
    n.nuevos('148', o[49], ['148.1'])
    n.renglon('151', o[50], 0, o[50].cuerpo(), 'despues')
    n.articulo('153', o[51])
    a, b, d = o[52].citas(0)
    n.palabras('154', o[52], (f'{a} {b}', f'{a}{d.rstrip(",")},'.replace('pagadoy', 'pagado y')), en=0)
    n.palabras('154', o[52], tuple(o[52].citas(1)), en=2)
    n.renglon('157', o[53], 1, o[53].cuerpo(1, 3), 'cambia', 2)
    n.renglon('157', o[53], -1, o[53].cuerpo(4), 'despues')
    n.renglon('158', o[54], n.fila('158', 'Los contribuyentes que tengan su domicilio principal'), o[54].cuerpo(3))
    n.al_final('158', o[54], 0, o[54].cuerpo(1, 2))
    x = 'y, de ser el caso, por el IVA retenido cuando corresponda,'
    for j, i in ((0, 0), (1, 4)):
        if x not in o[55].linea(j):
            raise ValueError('D.1114: la orden 55 no dice lo que se aplica')
        n.palabras('172', o[55], ('y retenido', x), en=i)
    if x not in o[56].manda:
        raise ValueError('D.1114: la orden 56 no dice lo que se aplica')
    n.palabras(IN(172), o[56], ('y retenido', x))
    x = o[57]
    n.sigue('177', x, 'ser certificados por la autoridad nacional de inclusión económica y social', x.linea(0).split('inclúyase: ')[1].strip(' ",.'), en=0)
    n.renglon('177', x, 1, x.linea(1).split('siguiente: ')[1].strip(' "'))
    n.punto('177', x, 4, x.linea(2).split('inclúyase: ')[1])
    n.sigue('177', x, 'el sujeto pasivo solicitó', x.linea(3).split('inclúyase ')[1].strip(' ".'), en=6)
    n.articulo('181', o[58])
    x = o[59]
    n.numera(IN(181), '181.1')
    n.numera(IN(181, 2), '181.2')
    n.articulo('181.1', x, 0, _i(x, 'Art. 181.2'))
    n.articulo('181.2', x, _i(x, 'Art. 181.2'))
    n.nuevos('184', o[60], ['184.1'])
    n.articulo('188', o[61])
    n.renglon('189', o[62], 2, o[62].cuerpo(), 'despues')
    x = o[63]
    m = {k: _i(x, t) for k, t in dict(uno='1. Servicios gravados', tres='En el número 3.1.', movil='3.2. Servicios', cuatro='4. Sustitúyanse', cinco='5. Sustitúyase el número 8', seis='6. A continuación del número 9').items()}
    n.renglon('197', x, -1, x.cuerpo(m['seis'] + 1), 'despues')
    n.pone_bloque('197', x, ('8.',), x.cuerpo(m['cinco'] + 1, m['seis']))
    a = n.fila('197', '4. Bienes importados')
    n.renglon('197', x, a, x.cuerpo(m['cuatro'] + 1, m['cinco']), 'cambia', n.fila('197', '7. Bebidas') - a)
    n.renglon('197', x, a - 1, x.cuerpo(m['movil'], m['cuatro']), 'despues')
    c1, c2, c3 = re.findall(r'"([^"]+)', x.linea(m['tres']))[0::2]
    n.palabras('197', x, (c1, f'{c1} {c2}'.rstrip(' ,')), en=a - 1)
    n.palabras('197', x, (', ' + c3.strip(' ,."'), ''), en=a - 1)
    n.renglon('197', x, 1, x.cuerpo(m['uno'], m['tres']), 'cambia', 4)
    n.nuevos('197', o[64], ['197.1'])
    n.articulo('198', o[65])
    n.renglon('199', o[66], 1, o[66].cuerpo())
    x = o[67]
    p = n.parte(IN(199, 0))  # el de las armas pasa a ser el 199.1 y el de los vehículos, el 199.2
    n.partes.remove(p)
    n.partes.insert(n.partes.index(n.parte(IN(199))) + 1, p)
    n.numera(IN(199, 1), '199.1')
    n.numera(IN(199, 0), '199.2')
    a, b = _i(x, 'Art. 199.2'), _i(x, 'Art. 199.3')
    n.articulo('199.1', x, 0, a)
    n.articulo('199.2', x, a, b)
    n.nuevos('199.2', x, ['199.3', '199.4', '199.5', '199.6'], b)
    n.articulo('200', o[68])
    n.renglon('201', o[69], 0, o[69].cuerpo(), 'despues')
    n.renglon('202', o[70], 1, o[70].cuerpo(), 'cambia', 4)
    n.punto('203', o[71], 0, o[71].cuerpo())
    n.articulo('204', o[72])
    n.palabras('209', o[73])
    x = o[74]
    n.renglon('211', x, -1, x.cuerpo(_i(x, '13. Fundas')), 'despues')
    n.renglon('211', x, n.fila('211', 'Alcohol etílico industrial'), x.cuerpo(_i(x, 'Alcohol metílico'), _i(x, '8. A continuación')), 'despues')
    n.renglon('211', x, n.fila('211', 'Alcohol.-'), x.cuerpo(_i(x, 'Alcohol.-'), _i(x, 'b) A continuación')))
    n.pone_bloque('211', x, ('11.',), x.cuerpo(_i(x, '11. Productos'), _i(x, '6. A continuación')) + '\n' + x.cuerpo(_i(x, '11.1. Tabaco'), _i(x, '7. En el número 12')))
    n.pone_bloque('211', x, ('9.',), '')
    n.pone_bloque('211', x, ('7.',), x.cuerpo(_i(x, '7. Cerveza'), _i(x, '4. Elimínese')), todo=True)
    n.pone_bloque('211', x, ('6.',), x.cuerpo(2, 3))
    n.al_final('211', x, n.fila('211', '4.'), x.citas(0)[0])
    n.articulo('212', o[75])
    n.nuevos('212', o[76], ['212.1'])
    n.punto(IN(214, 'm1'), o[77], 0, o[77].manda.split('siguiente texto:')[1])
    n.palabras('227', o[78], (', ' + o[78].manda.split('elimínese el texto:')[1].strip(' ".'), ''), en=-1)
    n.renglon('233', o[79], -1, o[79].cuerpo(), 'despues')
    n.poner(EPS(5), o[80].clave, o[80].pagina, o[80].cuerpo())
    n.nuevos(IN(253), o[81], [f'253.{i}' for i in range(1, 30)])
    n.titulo(['254', '255', '256', '257'], n.parte('254')['ubicacion'], 'Título VI ' + o[82].citas()[0])
    n.nuevos('257', o[83], [IN(257, 1), IN(257, 2)])  # al final del Título VI; así los ubica después el Decreto 157
    n.primero('254', o[84])
    n.sigue('260', o[85], o[85].citas()[0], o[85].citas()[1].rstrip(' ') , en=0)
    n.nuevos('277', o[86], ['277.1'])
    n.nuevos(IN(279, 7), o[87], [f'279.{i}' for i in range(1, 6)])
    n.disposiciones('Disposición general Sexta', o[88], 'general', ['Séptima', 'Octava', 'Novena', 'Décima'])


def _d1165(n):
    k = 'ro2020-303-S'
    o = ordenes(k, 21, 23, 'Artículo 43.', 'DISPOSICIONES TRANSITORIAS', r'Artículo (\d+)\.', 43)
    n.al_final('34', o[43], n.fila('34', 'd)', '6.'), o[43].cuerpo())
    n.renglon('51', o[44], -1, o[44].cuerpo(), 'despues')
    n.nuevos('77', o[45], ['77.1'])
    n.disposiciones('Disposición general Décima', o[46], 'general', ['Décima Primera'])
    n.disposiciones('Disposición transitoria Vigésima Cuarta', o[47], 'transitoria', ['Vigésima Quinta', 'Vigésima Sexta', 'Vigésima Séptima'])


def _d2021(n):
    o = ordenes('ro2021-395-3S', 4, 4, '1. En el primer inciso', 'Disposición General Única', r'(\d)\. (?=En el|A cont)')
    a, b = o[1].citas()
    n.sigue('253.20', o[1], a, b.rstrip('.'), en=0)
    n.disposiciones('Disposición transitoria Vigésima Séptima', o[2], 'transitoria', ['Vigésima Octava'])
    o = ordenes('ro2021-438-S', 28, 30, '1. En el artículo 13.2', 'DISPOSICIONES TRANSITORIAS', r'(\d)\. ')
    n.punto('13.2', o[1], 5, o[1].citas()[1])
    n.punto('253.2', o[2], ('8.',), o[2].citas()[0])
    # la tarifa del 1% se aplica desde el primer día hábil del mes siguiente a la publicación (disposición final, página 31)
    t = n.texto('253.22')
    n.desde_dia('253.22', o[3].clave, o[3].pagina, t.rstrip('.') + ', ' + o[3].citas()[1].rstrip('.') + '.', '2021-05-03')
    n.disposiciones('Disposición general Décima Primera', o[4], 'general', ['Décima Segunda'])


# ---------- decreto 304 (30 de diciembre de 2021) ----------

def _une_marcas(o):
    """Los numerales romanos que quedaron solos en su renglón («i.») van con el texto que sigue."""
    for x in o.values():
        i = 0
        while i < len(x.renglones) - 1:
            if re.fullmatch(r'[ivx]+\.', x.linea(i)):
                x.renglones[i:i + 2] = [(x.renglones[i][0], f'{x.linea(i)} {x.linea(i + 1)}')]
            i += 1


def _d304(n):
    D = 'Decreto Ejecutivo 304'
    o = ordenes('ro2021-608-2S', 13, 50, 'TÍTULO I. REFORMAS', 'TÍTULO II. REFORMAS', r'(?:Artículo|Art\.) (\d+)\s?\.?-?', 27)
    _une_marcas(o)
    x = o[27]
    n.pone_bloque('7', x, ('5.',), x.cuerpo(1, 3))
    n.renglon('7', x, -1, x.cuerpo(4), 'despues')
    n.renglon(IN(7, 5), o[28], n.fila(IN(7, 5), 'Se exceptúa de lo establecido en el literal b)'), o[28].cuerpo(), 'despues')
    n.articulo(IN(7, 3), o[29])
    n.renglon('10', o[30], 4, '')
    n.renglon('10', o[30], 3, o[30].cuerpo(1, 2))
    n.articulo('18', o[31])
    for i, k in ((1, 32), ('n4', 33), ('n5', 34), ('n8', 35)):
        titulo = re.search(r'["“](.+?)[.”"]', o[k].manda)[1][:60]
        if _plano(titulo)[:45] not in _plano(n.parte(IN(23, i))['versiones'][0]['texto'][:220]):
            raise ValueError(f'D.304: la orden {k} no es de ese artículo: {titulo}')
        n.fuera(IN(23, i), o[k], D)
    x = o[36]
    n.renglon('28', x, -1, x.cuerpo(_i(x, '21. Donaciones')), 'despues')
    n.pone_bloque('28', x, ('16.',), '', todo=True)
    a = n.fila('28', '12. Mermas')
    n.renglon('28', x, a - 1, x.cuerpo(_i(x, 'i. Para el caso de la deducción'), _i(x, '8. Elimínese')), 'despues')
    n.tramo('28', x, ('11. Promoción', 'h. Los gastos'), a, x.cuerpo(_i(x, 'h. Los gastos'), _i(x, '7. En el numeral 11')))
    b = n.fila('28', '11. Promoción', 'g. ')
    n.tramo('28', x, ('11. Promoción', 'e. '), b, x.cuerpo(_i(x, 'e) Se podrá deducir'), _i(x, '5. A continuación')) + '\n' + x.cuerpo(_i(x, 'e.1) Para aplicar'), _i(x, '6. Sustitúyase')))
    a = n.fila('28', '7. ')
    n.palabras('28', x, (' ' + x.citas(_i(x, '3. En el numeral 7'))[0], ''), en=n.fila('28', '7. ', 'b)'))
    n.renglon('28', x, a - 1, x.cuerpo(2, 3), 'despues')
    n.tramo('28', x, ('1.', 'f) Las provisiones'), ('1.', 'h) Las provisiones'), '')
    n.tramo(IN(28), o[37], ('11. ',), ('12. ',), '')
    x = o[38]
    n.renglon('30', x, -1, '')
    n.palabras('30', x, (x.citas(2)[0].rstrip('.'), ''), en=n.fila('30', '(IV)', '5.'))
    n.renglon('30', x, 1, x.cuerpo(1, 2))
    x = o[39]
    n.renglon('31', x, n.fila('31', '3.'), x.cuerpo(2))
    n.renglon('31', x, 0, re.search(r'siguiente: “(.*?)”?\.?$', x.linea(0), re.S)[1])
    n.articulo('34', o[40])
    n.renglon(IN(38), o[41], -1, o[41].cuerpo(), 'despues')
    x = o[42]
    n.tramo('46', x, ('12. ',), ('13. ',), '')
    n.tramo('46', x, ('10. ',), ('13. ',), x.cuerpo(2, 4))
    n.tramo('46', x, ('9. ',), ('10. ',), '')
    n.palabras('48', o[43], (' ' + o[43].citas()[0], ''))
    n.palabras('50', o[44], (' ' + o[44].citas()[0], ''))
    n.articulo('51', o[45])
    n.fuera(IN(51, 1), o[46], D)
    n.nuevos('51', o[47], ['51-A'])
    n.articulo('60', o[48])
    num = next(p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Art. innumerado después del 67') and o[49].citas()[0] in p['versiones'][-1]['texto'])
    n.palabras(num, o[49])
    x = o[50]
    num = next(p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Art. innumerado después del 67') and 'con tarifa progresiva' in p['versiones'][-1]['texto'])
    n.palabras(num, x, tuple(z.rstrip('.') for z in x.citas(2)), en=-2)
    n.renglon(num, x, 1, '')
    n.palabras(num, x, (' ' + x.citas(0)[0], ''), en=0)
    n.fuera(IN(72), o[51], D)
    n.renglon('73', o[52], 3, '')
    n.palabras('79', o[53], (' ' + o[53].citas()[0], ''))
    n.fuera('81', o[54], D)
    n.pone_bloque('82', o[55], ('3.',), o[55].cuerpo())
    n.primero('83', o[56])
    n.renglon('96', o[57], 0, 'Art. 96.- ' + re.match(r'Art\. 96\.- (.*?\.- )?', n.texto('96')).group(1) * bool(re.match(r'Art\. 96\.- .*?\.- ', n.texto('96'))) + o[57].cuerpo())
    n.articulo('104', o[58])
    n.primero('136', o[59])
    n.renglon('147', o[60], n.fila('147', '1.', 'c)'), o[60].cuerpo(), 'despues')
    n.articulo('150', o[61])
    n.nuevos('151', o[62], [IN(151)])
    a = n.fila('153', 'a)')
    n.palabras('153', o[63], (o[63].citas()[0] + '.', o[63].citas()[1]), en=a)
    n.renglon('153', o[63], a, o[63].cuerpo(), 'despues')
    n.primero('172', o[64])
    x = o[65]
    n.renglon('173', x, 0, x.cuerpo(3), 'despues')
    n.al_final('173', x, 0, x.cuerpo(1, 2))
    a, b = o[66].citas()
    num = next(p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Art. innumerado después del 173') and a in p['versiones'][-1]['texto'])
    n.palabras(num, o[66], en=1)
    n.articulo('181.1', o[67])
    n.articulo('182', o[68])
    n.articulo('184', o[69])
    n.numera('184.1', '184 (1)')
    n.articulo('184 (1)', o[70])
    n.fuera('195', o[71], D)
    n.nuevos('196', o[72], ['196 (1)', '196 (2)'])
    x = o[73]
    n.tramo('197', x, ('5. ',), ('6. ',), x.cuerpo(_i(x, '5. Alcohol')))
    n.tramo('197', x, ('2. ',), ('4. ',), x.cuerpo(1, 2) + '\n' + x.cuerpo(3, 7))
    n.tramo('198', o[74], ('1. ',), ('2. ',), o[74].cuerpo())
    if 'régimen simplificado para microempresas' not in n.texto('202').split('\n')[5]:
        raise ValueError('D.304: el inciso que elimina del 202 no es el del régimen de microempresas')
    n.renglon('202', o[75], 5, '')  # contando el título del numeral, el quinto; es el régimen que suprimió la ley de 2021
    x = o[76]
    n.renglon('211', x, -1, x.cuerpo(), 'despues')
    n.pone_bloque('211', x, ('1.',), '')
    n.articulo('212', o[77])
    x = o[78]
    nuevos = n.capitulos(x)
    if nuevos != [str(i) for i in range(215, 239)] + ['238.1', '238.2', '238.3']:
        raise ValueError(f'D.304: el Título IV trae {nuevos}')
    for num in (IN(219), IN(232)):
        if not n.parte(num)['derogado']:
            n.fuera(num, x, D)
    for i in range(1, 30):
        n.fuera(f'253.{i}', o[79], D)
    x = o[80]
    x.renglones[0] = (x.renglones[0][0], x.linea(0).replace('Décima Tercera: ', 'Décima Tercera.- '))
    n.disposiciones('Disposición general Décima Segunda', x, 'general', ['Décima Tercera'])
    n.fuera('Disposición transitoria Cuarta', o[81], D)


# ---------- decreto 586 (10 de noviembre de 2022) ----------

def _d586(n):
    o = ordenes('186-3S', 3, 19, 'TÍTULO I. REFORMAS', 'TÍTULO II', r'(?:Artículo|Art\.) (\d+)\s?\.\s?-?')
    n.nuevos(IN(7, '4o'), o[1], [IN(7, '4s')])
    n.articulo('25.2', o[2])
    n.articulo('26', o[3])
    x = o[4]
    n.renglon('28', x, n.fila('28', '17. Gastos') - 1, x.cuerpo(_i(x, '16.- Regalías')), 'despues')
    n.pone_bloque('28', x, ('8. ', 'd)'), x.cuerpo(_i(x, 'd) No serán'), _i(x, 'd) A continuación')))
    n.tramo('28', x, ('6. Dep',), ('7. ',), x.cuerpo(_i(x, '6. Dep'), _i(x, 'c) En el numeral 8')))
    n.renglon('28', x, n.fila('28', '1.', 'h) Las provisiones') - 1, 'f) ' + x.cuerpo(1, 2), 'despues')
    x = o[5]
    n.renglon(IN(28), x, -1, x.cuerpo(_i(x, '14.-')), 'despues')
    n.renglon(IN(28), x, n.fila(IN(28), '5. '), x.cuerpo(1, 2), 'despues')
    n.primero(IN(38), o[6])
    x = o[7]
    n.palabras('51-A', x, tuple(x.citas(0)), en=('b)',))
    n.renglon('51-A', x, -1, x.cuerpo(2))
    n.nuevos('51-A', o[8], ['51-B', '51-C', '51-D'])
    n.renglon('148', o[9], 2, o[9].cuerpo())
    n.sigue('158', o[10], en=1)
    n.primero('159', o[11])
    x = o[12]
    n.palabras(IN(173), x, (' ' + x.citas(0)[0], ''), en=1)
    n.al_final(IN(173), x, 3, x.citas(1)[0])
    n.fuera('181.2', o[13], 'Decreto Ejecutivo 586')
    x = o[14]
    n.renglon('197', x, n.fila('197', '7. Bebidas') - 1, x.cuerpo(_i(x, 'El impuesto se causará')), 'despues')
    a = n.fila('197', 'Para el caso de cerveza industrial')
    fuera = x.cuerpo(_i(x, 'Para el caso de cerveza industrial'), _i(x, '3. Al final'))
    if _plano('\n'.join(n.texto('197').split('\n')[a:a + 4])) != _plano(fuera):
        raise ValueError('D.586: los incisos que elimina del artículo 197 no son los que se quitan')
    n.renglon('197', x, a, '', 'cambia', 4)
    n.renglon('197', x, 0, 'Art. 197.- ' + x.cuerpo(1, 2).split('197.- ')[1])
    n.palabras('199.5', o[15], (o[15].citas()[0].rstrip('.').replace('de Aduana ', 'de Aduanas '), ''))
    n.sigue('211', o[16], en=n.fila('211', 'Cerveza artesanal.-'))
    n.renglon('224', o[17], 3, o[17].cuerpo())
    n.renglon('225', o[18], 0, o[18].cuerpo(), 'despues')
    n.renglon('228', o[19], -1, o[19].cuerpo())
    n.renglon('236', o[20], -1, o[20].cuerpo())
    n.nuevos('240', o[21], ['240.1'])
    n.articulo('265', o[22])
    n.renglon('273', o[23], -1, o[23].cuerpo(), 'despues')
    n.nuevos(IN(279, 7), o[24], [IN(279, 8), IN(279, 9)])
    n.disposiciones('Disposición general Décima Tercera', o[25], 'general', ['Décima Cuarta'])
    n.disposiciones('Disposición transitoria Vigésima Octava', o[26], 'transitoria', ['Vigésima Novena', 'Trigésima'])


# ---------- 2022 y 2023 ----------

def _con(n, base, texto):
    """La parte innumerada de ese grupo cuyo texto vigente trae esas palabras."""
    halladas = [p['etiqueta'] for p in n.partes if p['etiqueta'].startswith(f'Art. innumerado después del {base} ') and texto in p['versiones'][-1]['texto']]
    if len(halladas) != 1:
        raise ValueError(f'RALRTI: {len(halladas)} innumerados después del {base} con «{texto[:60]}»')
    return halladas[0]


def _d2023(n):
    # sentencia 17751-2021-00004: ilegalidad del segundo párrafo del quinto innumerado agregado después del 7
    k = 'ro2022-40-EJ'
    s = Orden(k, 16, '')
    if not n.texto(IN(7, '2d')).split('\n')[1].startswith('Para la distribución de dividendos de cada año, respecto a sociedades de transporte internacional'):
        raise ValueError('Sentencia de 2022: el párrafo no es el que declaró ilegal')
    n.renglon(IN(7, '2d'), s, 1, '')
    # decreto 813
    o = ordenes('ro2023-350-2S', 80, 81, '1) A continuación del numeral 8', 'REFORMAS AL REGLAMENTO GENERAL A LA LEY', r'(\d)\) ')
    n.renglon('30', o[1], n.fila('30', '(IV)', '8.') + 1, o[1].cuerpo(), 'despues')
    n.nuevos('146.1', o[2], ['146.2'])
    n.nuevos(IN(28), o[3], [IN(28, 2)])


def _d876(n):
    D = 'Decreto Ejecutivo 876'
    o = ordenes('ro2023-401-4S', 41, 58, 'TÍTULO I. REFORMAS', 'TÍTULO II. REFORMAS', r'Artículo (\d+) (?=[A-Z])')
    x = o[1]
    a = n.fila('28', '11. Promoción', 'e.1)', 'ii. El aporte se efectúa')
    n.renglon('28', x, a, x.cuerpo(_i(x, 'ii) El aporte puede')), 'cambia', 2)
    n.pone_bloque('28', x, ('8. ', 'd)'), x.cuerpo(1, _i(x, '2. Sustitúyase')))
    n.articulo('34', o[2])
    n.articulo(_con(n, 51, 'artículo 37.1 de la Ley'), o[3])
    n.renglon('92', o[4], n.fila('92', 'm)'), o[4].cuerpo(), 'despues')
    n.articulo('104', o[5])
    n.palabras('216', o[6], (' ' + o[6].citas()[0], ''), en=0)
    for num, i in (('217', 7), ('218', 8), ('219', 9), ('221', 11), ('223', 13), ('224', 14), ('228', 16), ('229', 17), ('230', 18), ('231', 19), ('236', 21)):
        n.articulo(num, o[i])
    n.fuera('220', o[10], D)
    n.pone_bloque('222', o[12], ('3.',), o[12].cuerpo())
    n.renglon('225', o[15], 1, '')
    n.palabras('225', o[15], (o[15].citas(0)[0], ''), en=0)
    n.fuera('233', o[20], D)
    n.fuera('238', o[22], D)
    n.primero('254', o[23])
    x = o[24]
    a, b = x.citas(0)
    n.titulo([p['num'] or p['etiqueta'] for p in n.partes if a in p['ubicacion']], a, b)
    a, b = x.citas(1)
    n.palabras(IN(279, 1), x, (a, b))
    a, b = x.citas(2)
    n.palabras(_con(n, 279, 'No son obligaciones fiscales mineras'), x, (a.rstrip(' ,.'), b.rstrip(' ,.')))
    a, b = x.citas(3)
    n.palabras(_con(n, 279, 'necesarios para la adecuada gestión'), x, (a.rstrip(' ,.'), b.rstrip(' ,.')))
    j = _i(x, 'Por lo siguiente')
    n.tramo(IN(279, 8), x, ('c. Inversiones',), ('Para la depreciación de propiedades',), x.cuerpo(j + 1, _i(x, '6. Sustitúyase')))
    a, b = _i(x, '6. Sustitúyase'), _i(x, '7. Agréguese')
    n.articulo(IN(279, 9), x, a + 1, b)
    n.nuevos(IN(279, 9), x, [IN(279, 'v1'), IN(279, 'v2')], b + 1)
    # decreto 929: derogatoria en la página 52, leída en la imagen
    k = 'ro2023-444-2S'
    for i in range(1, 6):
        n.fuera(IN(214, f'b{i}'), Orden(k, 52, ''), 'Decreto Ejecutivo 929')
    # decreto 99
    o = ordenes('ro2023-467-2S', 4, 5, '1) En el último inciso', 'Artículo 2.-', r'(\d)\) ')
    n.palabras('37', o[1], (' ' + o[1].cuerpo().rstrip('.'), ''), en=-1)
    n.articulo('77', o[2])
    n.palabras('156', o[3], en=0)
    n.primero('191', o[4]) if o[4].linea(0).startswith('"Art') else n.renglon('191', o[4], 0, 'Art. 191.- Servicios de salud.- ' + o[4].cuerpo())
    n.palabras('205', o[5], en=1)


# ---------- 2024 ----------

def _junta(o, *inicios):
    """Une al párrafo anterior los que empiezan así: el salto de renglón los había separado."""
    for x in o.values():
        i = 1
        while i < len(x.renglones):
            if x.linea(i).startswith(inicios):
                x.renglones[i - 1:i + 1] = [(x.renglones[i - 1][0], f'{x.linea(i - 1)} {x.linea(i)}')]
            else:
                i += 1


def _d157(n):
    k = 'ro2024-496-3S'
    o = ordenes(k, 176, 196, 'SEXTA. - En el Reglamento para la Aplicación', 'SÉPTIMA', r'(\d{1,2})\. (?=(?:Agr[ée]gue|A contin|Sustit|Agrega))')
    _junta(o, 'caso contrario, el régimen')
    x = o[2]
    j = next(j for j in range(len(x.renglones)) if x.linea(j).startswith('y, d. Contar'))
    x.renglones[j - 1:j + 1] = [(x.renglones[j - 1][0], x.linea(j - 1) + ' y,'), (x.renglones[j][0], x.linea(j)[3:])]
    n.nuevos(IN(7, 7), o[1], [IN(7, f'r{i}') for i in (1, 2, 3)])
    n.nuevos(IN(23, 'n7'), x, [IN(23, 'n7a'), IN(23, 'n7b')])
    n.renglon('27', o[3], -1, o[3].cuerpo())
    n.tramo('28', o[4], ('11. Promoción',), ('12. Mermas',), o[4].cuerpo())
    n.renglon('28', o[5], -1, o[5].cuerpo(), 'despues')
    n.renglon('30', o[6], n.fila('30', '(IV)', '9.'), o[6].cuerpo(), 'despues')
    n.nuevos('68', o[7], [IN(68)])
    n.articulo(_con(n, 51, 'artículo 37.1 de la Ley'), o[8])
    n.renglon('92.1', o[9], 1, o[9].cuerpo(), 'despues')
    n.nuevos('92.1', o[10], ['92.2'])
    n.primero('115', o[11])
    for num, i in (('118', 12), ('119', 13), ('120', 14), ('123', 15), ('138', 16), ('243', 19)):
        n.articulo(num, o[i])
    n.nuevos(IN(154, 3), o[17], [IN(154, 4)])
    n.nuevos(IN(173, 3), o[18], [IN(173, i) for i in (4, 5, 6)])
    n.renglon('254', o[20], 0, 'Art. 254.- ' + re.sub(r'^Art\.- 254 ', '', o[20].cuerpo()))
    x = o[21]
    a, b = _i(x, 'Art. (...).- Calificación de Contribuyentes'), _i(x, 'Art. (...).- Definición de Grandes')
    n.articulo(IN(257, 1), x, 0, a)
    n.articulo(IN(257, 2), x, a, b)
    n.nuevos(IN(257, 2), x, [IN(257, 3)], b)
    n.nuevos('278', o[22], [IN(278)])
    n.disposiciones('Disposición general Décima Cuarta', o[23], 'general', ['Décima Quinta'])


def _d2024(n):
    # decreto 176, reglamento de la Ley de Competitividad Energética
    o = ordenes('ro2024-507-S', 45, 49, 'TÍTULO V', 'DISPOSICIONES GENERALES', r'Artículo (\d+)\.-', 78)
    n.pone_bloque('28', o[78], ('6. Dep', 'g)'), o[78].cuerpo())
    n.tramo('28', o[79], ('11.4.',), ('11.5.',), '11.4. ' + o[79].cuerpo())
    n.renglon('28', o[80], n.fila('28', '11.6.3.') + 1, o[80].cuerpo())
    n.renglon('28', o[81], -1, o[81].cuerpo(), 'despues')
    n.renglon('28', o[82], -1, o[82].cuerpo(), 'despues')
    x = o[83]
    n.renglon('34', x, n.fila('34', 'c)', '2.'), x.cuerpo(_i(x, '3. Gastos de alimentación'), _i(x, '4. Sustitúyase el texto')), 'despues')
    n.renglon('34', x, n.fila('34', 'b)', '6.'), x.cuerpo(_i(x, '7. Gastos médicos'), _i(x, '3. A continuación')), 'despues')
    n.renglon('34', x, n.fila('34', 'a)', '3.'), x.cuerpo(_i(x, '4.- Sueldos'), _i(x, '2. A continuación')), 'despues')
    j = _i(x, '4. Sustitúyase el texto')
    n.palabras('34', x, (x.citas(j)[0], x.cuerpo(j + 1, j + 2)))
    n.renglon('34', x, n.fila('34', 'En los gastos referidos en los literales'), '')
    if 'comprendidos los correspondientes a las mascotas' not in x.linea(_i(x, '5. Elimínese')):
        raise ValueError('D.176: el inciso que elimina del artículo 34 no es el de las mascotas')
    n.renglon('34', x, -1, re.split(r'siguiente: ["“]', x.linea(_i(x, '6. Sustitúyase')))[1].rstrip(' ."”') + '.')
    n.nuevos('196 (2)', o[84], ['196 (3)'])
    n.pone_bloque('211', o[85], ('5.',), o[85].cuerpo())
    n.renglon('254', o[86], 0, 'Art. 254.- ' + re.sub(r'(?<=la declaración\.) (?=Los contr)', '- ', o[86].cuerpo()))
    n.disposiciones('Disposición general Décima Quinta', o[87], 'general', ['Décima Sexta'])
    # decreto 211
    o = suelta('ro2024-529-2S', 'Art. 8.-', 'TÍTULO IV', 8, 9)
    n.nuevos('140.1', o, ['140.2'])
    # decreto 313
    o = ordenes('ro2024-589-2S', 76, 79, 'Artículo 1.-', 'DISPOSICIÓN GENERAL', r'Artículo (\d+)\.-')
    n.renglon('92', o[1], n.fila('92', 'g)'), o[1].cuerpo(), 'despues')
    n.nuevos(IN(253), o[2], [IN(253, f'p{i}') for i in range(1, 13)])
    # decreto 333, reglamento de la Ley de Fortalecimiento de las Actividades Turísticas
    o = ordenes('600-3S', 39, 44, 'Artículo 25.-', 'CAPÍTULO IV REFORMA', r'Artículo (\d+)\s?\.-', 25)
    n.renglon('13', o[25], 0, o[25].cuerpo(), 'despues')
    x, num = o[26], IN(23, 'n7b')
    j = _i(x, 'Después del inciso')
    n.renglon(num, x, n.fila(num, 'Esta exoneración no es excluyente'), x.cuerpo(j + 1), 'despues')
    n.renglon(num, x, n.fila(num, 'A efectos de determinar la inversión'), x.cuerpo(_i(x, 'Para el efecto de determinar'), j), 'despues')
    n.nuevos('139', o[27], [IN(139, i) for i in (1, 2, 3, 4)])
    n.articulo(IN(141), o[28])
    a = o[29].citas()[0].rstrip('.').replace('son deducibles, hasta', 'son deducibles hasta')  # la orden cita con una coma de más
    n.palabras('153', o[29], (', ' + a if ', ' + a in n.texto('153') else ' ' + a, ''), en=0)
    n.renglon('159', o[30], -1, o[30].cuerpo())
    n.nuevos('159', o[31], [IN(159)])
    n.articulo('174', o[32])
    n.primero('177', o[33])
    n.primero('181', o[34])
    n.nuevos('181.2', o[35], ['181.3'])
    n.disposiciones('Disposición transitoria Trigésima', o[36], 'transitoria', ['Trigésima Primera', 'Trigésima Segunda', 'Trigésima Tercera'])
    # decreto 366
    o = suelta('ro2024-628-2S', 'Artículo Único.- Agréguese en el artículo 28', 'DISPOSICIÓN FINAL', 12, 13)
    a = n.fila('28', '12. Mermas')
    if not n.texto('28').split('\n')[a - 1].startswith('Finalmente, en el caso de auspicios'):
        raise ValueError('D.366: el numeral 11.6.3 no termina donde se creía')
    n.renglon('28', o, a - 2, o.cuerpo(), 'despues')
    # decreto 411
    n.articulo('194', suelta('ro2024-658-4S', 'Artículo 1.- Sustituir el artículo 194', 'Artículo 2.-', 8))


def _d487(n):
    o = ordenes('ro2024-709-2S', 14, 19, 'Artículo 1.- Sustitúyase el segundo', 'DISPOSICIONES GENERALES', r'Artículo (\d+)\.-')
    P = lambda i: IN(253, f'p{i}')
    n.articulo(P(2), o[1])
    n.articulo(P(3), o[2])
    n.articulo(P(4), o[3])
    x, tras = o[4], P(5)
    marcas = [j for j in range(len(x.renglones)) if x.linea(j).lstrip('"“').startswith('Artículo (...).-')] + [None]
    quien = ['Ámbito subjetivo', 'Base imponible', 'Licencia', 'Periodicidad', 'Declaración anual', 'Retención en la fuente', 'Procedimiento']
    estaba = {1: P(7), 3: P(6), 4: P(8), 5: P(9)}  # los que ya existían conservan su historia; el capítulo los trae en otro orden
    lugar = n.parte(P(6))['ubicacion']
    if len(marcas) != 8:
        raise ValueError(f'D.487: el capítulo II trae {len(marcas) - 1} artículos')
    for i, (a, b) in enumerate(zip(marcas, marcas[1:])):
        if quien[i] not in x.linea(a)[:60]:
            raise ValueError(f'D.487: se esperaba «{quien[i]}» en {x.linea(a)[:60]}')
        if i in estaba:
            n.articulo(estaba[i], x, a, b)
            p = n.parte(estaba[i])
            n.partes.remove(p)
            n.partes.insert(n.partes.index(n.parte(tras)) + 1, p)
            tras = estaba[i]
        else:
            n.nuevos(tras, x, [P(f's{i}')], a, b, ubicacion=lugar)
            tras = P(f's{i}')
    n.articulo(P(10), o[5])


def _d2025(n):
    n.articulo('192', suelta('ro2025-734-4S', 'Artículo 1.- Sustituir el artículo 192', 'Artículo 2.-', 9))
    n.articulo('18', suelta('ro2025-755-4S', 'ÚNICA.- Sustitúyase el artículo 18', 'DISPOSICIÓN FINAL', 13))
    n.nuevos('77.1', suelta('ro2025-81-5S', 'PRIMERA.- Agréguese a continuación del artículo 77.1', 'SEGUNDA. - En el Reglamento', 27, 28), ['77.2'])
    # decreto 191
    o = ordenes('ro2025-153-8S', 49, 59, '1. En el quinto artículo innumerado', 'DISPOSICIONES DEROGATORIAS', r'(\d)\. (?=(?:En el|Sustitúyase|A continuación|Agréguese) )')
    n.renglon(IN(7, '2d'), o[1], 2, o[1].cuerpo(), 'despues')
    n.articulo(IN(67, 2), o[2])
    n.articulo('125', o[3])
    n.nuevos('126', o[4], [IN(126, i) for i in range(1, 6)])
    n.tramo('136', o[5], ('a)',), ('b)',), o[5].cuerpo())
    n.primero('216', o[6])
    x = o[7]
    n._nueva('', 'Disposición transitoria Primera (Decreto Ejecutivo 191)', x.cuerpo(), x.clave, x.donde(0), 'Disposiciones transitorias', 'Disposición transitoria Trigésima Tercera')
    # decreto 213
    o = ordenes('ro2025-166-6S', 42, 45, '1. A continuación del CAPÍTULO IX', 'DISPOSICIONES TRANSITORIAS', r'([12])\. (?=A continuación del CAP|Agréguese como)')
    n.nuevos('91', o[1], [f'91.{i}' for i in range(1, 13)])
    n.renglon('141', o[2], -1, o[2].cuerpo(), 'despues')


def _d2026(n):
    # decreto 389: rige desde su suscripción
    n.articulo(IN(28, 2), suelta('ro2026-290-7S', 'Art. 11.- Sustituyese el segundo artículo innumerado', 'DISPOSICIONES GENERALES', 11, 12))
    # decreto 398
    o = ordenes('ro2026-300-4S', 6, 7, 'Artículo 1.', 'DISPOSICIONES GENERALES', r'Artículo (\d)\.')
    n.articulo('279.1', o[1])
    n.articulo('279.2', o[2])
    n.nuevos('279.2', o[3], ['279.2a'])
    n.articulo('279.3', o[4])
    n.articulo('279.4', o[5])
    # decreto 422, reglamento de la Ley del Deporte
    o = ordenes('ro2026-305-5S', 159, 160, '1. En el segundo artículo innumerado', 'DISPOSICIÓN DEROGATORIA', r'(\d)\. (?=(?:En el|Agréguese|Deróguese|Sustitúyase) )')
    P = lambda i: IN(253, f'p{i}')
    x = o[1]
    n.pone_bloque(P(2), x, ('9.',), x.cuerpo(_i(x, '9. Premios')), todo=True)
    n.pone_bloque(P(2), x, ('8.',), x.cuerpo(_i(x, '8. Jugador'), _i(x, 'c. Sustitúyase')))
    n.pone_bloque(P(2), x, ('7.',), '')
    n.renglon(P(4), o[2], -1, o[2].cuerpo(), 'despues')
    n.fuera(P('s0'), o[3], 'Decreto Ejecutivo 422')
    n.primero(P(7), o[4])
    n.renglon(P('s6'), o[5], 1, o[5].cuerpo())
    # decreto 530
    n.articulo('194', suelta('ro2026-407-5S', 'a. Sustitúyase el artículo 194', 'Artículo 2.-', 4, 5))


def _renumera(n):
    """Los artículos sin número se cuentan en el orden en que quedaron."""
    cuenta, temporal = {}, []
    for p in n.partes:
        m = re.fullmatch(r'Art\. innumerado después del (.+) \((\w+)\)', p['etiqueta'])
        if m and not p['num']:
            cuenta[m[1]] = cuenta.get(m[1], 0) + 1
            temporal.append((p, IN(m[1], cuenta[m[1]])))
    for p, etiqueta in temporal:
        p['etiqueta'] = etiqueta


def _solidaridad(n):
    """La Sentencia 51-25-IN/25 anuló la Ley de Solidaridad y, por conexidad, su reglamento (Decreto Ejecutivo 54), que agregó el 77.2."""
    if 'inconstitucionalidad conexa del Reglamento a la Ley Orgánica de Solidaridad' not in ' '.join(c.hojas('96-EC')[49]):
        raise ValueError('La sentencia no nombra el reglamento en la página 50')
    n.deroga('77.2', '96-EC', 50, 'Art. 77.2.- Sin efecto: la Corte Constitucional declaró inconstitucional el Reglamento a la Ley Orgánica de Solidaridad Nacional, que lo agregó, con efecto retroactivo (Sentencia 51-25-IN/25).')


def _avisos(n):
    n.anotar('73', 'ro2021-608-2S', 31, 'El Decreto Ejecutivo 304 eliminó «el cuarto inciso» de este artículo. Contando los párrafos como se publicaron en 2020 (Decreto Ejecutivo 1114), es el que empezaba «Cuando tales correcciones impliquen un mayor valor de impuesto…», y así se aplicó. Otras ediciones conservan ese párrafo y quitan el tercero («En los casos anteriores…»): confirme con el SRI si su caso depende de esto.')
    n.anotar('202', 'ro2021-608-2S', 38, 'El Decreto Ejecutivo 304 eliminó «el quinto inciso del numeral 1». Se contó el título del numeral: es el que remitía al régimen simplificado para microempresas.')
    n.anotar('77.2', '96-EC', 50, 'La sentencia tiene efecto retroactivo desde la publicación de la Ley de Solidaridad Nacional.')


PASOS = [_d732, _d825, _hasta_2013, _d539, _d580, _d2015, _d973, _d1064, _hasta_2018, _d476, _d617, _d2019, _d1114, _d1165, _d2021, _d304, _d586, _d2023, _d876, _d157, _d2024, _d487, _d2025, _solidaridad, _d2026]


def ralrti():
    antes, e.TRANSCRITAS[:] = list(e.TRANSCRITAS), ['ralrti']  # cada norma lee solo sus transcripciones
    try:
        return _armar()
    finally:
        e.TRANSCRITAS[:] = antes


def _armar():
    n = _original()
    for paso in PASOS:
        paso(n)
    _renumera(n)
    _avisos(n)
    e.un_dia(n)
    return n
