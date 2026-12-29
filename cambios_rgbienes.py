"""Reglamento General Sustitutivo de Bienes e Inventarios del Sector Público (Acuerdo 067-CG-2018, R.O. 388-S, 14/12/2018), con sus reformas.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
La lectura por posición (`renglones`, `parrafos`, `pasaje`) sirve también a los otros reglamentos de finanzas públicas.
"""
import re

import cambios_losncp as l
import consolidar as c
from nucleo import lector

NOMBRE = 'Reglamento General Sustitutivo para la Administración, Utilización, Manejo y Control de los Bienes e Inventarios del Sector Público'
_VIEJA = c.CORTE.replace('eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoi', '')
A067, A009, A047 = 'ro2018-388-S', 'ro2020-487-EE', 'ro2024-469-S'
c.DOCS.update({
    A067: ('2018-12-14', 'Acuerdo 067-CG-2018, Suplemento del R.O. 388', c.CORTE + 'ZDE4NGI4OTEtNThkZi00OTAzLWIxNmItZTg5NDA5MzlmOTljLnBkZiJ9'),
    A009: ('2020-04-08', 'Acuerdo 009-CG-2020, Edición Especial del R.O. 487', _VIEJA + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiNzg2YzZkZDEtYTBmNi00ZjIzLTljY2EtNzAzMWQyMDM4MmQzLnBkZiJ9'),
    A047: ('2024-01-03', 'Acuerdo 047-CG-2023, Suplemento del R.O. 469', c.CORTE + 'Y2QwYzk2ZjQtMWYyMC00ZTMwLWJmNTctZDMxZTliMzZjZWIxLnBkZiJ9'),
})


# ---------- leer por posición ----------

_FIN = re.compile(r'[.:;”"]$|[;,:.] ?[yoe],?$')
_ROTULO = re.compile(r'["“]?(?:\d{1,2}(?:\.\d{1,2}){0,3}[.)]?-?|[a-zñ]{1,2}[.)]|[-•·✓]|\(?[ivx]{1,4}[.)])\s')
_CABEZA = re.compile(r'(?:\d{1,3} [-–—]* ?)?(?:(?:.{0,20}Suplemento -- )?Registro Oficial N[º°] ?\d+ -- .{0,45}|(?:Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo),? \d+ de \w+ del? \d{4}|.{0,40}Registro\s?Oficial.{0,40}|.{0,20}Suplemento\s*[-–—]?)(?: ?[-–—]* \d{1,3})?', re.I)
_ARTICULO = re.compile(r'^(?:Art[íi]culo\.?|Art\.?) ?(\d+(?:\.\d+)?[A-Z]?)\s?(?:[.,]?\s?[-–.­]|, (?=[A-Z]))')
_LEIDAS = {}
TRANSCRITAS = {}  # clave: nombre de `fuentes/transcripcion-….txt`, con un párrafo por renglón


def _letras(t):
    t = re.sub(r'(?:(?<=ﬁ)|(?<=ﬂ)|(?<=ﬀ)) (?=[a-záéíóúñ])', '', t)  # "oﬁ cio"
    return re.sub(r'\s+', ' ', t.translate(lector.LIGADURAS)).strip()


def renglones(clave):
    """{página: [(x0, y0, x1, y1, texto, negrita, columna)]}. Algunas publicaciones llevan encima pedazos repetidos del mismo renglón: no entran."""
    if clave in _LEIDAS:
        return _LEIDAS[clave]
    import pymupdf
    sale = {}
    with lector.UNO, pymupdf.open(c.FUENTES / (f'{clave}.pdf' if clave.startswith('ro') else f'ro-{clave}.pdf')) as doc:
        for n, p in enumerate(doc, 1):
            filas, bloques, medio = [], p.get_text('dict')['blocks'], p.rect.width / 2
            cajas = [r['bbox'] for b in bloques for r in b.get('lines', [])]
            corrido = sum(x[0] < medio - 40 and x[2] > medio + 40 for x in cajas) > 0.25 * len(cajas)  # página de una sola columna
            for b in bloques:
                for r in b.get('lines', []):
                    t = _letras(''.join(s['text'] for s in r['spans']))
                    x0, y0, x1, y1 = r['bbox']
                    if not t or r['dir'] != (1.0, 0.0) or (y0 < 90 or y1 > p.rect.height - 70) and (re.fullmatch(r'[\d\W]+', t) or _CABEZA.fullmatch(t) and not re.search(r'[a-z]{3,} [a-z]{3,} [a-z]{3,}', t)):
                        continue
                    if any(abs(f[1] - y0) < 3 and f[0] - 1.5 <= x0 and x1 <= f[2] + 1.5 for f in filas):
                        continue
                    negra = sum(len(s['text']) for s in r['spans'] if 'Bold' in s['font'] or s['flags'] & 16) > len(t) * 0.8
                    if filas and abs(filas[-1][1] - y0) < 3 and -1 <= x0 - filas[-1][2] < 200 and (corrido or x0 > medio - 8) == (corrido or filas[-1][6]):
                        a = filas[-1]
                        filas[-1] = (a[0], a[1], x1, max(a[3], y1), f'{a[4]} {t}', a[5] and negra, a[6])
                    else:
                        filas.append((x0, y0, x1, y1, t, negra, not corrido and x0 > medio - 8))
            sale[n] = filas
    _LEIDAS[clave] = sale
    return sale


def parrafos(clave, desde, hasta):
    """[(página, texto, es_título)] según el espacio entre renglones y las columnas."""
    if clave in TRANSCRITAS:
        hojas = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{TRANSCRITAS[clave]}.txt').read_text('utf8'))
        sale = []
        for n, h in zip(map(int, hojas[1::2]), hojas[2::2]):
            for i, x in enumerate(filter(None, h.split('\n'))):
                if desde <= n <= hasta:
                    if not i and sale and not _FIN.search(sale[-1][1]) and not re.match(r'CAP[IÍ]TULO|Art', x):  # el párrafo sigue de la página anterior
                        sale[-1] = (sale[-1][0], f'{sale[-1][1]} {x}', False)
                    else:
                        sale.append((n, x, bool(re.fullmatch(r'[^a-z]+', x)) and len(x) > 5))
        return sale
    todas = [(n, r) for n, h in renglones(clave).items() if desde <= n <= hasta for r in h]
    sale, previa = [], None
    margen = {}
    for n, r in todas:  # borde derecho de cada columna
        k = (n, r[6])
        margen[k] = max(margen.get(k, 0), r[2])
    izquierda = {}
    for n, r in todas:
        k = (n, r[6])
        izquierda[k] = min(izquierda.get(k, 999), r[0])
    for n, r in todas:
        k = (n, r[6])
        centro = r[5] and not _ARTICULO.match(r[4].strip('“"')) and r[0] > izquierda[k] + 6 and r[2] < margen[k] + 1 and abs((r[0] - izquierda[k]) - (margen[k] - r[2])) < 14
        nuevo = True
        if previa and r[5] and previa[2] and (previa[0], previa[1][6]) == k and 0 < r[1] - previa[1][1] < 2.4 * (r[3] - r[1]) and not _ARTICULO.match(r[4]):
            centro = True  # renglón de un título que ocupa todo el ancho
        if previa:
            pn, pr, pcentro = previa
            pk = (pn, pr[6])
            fin = bool(_FIN.search(pr[4]))
            corto = pr[2] < margen[pk] - 9
            if pk == k and r[1] > pr[1]:
                salto = r[1] - pr[1] > 1.45 * (pr[3] - pr[1])
                nuevo = salto and (fin or centro or pcentro or r[4][0].isupper() or bool(_ROTULO.match(r[4] + ' '))) or fin and (corto or bool(_ROTULO.match(r[4] + ' ')))
            else:
                nuevo = fin and (corto or r[4][0].isupper() or bool(_ROTULO.match(r[4] + ' ')))
            if centro != pcentro:
                nuevo = True
            elif centro and pk == k and r[1] - pr[1] < 1.45 * (pr[3] - pr[1]):
                nuevo = False
        if nuevo:
            sale.append([n, r[4], centro])
        else:
            t = sale[-1][1]
            sale[-1][1] = t[:-1] + r[4] if re.search(r'[a-záéíóúñ]-$', t) and r[4][0].islower() else f'{t} {r[4]}'
        previa = (n, r, centro)
    return [tuple(x) for x in sale]



def articulos(clave, desde, hasta, empieza=None):
    """Divide en artículos: [{num, texto, pagina, ubicacion}] y, aparte, lo que sigue después del último."""
    sale, titulos, actual = [], {}, None
    nivel = {'L': -1, 'T': 0, 'C': 1, 'S': 2, 'P': 3}
    abierto = None
    for n, t, centro in parrafos(clave, desde, hasta):
        m = _ARTICULO.match(t)
        if m and not centro:
            abierto = None
            actual = {'num': m[1], 'texto': t, 'pagina': n, 'ubicacion': ' · '.join(titulos[k] for k in sorted(titulos))}
            sale.append(actual)
            continue
        if centro:
            k = re.match(r'(LIBRO|T[ÍI]TULO|CAP[ÍI]TULO|SECCI[ÓO]N|PAR[ÁA]GRAFO)\b', t, re.I)
            if k:
                abierto = nivel[t[0].upper()]
                titulos = {a: b for a, b in titulos.items() if a < abierto}
                titulos[abierto] = t
            elif abierto is not None:
                titulos[abierto] += ' ' + t
            else:
                actual = {'num': '', 'texto': t, 'pagina': n, 'ubicacion': t}
                sale.append(actual)
            continue
        if actual:
            actual['texto'] += '\n' + t
    return sale


def _comillas(t):
    """Quita las comillas con las que la reforma encierra el texto nuevo, no las que son parte de él."""
    t = re.sub(r'^["“\s]+', '', t.strip()) if t.count('“') + t.count('"') % 2 > t.count('”') or not re.search(r'[”"]\W*$', t) or re.match(r'["“]', t.strip()) else t.strip()
    if t.count('”') > t.count('“') or t.count('"') % 2:
        t = re.sub(r'\s*[”"]\s*([.;,]?)\s*$', lambda m: '' if re.search(r'[.;,:]\s*[”"]', t[-6:]) else m[1], t)
    return t.strip()


def pasaje(clave, empieza, termina=None, desde=1, hasta=None, cual=None, incluye=False):
    """(página, texto) entre dos marcas, en los párrafos que se ven en la página. Los títulos sueltos no entran."""
    junto, inicio = '', []
    for n, t, _ in parrafos(clave, desde, hasta or 999):
        inicio.append((len(junto), n))
        junto += t + '\n'
    halladas = list(re.finditer(l._flexible(empieza), junto))
    if not halladas or len(halladas) != 1 and cual is None:
        raise ValueError(f'{clave}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a, b = halladas[cual or 0].start(), len(junto)
    if termina:
        m = re.compile(l._flexible(termina)).search(junto, a + len(empieza) // 2)
        if not m:
            raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
        b = m.end() if incluye else m.start()
    return next(n for i, n in reversed(inicio) if i <= a), _comillas(junto[a:b])


# ---------- piezas de los tres reglamentos ----------

_DISPOSICION = re.compile(r'^((?:Décim[ao] )?[A-ZÁÉÍÓÚ][A-Za-zÁÉÍÓÚáéíóú]+)\s?(?:\.\s?[-–]|\.|:)\s?')
_ORDINAL = {o.lower(): l.ACENTOS.get(o, o.capitalize()) for o in l.ORDINALES}


def disposiciones(texto):
    """[(ordinal, texto)] de un grupo de disposiciones."""
    sale = []
    for x in texto.split('\n'):
        m = _DISPOSICION.match(x)
        o = _ORDINAL.get(lector.sin_tildes(m[1]).lower().replace(' ', '')) if m else None
        if o:
            sale.append([o, x])
        elif sale:
            sale[-1][1] += '\n' + x
    return sale


class Reglamento(l.Ley):
    """Norma con las órdenes de `Ley`, leyendo por posición."""
    lee = staticmethod(pasaje)
    ROTULO = 'Artículo'

    def __init__(self, sigla, nombre, clave):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = sigla, nombre, c.DOCS[clave][0], [clave], []

    def grupo(self, clase, texto, clave, pagina, plural=None):
        """Varias disposiciones de una vez, cada una como una parte."""
        plural = plural or f'Disposiciones {clase}es' if clase == 'general' else f'Disposiciones {clase}s'
        for o, t in disposiciones(texto):
            self._nueva('', f'Disposición {clase} {o}', t, clave, pagina, plural)

    def pone(self, num, clave, empieza, termina, tras=None, ubicacion=None, etiqueta=None, manual=False, **k):
        """El artículo se sustituye completo, o entra nuevo si `tras` dice después de cuál va. Sin número, `etiqueta` lo nombra."""
        pagina, t = self.lee(clave, empieza, termina, **k)
        t = re.sub(r'\.\s?[-–](?=\s)', '.-', t)
        if num:
            t = re.sub(r'^(?:Art[íi]culo|Art)\.?\s*[-–]?\s*\d[\d.-]*\s?[A-Z]?(?![a-z])\s*\.?\s*[-–]*\s*', f'{self.ROTULO} {num}.- ', t, count=1)
            if not t.startswith(f'{self.ROTULO} {num}.- '):
                raise ValueError(f'{clave} {num}: el pasaje empieza con «{t[:60]}»')
        if tras:
            return self._nueva(num, etiqueta or f'Art. {num}', t, clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)
        return self.poner(num or etiqueta, clave, pagina, t, manual)

    def inciso_de(self, num, clave, i, empieza, termina, modo='cambia', cuantos=1, **k):
        """El inciso `i` cambia por el pasaje, o el pasaje entra antes o después."""
        pagina, t = self.lee(clave, empieza, termina, **k)
        self.lineas(num, clave, pagina, i, t, modo, cuantos)

    def anotar(self, num, clave, pagina, texto):
        if 'nota' in self.parte(num):
            texto = f"{self.parte(num)['nota']['texto']} {texto}"
        fecha, vistas = self.fecha, list(self.fuentes)
        super().anotar(num, clave, pagina, texto)
        self.fecha, self.fuentes = max(fecha, c.DOCS[clave][0]), vistas if clave in vistas else [*vistas, clave]


# ---------- el reglamento de bienes ----------

def rgbienes():
    n = Reglamento('RGBIENES', NOMBRE, A067)
    for x in articulos(A067, 6, 32):
        cabeza, _, resto = x['texto'].partition('\n')
        if x['num']:
            n._nueva(x['num'], f"Art. {x['num']}", x['texto'].replace('biológicoinfeccioso', 'biológico-infeccioso'), A067, x['pagina'], x['ubicacion'])
        elif cabeza == 'DISPOSICIONES GENERALES':
            n.grupo('general', resto, A067, x['pagina'])
        elif cabeza == 'DISPOSICIONES TRANSITORIAS':
            n.grupo('transitoria', resto, A067, x['pagina'])
        elif cabeza == 'DEROGATORIAS':
            n._nueva('', 'Disposición derogatoria', resto, A067, x['pagina'], 'Disposición derogatoria')
        elif cabeza == 'DISPOSICIÓN FINAL':
            n._nueva('', 'Disposición final', resto.split('\nDado')[0], A067, x['pagina'], 'Disposición final')

    # Acuerdo 009-CG-2020
    k = A009
    pagina, t = pasaje(k, '“3.5. Bienes de asistencia', 'b) Re enlístense', 20, 20)
    lineas = n.texto('3').split('\n')
    i = next(i for i, x in enumerate(lineas) if x.startswith('3.5.- '))
    for j in range(i, len(lineas)):  # literal b): los numerales siguientes se recorren
        lineas[j] = re.sub(r'^3\.(\d+)', lambda m: f'3.{int(m[1]) + 1}', lineas[j])
    n.poner('3', k, pagina, '\n'.join([*lineas[:i], t.replace('humanitaria.-Son', 'humanitaria.- Son'), *lineas[i:]]), True)
    humanitaria = 'TÍTULO III ADMINISTRACIÓN DE BIENES E INVENTARIOS · CAPÍTULO VII DE LOS BIENES DE ASISTENCIA HUMANITARIA'
    n.pone('76A', k, 'Artículo 76A. Procedencia', 'Artículo 76B. Procedimiento', '76', humanitaria, desde=21, hasta=22)
    n.pone('76B', k, 'Artículo 76B. Procedimiento', 'Artículo 76C. Normativa', '76A', humanitaria, desde=21, hasta=22)
    n.pone('76C', k, 'Artículo 76C. Normativa', 'Artículo 3.- Sustitúyase', '76B', humanitaria, desde=21, hasta=22)
    n.pone('130', k, 'Artículo 130.- Procedencia', 'Artículo 4.- Dentro del Capítulo X', desde=22, hasta=22)
    n.pone('144A', k, 'Artículo 144A.- Baja', 'DISPOSICIÓN TRANSITORIA', '144', desde=22, hasta=23)
    pagina, t = pasaje(k, 'PRIMERA.- En atención a la solicitud', 'DISPOSICIÓN FINAL', 23, 23)
    n._nueva('', 'Disposición transitoria del Acuerdo 009-CG-2020', t, k, pagina, 'Disposiciones transitorias', 'Disposición transitoria Segunda')
    n.anotar('Disposición transitoria Segunda', k, pagina, 'El Acuerdo 009-CG-2020 amplió hasta el 31 de diciembre de 2020 el plazo para cumplir el procedimiento de esta disposición.')

    # Acuerdo 047-CG-2023: el capítulo de la permuta
    k, permuta = A047, n.parte('128')['ubicacion']
    n.pone('128', k, 'Artículo 128.- Procedencia', 'Artículo 129.- Contrato', desde=17, hasta=17)
    n.pone('129', k, 'Artículo 129.- Contrato', 'Sección II', desde=17, hasta=17)
    n.pone('129A', k, 'Artículo 129A.- Procedencia', 'DISPOSICIÓN FINAL', '129', permuta + ' · ' + pasaje(k, 'Sección II', 'Artículo 129A', 17, 17)[1], desde=17, hasta=18)
    for x in ('128', '129'):
        n.parte(x)['ubicacion'] = permuta + ' · Sección I Generalidades'
    return n
