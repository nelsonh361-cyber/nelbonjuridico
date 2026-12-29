"""Arma el texto de las normas propias desde los documentos oficiales de `fuentes/`.

    python consolidar.py            escribe normas/*.json en estado borrador
    python consolidar.py locge cre  solo esas
    python consolidar.py aprobar SIGLA "Nombre de quien revisó"

Cada artículo guarda todas sus versiones, con la publicación de la que sale cada una.
Lo que cambia solo una frase o un inciso queda marcado `manual`: una persona debe revisarlo.
"""
import concurrent.futures
import datetime
import json
import re
import sys
from pathlib import Path

from nucleo import lector

AQUI = Path(__file__).resolve().parent
FUENTES, NORMAS = AQUI / 'fuentes', AQUI / 'normas'
CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoi'
SERCOP = 'https://portal.compraspublicas.gob.ec/sercop/wp-content/uploads/2026/'


_FIRMAS = [(re.compile(r'(Comun[ií]quese y publ[ií]quese\.)-? .*Firmado electrónicamente por:.*', re.S), r'\1'),
           (re.compile(r'(COMUNÍQUESE), .*Firmado electrónicamente por:.*?(?=NORMAS DE CONTROL INTERNO PARA)', re.S), r'\1.\n'),
           (re.compile(r'\n7\. FIRMAS DE ELABORACIÓN Y APROBACIÓN\..*Firmado electrónicamente por:.*', re.S), '')]


def sin_firmas(texto):
    """Quita el bloque de firmas electrónicas: no es parte de la norma."""
    if 'Firmado electrónicamente por:' in texto:
        for patron, queda in _FIRMAS:
            texto = patron.sub(queda, texto)
    return texto


class _Docs(dict):
    """El Registro Oficial repite números con cada gobierno: una clave ya usada no puede pasar a otra publicación."""

    def update(self, otros):
        for k, v in otros.items():
            if k in self and (self[k][0], self[k][2]) != (v[0], v[2]):
                raise ValueError(f'La clave {k} ya es de la publicación del {self[k][0]}')
            if k not in self or len(v[1]) > len(self[k][1]):  # varias leyes la declaran: queda el nombre más completo
                self[k] = v


