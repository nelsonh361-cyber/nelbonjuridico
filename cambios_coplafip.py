"""Código Orgánico de Planificación y Finanzas Públicas (Segundo Suplemento del R.O. 306, 22/10/2010), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
La edición de 2010 no está en el catálogo en línea del Registro Oficial; `fuentes/ro2010-306-2S.pdf` es la misma edición,
publicada por el Ministerio de Finanzas, y se comparó palabra por palabra con la que imprimió la Asamblea Nacional (tomo 21).
Lo publicado como imagen se transcribió a la vista: `transcripcion-ro2020-253-S.txt` y `transcripcion-coplafip-CLAVE.txt`.

El Decreto Ejecutivo 544 (R.O. 329, 26/11/2010) reglamenta el artículo 104 y no cambia ninguna palabra.
"""
import re

import consolidar as c
from cambios_losncp import Ley

NOMBRE = 'Código Orgánico de Planificación y Finanzas Públicas'
O, SOC, COIP, COMF, COGEP = 'ro2010-306-2S', 'ro2014-249-S', 'ro2014-180-S', '332-2S', 'ro2015-506-S'
A16, J16, D17, A18, F18, M19, D19 = 'ro2016-744-S', 'ro2016-790-S', '150-2S', 'ro2018-245-S', '309-S', 'ro2019-481-S', 'ro2019-111-S'
L20, E21, N21, S22, G24, I25, C25, T25, M25 = 'ro2020-253-S', 'ro2021-434-S', 'ro2021-587-3S', 'ro2022-195-2S', 'ro2024-488-3S', '68-3S', '96-EC', 'ro2025-112-3S', 'ro2025-142-6S'
S21, E24 = 'cc-32-21-IN-21', 'ro2024-689-5S'
c.DOCS.update({
    O: ('2010-10-22', 'Segundo Suplemento del R.O. 306 (copia del Ministerio de Finanzas)', 'https://web.archive.org/web/20250729171719/https://spryn2.finanzas.gob.ec/esipren-web/archivos_html/file/C%C3%B3digo%20de%20Planificaci%C3%B3n%20y%20Finanzas%20P%C3%BAblicas.pdf'),
    COIP: ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', c.CORTE + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    SOC: ('2014-05-20', 'Ley del Sector Societario y Bursátil, Suplemento del R.O. 249', c.CORTE + 'MjIyY2JkZjUtZDY3NC00MWI1LTg5OGEtMGNhNWU2M2IzYjVlLnBkZiJ9'),
    COGEP: ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', c.CORTE + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    A16: ('2016-04-29', 'Ley para el Equilibrio de las Finanzas Públicas, Suplemento del R.O. 744', c.CORTE + 'NGJmY2U4NDUtM2U4My00MDVjLWJiNmEtNjNjMzg4NWM3NDFlLnBkZiJ9'),
    J16: ('2016-07-05', 'Ley de Ordenamiento Territorial, Uso y Gestión de Suelo, Suplemento del R.O. 790', c.CORTE + 'ZjgyMWU4M2MtOWYyZC00YTc5LTlmZTgtYTUyN2JhMjZjZmM1LnBkZiJ9'),
    A18: ('2018-05-21', 'Ley para la Planificación Integral de la Circunscripción Territorial Especial Amazónica, Suplemento del R.O. 245', c.CORTE + 'MDlmZDU0YjgtY2RlMi00MTg0LTgyNWQtMzVhN2ZkZjgzMGIwLnBkZiJ9'),
    M19: ('2019-05-06', 'Ley Orgánica de la Defensoría del Pueblo, Suplemento del R.O. 481', c.CORTE + 'Y2U5ZWJkMTItMGFlYS00YzM3LTkzYzctZjlkNjNjNDYwYWIwLnBkZiJ9'),
    D19: ('2019-12-31', 'Ley de Simplificación y Progresividad Tributaria, Suplemento del R.O. 111', c.CORTE + 'M2I1YWQ3ZTAtNWVjMC00OWViLTkxZWYtNWU2NTdkZGZiNWI1LnBkZiJ9'),
    L20: ('2020-07-24', 'Ley para el Ordenamiento de las Finanzas Públicas, Suplemento del R.O. 253', 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiZGEyNWQyOWUtNjdhMS00ZTU0LTg2MDMtOTU1YjVhMTI4NTAyLnBkZiJ9'),
    E21: ('2021-04-19', 'Ley reformatoria de la Ley Orgánica de Educación Intercultural, Suplemento del R.O. 434', c.CORTE + 'Y2MwNzA1ZDUtZjAxMy00MDA0LWFhNjktODEyODI0NWJkOTIxLnBkZiJ9'),
    S21: ('2021-08-11', 'Sentencia 32-21-IN/21 y acumulado (portal de la Corte Constitucional)', 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/e2NhcnBldGE6J3RyYW1pdGUnLCB1dWlkOicyNmJiNjM3NS03YzQ3LTQ2YmItOGMxZC0zNTkyMjVkZTk2NWQucGRmJ30'),
    N21: ('2021-11-29', 'Ley para el Desarrollo Económico y Sostenibilidad Fiscal, Tercer Suplemento del R.O. 587', c.CORTE + 'M2E4YTNiNTktNzQ0My00ZmU0LWFlMmMtOWZjNjljODI1MDhkLnBkZiJ9'),
    S22: ('2022-11-23', 'Ley sobre Presupuestos Incrementales en Salud y Educación, Segundo Suplemento del R.O. 195', c.CORTE + 'ZTQ3OTkxMTMtYjc5Yi00MGMzLWI2MjUtMWVmYWJhMmRkOGY5LnBkZiJ9'),
    G24: ('2024-01-30', 'Ley para la Gestión Integral del Riesgo de Desastres, Tercer Suplemento del R.O. 488', c.CORTE + 'YjRhMDNlOWMtMzZjMy00ZTg0LTk4NDItOWMyZDdiNDZiYTUxLnBkZiJ9'),
    E24: ('2024-11-22', 'Codificación de la Ley Orgánica de Educación Intercultural, Quinto Suplemento del R.O. 689', c.CORTE + 'MGUwMDA3NTEtODJhMS00ZTYzLWI3YmItYzBkZTVjYTc4NGEzLnBkZiJ9'),
    T25: ('2025-08-28', 'Ley Orgánica de Transparencia Social, Tercer Suplemento del R.O. 112', c.CORTE + 'M2U4ZDA4ODQtMThkMC00MjBiLWE1M2ItYjE5MDNmMDM1OTllLnBkZiJ9'),
    M25: ('2025-10-13', 'Ley reformatoria del Código Orgánico Monetario y Financiero, Sexto Suplemento del R.O. 142', c.CORTE + 'ZjU4MDExMGMtZjJmNC00ZTQzLWEyM2QtMTA5OGExNjkwOWZlLnBkZiJ9'),
})
# Publicaciones que empezaron a regir después, según su disposición final.
for _k, _v in ((COIP, '2014-08-10'), (COGEP, '2016-05-22'), (A16, '2016-04-30')):
    if c.RIGE.setdefault(_k, _v) != _v:
        raise ValueError(f'{_k}: otro programa le puso otra fecha de vigencia ({c.RIGE[_k]})')
# Partes de una publicación que rigen desde un día propio.
APORTE_CGE = '2015-01-01'  # disposición transitoria Trigésima séptima del Código Monetario (R.O. 332-2S, p. 103): «a partir del ejercicio presupuestario 2015»
NOTAS_DEL_TESORO = '2021-01-01'  # disposición transitoria Vigésima Tercera de este Código (R.O. 253-S, p. 64)
REGLAS_DE_GASTO = '2022-01-01'  # disposición transitoria Vigésima Quinta de este Código (R.O. 253-S, p. 64)


# ---------- la publicación de 2010 ----------

def parrafos():
    """[(página, párrafo)] del Código. Un renglón en blanco separa los párrafos en la publicación."""
    import pymupdf
    from nucleo import lector
    sale, abierto = [], False
    with lector.UNO, pymupdf.open(c.FUENTES / f'{O}.pdf') as doc:
        for n in range(3, 33):
            columnas = ([], [])
            for b in doc[n - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    if l['bbox'][1] > 66:  # más arriba está el encabezado
                        columnas[l['bbox'][0] > 306].append((l['bbox'][3], l['bbox'][0], l['bbox'][2], ''.join(s['text'] for s in l['spans']).translate(lector.LIGADURAS)))
            for columna in columnas:
                filas = []
                for y, x, fin, t in sorted(columna):
                    if filas and abs(filas[-1][0] - y) < 4:
                        filas[-1][1].append((x, fin, t))
                    else:
                        filas.append((y, [(x, fin, t)]))
                primera = True
                for _, f in filas:
                    t = re.sub(r'\s+', ' ', ' '.join(p[2] for p in sorted(f))).strip()
                    if not t:
                        abierto = abierto and primera
                        continue
                    if primera and abierto and re.search(r'[.;:]$', sale[-1][1]) and re.match(r'[A-Z0-9ÁÉÍÓÚ“"]|[a-z][.)] ', t):
                        abierto = 'duda'
                    if not abierto or abierto == 'duda':
                        sale.append([n, t, abierto == 'duda'])
                    else:
                        antes = sale[-1][1]
                        sale[-1][1] = antes[:-1] + t if re.search(r'[a-záéíóúñ]-$', antes) and t[0].islower() else f'{antes} {t}'
                    abierto, primera = True, False
    return sale


_CABEZA = re.compile(r'(LIBRO|TÍTULO|CAPÍTULO|SECCIÓN|PARÁGRAFO) (?:[IVX]+|\d º|\dº|PRELIMINAR|PRIMER[OA]|SEGUND[OA]|TERCER[OA]|CUART[OA])$')
_NIVELES = ('LIBRO', 'TÍTULO', 'CAPÍTULO', 'SECCIÓN', 'PARÁGRAFO')
_ORDINAL = re.compile(r'((?:DÉCIMA|VIGÉSIMA|TRIGÉSIMA)(?: [A-ZÉ]+)?|[A-ZÉ]{5,8})\s?(?:\.\s?-|:)')
ORDINALES = ('primero segundo tercero cuarto quinto sexto séptimo octavo noveno décimo undécimo duodécimo decimotercero decimocuarto decimoquinto decimosexto decimoséptimo decimoctavo decimonoveno '
             'vigésimo vigesimoprimero vigesimosegundo vigesimotercero vigesimocuarto vigesimoquinto vigesimosexto vigesimoséptimo vigesimoctavo vigesimonoveno trigésimo').split()


def _baja(arbol, clase):
    for k in _NIVELES[_NIVELES.index(clase):]:
        arbol.pop(k, None)


def original():
    """[(etiqueta, num, ubicación, página, texto)] del Código de 2010."""
    sale, arbol, cabeza, zona = [], {}, None, 'articulos'
    for pagina, t, _ in parrafos():
        if zona == 'articulos' and not sale and not arbol and t != 'TÍTULO PRELIMINAR':
            continue  # considerandos
        if t == 'DISPOSICIONES GENERALES' and any(x[1] == '181' for x in sale):  # también se llama así una sección del Libro II
            zona = 'general'
        elif t == 'DISPOSICIONES TRANSITORIAS Y REFORMAS':
            zona = 'transitoria'
        elif t == 'DEROGATORIAS':
            zona = 'fin'
            sale.append(['Disposición derogatoria', '', 'Derogatorias', pagina, []])
        elif t == 'DISPOSICIÓN FINAL':
            sale.append(['Disposición final', '', 'Disposición final', pagina, []])
        elif t.startswith('Dado y suscrito en la sede'):
            break
        elif m := _CABEZA.match(t):
            cabeza = m[1]
            _baja(arbol, cabeza)
            arbol[cabeza] = t
        elif zona == 'articulos' and (m := re.match(r'Art\. ?(\d+)\s?\.?\s?-', t)):
            cabeza = None
            sale.append([f'Art. {m[1]}', m[1], ' · '.join(arbol.values()), pagina, [f'Art. {m[1]}.-{t[m.end():]}']])
        elif cabeza:
            arbol[cabeza] += ' ' + t
        elif zona in ('general', 'transitoria') and (m := _ORDINAL.match(t)):
            sale.append([f'Disposición {zona} {m[1].title()}', '', 'Disposiciones generales' if zona == 'general' else 'Disposiciones transitorias y reformas', pagina, [t]])
        else:
            sale[-1][4].append(t)
    # En los artículos 123 y 140 un numeral quedó impreso a continuación del anterior.
    return [(e, n, u, p, re.sub(r'(?<=[.;]) (?=\d\. (?:Por contingentes|Regular la contratación))', '\n', '\n'.join(x))) for e, n, u, p, x in sale]


# ---------- leer las reformas ----------

_PARRAFOS = {}


def parrafos_de(clave, paginas):
    """[(página, párrafo)] de una publicación con letras: el espacio entre renglones dice dónde termina cada párrafo.

    La marca de agua de 2018 y 2019 repite pedazos de renglón encima de los verdaderos: se descartan.
    """
    import pymupdf
    from nucleo import lector
    archivo = c.FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
    sale = []
    with lector.UNO, pymupdf.open(archivo) as doc:
        for n in paginas:
            if (clave, n) in _PARRAFOS:
                sale.extend(_PARRAFOS[clave, n])
                continue
            piezas = []
            for b in doc[n - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    x0, y0, x1, y1 = l['bbox']
                    t = ''.join(s['text'] for s in l['spans']).translate(lector.LIGADURAS)
                    if not t.strip() or y1 < 88 or y0 > 790 or any(abs(p[1] - y1) < 5 and min(p[2], x1) - max(p[0], x0) > 0.4 * (x1 - x0) for p in piezas):
                        continue
                    piezas.append((x0, y1, x1, t, l['spans'][0]['size']))
            medio = doc[n - 1].rect.width / 2
            una = sum(p[0] < medio - 15 and p[2] > medio + 15 for p in piezas) > 0.3 * len(piezas)
            hoja = []
            for lado in ((None,) if una else (0, 1)):
                filas = []
                for p in sorted((p for p in piezas if lado is None or (p[0] >= medio - 6) == lado), key=lambda p: (p[1], p[0])):
                    if filas and abs(filas[-1][0] - p[1]) < 4:
                        filas[-1][1].append(p)
                    else:
                        filas.append((p[1], [p]))
                pasos = sorted(b[0] - a[0] for a, b in zip(filas, filas[1:]))
                paso = pasos[len(pasos) // 3] if pasos else 11
                antes = None
                for y, f in filas:
                    t = re.sub(r'\s+', ' ', ' '.join(p[3] for p in sorted(f))).strip()
                    if antes is None:  # sigue el párrafo de la columna anterior, salvo que ya hubiera cerrado
                        nuevo = 'duda'
                    else:
                        nuevo = y - antes > paso * 1.28 or bool(re.match(r'(?:\d{1,2}\.|[a-z]\))\s?-?\s', t) and hoja and re.search(r'(?:[.;:]|, y|; [yo],?)$', hoja[-1][1]))
                    if nuevo == 'duda':
                        nuevo = not hoja or bool(re.search(r'[.;:”"]$', hoja[-1][1]))
                    if nuevo:
                        hoja.append([n, t])
                    else:
                        a = hoja[-1][1]
                        hoja[-1][1] = a[:-1] + t if re.search(r'[a-záéíóúñ]-$', a) and t[0].islower() else f'{a} {t}'
                    antes = y
            _PARRAFOS[clave, n] = [tuple(x) for x in hoja]
            sale.extend(_PARRAFOS[clave, n])
    return sale


TRANSCRITAS = {L20: L20, **{k: f'coplafip-{k}' for k in (D17, E21, N21, G24, E24, M25)}}  # publicadas como imagen, transcritas a la vista


def _parrafos(clave, desde, hasta):
    if clave not in TRANSCRITAS:
        return parrafos_de(clave, range(desde, hasta + 1))
    hojas = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{TRANSCRITAS[clave]}.txt').read_text('utf8'))
    return [(int(n), x) for n, t in zip(hojas[1::2], hojas[2::2]) if desde <= int(n) <= hasta for x in t.strip().split('\n')]


def _flexible(marca):
    return r'\s+'.join(re.escape(p) for p in marca.split())


def saca(clave, desde, hasta, empieza, termina=None):
    """(página, texto) desde `empieza`, incluido, hasta `termina`, sin incluirlo; sin las comillas que lo encierran."""
    junto, inicio, antes = '', [], None
    for n, t in _parrafos(clave, desde, hasta):
        t = re.sub(r'(?<=[a-záéíóúñA-ZÁÉÍÓÚ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], t)  # "benefi cio"
        if junto:
            sigue = n != antes and not re.search(r'[.;:”"]$', junto)  # el párrafo continúa en la página siguiente
            junto += ' ' if sigue else '\n'
        inicio.append((len(junto), n))
        junto += t
        antes = n
    halladas = list(re.finditer(_flexible(empieza), junto))
    if len(halladas) != 1:
        raise ValueError(f'{clave}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a, b = halladas[0].start(), len(junto)
    if termina:
        m = re.compile(_flexible(termina)).search(junto, halladas[0].end())
        if not m:
            raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
        b = m.start()
    t = re.sub(r'^["“\s]+', '', junto[a:b].rstrip(' "“\n') if termina else junto[a:b]).strip()
    t = re.sub(r'\s*[”"]\s*[.;,]*$', '', t)
    if re.search(r'[\wáéíóú)%]$', t):
        t += '.'
    return next(n for i, n in reversed(inicio) if i <= a), t


# ---------- piezas ----------

def _nombre_senplades(t):
    """Artículo 42 de la ley de 2020: la frase cambia y su artículo concuerda («la Secretaría» pasa a «el ente rector»)."""
    s = r'Secretar[ií]a Nacional de Planificación y Desarrollo'
    for a, b in ((rf'\bde la {s}', 'del ente'), (rf'\ba la {s}', 'al ente'), (rf'\bla {s}', 'el ente'), (rf'\bLa {s}', 'El ente')):
        t = re.sub(a, b + ' rector de la planificación nacional', t)
    if re.search(s, t):
        raise ValueError('Queda una mención de la Secretaría Nacional de Planificación y Desarrollo sin artículo delante')
    return t


class Codigo(Ley):
    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = 'COPLAFIP', NOMBRE, '2010-10-22', [O], []
        for etiqueta, num, ubicacion, pagina, texto in original():
            self._nueva(num, etiqueta, texto, O, pagina, ubicacion)

    def _nueva(self, num, etiqueta, texto, *resto):
        super()._nueva(num, etiqueta, texto, *resto)
        m = re.match(r'Art\. [\d.]+\.- ?([^.\n]{3,190})\.-|Art\. \(…?\.*\)\.- ?([^.\n]{3,190})\.-', texto)
        self.parte(etiqueta)['epigrafe'] = (m[1] or m[2]).strip() if m else ''

    def poner(self, num, clave, pagina, texto, manual=False):
        super().poner(num, clave, pagina, texto, manual)
        m = re.match(r'Art\. (?:[\d.]+|\(\.*\))\.- ?([^.\n]{3,190})\.-', texto)
        if m:
            self.parte(num)['epigrafe'] = m[1].strip()

    def desde(self, num, dia):
        """Esta versión rige desde un día propio, distinto del resto de su publicación."""
        v = self.parte(num)['versiones'][-1]
        v['desde'], v['publicado'] = dia, c.DOCS[v['fuente']['ro']][0]

    def anotar(self, num, clave, pagina, texto):
        fecha, vistas = self.fecha, list(self.fuentes)
        super().anotar(num, clave, pagina, texto)
        self.fecha, self.fuentes = fecha, vistas if clave in vistas else [*vistas, clave]

    def entero(self, num, clave, desde, hasta, empieza, termina):
        """El artículo se sustituye completo."""
        pagina, t = saca(clave, desde, hasta, empieza, termina)
        self.poner(num, clave, pagina, _rotulo(t, num))

    def suma(self, tras, num, clave, desde, hasta, empieza, termina, ubicacion=None):
        """Artículo nuevo con número propio."""
        pagina, t = saca(clave, desde, hasta, empieza, termina)
        self._nueva(num, f'Art. {num}', _rotulo(t, num), clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def innumerado(self, tras, etiqueta, clave, desde, hasta, empieza, termina):
        """Artículo nuevo sin número: la publicación lo llama «Art. (...)»."""
        pagina, t = saca(clave, desde, hasta, empieza, termina)
        self._nueva('', etiqueta, _rotulo(t, '(...)'), clave, pagina, self.parte(tras)['ubicacion'], tras)

    def parrafo(self, num, clave, desde, hasta, i, empieza, termina, modo='cambia', cuantos=1, rotulo=False):
        """El inciso `i` cambia por la cita, o la cita entra después de él."""
        pagina, t = saca(clave, desde, hasta, empieza, termina)
        self.lineas(num, clave, pagina, i, _rotulo(t, num) if rotulo else t, modo, cuantos)

    def disposiciones(self, clase, nombres, clave, desde, hasta, termina, tras):
        """Disposiciones nuevas, una detrás de otra en la publicación."""
        for i, n in enumerate(nombres):
            fin = nombres[i + 1] if i + 1 < len(nombres) else termina
            pagina, t = saca(clave, desde, hasta, n, fin)
            etiqueta = f'Disposición {clase} {_ORDINAL.match(t)[1].title()}'
            self._nueva('', etiqueta, t, clave, pagina, self.parte(tras)['ubicacion'], tras)
            tras = etiqueta

    def en_todas(self, clave, pagina, cambio):
        """Un cambio general de nombre, en cada parte que lo lleve."""
        for p in self.partes:
            viejo = p['versiones'][-1]['texto']
            nuevo = cambio(viejo)
            if nuevo != viejo:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)

    def cabeza(self, vieja, nueva, partes=None):
        """Cambia el título de un libro, capítulo o sección."""
        veces = 0
        for p in self.partes:
            if vieja in p['ubicacion'] and (partes is None or p['num'] in partes):
                p['ubicacion'], veces = p['ubicacion'].replace(vieja, nueva), veces + 1
        if not veces:
            raise ValueError(f'No hay partes bajo «{vieja}»')


def _rotulo(t, num):
    t, veces = re.subn(r'^Art(?:[íi]culo|\.)?\s*[-–.]*\s*(?:\(?[.…]+\)?|\d[\d.]*?)\s*\.?\s*[-–]+\s*', f'Art. {num}.- ', t, count=1)
    if veces != 1:
        raise ValueError(f'«{t[:60]}» no empieza con el rótulo de un artículo')
    return t


# ---------- 2014 a 2019 ----------

def _hasta_2015(n):
    n.en_todas(SOC, 27, lambda t: re.sub(r'\bSuperintendencia de Compañías\b(?! y Valores|, Valores)', 'Superintendencia de Compañías y Valores', t))
    n.en_todas(COIP, 121, lambda t: re.sub(r'\bCódigo Penal\b', 'Código Orgánico Integral Penal', t))
    k = COMF
    n.en_todas(k, 83, lambda t: t.replace('Superintendencia de Compañías y Valores', 'Superintendencia de Compañías, Valores y Seguros'))
    n.parrafo('74', k, 83, 83, '22. ', '22. Utilizar instrumentos y operaciones', '2. En el artículo 75')
    n.parrafo('75', k, 83, 83, -1, 'Para el cumplimiento de sus deberes y atribuciones, el ente rector', '3. En el artículo 129', 'despues')
    n.cambiar('129', k, 83, ' ' + saca(k, 83, 83, 'La banca pública podrá hacerlo únicamente a favor', '4. A continuación')[1], '')
    n.innumerado('130', 'Art. innumerado después del 130', k, 83, 83, 'Artículo ….- Pignoración de rentas', '5. En el artículo 137')
    pagina, t = saca(k, 83, 84, 'Contratos que contribuyan a concretar operaciones de endeudamiento público interno', '”, y después de la frase')
    n.cambiar('137', k, pagina, 'Contratos que contribuyan a concretar operaciones de endeudamiento público interno o externo.-', t + '-')
    n.cambiar('137', k, 84, 'recompra de títulos emitidos por el Estado,', 'recompra de títulos emitidos por el Estado, cobertura')
    n.cambiar('144', k, 84, 'a través de las bolsas de valores.', 'a través de las bolsas de valores y/o plataformas de negociación.')
    n.cambiar('157', k, 84, 'ente financiero del Sector Público no Financiero', 'organismo del Sector Público')
    n.cambiar('158', k, 84, 'Sector Público no Financiero', 'Sector Público')
    n.parrafo('168', k, 84, 84, 0, 'La inversión y operación de los activos internacionales', '10. “Incorpórese', 'despues')
    n.disposiciones('general', ['VIGÉSIMA PRIMERA: Toda', 'VIGÉSIMA SEGUNDA: El Servicio', 'VIGÉSIMA TERCERA.- Los recursos', 'VIGÉSIMA CUARTA.- En razón', 'VIGÉSIMA QUINTA: La Unidad'], k, 84, 85, 'Cuarta.-', 'Disposición general Vigésima')
    n.desde('Disposición general Vigésima Cuarta', APORTE_CGE)


def _2016(n):
    k = A16
    n.parrafo('74', k, 9, 9, '10. ', '10. Aumentar y rebajar los ingresos', '2. En el primer inciso')
    pagina, t = saca(k, 9, 9, 'autogestión y otras preasignaciones de ingreso; el IVA pagado', '3. Sustitúyase el primer inciso')
    n.cambiar('80', k, pagina, 'autogestión y otras preasignaciones de ingreso.', t)
    n.parrafo('118', k, 9, 9, 0, 'Art. 118.- Modificación del Presupuesto', '4. Sustitúyase', rotulo=True)
    n.parrafo('118', k, 10, 10, 2, 'El Presidente de la República, a propuesta del ente rector', 'Artículo 7.-')
    n.en_todas(COGEP, 71, lambda t: t.replace('Código de Procedimiento Civil', 'Código Orgánico General de Procesos'))
    k = J16
    n.cabeza('TÍTULO I DE LA PLANIFICACIÓN DEL DESARROLLO Y LA POLÍTICA PÚBLICA', 'TÍTULO I DE LA PLANIFICACIÓN DEL DESARROLLO, EL ORDENAMIENTO TERRITORIAL Y LA POLÍTICA PÚBLICA')
    n.cabeza('CAPÍTULO PRIMERO DE LA PLANIFICACIÓN DEL DESARROLLO', 'CAPÍTULO PRIMERO DE LA PLANIFICACIÓN DEL DESARROLLO Y DEL ORDENAMIENTO TERRITORIAL')
    n.cabeza('SECCIÓN SEGUNDA DEL PLAN NACIONAL DE DESARROLLO Y LOS LINEAMIENTOS', 'SECCIÓN SEGUNDA DEL PLAN NACIONAL DE DESARROLLO, LA ESTRATEGIA TERRITORIAL NACIONAL Y LOS LINEAMIENTOS')
    n.cambiar('18', k, 29, 'la planificación del desarrollo en todos', 'la planificación del desarrollo y del ordenamiento territorial en todos')
    n.parrafo('28', k, 29, 29, '5. ', '5. Un representante de los niveles de gobierno', '5. En la Sección Segunda')
    n.parrafo('36', k, 29, 29, '6. ', '6. Estrategia Territorial Nacional y lineamientos', '7. A continuación del artículo 36')
    n.suma('36', '36.1', k, 29, 29, 'Art.- 36.1.- De la Estrategia', 'Artículo 36.2.-')
    n.suma('36.1', '36.2', k, 29, 29, 'Artículo 36.2.- Contenido', '8. En el epígrafe')
    n.cambiar('37', k, 29, 'Formulacion del Plan.-', 'Formulacion del Plan y de la Estrategia Territorial Nacional.-')
    n.cambiar('37', k, 29, 'El Plan Nacional de Desarrollo será formulado,', 'El Plan Nacional de Desarrollo y la Estrategia Territorial Nacional será formulado,')
    n.entero('38', k, 29, 29, 'Art. 38.- Aprobación del Plan', '10. Sustitúyase el artículo 39')
    n.entero('39', k, 29, 30, 'Art. 39.- Seguimiento', '11. A continuación')
    n.suma('40', '40.1', k, 30, 30, 'Art.- 40.1.- De los planes especiales', 'Art. 40.2.-')
    n.suma('40.1', '40.2', k, 30, 30, 'Art. 40.2.- De los planes sectoriales', '12. Sustitúyase')
    n.entero('41', k, 30, 30, 'Art. 41.- Planes de Desarrollo', '13. Sustitúyase')
    n.entero('42', k, 30, 31, 'Art. 42.- Contenidos mínimos', 'Tercera.- Refórmese')
    n.cambiar('42', k, 30, 'económicoproductivas', 'económico-productivas')  # el guion cae al final del renglón
    n.deroga('43', k, 32, 'Art. 43.- Derogado por la Ley de Ordenamiento Territorial, Uso y Gestión de Suelo.')
    n.deroga('53', k, 32, 'Art. 53.- Derogado por la Ley de Ordenamiento Territorial, Uso y Gestión de Suelo.')
    n.lineas('45', k, 32, 'El gobierno central podrá formular instrumentos', '')


def _hasta_2019(n):
    n.parrafo('74', D17, 36, 36, '15. ', 'Cualquier decisión de autoridad u órgano', '2. En el numeral 2', 'despues')
    n.parrafo('125', D17, 36, 36, '2. ', 'En caso de que los recursos de endeudamiento', 'Artículo 6.-', 'despues')
    pagina, t = saca(A18, 20, 20, 'Consejo de Planificación y Desarrollo de la Circunscripción Territorial Especial Amazónica', 'como entidad del Sistema')
    n.lineas('21', A18, pagina, -1, t, 'despues')
    n.anotar('21', A18, pagina, 'La ley de 2018 no dio el texto de esta reforma. Solo dice: «Se reforma el Artículo 21 del Código de Planificación, en que se incluye al Consejo de Planificación y Desarrollo de la Circunscripción Territorial Especial Amazónica como entidad del Sistema Nacional de Planificación». Por eso el Consejo aparece al final de la lista, sin numeral.')
    k = F18
    n.innumerado('77', 'Art. innumerado después del 77', k, 21, 21, 'Artículo (…).- No podrán establecerse', '2. A continuación del artículo 91')
    n.innumerado('91', 'Art. innumerado después del 91', k, 21, 21, 'Artículo (...).- Se entenderá por excedentes', '3. A continuación del segundo')
    n.parrafo('97', k, 21, 21, 1, 'En los proyectos aprobados bajo la modalidad', '4. Reemplazar', 'despues')
    n.entero('123', k, 21, 22, 'Art. 123.- Contenido y finalidad', '5. Sustitúyase el artículo 124')
    n.entero('124', k, 22, 23, 'Art. 124.- Sostenibilidad fiscal', '6. Sustitúyase')
    n.entero('130', k, 23, 23, 'Art. 130.- Gravación global', '7. Sustitúyase')
    n.parrafo('171', k, 23, 23, 1, 'Los Certificados de Tesorería, por ser relativos', 'SECCIÓN NOVENA')
    n.disposiciones('general', ['VIGÉSIMA SEXTA.- La Secretaría'], M19, 10, 11, 'DÉCIMA.- Refórmase', 'Disposición general Vigésima Quinta')
    n.parrafo('126', D19, 24, 24, '3. ', '3. Refinanciamiento de deuda pública externa', 'Artículo 54.-')
    n.innumerado('127', 'Art. innumerado después del 127', D19, 24, 24, 'Art. (…).- Los saldos deudores', 'Sección 9na.')


# ---------- la ley de 2020 ----------

def _ordenamiento(n):
    k = L20
    s = lambda *a: saca(k, *a)
    p, t = s(23, 23, ', en sujeción al Plan Nacional de Desarrollo, en concordancia', '2. En el número 4')
    n.cambiar('6', k, p, 'con la finalidad de optimizar el desempeño de la inversión pública.', 'con la finalidad de optimizar el desempeño de la inversión pública' + t)
    n.cambiar('6', k, p, 'que permitan adoptar medidas correctivas', 'que permitan adoptar medidas preventivas y correctivas')
    n.innumerado('8', 'Art. innumerado después del 8', k, 23, 25, 'Art. (...).- Clasificación del Sector Público', 'Artículo 3.- Sustit')
    n.entero('26', k, 25, 26, 'Art. 26.- La Secretaría Técnica', 'Artículo 4.- Sustit')
    n.parrafo('34', k, 26, 26, 2, 'Se sujetan al Plan Nacional de Desarrollo', 'Artículo 5.- En')
    p, t = s(27, 27, 'los calendarios fiscales, la programación presupuestaria', '2. Incluir después')
    n.cambiar('58', k, p, 'la programación presupuestaria cuatrianual.', t)
    n.parrafo('58', k, 27, 27, 0, 'En lo referente al Presupuesto General del Estado y empresas públicas', 'Artículo 6.- En', 'despues')
    n.parrafo('60', k, 27, 27, 0, 'Art. 60.- Priorización', '2. Incluir los siguientes', rotulo=True)
    n.parrafo('60', k, 27, 28, 0, 'Las modificaciones al plan anual de inversiones', 'Artículo 7.- Agr', 'despues')
    n.innumerado('60', 'Art. innumerado después del 60', k, 28, 28, 'Art. (...).- Programas de preservación', 'Artículo 8.- Sust')
    n.entero('69', k, 28, 28, 'Art. 69.- Aprobación, registro', None)
    n.parrafo('74', k, 29, 29, '1. ', '1. Formular y proponer, para la aprobación', '2. En el número 2')
    n.cambiar('74', k, 29, '2. Ejecutar la política fiscal', '2. Ejecutar la política económica y fiscal')
    n.cambiar('74', k, 29, 'los objetivos de política fiscal prevista', 'los objetivos de política económica y fiscal prevista')
    p, t = s(29, 29, ', dirigir el proceso presupuestario', '5. Después del numeral 8')
    n.cambiar('74', k, p, '8. Formular y actualizar la programación fiscal plurianual y anual;', '8. Formular y actualizar la programación fiscal plurianual y anual' + t)
    n.parrafo('74', k, 29, 29, '8. ', '(...) Participar, elaborar', '6. Sustituyese', 'despues')
    n.parrafo('74', k, 29, 29, '10. ', '10. Aumentar y rebajar', '7. En el número 18')
    p, t = s(29, 29, 'a excepción de los planes de inversiones', '8. En el numeral 21')
    n.cambiar('74', k, p, 'la inversión financiera de las entidades del Sector Público no Financiero;', f"la inversión financiera de las entidades del Sector Público no Financiero {t.rstrip('.')};")
    n.cambiar('74', k, 29, 'relacionadas con el SINFIP;', 'relacionadas con el SINFIP y en política económica;')
    n.cambiar('74', k, 29, 'y la disponibilidad de caja; y,', 'y la disponibilidad de caja;')
    n.cambiar('74', k, 30, '\n37. Las demás', '\n38. Las demás')
    n.parrafo('74', k, 30, 30, '36. ', '37. Fijar políticas generales', '11. Renumerar', 'despues')
    n.deroga('81', k, 30, 'Art. 81.- Derogado por la Ley para el Ordenamiento de las Finanzas Públicas.')
    n.cambiar('84', k, 30, 'las variables fiscales', 'las variables macroeconómicas y fiscales')
    n.innumerado('85', 'Art. innumerado después del 85', k, 30, 31, 'Art. (...).- Política de prevención', 'Artículo 13.- Sust')
    n.entero('86', k, 31, 31, 'Art. 86.- Participación', 'Artículo 14.- A cont')
    n.innumerado('86', 'Art. innumerado después del 86', k, 31, 32, 'Art (...).- Programación macroeconómica', 'Artículo 15.- Sust')
    n.entero('87', k, 32, 32, 'Art. 87.- Programación', 'Artículo 16.- Sust')
    n.entero('88', k, 33, 33, 'Art. 88.- Fases', 'Artículo 17.- A cont')
    n.cambiar('88', k, 33, 'evaluación y actualización."', 'evaluación y actualización.')
    n.innumerado('88', 'Art. innumerado después del 88', k, 33, 33, 'Art. (...).- Documento', 'Artículo 18.- A cont')
    p, t = s(33, 34, 'Art. (...).- Previsibilidad', 'Artículo 19.- En')
    n._nueva('90.1', 'Art. 90.1', _rotulo(t, '(...)'), k, p, n.parte('90')['ubicacion'], '90')  # nació sin número, después del 90; la reforma de 2025 lo llama 90.1
    n.parrafo('94', k, 34, 34, 1, 'Las administraciones tributarias nacionales', '2. A continuación del segundo')
    n.parrafo('94', k, 35, 35, 2, 'El ente rector de las finanzas públicas utilizará esta', 'Artículo 20.- Sust', 'despues')
    n.entero('97', k, 35, 36, 'Art. 97.- Contenido', 'Artículo 21.- En')
    p, t = s(36, 36, 'Gobiernos Autónomos Descentralizados, de conformidad con el artículo 298', '2. En el inciso cuarto')
    n.cambiar('99', k, p, 'para los Gobiernos Autónomos Descentralizados. El ente', f'para los {t} El ente')
    p, t = s(36, 36, 'el resumen de programación fiscal', 'Artículo 22.- En')
    n.cambiar('99', k, p, 'gasto para cierre de brechas de equidad, entre otros.', f'gasto para cierre de brechas de equidad, {t}')
    n.parrafo('100', k, 36, 37, 0, 'Art. 100.- Formulación', 'Artículo 23.- A cont', rotulo=True)
    n.innumerado('102', 'Art. innumerado después del 102', k, 37, 37, 'Art. (...).- Asignación para contingencias', 'Artículo 24.- Sust')
    n.entero('107', k, 37, 37, 'Art. 107.- Presupuestos', 'Artículo 25.- En')
    n.parrafo('117', k, 37, 37, -1, 'Las obligaciones registradas en la contabilidad', 'Artículo 26.- En')
    n.parrafo('118', k, 38, 38, 0, 'Art. 118.- Modificación', '2. A continuación', rotulo=True)
    n.parrafo('118', k, 38, 38, 0, 'Los incrementos de gasto que computen', 'Artículo 27.- A cont', 'despues')
    n.innumerado('118', 'Art. innumerado primero después del 118', k, 38, 39, 'Art. (...).- Modificación al Presupuesto', 'Art. (...).- Uso de la Asignación')
    n.innumerado('Art. innumerado primero después del 118', 'Art. innumerado segundo después del 118', k, 39, 39, 'Art. (...).- Uso de la Asignación', 'Artículo 28.- En')
    n.cambiar('121', k, 39, 'para el nuevo ejercicio fiscal en los términos', 'para el nuevo ejercicio fiscal sin incrementar el techo presupuestario institucional y en los términos')
    n.cambiar('122', k, 39, 'hasta el 31 de marzo', 'hasta el 1 de marzo')
    n.parrafo('123', k, 39, 39, 1, 'El endeudamiento público constituye el conjunto', '2. Sustitúyase el tercer')
    n.parrafo('123', k, 39, 39, 2, 'Además constituyen endeudamiento público', '3. A continuación')
    n.lineas('123', k, 40, 'Para el caso de las empresas públicas se excluyen', '')  # el inciso quinto, contado antes de agregar el siguiente
    n.parrafo('123', k, 40, 40, 2, 'Se excluye del endeudamiento público las siguientes', '4. Elimínese', 'despues')
    p, t = s(40, 41, 'Con base en la programación presupuestaria cuatrianual, el ente rector', 'Artículo 31.- En')
    n.lineas('123', k, p, 'Los títulos valores de menos de 360', t, 'despues')
    n.cabeza('SECCIÓN II DE LOS LÍMITES DE ENDEUDAMIENTO, DESTINO', 'SECCIÓN II DEL ENDEUDAMIENTO, DESTINO')
    for num in ('124', '125'):
        n.deroga(num, k, 41, f'Art. {num}.- Derogado por la Ley para el Ordenamiento de las Finanzas Públicas.')
    n.parrafo('144', k, 41, 41, 1, 'Toda emisión de bonos, en moneda', 'Artículo 35.- En')
    n.parrafo('152', k, 41, 41, 3, 'Los servidores de las entidades del sector público no financiero', 'Artículo 36.- A cont', 'despues')
    n.innumerado('155', 'Art. innumerado después del 155', k, 41, 42, 'Art. (...).- Atrasos', 'Artículo 37.- Desp')
    n.innumerado('160', 'Art. innumerado después del 160', k, 42, 42, 'Art. (...).- Plan Financiero', 'Artículo 38.- Sust')
    n.entero('171', k, 42, 43, 'Art. 171.- Notas del Tesoro', 'Artículo 39.- Sust')
    n.desde('171', NOTAS_DEL_TESORO)
    n.entero('175', k, 43, 45, 'Art. 175.- Sistemas', 'Artículo 40.- A cont')
    _reglas_fiscales(n)
    libro = n.parte('177')['ubicacion'].split(' · ')[0]
    titulo = f'{libro} · TÍTULO V DE LAS RESPONSABILIDADES Y SANCIONES · '
    for num, fin, lugar in (('178', 'CAPÍTULO II', 'CAPÍTULO I RESPONSABILIDADES'), ('179', 'CAPÍTULO III', 'CAPÍTULO II DE LAS INFRACCIONES'), ('180', 'Artículo 42.- En', 'CAPÍTULO III DEL INCUMPLIMIENTO DE LAS REGLAS FISCALES')):
        n.entero(num, k, 60, 61, f"Art{'' if num == '180' else '.'} {num}.-", fin)
        n.parte(num)['ubicacion'] = titulo + lugar
    n.parte('178')['epigrafe'] = ''  # el texto nuevo no trae epígrafe
    n.deroga('181', k, 59, 'Art. 181.- Sin vigencia: la Ley para el Ordenamiento de las Finanzas Públicas sustituyó este título, que ahora termina en el artículo 180.')
    n.parte('181')['ubicacion'] = titulo.rstrip(' ·')
    p, t = s(61, 61, 'La modificación o actualización de las tasas', 'Artículo 44.- Agr')
    n.lineas('Disposición general Cuarta', k, p, -1, t, 'despues')
    n.disposiciones('general', ['VIGÉSIMA SÉPTIMA.- Todos', 'VIGÉSIMA OCTAVA.- Las entidades', 'VIGÉSIMA NOVENA.- Los recursos', 'TRIGÉSIMA: Lo', 'TRIGÉSIMA PRIMERA: Para', 'TRIGÉSIMA SEGUNDA: De'], k, 61, 62, 'Artículo 45.- Agr', 'Disposición general Vigésima Sexta')
    n.disposiciones('transitoria', ['VIGÉSIMA.- Reporte', 'VIGÉSIMA PRIMERA.- El', 'VIGÉSIMA SEGUNDA.- El', 'VIGÉSIMA TERCERA.- La', 'VIGÉSIMA CUARTA.- En', 'VIGÉSIMA QUINTA.- Las', 'VIGÉSIMA SEXTA.- Con', 'VIGÉSIMA SÉPTIMA.- El fondo', 'VIGÉSIMA OCTAVA.- Los', 'VIGÉSIMA NOVENA.- Hasta'], k, 62, 65, None, 'Disposición transitoria Décima Novena')
    n.en_todas(k, 61, _nombre_senplades)


def _reglas_fiscales(n):
    """El Título IV que la ley de 2020 agregó después del artículo 177: treinta artículos sin número."""
    k, arbol, cabeza, arts = L20, {}, None, []
    libro = n.parte('177')['ubicacion'].split(' · ')[0]
    abierto = False
    for pagina, t in _parrafos(k, 45, 59):
        if t.startswith('Artículo 41.-'):
            break
        t = t.lstrip('"')
        if t == 'TÍTULO IV':
            abierto = True
        if not abierto:
            continue
        if m := re.match(r'(TÍTULO|CAPÍTULO|SECCIÓN) [IVX]+$', t):
            cabeza = m[1]
            _baja(arbol, cabeza)
            arbol[cabeza] = t
        elif re.match(r'Art\. \(\.+\)\.-', t):
            cabeza = None
            arts.append([pagina, pagina, ' · '.join([libro, *arbol.values()]), t])
        elif cabeza:
            arbol[cabeza] += ' ' + t
        else:
            a = arts[-1]
            a[3] += ('\n' if pagina == a[1] or re.search(r'[.;:”"]$', a[3]) else ' ') + t
            a[1] = pagina
    if len(arts) != len(ORDINALES):
        raise ValueError(f'Título IV: {len(arts)} artículos')
    tras = '177'
    for orden, (pagina, _, ubicacion, t) in zip(ORDINALES, arts):
        etiqueta = f'Art. innumerado {orden} después del 177'
        n._nueva('', etiqueta, _rotulo(t.rstrip(' "'), '(...)'), k, pagina, ubicacion, tras)
        if re.match(r'Art\. \(\.\.\.\)\.- (?:Metas anuales del resultado primario|Regla de gasto primario computable)', t):
            n.desde(etiqueta, REGLAS_DE_GASTO)
        tras = etiqueta


# ---------- 2021 en adelante ----------

def _hasta_2024(n):
    n.entero('107', E21, 105, 105, 'Art. 107.- Presupuestos', 'LEY DE SEGURIDAD SOCIAL')
    n.anotar('107', S21, 49, 'La ley de 2021 que cambió este artículo fue demandada. La Corte Constitucional declaró su constitucionalidad frente al cargo de tratar materias ajenas a la educación, donde se discutió esta reforma, y levantó las medidas cautelares dictadas el 20 de mayo de 2021 (Sentencia 32-21-IN/21, párrafos 125.1 y 125.2).')
    p, t = saca(N21, 75, 76, 'siempre que las personas naturales o jurídicas de derecho privado', 'TÍTULO VI.')
    n.cambiar('74', N21, p, 'y la disponibilidad de caja;', 'y la disponibilidad de caja; ' + t)
    k = S22
    n.suma('80', '80.1', k, 6, 7, 'Artículo 80.1.- Cálculo', 'Artículo 80.2.-')
    n.suma('80.1', '80.2', k, 7, 7, 'Artículo 80.2.- Cómputo', 'Artículo 80.3.-')
    n.suma('80.2', '80.3', k, 7, 8, 'Artículo 80.3.- Cómputo', 'Artículo 80.4.-')
    n.suma('80.3', '80.4', k, 8, 8, 'Artículo 80.4.- No regresión', 'Artículo 3.- A cont')
    n.suma('105', '105.1', k, 8, 8, 'Art. 105.1.- Responsabilidad', 'Artículo 4. No')
    p, t = saca(k, 8, 8, ', las asignaciones para el tratamiento', 'Artículo 5.- En')
    t = t.rstrip('.')
    n.cambiar('118', k, p, 'con excepción de los ingresos de la Seguridad Social', 'con excepción de los ingresos de la Seguridad Social' + t)
    n.cambiar('118', k, p, 'con excepción del presupuesto de la Seguridad Social', 'con excepción del presupuesto de la Seguridad Social' + t)  # el inciso cuarto dice «del presupuesto», no «de los ingresos»
    n.cambiar('119', k, 8, 'evaluación financiera global semestral', 'evaluación financiera global trimestral')
    n.cambiar('119', k, 9, 'en el plazo de 90 días de terminado cada semestre.', 'en el plazo de 45 días de terminado cada trimestre.')
    p, t = saca(k, 9, 9, 'en el plazo de 90 días de terminado cada semestre', 'DISPOSICIÓN FINAL')
    n.cambiar('119', k, p, 'a sus respectivos órganos legislativos.', 'a sus respectivos órganos legislativos ' + t)
    n.entero('35', G24, 96, 96, 'Art. 35.- Políticas', 'DISPOSICIÓN DEROGATORIA')
    n.entero('107', E24, 228, 228, 'Artículo 107.- Presupuestos', None)  # repite la ley de 2021, que esta codificación deroga (p. 231), con dos retoques; «y de Sistema» es de la publicación


def _banco_central(n, k, desde, hasta, m1, m2, m3, m4, fin):
    """Las cuatro reformas que trajo la Ley de Integridad Pública y que repitió la ley de octubre de 2025."""
    inn = 'Art. innumerado después del 8'
    n.parrafo(inn, k, desde, hasta, -2, 'El Banco Central del Ecuador no forma parte', m1, 'despues')
    n.entero('90.1', k, desde, hasta, 'Art. 90.1.- Las empresas públicas nacionales', m2)
    n.parrafo('123', k, desde, hasta, '6. Si no se requiere', '7. Líneas contingentes contratadas', m3, 'despues')
    n.parrafo('139', k, desde, hasta, 1, 'El Comité de Deuda y Financiamiento regulará', m4 or fin)


def _2025(n):
    tocadas = ('Art. innumerado después del 8', '90.1', '123', '139')
    antes = {x: n.texto(x) for x in tocadas}
    _banco_central(n, I25, 145, 146, '2. Sustitúyase el artículo innumerado', '3. Agréguese, a continuación del numeral 6', '4. Sustitúyase el segundo inciso', None, 'Décima quinta.- En')
    n.disposiciones('general', ['TRIGÉSIMA TERCERA.-', 'TRIGÉSIMA CUARTA.-', 'TRIGÉSIMA QUINTA.-', 'TRIGÉSIMA SEXTA.-'], T25, 58, 60, 'DISPOSICIONES FINALES', 'Disposición general Trigésima Segunda')
    for x in tocadas:  # la Corte anuló toda la Ley de Integridad Pública por la forma: vuelve el texto anterior
        n.poner(x, C25, 179, antes[x], True)
    _banco_central(n, M25, 58, 59, 'Dos.- Sustit', 'Tres.- Agr', 'Cuatro.- Sust', None, 'Cinco.- Inc')
    p, t = saca(M25, 59, 59, 'Exceptuase el cobro de este aporte', 'QUINTA.- En')
    n.lineas('Disposición general Vigésima', M25, p, 0, n.texto('Disposición general Vigésima').split('\n')[0] + ' ' + t)
    n.anotar('Disposición general Vigésima', M25, p, 'La ley de octubre de 2025 mandó poner la frase final en esta disposición. Habla de «este aporte», pero aquí no hay ninguno: el aporte del cinco por mil de los ingresos de las entidades está en la disposición general Vigésima Cuarta. Se muestra donde la ley lo ordenó.')


def coplafip():
    n = Codigo()
    _hasta_2015(n)
    _2016(n)
    _hasta_2019(n)
    _ordenamiento(n)
    _hasta_2024(n)
    _2025(n)
    return n