DOCS = _Docs({  # clave: (fecha, nombre visible, dirección oficial)
    '153-9S': ('2025-10-28', 'Decreto Ejecutivo 193, Noveno Suplemento del R.O. 153', CORTE + 'ODE5ZTJkMTUtYmM4ZS00NWZhLWIyMTEtYmZmZjA5OTMxN2Y4LnBkZiJ9'),
    '155-7S': ('2025-10-30', 'Fe de erratas, Séptimo Suplemento del R.O. 155', CORTE + 'ZjhmYTdkZDktNDdlZC00MWI2LWEwYTItNWEyN2MyNGIwOTJkLnBkZiJ9'),
    '185-S': ('2025-12-16', 'Decreto Ejecutivo 243, Suplemento del R.O. 185', CORTE + 'YzRjMzNiMmUtYWVmOS00MDY0LWJjMTAtYzA4ZTkyOGI4ZjA2LnBkZiJ9'),
    '206-3S': ('2026-01-19', 'Decreto Ejecutivo 289, Tercer Suplemento del R.O. 206', CORTE + 'NGI2MTI0M2EtMmZhZC00MGEwLWIxOGEtMTEyZjNkMzM2MzFkLnBkZiJ9'),
    '215-2S': ('2026-01-30', 'Decreto Ejecutivo 295, Segundo Suplemento del R.O. 215', CORTE + 'N2U0ZDY4MjQtNjM2MC00OWYwLTlmZDgtODgzMjM5MGZkY2FhLnBkZiJ9'),
    '260-3S': ('2026-04-08', 'Decreto Ejecutivo 356, Tercer Suplemento del R.O. 260', CORTE + 'NWU4ZDQ3MGQtODk2ZS00MWVmLWJkMTUtOWVkNDAyOThjYjJhLnBkZiJ9'),
    '337-3S': ('2026-07-30', 'Decreto Ejecutivo 461, Tercer Suplemento del R.O. 337', CORTE + 'NTRiYTBmM2UtODUzYy00NTczLWE3YmItZjBkOWM3NjMzYjBkLnBkZiJ9'),
    '74': ('2025-07-04', 'Acuerdo 023-CG-2025, R.O. 74', CORTE + 'ZjhjMmVjNzAtYzhiZC00MjE1LThmNDYtNTVkNjVlZTljYTY4LnBkZiJ9'),
    '160-S': ('2025-11-10', 'Acuerdo 077-CG-2025, Suplemento del R.O. 160', CORTE + 'YTc4YThhZmEtNTBkZC00MWJiLWFlMjAtNzYyNThiNTE4OGM5LnBkZiJ9'),
    'cge-004-CG-2023': ('2023-02-27', 'Acuerdo 004-CG-2023, Suplemento del R.O. 257 (texto de la Contraloría)', 'https://www.contraloria.gob.ec/WFDescarga.aspx?id=1486&tipo=mul'),
    'sercop-2026-0006': ('2026-08-27', 'Resolución R.E-SERCOP-2026-0006 (portal del SERCOP)', SERCOP + '08/RESOLUCIO%CC%81N-Nro.-R.E-SERCOP-2026-0006.pdf'),
    '209-3S': ('2026-01-22', 'Resolución R.E-SERCOP-2026-0001 y su anexo, Tercer Suplemento del R.O. 209', CORTE + 'NWU0YWVlMTItN2VjNy00MGZjLTg5ZDItOTJiYjBiZmRmMTdkLnBkZiJ9'),
    '417-5S': ('2026-11-26', 'Resolución R.E-SERCOP-2026-0007, Quinto Suplemento del R.O. 417', CORTE + 'ZTViNjcxYzQtMTVkNC00OGEyLThiOTktNmU2ZDUxZjVlMzFiLnBkZiJ9'),
    # LOSNCP, desde 2008
    '395-S': ('2008-08-04', 'Suplemento del R.O. 395',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNGM4YzJiZGQtYTJiZi00ZjMwLWE5MGQtODg0NTBmZDYwMjlhLnBkZiJ9'),
    '409-S': ('2008-08-22', 'Fe de erratas, Suplemento del R.O. 409',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTE1MGY5NmYtYzUxMy00OGE0LWE5NDktYzhkNjk1ZjcxOTM3LnBkZiJ9'),
    '48-S': ('2009-10-16', 'Ley Orgánica de Empresas Públicas, Suplemento del R.O. 48',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWRmNWExN2MtODgxZi00MGEwLTkyYjctMjFkYzBiOTI4NzJmLnBkZiJ9'),
    '100-2S': ('2013-10-14', 'Ley reformatoria, Segundo Suplemento del R.O. 100',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGIxNWY5ZGYtOTVjMC00ZWI3LTk3MjctNGM2OGZhNTM0M2FjLnBkZiJ9'),
    '332-2S': ('2014-09-12', 'Código Orgánico Monetario y Financiero, Segundo Suplemento del R.O. 332',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDIwM2NhZGUtMzY2Yy00ZWIzLTgzZmQtZDI5Yzg3NGY3ZjU0LnBkZiJ9'),
    '652-S': ('2015-12-18', 'Ley de Asociaciones Público-Privadas, Suplemento del R.O. 652',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTY1MDAyOWMtYzkwYi00MmJlLTgyNmItMTAxYjJmZjE1ODI5LnBkZiJ9'),
    '899-S': ('2016-12-09', 'Código de la Economía Social de los Conocimientos, Suplemento del R.O. 899',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmNkYWQ4ZGQtYjRlYS00MTdlLThkMzMtZmVhMGYzYjY1NmY4LnBkZiJ9'),
    '966-2S': ('2017-03-20', 'Ley para la Eficiencia en la Contratación Pública, Segundo Suplemento del R.O. 966',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTgxNDdjZmUtNDI3Ni00MTlhLTljMzYtZjBjNjYyN2M2ZmM2LnBkZiJ9'),
    '31-2S': ('2017-07-07', 'Código Orgánico Administrativo, Segundo Suplemento del R.O. 31',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTFhOGY3ZGYtZWMzMC00MTI0LWIzNDQtMzJjYTYzMzdkYjJmLnBkZiJ9'),
    '150-2S': ('2017-12-29', 'Ley para la Reactivación de la Economía, Segundo Suplemento del R.O. 150',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzFiNTJhNDctOWRjMS00MjE2LThjZDktY2EwOWIyNDIxMWNmLnBkZiJ9'),
    '309-S': ('2018-08-21', 'Ley para el Fomento Productivo, Suplemento del R.O. 309',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDMxY2EwMGItMzllZS00MDdiLWE0MzAtNjk4ZDQzMmM3Yzk5LnBkZiJ9'),
    '392-2S': ('2021-02-17', 'Ley reformatoria del COIP en materia anticorrupción, Segundo Suplemento del R.O. 392',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZmJlZjNjNjEtY2QyNS00MzYzLWJlYmMtOTUyZTA3NjY0NGMzLnBkZiJ9'),
    '245-2S': ('2023-02-07', 'Ley de Transparencia y Acceso a la Información, Segundo Suplemento del R.O. 245',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzA2NDc3NGYtMzIzMS00MGU5LTkzYTItNzJjMTZlNmExNzk5LnBkZiJ9'),
    '311-S': ('2023-05-16', 'Ley de la Economía Popular y Solidaria y Emprendimientos, Suplemento del R.O. 311',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWEyZDJjNDItMDE5YS00YWQ0LTk3MGEtMjQ4YjljZDIxNjNhLnBkZiJ9'),
    '294-EC': ('2023-12-04', 'Sentencia 87-20-IN/23, Edición Constitucional del R.O. 294',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWNiOTk3YmEtNDNjNC00NjUzLTg0ZTMtYzk3ZDY5ODg4ZThlLnBkZiJ9'),
    '496-2S': ('2024-02-09', 'Ley para el Ahorro y la Monetización, Segundo Suplemento del R.O. 496',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTU0ZDJlY2MtYzkzNi00NDkxLTk0OTMtM2UzMzA2MTNhZTlhLnBkZiJ9'),
    '525-S': ('2024-03-25', 'Ley de Actividades Turísticas, Suplemento del R.O. 525',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZmZhZmQwMjEtYTI2NS00ZWVhLTllNDgtOWM5ZjFiNjBhZDc3LnBkZiJ9'),
    '758-3S': ('2025-03-10', 'Ley de Mujeres Emprendedoras, Tercer Suplemento del R.O. 758',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjg3NWUzNjAtNTdlZS00Njk1LThjNGQtYTY2YWNkMTNhZDM2LnBkZiJ9'),
    '38-7S': ('2025-05-14', 'Ley sobre discriminación por edad, Séptimo Suplemento del R.O. 38',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjQ4ODM4ZjYtMzMwNi00YWYyLTllZjEtYmZiOTFlYzQxNmY4LnBkZiJ9'),
    '68-3S': ('2025-06-26', 'Ley de Integridad Pública, Tercer Suplemento del R.O. 68',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmU4NDg4OTctMzIzNy00YjBiLWI0NWItNWI3YTAxYmJmOTA5LnBkZiJ9'),
    '96-EC': ('2025-10-03', 'Sentencia 52-25-IN/25, Edición Constitucional del R.O. 96',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjk4MGI1YmMtMjM3MS00YmNlLThhZGUtZDEwZTllMzUxMzI0LnBkZiJ9'),
    '140-4S': ('2025-10-07', 'Ley reformatoria a la LOSNCP, Cuarto Suplemento del R.O. 140',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjU4MDg5ZDYtZmJlZC00NDk0LTkyZjktZDZhYjk5NWMzYTkyLnBkZiJ9'),
    '425-3S': ('2026-12-09', 'Ley reformatoria al COOTAD, Tercer Suplemento del R.O. 425',
        'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDQ1OTgxMTQtOTYwOS00ZWVkLWJkOGEtODZlYmQzM2MxOGFmLnBkZiJ9'),
})


# Reformas que empezaron a regir después de publicarse, según su disposición final.
RIGE = {'31-2S': '2018-07-07', '392-2S': '2021-08-16'}


# Normas que otra reemplazó: (rigió desde, hasta ese día sin incluirlo, sigla de la que sigue, quién la reemplazó).
RIGIO = {
    'RGLOSNCP-2009': ('2009-05-12', '2022-08-20', 'RGLOSNCP-2022', 'el Decreto Ejecutivo 458, que empezó a regir dos meses después de publicado'),
    'RGLOSNCP-2022': ('2022-08-20', '2025-10-28', 'RGLOSNCP', 'el Decreto Ejecutivo 193'),
}


# Su última reforma es anterior a lo que la PC revisa del Registro Oficial, pero otra copia de esta fecha declara la misma.
COTEJADA = {'CRE': '2026-10-26', 'RGBIENES': '2026-10-26'}


# Decretos, acuerdos y resoluciones cuya disposición final dice que rigen «desde su suscripción» o «desde la presente fecha».
# Se leyó en cada uno la frase y el día de la firma (página del cierre). Otros módulos ya lo hacen con `RIGE` o `DESDE`.
FIRMA = {
    ('CARRERA PN', 'ro2025-77-3S'): '2025-05-21',  # p. 119
    ('DE 308', 'ro2024-713-4S'): '2024-12-20',  # decreto 488, p. 6
    ('LRTI', 'ro2023-235-2S'): '2023-01-10',  # p. 19
    ('NCI', '74'): '2025-06-19',  # acuerdo 023, p. 46
    ('NCI', '160-S'): '2025-10-21',  # acuerdo 077, p. 73
    ('RALRTI', 'ro2025-153-8S'): '2025-10-27',  # decreto 191, p. 66
    ('RALRTI', 'ro2026-300-4S'): '2026-06-04',  # decreto 398, p. 10
    ('RGBIENES', 'ro2020-487-EE'): '2020-03-25',  # acuerdo 009, p. 23
    ('RGCOPLAFIP', 'ro2017-36-S'): '2017-07-04',  # decreto 58, p. 12
    ('RGCOPLAFIP', 'ro2017-124-S'): '2017-10-25',  # decreto 198, p. 2
    ('RGLOCGE', 'ro2008-253'): '2008-01-03',  # decreto 854, p. 7
    ('RGLOCGE', 'ro2023-278-6S'): '2023-03-20',  # decreto 695, p. 55
    ('RGLOCGE', 'ro2023-324-3S'): '2023-05-22',  # decreto 746, p. 22
    ('RGLOSEP', '422-3S'): '2015-01-14',  # decreto 542, p. 4
    ('RGLOSNCP-2009', '876'): '2016-10-13',  # decreto 1203, p. 6
    ('RGLOSNCP-2022', '171-2S'): '2022-10-12',  # decreto 572, p. 5
    ('RGLOSNCP-2022', '381-3S'): '2023-08-19',  # decreto 847, p. 14
    ('SERCOP-2026-0001', '209-3S'): '2026-01-20',  # p. 48
}


# ---------- leer ----------

IMPRESO = {'cge-004-CG-2023': 3}  # cuántas páginas de portada hay antes de la número 1


def hojas(clave):
    """Líneas de cada página, sin encabezados, pies ni números de página."""
    archivo = FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
    textos, _ = lector.paginas(archivo, AQUI / '.bitacora' / 'ocr' / f'{clave}.json')
    sale = []
    for n, h in enumerate(lector.limpiar(textos), 1):
        sale.append([re.sub(rf'^{n}\s{{1,3}}(?=[A-ZÁÉÍÓÚ])', '', x) if x is h[0] else x for x in h
                     if x != str(n) and not (x is h[0] and x == str(n - IMPRESO.get(clave, 0))) and not re.match(r'(?:Registro Oficial ?[-–] |(?:\d+ ?[-–—]* ?)?(?:\w+ )?(?:(?:Suplemento|Edici[óo]n \w+)[^a-z]{0,30})?Registro Oficial$)', x) and not re.match(r'\w+ \d{1,2} de \w+ de 20\d\d$|Dirección Nacional Jurídica – Gestión de Normativa Técnica$|Página \d+$', x)])
    return sale


def ordenar(texto):
    """Une el número de una lista con su texto: "1.\\nLa máxima" -> "1. La máxima"."""
    texto = re.sub(r'[\x00-\x08\x0b-\x1f]\s?', '', texto)
    texto = re.sub(r'(?m)^(\d{1,2}[.)]|[a-zñ]\)|\(?[ivx]+\))\n(?=\S)', r'\1 ', texto)
    texto = re.sub(r'(?<=[a-záéíóú)])\.(?=[A-ZÁÉÍÓÚ][a-záéíóú]+ )', '. ', re.sub(r' +', ' ', texto))
    # Títulos de la sección siguiente que quedaron pegados al final del artículo.
    return re.sub(r'\s*(?:\s?(?:TÍTULO|CAPÍTULO|LIBRO|Sección|SECCIÓN|Parágrafo|PARÁGRAFO) (?:[IVXL]+|(?:Décimo )?[A-Z][a-zé]+)(?: [A-ZÁÉÍÓÚÑ,;.\-]+)+)+$', '', texto).strip()


def separar(sigla, clave, paginas=None):
    """[{num, etiqueta, epigrafe, ubicacion, texto, pagina}] de una publicación, o solo de esas páginas."""
    leidas = [h if not paginas or n in paginas else [] for n, h in enumerate(hojas(clave), 1)]
    if paginas:  # documento con anexos: sus citas a artículos de otras leyes confundirían la división
        return [{'etiqueta': f'Página {n}', 'num': '', 'epigrafe': '', 'ubicacion': '', 'texto': unir(h), 'pagina': n} for n, h in enumerate(leidas, 1) if h]
    return [{**t, 'texto': ordenar(t['texto'])} for t in lector.trozos(leidas)]


def unir(lineas):
    return ordenar(lector._unir(lineas))


# ---------- la norma y sus cambios ----------

class Norma:
    def __init__(self, sigla, nombre, clave, paginas=None):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = sigla, nombre, DOCS[clave][0], [clave], []
        for t in separar(sigla, clave, paginas):
            if t['etiqueta'] == 'Encabezado':
                continue
            self.partes.append({'num': t['num'], 'etiqueta': t['etiqueta'], 'epigrafe': t['epigrafe'], 'ubicacion': t['ubicacion'], 'derogado': False,
                                'versiones': [self._version(clave, t['texto'], t['pagina'], False)]})

    @staticmethod
    def _version(clave, texto, pagina, manual):
        fecha, nombre, url = DOCS[clave]
        return {'desde': RIGE.get(clave, fecha), **({'publicado': fecha} if clave in RIGE else {}), 'texto': texto, 'manual': manual, 'fuente': {'ro': clave, 'nombre': nombre, 'url': url, 'pagina': pagina}}

    def parte(self, num):
        halladas = [p for p in self.partes if num in (p['num'], p['etiqueta'])]
        if len(halladas) != 1:
            raise ValueError(f'{self.sigla}: {len(halladas)} partes para {num}')
        return halladas[0]

    def texto(self, num):
        return self.parte(num)['versiones'][-1]['texto']

    def poner(self, num, clave, pagina, texto, manual=False):
        """Nueva versión completa de un artículo que ya existe."""
        p = self.parte(num)
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        v = self._version(clave, texto.strip(), pagina, manual)
        if p['versiones'][-1]['fuente']['ro'] == clave:  # dos órdenes de la misma publicación
            v['manual'] = manual or p['versiones'][-1]['manual']
            p['versiones'][-1] = v
        else:
            p['versiones'].append(v)
        if p['num']:
            p['epigrafe'] = _titulo(texto) or p['epigrafe']
        self.fecha = max(self.fecha, DOCS[clave][0])

    def retocar(self, num, patron, texto):
        """Arregla solo la forma (tablas, signos) de la versión original, sin crear otra versión."""
        v = self.parte(num)['versiones'][0]
        v['texto'], veces = re.subn(patron, lambda _: texto, v['texto'], flags=re.S)
        if veces != 1:
            raise ValueError(f'{self.sigla} {num}: la tabla no aparece una sola vez')
        v['texto'] = v['texto'].strip()

    def cambiar(self, num, clave, pagina, viejo, nuevo, veces=1):
        """Cambia una frase exacta; falla si no aparece las veces esperadas."""
        t = self.texto(num)
        if t.count(viejo) != veces:
            raise ValueError(f'{self.sigla} {num}: «{viejo[:60]}» aparece {t.count(viejo)} veces')
        self.poner(num, clave, pagina, t.replace(viejo, nuevo), True)

    def inciso(self, num, clave, pagina, empieza, nuevo, veces=1):
        """Cambia el párrafo que empieza así. `nuevo` vacío lo elimina."""
        lineas = self.texto(num).split('\n')
        iguales = [i for i, x in enumerate(lineas) if x.startswith(empieza)]
        if len(iguales) != veces:
            raise ValueError(f'{self.sigla} {num}: {len(iguales)} párrafos empiezan con «{empieza[:60]}»')
        for i in iguales:
            lineas[i] = nuevo
        self.poner(num, clave, pagina, '\n'.join(x for x in lineas if x), True)

    def despues(self, num, clave, pagina, empieza, nuevo):
        """Agrega un párrafo después del que empieza así (o al final si `empieza` es None)."""
        lineas = self.texto(num).split('\n')
        if empieza is None:
            i = len(lineas) - 1
        else:
            iguales = [i for i, x in enumerate(lineas) if x.startswith(empieza)]
            if len(iguales) != 1:
                raise ValueError(f'{self.sigla} {num}: {len(iguales)} párrafos empiezan con «{empieza[:60]}»')
            i = iguales[0]
        lineas.insert(i + 1, nuevo)
        self.poner(num, clave, pagina, '\n'.join(lineas), True)

    def agregar(self, tras, num, clave, pagina, texto, ubicacion=None, manual=False):
        anterior = self.parte(tras)
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        self.partes.insert(self.partes.index(anterior) + 1, {
            'num': num, 'etiqueta': f'Art. {num}', 'epigrafe': _titulo(texto), 'ubicacion': ubicacion or anterior['ubicacion'], 'derogado': False,
            'versiones': [self._version(clave, texto.strip(), pagina, manual)]})
        self.fecha = max(self.fecha, DOCS[clave][0])

    def anotar(self, num, clave, pagina, texto):
        """Aviso junto al artículo: otra publicación cambia su efecto sin cambiar sus palabras."""
        fecha, nombre, url = DOCS[clave]
        self.parte(num)['nota'] = {'texto': texto, 'desde': fecha, 'nombre': nombre, 'url': url, 'pagina': pagina}
        self.fuentes.append(clave)
        self.fecha = max(self.fecha, fecha)

    def eliminar(self, num, clave, pagina):
        self.poner(num, clave, pagina, f'Artículo {num}.- Eliminado por el {DOCS[clave][1]}.', True)
        p = self.parte(num)
        p['derogado'], p['epigrafe'], p['versiones'][-1]['sin'] = True, 'Eliminado', True

    def _desde_la_firma(self):
        for p in self.partes:
            for v in p['versiones']:
                firma, publicado = FIRMA.get((self.sigla, v['fuente']['ro'])), DOCS.get(v['fuente']['ro'], (None,))[0]
                if firma and v['desde'] == publicado:
                    v.update(desde=firma, publicado=publicado)
            dias = [v['desde'] for v in p['versiones']]
            if dias != sorted(set(dias)):
                raise ValueError(f"{self.sigla} {p['etiqueta']}: con la fecha de firma, las versiones quedan en desorden: {dias}")

    def guardar(self):
        self._desde_la_firma()
        for p in self.partes:
            for v in p['versiones']:
                v['texto'] = sin_firmas(v['texto'])
        cortas = [p['num'] or p['etiqueta'] for p in self.partes for v in p['versiones'] if len(re.sub(r'^(?:Art[íi]culo|Art\.) ?[\d.]+[A-Z]?\s*[.–-]*\s*', '', v['texto']).strip()) < 5]
        if cortas:
            raise ValueError(f'{self.sigla}: partes sin texto: {cortas}')
        archivo = NORMAS / f'{self.sigla}.json'
        d = {'sigla': self.sigla, 'nombre': self.nombre, 'estado': 'borrador', 'ultima_reforma': self.fecha, 'revisado_por': None, 'revisado_el': None,
             'fuentes': [{'ro': c, 'fecha': DOCS[c][0], 'nombre': DOCS[c][1], 'url': DOCS[c][2]} for c in self.fuentes], 'articulos': self.partes}
        if self.sigla in COTEJADA:
            d['cotejada'] = COTEJADA[self.sigla]
        if self.sigla in RIGIO:
            d['rigio'] = dict(zip(('desde', 'hasta', 'sigue', 'por'), RIGIO[self.sigla]))
        if archivo.is_file():  # volver a armarla no debe borrar una aprobación si el texto es idéntico
            antes = json.loads(archivo.read_text('utf8'))
            if antes['articulos'] == json.loads(json.dumps(d['articulos'])):
                d.update({k: antes[k] for k in ('estado', 'revisado_por', 'revisado_el')})
        archivo.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', 'utf8', newline='\n')
        return d


def _titulo(texto):
    m = lector._ART.match(texto.split('\n')[0])
    return lector._epigrafe(m[2]) if m else ''


# ---------- comparar ----------

def _plano(t):
    return re.sub(r'[^a-z0-9]+', ' ', lector.sin_tildes(t).lower()).split()


def comparar(propia, referencia):
    """Diferencias de palabras por artículo. Ignora mayúsculas, tildes, signos y cortes de línea."""
    import difflib
    otra = {t['num']: t['texto'] for t in referencia if t['num']}
    mia = {t['num']: t['texto'] for t in propia if t['num']}
    sale = []
    for num in dict.fromkeys([*mia, *otra]):
        if num not in otra or num not in mia:
            sale.append({'num': num, 'falta_en': 'referencia' if num not in otra else 'propia', 'cambios': []})
            continue
        a, b = _plano(mia[num]), _plano(otra[num])
        if ''.join(a) == ''.join(b):
            continue
        cambios = [(' '.join(a[max(0, i - 4):i]), ' '.join(a[i:j]), ' '.join(b[k:l])) for tipo, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                   if tipo != 'equal' and ''.join(a[i:j]) != ''.join(b[k:l])]
        if cambios:
            sale.append({'num': num, 'falta_en': None, 'cambios': cambios})
    return sale


def vigente(norma):
    return [{'num': a['num'], 'texto': a['versiones'][-1]['texto']} for a in norma['articulos'] if not a['versiones'][-1].get('sin')]


def aprobar(sigla, quien):
    archivo = NORMAS / f'{sigla}.json'
    d = json.loads(archivo.read_text('utf8'))
    d.update(estado='aprobada', revisado_por=quien, revisado_el=datetime.date.today().isoformat())
    archivo.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', 'utf8', newline='\n')


def _armar(i):
    import cambios
    d = cambios.TODAS[i]().guardar()
    return f"{d['sigla']} {len(d['articulos'])} partes, última reforma {d['ultima_reforma']} {d['estado']}"


def main():
    if sys.argv[1:2] == ['aprobar'] and len(sys.argv) == 4:
        return aprobar(sys.argv[2], sys.argv[3])
    import cambios
    NORMAS.mkdir(exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(4) as varios:
        solo = sys.argv[1:]  # nombres de función: `consolidar.py locge cre`
        for x in varios.map(_armar, [i for i, f in enumerate(cambios.TODAS) if not solo or f.__name__ in solo]):
            print(x)


if __name__ == '__main__':
    main()
