"""Ley Orgánica de Transporte Terrestre, Tránsito y Seguridad Vial (R.O. 398-S, 07/08/2008), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import cambios_losncp as l
import consolidar as c
from nucleo import lector

NOMBRE = 'Ley Orgánica de Transporte Terrestre, Tránsito y Seguridad Vial'
O = 'ro2008-398-S'
c.DOCS.update({
    'ro2009-503': ('2009-01-09', 'Ley derogatoria del literal e) del artículo 139, R.O. 503', c.CORTE + 'ODM3YTlkODAtZDMxYi00Y2U3LWExZTktY2MyZTAwOGMxY2EwLnBkZiJ9'),
    O: ('2008-08-07', 'Suplemento del R.O. 398', c.CORTE + 'NDJlMTZmOTctMDM3NS00NDE2LWIyNTQtMWY4ZDM3YmQ4NGQ4LnBkZiJ9'),
})

_LEIDAS = {}
_TITULO = re.compile(r'(LIBRO|T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N) ?(\w+)$')
ORDINAL = re.compile(r'((?:PRIMER|SEGUND|TERCER|CUART|QUINT|SEXT|S[EÉ]PTIM|OCTAV|NOVEN|D[EÉ]CIM ?A? ?(?:PRIMER|SEGUND|TERCER|CUART|QUINT|SEXT|S[EÉ]PTIM|OCTAV|NOVEN)?|VIG[EÉ]SIM ?A? ?(?:PRIMER)?)A) ?\.-')


def renglones(clave):
    """[(página, renglón)] sin encabezados."""
    if clave not in _LEIDAS:
        escrita = c.FUENTES / f'transcripcion-lotttsv-{clave}.txt'
        if escrita.is_file():  # páginas escaneadas, corregidas contra su imagen
            _LEIDAS[clave] = [(int(m[1]), x) for m in re.finditer(r'\[\[p(\d+)\]\]\n(.*?)(?=\n\[\[p|\Z)', escrita.read_text('utf8'), re.S) for x in m[2].split('\n') if x.strip()]
            return _LEIDAS[clave]
        archivo = c.FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
        textos, _ = lector.paginas(archivo, c.AQUI / '.bitacora' / 'ocr' / f'{clave}.json')
        sale = [(n, x) for n, h in enumerate(lector.limpiar(textos), 1) for x in h
                          if not (x.strip(' -') in (str(n), str(n - 1), str(n - 2)) or l._ENCABEZADO.match(x) or re.match(r'.{0,30}Suplemento N\S+ ?\d+ ?- ?Registro Oficial$|Registro Oficial ?- ?.{0,30}Suplemento N\S+ ?\d+$|\w+ \d{1,2} de \w+ de 20\d\d$', x))]
        for i in range(len(sale) - 2, -1, -1):  # "Art." quedó solo y su número en el renglón siguiente
            while i + 1 < len(sale) and re.fullmatch(r'Art(?:\.|ículo)(?: ?\d+ ?\.-)?', sale[i][1]):
                sale[i:i + 2] = [(sale[i][0], f'{sale[i][1]} {sale[i + 1][1]}')]
        _LEIDAS[clave] = sale
    return _LEIDAS[clave]


def original():
    """Páginas 4 a 37 de la publicación: [(etiqueta o número, ubicación, página, texto)]."""
    lineas = renglones(O)
    lineas = lineas[next(i for i, (_, x) in enumerate(lineas) if x.startswith('Art. 1.- La presente Ley')):]
    lineas = lineas[:next(i for i, (_, x) in enumerate(lineas) if re.match(r'Dad[ao] ', x))]
    titulos, partes, en_titulo, clase = {}, [], False, ''
    for n, x in lineas:
        m, art, orden = _TITULO.match(x), re.match(r'Art\. ?(\d+) ?\. ?-', x), ORDINAL.match(x)
        if re.match(r'DISPOSICIONES (GENERALES|TRANSITORIAS|FINALES)$', x):
            clase = {'G': 'general', 'T': 'transitoria', 'F': 'final'}[x[14]]
            titulos, en_titulo = {0: x.capitalize()}, False
        elif m and not clase:
            nivel = ('LIBR', 'TITU', 'CAPI', 'SECC').index(lector.sin_tildes(m[1])[:4])
            titulos = {k: v for k, v in titulos.items() if k < nivel} | {nivel: x}
            en_titulo = nivel
        elif art and not clase or orden and clase:
            partes.append([art[1] if not clase else f'Disposición {clase} {orden[1]}', ' · '.join(titulos[k] for k in sorted(titulos)), n, [x]])
            en_titulo = False
        elif en_titulo is not False:
            titulos[en_titulo] += f' {x}'
        else:
            partes[-1][3].append(x)
    return [(a if a.isdigit() else a.split(' ', 2)[0] + ' ' + a.split(' ', 2)[1] + ' ' + ordinal(a.split(' ', 2)[2]), b, n, unir(t)) for a, b, n, t in partes]


# ---------- piezas para leer reformas (las usa también cambios_cootad.py) ----------

_UNOS = ('Primera', 'Segunda', 'Tercera', 'Cuarta', 'Quinta', 'Sexta', 'Séptima', 'Octava', 'Novena')
_DIECES = ('Décima', 'Vigésima', 'Trigésima', 'Cuadragésima', 'Quincuagésima', 'Sexagésima', 'Septuagésima', 'Octogésima', 'Nonagésima')


def ordinal(t):
    """«DECIMAPRIMERA», «Décimo Primera» o «DÉCIMA PRIMERA» -> «Décima Primera»."""
    t = re.sub(r'[^a-z]', '', lector.sin_tildes(t).lower())
    sale = ''
    for x in _DIECES:
        k = lector.sin_tildes(x).lower()[:-1]
        if t.startswith(k):
            sale, t = x, t[len(k) + 1:]
            break
    for x in _UNOS:
        if t and lector.sin_tildes(x).lower()[:-1] == t[:-1]:
            return f'{sale} {x}'.strip()
    if t or not sale:
        raise ValueError(f'No es un ordinal: {t}')
    return sale


def unir(lineas):
    """Párrafos completos: además de lo que une consolidar, vuelve a pegar lo que el renglón cortó después de «:», «;» o de una abreviatura."""
    junto = re.sub(r'(?<=[a-záéíóúñ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], '\n'.join(lineas))  # "certifi cado"
    sale = []
    junto = re.sub(r'(?m)^(\d{1,2}\)|[a-zñ]\))(?=[A-ZÁÉÍÓÚ])', r'\1 ', junto)
    for x in c.unir(junto.split('\n')).split('\n'):
        if sale and not re.match(r'[a-zñ] [A-ZÁÉÍÓÚ]', x) and (re.match(r'[a-zñ]\)(?:[,;]| y [a-zñ]\)| [a-záéíóú]{2})', x) or re.match(r'(?:[a-záéíóúñ]+[ ,;.]|[(]?[A-Z]{3,}[)],)', x) and not re.match(r'[a-zñ]{1,2}[.)]', x) or re.search(r'\b(?:No|Nº|N|Nro|Art|Arts)\.$', sale[-1])):
            sale[-1] += f' {x}'
        else:
            sale.append(x)
    return '\n'.join(sale)


def sin_comillas(t):
    t = re.sub(r'^["“”\s.]+', '', t.strip())
    if len(re.findall('["”“]', t)) % 2 or re.search(r'[”"]\s*[.;,]*$', t) and not re.search(r'“[^”"\n]*[”"]\s*[.;,]*$', t):
        m = re.search(r'\s*[”"“]\s*([.;,]*)\s*$', t)
        t = t[:m.start()] + ('.' if '.' in m[1] and t[:m.start()][-1:].isalpha() else '') if m else t
    return t.strip()


_VERBO = r'(?:["“]?\s*)(?:Sust|Agr|Elim|Supr|En (?:el|la|los|las|todo)|Reem|Rem|Añ|A (?:continuaci|partir)|Despu|Inc|Modif|Der[óo]|Ref|Luego|C[aá]mb|Denom|Renum|Reenum|Int[eé]rc|Al final|Corr|Real[íi]c|El t[íi]tulo)'


class Reforma:
    """Las órdenes de una ley reformatoria: r[12] son los renglones de su artículo 12."""

    def __init__(self, clave, desde, hasta, marca=r'["“]?\s?(?:Art[íi]culo|Art)\s?\.?\s*{n}\s?[.,]?\s?[.,-]*\s*', textos=None, primera=1, ultima=None, fin=r'DISPOSICI[ÓO]N(?:ES)? FINAL'):
        self.clave, self.ordenes = clave, {}
        lineas = [(n, x) for n, x in (textos or renglones(clave)) if desde <= n <= hasta]
        k = primera - 1
        for i, (n, x) in enumerate(lineas):
            if k >= (ultima or primera) and re.match(fin, x):
                break
            m = re.match(marca.replace('{n}', str(k + 1)) + _VERBO, x) if ultima is None or k < ultima else None
            if m:
                k += 1
                self.ordenes[k] = []
            if k >= primera:
                self.ordenes[k].append((n, x))

    def __getitem__(self, k):
        return self.ordenes[k]

    def saca(self, k, empieza=None, termina=None, cual=0):
        """(página, texto) dentro de la orden: desde `empieza` (incluido) hasta `termina`. Sin marcas, lo que está entre comillas."""
        junto, inicio = '', []
        for n, x in self.ordenes[k]:
            inicio.append((len(junto), n))
            junto += x + '\n'
        empieza, termina = (x and re.sub(r'(?<!\\) (\??)', lambda m: r'\s?' if m[1] else r'\s+', x) for x in (empieza if empieza is not None else r'["“]', termina))
        halladas = list(re.finditer(empieza, junto))
        if len(halladas) <= cual:
            raise ValueError(f'{self.clave}, orden {k}: no se halló «{empieza}»')
        a = halladas[cual].start()
        b = len(junto)
        if termina:
            fin = re.compile(termina).search(junto, halladas[cual].end())
            if not fin:
                raise ValueError(f'{self.clave}, orden {k}: no se halló el final «{termina}»')
            b = fin.start()
        t = sin_comillas(l._sin_cabeza(unir(junto[a:b].strip().split('\n'))))
        return next(n for i, n in reversed(inicio) if i <= a), t


def rotulo(num):
    return r'(?:Art[íi]culo|Art)\s?\.?\s?[-–]?\s*' + re.escape(num) + r'\s?[.,]?\s?[-–—*]*\.?[-–—]*\s*'


class LeyRO(l.Ley):
    """Norma armada con órdenes completas («sustitúyase el artículo…») sacadas de cada ley reformatoria."""

    def __init__(self, sigla, nombre, clave, partes):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = sigla, nombre, c.DOCS[clave][0], [clave], []
        for nombre_parte, ubicacion, pagina, texto in partes:
            num = nombre_parte if nombre_parte[0].isdigit() else ''
            self._nueva(num, f'Art. {num}' if num else nombre_parte, texto, clave, pagina, ubicacion)

    MIOS, DESDE = {}, {}  # nombre con que esta ley muestra cada publicación, y las que no rigieron desde que se publicaron

    def _version(self, clave, texto, pagina, manual):
        v = c.Norma._version(clave, texto, pagina, manual)
        if clave in self.MIOS:
            v['fuente']['nombre'] = self.MIOS[clave][1]
        if clave in self.DESDE:
            v = {'desde': self.DESDE[clave], 'publicado': c.DOCS[clave][0], **{k: x for k, x in v.items() if k not in ('desde', 'publicado')}}
        return v

    def anotar(self, num, clave, pagina, texto):
        super().anotar(num, clave, pagina, texto)
        if clave in self.MIOS:
            self.parte(num)['nota']['nombre'] = self.MIOS[clave][1]

    def guardar(self):
        self.fuentes = list(dict.fromkeys(self.fuentes))
        antes = {k: c.DOCS[k] for k in self.fuentes}
        try:
            for k in antes:
                if k in self.MIOS:
                    dict.__setitem__(c.DOCS, k, self.MIOS[k])
            return super().guardar()
        finally:
            dict.update(c.DOCS, antes)

    # -- completas --
    def vuelve(self, num):
        """Un artículo que ya no regía vuelve a tener texto."""
        self.parte(num)['derogado'] = False

    def todo(self, num, r, k, termina=None, cual=0):
        """El artículo se sustituye completo."""
        cual += re.match(r'["“\s]*' + rotulo(num) + _VERBO, r[k][0][1]) is not None  # la orden lleva el mismo número que el artículo
        pagina, t = r.saca(k, r'(?m)^["“\s]*' + rotulo(num), termina, cual)
        self.poner(num, r.clave, pagina, self._rotula(num, t))
        self.vuelve(num)

    @staticmethod
    def _rotula(num, t):
        t, veces = re.subn('^' + rotulo(num), lambda _: f'Art. {num}.- ', t, count=1)
        if veces != 1:
            raise ValueError(f'{num}: no empieza con su rótulo: {t[:60]}')
        return t

    def nuevo(self, tras, num, r, k, termina=None, ubicacion=None, cual=0):
        """Artículo nuevo después de otro."""
        pagina, t = r.saca(k, r'(?m)^["“\s]*' + rotulo(num), termina, cual)
        self._nueva(num, f'Art. {num}', self._rotula(num, t), r.clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def nuevos(self, tras, nums, r, k, termina=None, ubicacion=None):
        for i, num in enumerate(nums):
            self.nuevo(tras, num, r, k, r'(?m)^["“\s]*' + rotulo(nums[i + 1]) if i + 1 < len(nums) else termina, ubicacion)
            tras = num

    def disp(self, clase, nombre, clave, pagina, texto, tras=None):
        """Disposición nueva o texto nuevo de una que ya existe."""
        etiqueta = f'Disposición {clase} {nombre}'
        if any(p['etiqueta'] == etiqueta for p in self.partes):
            self.poner(etiqueta, clave, pagina, texto)
            return self.vuelve(etiqueta)
        grupo = [p for p in self.partes if p['etiqueta'].startswith(f'Disposición {clase} ')]
        return self._nueva('', etiqueta, texto, clave, pagina, grupo[-1]['ubicacion'] if grupo else f'Disposiciones {clase}s', tras or (grupo[-1]['etiqueta'] if grupo else None))

    # -- en parte --
    def pasa(self, num, i, r, k, empieza=None, termina=None, modo='cambia', cuantos=1, cual=0, cierre=''):
        """Un inciso (por su orden o por cómo empieza) cambia por el pasaje, o el pasaje entra después."""
        pagina, t = r.saca(k, empieza, termina, cual)
        self.lineas(num, r.clave, pagina, i, t if t.endswith(cierre) else t + cierre, modo, cuantos)

    def frase(self, num, r, k, viejo, nuevo, veces=1):
        """Cambia palabras exactas; la página es la de la orden."""
        self.cambiar(num, r.clave, r[k][0][0], viejo, nuevo, veces)

    def titulo(self, viejo, nuevo):
        """El nombre de un título, capítulo o sección cambia en todos sus artículos."""
        n = 0
        for p in self.partes:
            if viejo in p['ubicacion']:
                p['ubicacion'], n = p['ubicacion'].replace(viejo, nuevo), n + 1
        if not n:
            raise ValueError(f'No hay artículos en «{viejo}»')

    def en_todas(self, clave, pagina, orden, cambios, menos=()):
        """Cambio general de nombres en todo lo que rige ese día."""
        exige(clave, pagina, orden)
        tocadas = []
        for p in self.partes:
            k, viejo = p['num'] or p['etiqueta'], p['versiones'][-1]['texto']
            if p['derogado'] or k in menos:
                continue
            nuevo = viejo
            for a, b in cambios:
                nuevo = re.sub(a, b, nuevo)
            if nuevo != viejo:
                self.poner(k, clave, pagina, nuevo, True)
                tocadas.append(k)
        return tocadas

    def quita(self, nums, clave, pagina, por):
        for num in nums:
            p = self.parte(num)
            self.deroga(num, clave, pagina, f"{'Art. ' + num if p['num'] else p['etiqueta']}.- Derogado por {por}.")


def exige(clave, pagina, orden):
    """La orden que se aplica debe estar en esa página de la publicación."""
    junto = re.sub(r'\s+', ' ', re.sub(r'(?<=[a-záéíóúñ])-\s*\n\s*(?=[a-záéíóúñ])|(?<=[a-z]f[il]) (?=[a-z])', '', '\n'.join(x for n, x in renglones(clave) if n == pagina)))
    if not re.search(l._flexible(orden), junto):
        raise ValueError(f'{clave}: en la página {pagina} no está la orden «{orden[:70]}»')


# ---------- las reformas de esta ley ----------

COOTAD, S10, SP, L11, COIP, COMF = 'ro2010-303-S', 'ro2010-294-S', 'ro2010-294-2S', 'ro2011-415-S', 'ro2014-180-S', '332-2S'
L14, COGEP, VIAL, COESCOP = 'ro2014-407-2S', 'ro2015-506-S', 'ro2017-998-S', 'ro2017-19-S'
REACT, FOMENTO, L21 = '150-2S', '309-S', 'ro2021-512-5S'
CICLO, EFICIENCIA, ENERGIA, TURISMO, DL477, S94 = 'ro2023-309-S', 'ro2023-461-S', 'ro2024-475-2S', '525-S', 'ro2024-700-5S', 'ro2025-8-EC'
L25, INTEG, L73, S52, CONTRA, CIBER, L26 = 'ro2025-38-5S', '68-3S', 'ro2025-73-3S', '96-EC', '140-4S', 'ro2026-290-5S', 'ro2026-380-7S'
MIOS = {
    'ro2010-294-S': ('2010-10-06', 'Sentencia de la Corte Constitucional sobre los artículos 167 y 168, Suplemento del R.O. 294', c.CORTE + 'NWQ5ZGNhZDMtNzhjMy00OTBhLTk0MjQtZTcyMTFmMzJiOGRiLnBkZiJ9'),

    'ro2010-294-2S': ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', c.CORTE + 'NmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),

    'ro2014-180-S': ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', c.CORTE + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),

    'ro2017-19-S': ('2017-06-21', 'Código de las Entidades de Seguridad Ciudadana, Suplemento del R.O. 19', c.CORTE + 'NjY4ZTBhYzYtZTg2MS00M2U1LTk0NmYtNzViY2M1MmVhY2Q2LnBkZiJ9'),

    'ro2015-506-S': ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', c.CORTE + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),

    COOTAD: ('2010-10-19', 'Código Orgánico de Organización Territorial, Suplemento del R.O. 303', c.CORTE + 'ZGI3OWJjNDUtNTMyZC00NmVlLWFjYjItMWZmZDViYTcyYWViLnBkZiJ9'),
    L11: ('2011-03-29', 'Ley reformatoria a la LOTTTSV, Suplemento del R.O. 415', c.CORTE + 'NGYxYzEzYzUtMTllNC00MzEwLThmNjctOGYzZTBhYzJlNWNlLnBkZiJ9'),
    L14: ('2014-12-31', 'Ley reformatoria a la LOTTTSV, Segundo Suplemento del R.O. 407', c.CORTE + 'ZjYzODUyOGMtNDE2ZC00Yzk2LTkyMGItNGMxNzkxOTYyMDgxLnBkZiJ9'),
    'ro2021-512-5S': ('2021-08-10', 'Ley reformatoria a la LOTTTSV, Quinto Suplemento del R.O. 512', c.CORTE + 'MjAzM2FiNjMtNTIzNC00NGY4LThjNDEtZTAzYzZjMzRlMzhjLnBkZiJ9'),
'ro2023-309-S': ('2023-05-12', 'Ley reformatoria al COOTAD, Suplemento del R.O. 309', c.CORTE + 'MGJmMWM2MmMtNTViMy00NDA0LTk2ZWYtMjBmNDRmODA1MDU4LnBkZiJ9'),
    'ro2023-461-S': ('2023-12-20', 'Ley de Eficiencia Económica y Generación de Empleo, Suplemento del R.O. 461', c.CORTE + 'MmZiYzQ0ODYtOWUwNS00YjJkLWI0MzQtYWJjMGM5NjkyY2RhLnBkZiJ9'),
    'ro2024-475-2S': ('2024-01-11', 'Ley de Competitividad Energética, Segundo Suplemento del R.O. 475', c.CORTE + 'MmRiYzlmMTAtZTAyZi00NWY1LWIwMjQtODY5Y2U3YWI3MjNlLnBkZiJ9'),
    'ro2025-73-3S': ('2025-07-03', 'Ley reformatoria a la LOTTTSV, Tercer Suplemento del R.O. 73', c.CORTE + 'ODZhMDYwOTAtZmIwYy00Y2EzLWEzMjEtMGY1ZTAxMDEzYTAzLnBkZiJ9'),
    'ro2024-700-5S': ('2024-12-10', 'Decreto-Ley 477, Quinto Suplemento del R.O. 700', c.CORTE + 'MDBmOWM3MWEtZTgwNS00MzU1LTg1NzAtYzBiMmRkMDY1ZGRmLnBkZiJ9'),
    'ro2025-8-EC': ('2025-03-27', 'Sentencia 94-24-IN/25, Edición Constitucional del R.O. 8', c.CORTE + 'ZGM0YzMyMTAtYWVlMS00MTcxLTgzNjUtNTA3MzhjNTQyOGM3LnBkZiJ9'),
    'ro2026-290-5S': ('2026-05-22', 'Ley de Ciberseguridad, Quinto Suplemento del R.O. 290', c.CORTE + 'YTU2YzBiOTQtNzU3ZC00YzQ3LTk2NTItMTJiNjFkZGZiMDQzLnBkZiJ9'),
    'ro2026-380-7S': ('2026-09-30', 'Ley reformatoria a la LOTTTSV, Séptimo Suplemento del R.O. 380', c.CORTE + 'NzExODE4Y2QtMmFlNy00NWE0LWIyZDMtNWU4ZTUwYjlhNTMxLnBkZiJ9'),
    'ro2025-38-5S': ('2025-05-14', 'Ley reformatoria a la LOTTTSV, Quinto Suplemento del R.O. 38', c.CORTE + 'NjIzMmRkZjMtYjkxOC00MTgwLTk1M2UtMTZlZGU0OWQ1MmQxLnBkZiJ9'),
    VIAL: ('2017-05-05', 'Ley del Sistema Nacional de Infraestructura Vial, Suplemento del R.O. 998', c.CORTE + 'YmNhYzczZjAtNWMwZC00ODQ1LWFlYWItODE0NjQ1NTdjY2JkLnBkZiJ9'),
}
c.DOCS.update(MIOS)  # si otra ley ya registró la publicación, aquí se conserva el nombre de MIOS


def disposiciones(n, clase, r, k, empieza=None):
    """Todas las disposiciones que agrega una orden, cada una con su página."""
    hallada, partes = empieza is None, []
    for p, x in r[k][1:]:
        hallada = hallada or bool(re.match(empieza, x))
        m = re.match(r'["“]?\s*((?:D[EÉ]CIM|VIG[EÉ]SIM|TRIG[EÉ]SIM|CUADRAG[EÉ]SIM|QUINCUAG[EÉ]SIM|SEXAG[EÉ]SIM|SEPTUAG[EÉ]SIM|OCTOG[EÉ]SIM)[AO]? ?[A-ZÉ]*)\s?[.:,]?\s?[-–—. ]*[-–—]', x, re.I) if hallada else None
        if m:
            partes.append((ordinal(m[1]), p, [x]))
        elif partes:
            partes[-1][2].append(x)
    for nombre, p, lineas in partes:
        n.disp(clase, nombre, r.clave, p, sin_comillas(unir(lineas)))
    return [x[0] for x in partes]


def _hasta_2011(n):
    n.retocar('97', r'INFRACCIONES PUNTOS .*$', """INFRACCIONES | PUNTOS
Contravenciones leves de primera clase | 1,5
Contravenciones leves de segunda clase | 3
Contravenciones leves de tercera clase | 4,5
Contravenciones graves de primera clase | 6
Contravenciones graves de segunda clase | 7,5
Contravenciones graves de tercera clase | 9
Contravención muy grave | 10
Delitos | 11 - 30""")
    exige(S10, 75, 'Se declara la inconstitucionalidad total por el fondo del inciso tercero del artículo 168')
    n.cambiar('167', S10, 75, ' y la del juicio', '')
    n.lineas('168', S10, 75, 2, '')
    exige(COOTAD, 113, 'y) Los artículos 20 numeral 13, 44, 45, Disposiciones General Décimo Cuarta y Disposición Transitoria Décimo Cuarta de la Ley Orgánica de Tránsito')
    n.lineas('20', COOTAD, 113, '13. ', '')
    n.quita(['44', '45', 'Disposición general Décima Cuarta', 'Disposición transitoria Décima Cuarta'], COOTAD, 113, 'el Código Orgánico de Organización Territorial, Autonomía y Descentralización')

    r = Reforma(L11, 2, 23)
    k = r.clave
    n.todo('5', r, 1)
    n.frase('8', r, 2, 'emergencia', 'excepción')
    n.todo('10', r, 3)
    n.todo('13', r, 4)
    n.frase('14', r, 5, 'Transporte Terrestre y Tránsito; y', 'Transporte Terrestre, Tránsito y Seguridad Vial; y')
    for num, o in (('15', 6), ('16', 7), ('17', 8), ('18', 9), ('20', 10), ('23', 12), ('24', 13), ('29', 15), ('30', 16), ('48', 20), ('65', 30), ('66', 31), ('67', 32), ('73', 35), ('75', 36), ('92', 43), ('96', 46), ('98', 47), ('100', 48), ('103', 50), ('104', 51)):
        n.todo(num, r, o)
    n.frase('22', r, 11, 'cumplir la Constitución,', 'cumplir la Constitución, convenios internacionales,')
    ley = 'la Ley reformatoria de 2011'
    n.quita(['26'], k, 4, ley)
    n.quita([str(i) for i in range(31, 44)], k, 6, ley)
    n.nuevos('30', ['30.1', '30.2', '30.3'], r, 18, ubicacion=n.parte('37')['ubicacion'].split(' · CAP')[0] + ' · CAPITULO III DEL CONTROL DEL TRANSPORTE TERRESTRE, TRÁNSITO Y SEGURIDAD VIAL')
    n.nuevos('30.3', ['30.4', '30.5'], r, 19, ubicacion=n.parte('37')['ubicacion'].split(' · CAP')[0] + ' · CAPITULO IV DE LAS COMPETENCIAS DE LOS GOBIERNOS AUTÓNOMOS DESCENTRALIZADOS REGIONALES, MUNICIPALES Y METROPOLITANOS')
    x = n.texto('51').split('\n')
    n.poner('51', k, 8, '\n'.join([x[0], x[1], 'b) Comercial;', 'c) Por cuenta propia; y,', 'd) Particular.']), True)
    n.frase('54', r, 22, 'las mujeres,', 'las mujeres, hombres, adultos mayores')
    n.frase('57', r, 23, 'taxis, carga liviana', 'taxis, tricimotos, carga pesada, carga liviana')
    n.pasa('57', -1, r, 23, '"El servicio de taxis', modo='despues')
    n.pasa('58', -1, r, 24, '"Los vehículos que realicen', modo='despues')
    n.nuevo('58', '58.1', r, 25)
    n.frase('60', r, 26, 'un contrato de operación', 'un contrato o permiso de operación')
    n.frase('61', r, 27, 'gobiernos seccionales', 'gobiernos Autónomos Descentralizados')
    n.frase('61', r, 27, 'Comisión Nacional o Comisiones Provinciales', 'Agencia Nacional de Regulación y Control de Transporte Terrestre, Tránsito y Seguridad Vial o por el organismo competente')
    n.frase('62', r, 28, 'los municipios en coordinación con las respectivas Comisiones Provinciales,', 'los Gobiernos Autónomos Descentralizados')
    n.frase('63', r, 29, 'Los organismos seccionales', 'Los Gobiernos Autónomos Descentralizados')
    n.nuevo('67', '67.1', r, 33)
    n.frase('70', r, 34, 'de personas o bienes', 'de personas, animales o bienes')
    n.frase('79', r, 37, 'económico - estratégico', 'económico y estratégico')
    n.frase('80', r, 38, 'o vendan vehículos,', 'o vendan vehículos, partes o piezas,')
    n.frase('80', r, 38, 'Comisiones Provinciales y demás organismos de transporte terrestre, tránsito y seguridad vial', 'o los Gobiernos Autónomos Descentralizados Municipales, Metropolitanos y Regionales, en el ámbito de sus competencias')
    n.frase('81', r, 39, 'Comisión Provincial del Transporte Terrestre, Tránsito y Seguridad Vial', 'los Gobiernos Autónomos Descentralizados Regionales, Municipales y Metropolitanos, en el ámbito de sus competencias')
    n.frase('82', r, 40, 'capacidades especiales', 'discapacidad')
    n.frase('87', r, 41, 'ciclistas', 'ciclistas, motociclistas')
    n.frase('90', r, 42, 'maquinaria agrícola,', 'maquinaria agrícola o equipo caminero,')
    n.frase('90', r, 42, 'dieciséis años,', 'dieciséis años, que deberán estar acompañados por una persona mayor de edad, que posea licencia de conducir,')
    pagina, t = r.saca(44, '“El certificado o los títulos')  # los literales y el inciso final vienen también en el texto nuevo
    n.poner('93', k, pagina, f'Art. 93.- {t}')
    n.frase('94', r, 45, 'capacidades especiales', 'discapacidades')
    n.nuevo('101', '101.1', r, 49)

    # Delitos y contravenciones: rigieron hasta el Código Orgánico Integral Penal.
    n.frase('109', r, 52, 'del Ministerio Público', 'Fiscalía General del Estado')
    n.todo('115', r, 53)
    n.frase('122', r, 54, 'la tercera y la quinta parte', 'la mitad y cuarta parte')
    n.pasa('122', -1, r, 54, 'La rebaja penitenciaria', modo='despues')
    n.todo('124', r, 55)
    n.frase('126', r, 56, ' a motor', '', 2)
    n.pasa('126', -1, r, 56, '“En el caso del transporte', modo='despues')
    n.nuevo('126', '126.1', r, 57)
    n.pasa('127', -1, r, 58, '"En el caso de que', modo='despues')
    n.pasa('128', -1, r, 59, '"De verificarse', 'Art...Innumerado', modo='despues')
    n.pasa('129', -1, r, 59, '“La misma multa')
    n.todo('130', r, 60)
    n.frase('131', r, 61, 'que exceda de quince días y sea menor a treinta días, y', 'que sea menor de treinta días, y')
    n.frase('131', r, 61, 'superior a cuatro', 'superior a seis')
    n.frase('131', r, 61, '12 puntos', '9 puntos')
    n.pasa('131', -1, r, 61, '"Cuando se tratare', modo='despues')
    n.todo('132', r, 62, r'Art\.\.\. Innumerado')
    n.nuevos('135', ['135.1', '135.2'], r, 62)
    n.frase('137', r, 63, '127, 128, 129 y 130', '126, 127, 128 y 129')
    for num, o in (('139', 64), ('140', 65), ('141', 66), ('142', 67), ('143', 68), ('144', 69), ('145', 70)):
        n.todo(num, r, o)
    n.nuevos('145', ['145.1', '145.2', '145.3', '145.4'], r, 71)
    n.frase('147', r, 72, 'la Ley Orgánica de la Función Judicial', 'el Código Orgánico de la Función Judicial')
    n.pasa('147', -1, r, 72, '"Para la ejecución', modo='despues')
    n.pasa('151', 1, r, 73, '“En el caso de que')
    n.todo('155', r, 74)
    n.frase('156', r, 75, 'caución,', 'caución o indemnizaciones de daños y perjuicios,')
    n.todo('157', r, 76)
    n.frase('158', r, 77, 'Si el imputado no compareciere ante', 'Si el procesado no comparece personalmente ante')
    n.pasa('160', -1, r, 78, '"Cuando del proceso', modo='despues')
    n.todo('161', r, 79)
    n.pasa('163', -1, r, 80, '“Las instituciones públicas', modo='despues')
    pagina, t = r.saca(81, '"Los agentes de tránsito', 'En el segundo inciso')
    n.lineas('165', k, pagina, 0, f'Art. 165.- {t}')
    n.frase('165', r, 81, 'la destitución inmediata del agente que tomó procedimiento y del Fiscal', 'la baja inmediata del agente que tomó procedimiento y la destitución del Fiscal')
    n.frase('165', r, 81, ' o su poseedor', '')
    n.nuevo('165', '165.1', r, 82)
    n.todo('166', r, 83)
    # La palabra «juicio», después de la que se mandó agregar «en la que», ya no estaba: la quitó la Corte en 2010.
    n.frase('167', r, 84, 'En todo tipo de audiencia', 'En toda audiencia')
    n.frase('167', r, 84, 'salvo la audiencia donde', 'salvo la audiencia de formulación de cargos donde')
    n.frase('167', r, 84, 'antecedente escrito,', 'antecedente escrito única y exclusivamente para las audiencias de formulación de cargos,')
    n.pasa('168', -1, r, 85, '“Si al tiempo de convocarse')
    n.frase('170', r, 86, 'menor a 90 días', 'de hasta a 90 días')
    n.frase('176', r, 87, 'Corte Suprema de Justicia', 'Corte Nacional de Justicia')
    n.todo('178', r, 88)
    n.nuevo('178', '178.1', r, 89)
    n.frase('179', r, 90, 'en el Reglamento. El original', 'en el Reglamento, en caso de impugnación de la contravención, el impugnante presentará la copia de la boleta de citación ante el Juez o la autoridad competente. El original')
    n.pasa('179', 1, r, 90, '"Los registros electrónicos', modo='despues')
    n.frase('181', r, 91, 'personas con capacidades especiales', 'personas con discapacidades')
    n.frase('182', r, 92, 'psicotrópicas. A igual', 'psicotrópicas. La negativa de los conductores a realizarse los exámenes que se señalen en esta Ley y su Reglamento, será considerada como presunción de estar en el máximo grado de intoxicación. A igual')
    n.frase('185', r, 93, 'Gobiernos Seccionales', 'Gobiernos Autónomos Descentralizados')
    n.frase('188', r, 94, 'Educación Superior autorizados', 'Educación Superior, Universidades y Escuelas Politécnicas autorizados')
    n.frase('188', r, 94, 'operadores de maquinaria agrícola.', 'operadores de maquinaria agrícola y, a FEDESOMEC para el caso del equipo caminero.')
    n.pasa('189', -1, r, 95, '"Las Escuelas de Conducción', modo='despues')
    n.nuevo('192', '192.1', r, 96)
    n.frase('199', r, 97, 'disposiciones que al efecto', 'disposiciones que para al efecto')
    n.pasa('199', 'd) ', r, 97, r'(?m)^d\) Cruzar', r'(?m)^f\) Abst')
    n.pasa('199', 'f) ', r, 97, r'(?m)^f\) Abst')
    n.frase('200', r, 98, 'Las personas con movilidad reducida', 'Las personas con discapacidad, movilidad reducida y grupos vulnerables')
    n.frase('202', r, 99, 'capacidades especiales', 'discapacidad')
    n.pasa('223', -1, r, 100, '“El FONSAT', modo='despues', cierre='.')
    n.todo('227', r, 101)
    n.pasa('228', -1, r, 102, '“El FONSAT contará', modo='despues', cierre='.')
    n.pasa('229', -1, r, 103, '“La Superintendencia', modo='despues', cierre='.')
    n.quita(['232', '233'], k, 19, ley)
    nums = ['234', '235', '236', '237', '238', '239']
    for i, num in enumerate(nums):
        n.todo(num, r, 106, r'(?m)^Art\. ' + nums[i + 1] if i < 5 else None)

    g, t = 'Disposición general ', 'Disposición transitoria '
    n.frase(g + 'Segunda', r, 107, 'órganos competentes', 'Gobiernos Autónomos Descentralizados')
    n.frase(g + 'Sexta', r, 108, 'Las licencias', 'Los permisos')
    n.pasa(g + 'Octava', -1, r, 109, '"En el plazo de noventa', modo='despues')
    n.quita([g + 'Décima'], k, 21, ley)
    n.frase(g + 'Décima Segunda', r, 111, 'municipios', 'Gobiernos Autónomos Descentralizados Municipales')
    n.disp('general', 'Vigésima', k, *r.saca(112, r'"VIGÉSIMA\.-'))
    disposiciones(n, 'general', r, 113)
    n.frase(t + 'Séptima', r, 114, 'en el plazo máximo de dos años', 'hasta el 31 de Diciembre del 2011')
    n.frase(t + 'Octava', r, 115, 'disposiciones de la presente Ley', 'disposiciones de la Constitución de la República del Ecuador, Código Orgánico de Organización Territorial y Descentralización')
    pagina, x = r.saca(116, '"Se garantiza')
    n.disp('transitoria', 'Décima', k, pagina, f'DÉCIMA.- {x}')
    pagina, x = r.saca(117, '"A partir')
    n.disp('transitoria', 'Décima Primera', k, pagina, f'DÉCIMAPRIMERA.- {x}')
    n.frase(t + 'Décima Segunda', r, 118, 'maquinaria agrícola', 'maquinaria agrícola y equipo caminero', n.texto(t + 'Décima Segunda').count('maquinaria agrícola'))
    n.frase(t + 'Décima Tercera', r, 119, 'de cinco años contados a partir de la promulgación de la presente Ley', 'máximo hasta el 31 de diciembre de 2013')
    for o, nombre in ((120, 'Décima Cuarta'), (121, 'Décima Sexta'), (122, 'Décima Séptima')):
        n.disp('transitoria', nombre, k, *r.saca(o, r'["“]D[EÉ]CIMA ?(?:CUARTA|SEXTA|S[EÉ]PTIMA)\.-'))
    disposiciones(n, 'transitoria', r, 123)


def _hasta_2018(n):
    # Código Orgánico Integral Penal: rige desde el 10 de agosto de 2014 (disposición final, página 144).
    exige(COIP, 143, 'Deróguense del Título III denominado “De las Infracciones de Tránsito” constante en el Libro Tercero de la Ley Orgánica de Transporte Terrestre')
    penal = [p['num'] for p in n.partes if p['num'] and re.search(r'TITULO III DE LAS INFRACCIONES DE TRANSITO · CAPITULO (?:I|II|III|IV|V) ', p['ubicacion'])]
    codigo = 'el Código Orgánico Integral Penal'
    n.quita([*penal, '149'], COIP, 143, codigo)
    n.quita(['150', '151', '152', *map(str, range(153, 160)), '160', '161', '162', *map(str, range(167, 179)), '178.1', '180'], COIP, 144, codigo)
    r = Reforma(COIP, 126, 127, marca=r'{n}\. ?', textos=[(p, x) for p, x in renglones(COIP) if p in (126, 127)][next(i for i, (p, x) in enumerate(y for y in renglones(COIP) if y[0] in (126, 127)) if x.startswith('NOVENA')):], ultima=6, fin='DÉCIMA: En la Ley')
    n.todo('97', r, 1)
    n.todo('147', r, 2)
    n.todo('165.1', r, 3)
    n.disp('general', 'Vigésima Primera', COIP, *r.saca(4, '“VIGESIMAPRIMERA'))
    n.disp('general', 'Vigésima Séptima', COIP, *r.saca(5, '“VIGESIMASEPTIMA'))
    n.disp('transitoria', 'Vigésima Segunda', COIP, *r.saca(6, '“VIGESIMASEGUNDA'))
    n.en_todas(COIP, 121, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico nacional en lo que diga:', [
        (r'\bCódigo Penal, Código de Procedimiento Penal\b', 'Código Orgánico Integral Penal'), (r'\bCódigo Penal\b', 'Código Orgánico Integral Penal'), (r'\bCódigo de Procedimiento Penal\b', 'Código Orgánico Integral Penal'),
        (r'\bimputado\b', 'procesado'), (r'\bImputado\b', 'Procesado'), (r'\bimputados\b', 'procesados'), (r'\bofendido\b', 'víctima'), (r'\bofendidos\b', 'víctimas')])
    n.en_todas(COMF, 83, '1. Sustituir “Superintendencia de Bancos y Seguros” y', [(r'\bSuperintendencia de Bancos y Seguros\b', 'Superintendencia de Bancos')])

    r = Reforma(L14, 2, 8, ultima=33, fin='DISPOSICIONES GENERALES')
    k = r.clave
    n.frase('2', r, 1, 'desconcentración y descentralización.', 'desconcentración y descentralización interculturalidad e inclusión a personas con discapacidad.')
    for num, o in (('4', 2), ('5', 3), ('18', 4), ('28', 6), ('64', 15), ('74', 16), ('75', 17), ('77', 18), ('83', 20), ('85', 21), ('86', 23), ('93', 25), ('188', 27), ('194', 28), ('205', 30)):
        n.todo(num, r, o)
    n.frase('20', r, 5, '\n22. Las demás', '\n23. Las demás')
    n.frase('20', r, 5, '\n21. Aprobar', '\n22. Aprobar')
    n.pasa('20', '20. ', r, 5, '“21\\. Regular', modo='despues')
    n.frase('29', r, 7, '\n29. Las demás', '\n31. Las demás')
    n.pasa('29', '28. ', r, 7, '“28\\. Autorizar')
    n.pasa('30.2', -1, r, 8, '“De conformidad', modo='despues')
    n.lineas('30.5', k, r[9][0][0], 'i) ', '')
    n.pasa('30.5', 'c) ', r, 9, r'“c\) Plan', r'“p\) Emitir')
    n.pasa('30.5', 'p) ', r, 9, r'“p\) Emitir', r'(?m)^q\) Impl')
    n.pasa('30.5', 'q) ', r, 9, r'(?m)^q\) Impl')
    n.frase('47', r, 10, 'de personas o', 'de personas animales o')
    n.frase('52', r, 10, 'de personas y', 'de personas animales y')
    n.pasa('56', 0, r, 11, '“Art. 56')
    n.pasa('57', 1, r, 12, '“Dentro de esta')
    n.pasa('58', 1, r, 13, '“Por lo tanto')
    n.frase('63', r, 14, 'estaciones de trolebús, metrovía y similares', 'estaciones de bus o similares')
    n.pasa('82', '4. ', r, 19, r'“4\. Las operadoras')
    donde = n.parte('85')['ubicacion'].split(' · CAP')[0] + ' · DE LA CONTRATACIÓN DE SERVICIOS DE TRANSPORTE TERRESTRE'
    _innumerados(n, r, 22, '85', donde, ' después del 85')
    n.pasa('88', 'd) ', r, 24, r'“d\) La formación')
    n.pasa('98', 1, r, 26, '“El conductor que no haya', modo='despues')
    n.frase('204', r, 29, 'estaciones de trolebús, metrovía y similares', 'estaciones de bus o similares')
    n.quita([str(i) for i in range(215, 230)], k, 7, 'la Ley reformatoria de 2014, que creó el Sistema Público para Pago de Accidentes de Tránsito')
    _innumerados(n, r, 31, '214', 'LIBRO QUINTO DEL ASEGURAMIENTO · TITULO I SISTEMA PÚBLICO PARA PAGO DE ACCIDENTES DE TRÁNSITO', ' del Libro Quinto, Título I (después del 214)')
    n.disp('general', 'Quinta', k, *r.saca(32, '“Quinta'))
    n.disp('general', 'Décima Novena', k, *r.saca(33, '“Décima Novena'))
    n.en_todas(L14, 8, 'Sustitúyase en el texto íntegro de la Ley Orgánica de Transporte Terrestre, Tránsito y Seguridad Vial, las denominaciones', [
        (r'\bComisión Nacional (?:de|del) Transporte Terrestre,? Tránsito y Seguridad Vial\b', ANT), (r'\bCNTTTSV\b', ANT), (r'\bAgencia de Regulación y Control del Transporte Terrestre, Tránsito y Seguridad Vial\b', ANT)])

    # Código Orgánico General de Procesos: rige desde el 22 de mayo de 2016.
    n.en_todas(COGEP, 62, 'PRIMERA.- En todas las disposiciones legales o reglamentarias vigentes, sustitúyase en lo que diga:', [(r'\bCódigo de Procedimiento Civil\b', 'Código Orgánico General de Procesos')])
    pagina, t = pasaje(VIAL, '“25. Declarar de utilidad', 'DISPOSICIÓN DEROGATORIA', 10)
    n.lineas('29', VIAL, pagina, '25. ', t.replace('exp ropiación', 'expropiación'))
    # Código de las Entidades de Seguridad Ciudadana: rige desde el 18 de diciembre de 2017 (disposición final, página 64).
    pagina, t = pasaje(COESCOP, '"Artículo 166.-', 'DISPOSICIÓN REFORMATORIA OCTAVA', 62)
    n.poner('166', COESCOP, pagina, n._rotula('166', t))
    k = REACT
    pagina, t = pasaje(k, r'Art\. \(\.\.\.\) Las cooperativas', r'2\. Agréguense', 58)
    n._nueva('', 'Art. innumerado después del 86', t.replace('Art. (...) ', 'Art. (...).- ', 1), k, pagina, 'LIBRO SEGUNDO DEL TRANSPORTE TERRESTRE AUTOMOTOR · TÍTULO VII DEL SISTEMA DE PAGO ELECTRÓNICO', '86')
    n.disp('transitoria', 'Vigésima Sexta', k, *pasaje(k, '“Vigésima sexta', 'Vigésima séptima', 58, 59))
    n.disp('transitoria', 'Vigésima Séptima', k, *pasaje(k, 'Vigésima séptima', r'Artículo 14\.', 59))
    pagina, t = pasaje(FOMENTO, '“Se exonera el pago de multas y recargos', 'SECCIÓN DÉCIMO OCTAVA', 25)
    n.lineas('Art. innumerado tercero del Libro Quinto, Título I (después del 214)', FOMENTO, pagina, -1, t, 'despues')


ANT = 'Agencia Nacional de Regulación y Control del Transporte Terrestre, Tránsito y Seguridad Vial'
_TURNO = ('primero', 'segundo', 'tercero', 'cuarto', 'quinto', 'sexto', 'séptimo')


def _innumerados(n, r, k, tras, donde, nombre):
    """Los artículos sin número que agrega una orden."""
    partes = []
    for p, x in r[k]:
        if re.match(r'“?Art\.? ?\(…\)', x):
            partes.append((p, [x]))
        elif partes:
            partes[-1][1].append(x)
    for i, (p, lineas) in enumerate(partes):
        etiqueta = f'Art. innumerado {_TURNO[i]}{nombre}'
        t = re.sub(r'^Art\.? ?\(…\)\.?-+ *', 'Art. (...).- ', sin_comillas(unir(lineas)))
        n._nueva('', etiqueta, t, r.clave, p, donde, tras)
        tras = etiqueta


def pasaje(clave, empieza, termina, desde, hasta=None):
    """(página, texto) entre dos marcas de una publicación que no se divide en órdenes."""
    r = Reforma.__new__(Reforma)
    r.clave, r.ordenes = clave, {1: [(n, x) for n, x in renglones(clave) if desde <= n <= (hasta or desde)]}
    halladas = sum(1 for _ in re.finditer(empieza.replace(' ', r'\s+'), '\n'.join(x for _, x in r.ordenes[1])))
    if halladas != 1:
        raise ValueError(f'{clave}: «{empieza}» aparece {halladas} veces')
    return r.saca(1, empieza, termina)


def _de_2021(n):
    r = Reforma(L21, 10, 147, ultima=171)
    k = r.clave
    for num, o in (('2', 1), ('4', 3), ('5', 5), ('9', 6), ('13', 7), ('15', 8), ('16', 10), ('17', 12), ('18', 13), ('19', 14), ('20', 15), ('22', 16), ('23', 17), ('24', 18), ('25', 19), ('27', 20), ('28', 23), ('29', 24), ('30', 25),
                   ('30.1', 26), ('30.2', 28), ('30.4', 30), ('30.5', 31), ('47', 32), ('48', 33), ('49', 35), ('53', 38), ('54', 39), ('56', 40), ('57', 42), ('58', 43), ('59', 44), ('61', 45), ('65', 48), ('68', 50), ('69', 51), ('70', 52),
                   ('71', 53), ('72', 54), ('73', 55), ('74', 57), ('75', 58), ('76', 59), ('77', 61), ('78', 65), ('79', 66), ('80', 70), ('81', 71), ('82', 72), ('83', 75), ('84', 77), ('85', 79), ('86', 82), ('88', 84), ('90', 85),
                   ('92', 86), ('93', 87), ('94', 88), ('95', 89), ('96', 90), ('97', 92), ('98', 93), ('99', 95), ('100', 96), ('101', 97), ('102', 99), ('103', 100), ('104', 101), ('105', 102), ('147', 103), ('163', 105), ('165', 106),
                   ('165.1', 107), ('166', 108), ('179', 109), ('181', 111), ('182', 112), ('185', 113), ('186', 114), ('187', 115), ('188', 116), ('189', 118), ('190', 119), ('191', 120), ('193', 121), ('194', 122), ('196', 123), ('197', 126),
                   ('198', 127), ('199', 128), ('202', 129), ('204', 131), ('206', 135), ('207', 137), ('208', 138), ('209', 139), ('210', 140), ('211', 142), ('214', 143), ('234', 147), ('235', 148), ('237', 150), ('238', 151), ('239', 152), ('240', 153)):
        n.todo(num, r, o)
    n.todo('62', r, 46, r'(?m)^Art\. 62\.a')
    donde = lambda num: n.parte(num)['ubicacion']
    n.titulo('CAPITULO II DE LA COMISION NACIONAL DEL TRANSPORTE TERRESTRE, TRANSITO Y SEGURIDAD VIAL', f'CAPÍTULO II DE LA {ANT.upper()}')
    n.titulo('SECCION 1 DEL DIRECTORIO DE LA COMISION NACIONAL DEL TRANSPORTE TERRESTRE, TRANSITO Y SEGURIDAD VIAL', f'SECCIÓN I DEL DIRECTORIO DE LA {ANT.upper()}')
    n.titulo('SECCION 4 DEL DIRECTOR EJECUTIVO DE LA COMISION NACIONAL DEL TRANSPORTE TERRESTRE, TRANSITO Y SEGURIDAD VIAL', f'SECCIÓN IV DEL DIRECTOR EJECUTIVO DE LA {ANT.upper()}')
    n.titulo('SECCION I DE LAS OPERADORAS DEL TRANSPORTE TERRESTRE', 'SECCIÓN I DE LAS OPERADORAS DEL TRANSPORTE TERRESTRE Y COMPAÑÍAS DE RENTA O ALQUILER DE VEHÍCULOS')
    n.titulo('SECCION 2 DE LA APLICACION DE LAS SANCIONES', 'SECCIÓN II DE LA APLICACIÓN DE LAS SANCIONES ADMINISTRATIVAS')
    n.titulo('TITULO VI DE LA HOMOLOGACION DE LOS MEDIOS DE TRANSPORTE', 'TÍTULO VI DE LA HOMOLOGACIÓN DE LOS MEDIOS, EQUIPOS Y DISPOSITIVOS DE TRANSPORTE')
    n.titulo('SECCION 3 DE LOS CICLISTAS Y SUS DERECHOS', 'SECCIÓN III DE LOS BICIUSUARIOS Y SUS DERECHOS')
    n.titulo('CAPITULO IV DEL AMBIENTE', 'CAPÍTULO IV DE LA MOVILIDAD SOSTENIBLE Y EL AMBIENTE')
    for tras, nums, o in (('3', ['3.a'], 2), ('4', ['4.a'], 4), ('27', ['27.a'], 21), ('30.1', ['30.1.a'], 27), ('30.3', ['30.3.a'], 29), ('48', ['48.a'], 34), ('49', ['49.a'], 36), ('56', ['56.a'], 41), ('62', ['62.a'], 46), ('65', ['65.a'], 49),
                          ('73', ['73.a'], 56), ('79', ['79.a'], 67), ('79.a', ['79.1'], 68), ('79.1', ['79.2'], 69), ('83', ['83.a'], 76), ('84', ['84.a'], 78), ('85', ['85.a', '85.b'], 80), ('96', ['96.a'], 91), ('98', ['98.a', '98.b', '98.c'], 94),
                          ('101', ['101.a'], 98), ('147', ['147.a'], 104), ('179', ['179.a', '179.b'], 110), ('188', ['188.a'], 117), ('196', ['196.a'], 124), ('196.a', ['196.b'], 125), ('204', ['204.a'], 132), ('206', ['206.a'], 136), ('235', ['235.a'], 149)):
        n.nuevos(tras, nums, r, o)
    capitulo = donde('49') + ' · CAPÍTULO I DE LAS INFRACCIONES Y SANCIONES ADMINISTRATIVAS A LAS OPERADORAS AUTORIZADAS PARA LA TRANSPORTACIÓN DE MERCANCÍAS, SUSTANCIAS Y MATERIALES PELIGROSOS'
    n.nuevos('49.a', [f'49.a.{i}' for i in range(1, 6)], r, 37, ubicacion=capitulo)
    n.nuevos('64', ['64.a', '64.b'], r, 47, ubicacion=donde('64').split(' · CAP')[0] + ' · CAPÍTULO III DEL SISTEMA NACIONAL UNIFICADO DE PEAJES AUTOMÁTICOS')
    regimen = donde('77').split(' · SECC')[0]
    n.nuevo('77', '77.a', r, 62, ubicacion=regimen + ' · SECCIÓN II DE LAS COMPAÑÍAS DE ALQUILER Y RENTA DE VEHÍCULOS')
    n.nuevos('77.a', ['77.b', '77.c', '77.d'], r, 63, ubicacion=regimen + ' · SECCIÓN III DE LAS INFRACCIONES Y SANCIONES ADMINISTRATIVAS PARA LAS COMPAÑÍAS DE ALQUILER Y RENTA DE VEHÍCULOS')
    n.nuevos('77.d', ['77.e', '77.f'], r, 64, ubicacion=regimen + ' · SECCIÓN IV DE LA APLICACIÓN DE LAS SANCIONES ADMINISTRATIVAS PARA LAS COMPAÑÍAS DE RENTA O ALQUILER DE VEHÍCULOS')
    n.nuevo('82', '82.1', r, 73)
    n.nuevos('Art. innumerado después del 86', ['86.a', '86.b', '86.c', '86.d', '86.e'], r, 83)
    n.nuevos('204.a', ['204.b', '204.c', '204.d', '204.e'], r, 134, ubicacion=donde('204').split(' · SECC')[0] + ' · SECCIÓN IV DE LOS CONDUCTORES DE BICIMOTOS, MOTOCICLETAS, MOTONETAS, TRICAR, CUADRIMOTOS, Y SIMILARES')
    ambiente = donde('214').split(' · SECC')[0]
    n.nuevos('214', [f'214.{x}' for x in 'abcdef'], r, 144, ubicacion=ambiente + ' · SECCIÓN III DE LA PROMOCIÓN DEL USO DE VEHÍCULOS DE CERO EMISIONES')
    n.nuevos('214.f', [f'214.{x}' for x in 'ghijklmnopqrstuvwxy'], r, 145, ubicacion=ambiente + ' · SECCIÓN IV DE LA MOVILIDAD ACTIVA')
    primero = n.parte('Art. innumerado primero del Libro Quinto, Título I (después del 214)')  # desde aquí tiene número
    primero.update(num='214.z', etiqueta='Art. 214.z')
    n.todo('214.z', r, 146)
    n.nuevos('240', ['240.a', '240.b'], r, 154, ubicacion='LIBRO VII DE LA DIRECCIÓN NACIONAL DE CONTROL DEL TRÁNSITO Y SEGURIDAD VIAL DE LA POLICÍA NACIONAL')
    n.titulo('LIBRO SEXTO DE LA COMISION DE TRANSITO DEL GUAYAS', 'LIBRO SEXTO DE LA COMISIÓN DE TRÁNSITO DEL ECUADOR')

    for nombre, o, empieza in (('Segunda', 155, r'SEGUNDA\.-'), ('Cuarta', 156, r'CUARTA\.-'), ('Quinta', 157, 'QUINTA'), ('Sexta', 158, r'(?m)^SEXTA'), ('Novena', 159, r'(?m)^NOVENA'), ('Décima Tercera', 160, r'(?m)^DÉCIMA TERCERA'),
                               ('Décima Octava', 161, r'(?m)^DÉCIMA OCTAVA'), ('Vigésima', 162, r'(?m)^VIGÉSIMA'), ('Vigésima Primera', 163, r'(?m)^VIGÉSIMA PRIMERA'), ('Vigésima Tercera', 164, r'(?m)^VIGÉSIMA TERCERA'), ('Vigésima Quinta', 165, r'(?m)^VIGÉSIMA QUINTA')):
        n.disp('general', nombre, k, *r.saca(o, empieza))
    generales = disposiciones(n, 'general', r, 166)
    n.disp('transitoria', 'Décima Tercera', k, *r.saca(167, r'DÉCIMA TERCERA\.-'))
    n.disp('transitoria', 'Vigésima Séptima', k, *r.saca(168, '(?m)^VIGÉSIMA SÉPTIMA'))
    transitorias = disposiciones(n, 'transitoria', r, 169)
    if len(generales) != 40 or len(transitorias) != 57:
        raise ValueError(f'512-5S: {len(generales)} disposiciones generales y {len(transitorias)} transitorias')
    for p in n.partes:  # disposición general vigésima octava
        t = p['versiones'][-1]['texto']
        nuevo = re.sub(r'Comisiones Provinciales (?:de|del) Transporte Terrestre, Tránsito y Seguridad Vial', 'Direcciones Provinciales del Transporte Terrestre, Tránsito y Seguridad Vial', t)
        if not p['derogado'] and nuevo != t and p['etiqueta'] != 'Disposición general Vigésima Octava':
            n.poner(p['num'] or p['etiqueta'], k, 122, nuevo, True)
    exige(k, 121, 'VIGÉSIMAOCTAVA.- En todo el texto de la ley sustitúyase: "Comisiones')
    n.quita(['10', 'Art. innumerado tercero después del 85', '63', '67.1', '192', '230', '231', '236', *(f'Disposición general {x}' for x in ('Octava', 'Décima Primera', 'Décima Sexta', 'Vigésima Cuarta'))], k, 146, 'la Ley reformatoria de 2021')


def _de_2023_a_2025(n):
    k = CICLO
    pagina, t = pasaje(k, '“Art. 204.- Los ciclistas', r'SEGUNDA\.- Sustitúyase', 39, 40)
    n.poner('204', k, pagina, n._rotula('204', t))
    pagina, t = pasaje(k, '“Art. 204A.- Deberes', 'DISPOSICIONES GENERALES', 40, 41)
    n.poner('204.a', k, pagina, 'Art. 204.a.- ' + sin_comillas(re.sub('^Art. 204A.- ', '', t)))
    k = EFICIENCIA  # páginas 146 y 147, disposiciones derogatorias quinta y sexta
    exige(k, 146, 'QUINTA.- Deróguese la última oración del inciso tercero del artículo 77a.')
    n.cambiar('77.a', k, 146, ' Solo podrán destinarse al transporte particular y por ningún motivo podrán realizar servicio de transporte público o comercial.', '')
    exige(k, 147, 'SEXTA.- Deróguese el numeral uno del artículo 77d.')
    n.lineas('77.d', k, 147, '1) ', '')
    n.disp('transitoria', 'Septuagésima Primera', ENERGIA, *pasaje(ENERGIA, '“Septuagésima Primera', 'DISPOSICIONES TRANSITORIAS', 26))

    k = TURISMO
    pagina, t = pasaje(k, r'“Art. 58\.- Transporte', r'Artículo 25\.', 19, 20)
    n.poner('58', k, pagina, n._rotula('58', t))
    pagina, t = pasaje(k, '“Los vehículos que sean alquilados', r'Artículo 26\.', 20)
    n.lineas('77.a', k, pagina, 2, t)
    pagina, t = pasaje(k, '“Todo transporte público deberá contar', None, 20)
    n.lineas('79.1', k, pagina, 1, t)

    # Decreto-Ley 477: la Corte lo suspendió diez días después y lo anuló con efectos retroactivos; no se arma como versión.
    exige(DL477, 23, 'Refórmase en la Ley Orgánica de Transporte Terrestre, Tránsito y Seguridad Vial')
    exige(S94, 91, '2. Declarar la inconstitucionalidad por la forma con efectos retroactivos de la')
    for num, que in (('30.4', 'cambió el cuarto inciso de este artículo'), ('30.3.a', 'agregó un literal e) a este artículo'), ('179.b', 'cambió el segundo inciso de este artículo')):
        n.anotar(num, S94, 91, f'El Decreto-Ley 477 (Quinto Suplemento del R.O. 700, 10/12/2024, páginas 23 y 24) {que}. La Corte Constitucional lo suspendió el 20/12/2024 y, en la Sentencia 94-24-IN/25, lo declaró inconstitucional con efectos retroactivos: ese texto no se incluye.')

    k = L25
    pagina, t = pasaje(k, r'Artículo 58\.- Transporte', 'DISPOSICIONES REFORMATORIAS', 8, 10)
    n.poner('58', k, pagina, n._rotula('58', t))

    # Ley de Integridad Pública y su inconstitucionalidad, con efectos hacia el futuro desde el 3 de octubre de 2025.
    k = INTEG
    antes = {num: n.texto(num) for num in ('30.3.a', '64.b')}
    pagina, t = pasaje(k, r'e\) Con la finalidad de salvaguardar los recursos públicos, y evitar', r'2\. Añádase el siguiente inciso', 143, 144)
    n.lineas('30.3.a', k, pagina, -1, t, 'despues')
    pagina, t = pasaje(k, 'Si en el país se encuentra reconocido un conflicto armado interno, el Presidente', r'Décima tercera\.-', 144)
    n.lineas('64.b', k, pagina, -1, t, 'despues')
    pagina, t = pasaje(L73, r'Artículo 96\.- Requisitos', 'DISPOSICIÓN TRANSITORIA', 18, 19)
    n.poner('96', L73, pagina, n._rotula('96', t))
    exige(S52, 179, '2. Declarar la inconstitucionalidad por la forma de la Ley Orgánica de Integridad Pública')
    for num, t in antes.items():
        n.poner(num, S52, 179, t, True)
    # La orden dice «en el artículo 30.3», «después del d)»: el único que tiene ese literal es el 30.3.a.
    pagina, t = pasaje(CONTRA, r'“e\) Con la finalidad de salvaguardar', r'SÉPTIMA\.-', 108)
    n.lineas('30.3.a', CONTRA, pagina, -1, t, 'despues')


def _de_2026(n):
    pagina, t = pasaje(CIBER, '"Si el país se encuentra en grave conmoción', r'2\. Añádase', 58)
    n.lineas('64.b', CIBER, pagina, -1, t, 'despues')
    n.disp('transitoria', 'Octogésima Quinta', CIBER, *pasaje(CIBER, '“Octogésima Quinta', 'A LA LEY ORGÁNICA DE TELECOMUNICACIONES', 58))

    r = Reforma(L26, 12, 108, ultima=78, fin='DISPOSICIONES GENERALES')
    k = r.clave
    for num, o in (('18', 3), ('27', 4), ('27.a', 5), ('30.1.a', 8), ('30.2', 10), ('30.4', 12), ('57', 20), ('58', 22), ('61', 23), ('62', 24), ('64.a', 25), ('64.b', 26), ('65', 28), ('72', 29), ('74', 32), ('75', 33), ('86', 37), ('86.a', 38),
                   ('92', 41), ('94', 43), ('98', 45), ('101', 46), ('101.a', 47), ('102', 49), ('181', 52), ('188.a', 55), ('196.a', 58), ('196.b', 59), ('198', 61), ('204.b', 63), ('206', 65), ('214.z', 66), ('234', 68), ('240.a', 69)):
        n.todo(num, r, o)
    n.pasa('4.a', -1, r, 1, '"Para el efecto', modo='despues')
    n.frase('13', r, 2, 'órganos desconcentrados; y,\n', 'órganos desconcentrados;\n')
    n.pasa('13', -1, r, 2, r'"e\) El ente', modo='despues')
    n.pasa('28', '3. ', r, 6, r'"?3\. ', r'(?m)^"?5\. ')
    n.pasa('28', '4. ', r, 6, r'(?m)^"?5\. ', modo='despues')
    n.pasa('28', -1, r, 7, '"La o el director')
    n.nuevos('30.1.a', ['30.1.b', '30.1.c'], r, 9)
    x = n.texto('30.3.a').split('\n')
    n.poner('30.3.a', k, r[11][0][0], '\n'.join(y for y in x if not y.startswith('e) ')), True)
    n.pasa('30.3.a', 'd) ', r, 11, r'"d\) Todo')
    n.pasa('30.5', 'h) ', r, 13, r'"h\) Regular')
    n.pasa('47', 1, r, 14, '"La Agencia')
    n.nuevo('47', '47.a', r, 15)
    n.pasa('48', 1, r, 16, '"Se establecerá')
    n.pasa('49.a.2', '4) ', r, 17, r'"4\) Operar')
    n.pasa('53', 3, r, 18, '"La internación')
    n.pasa('54', 'e) ', r, 19, r'"e\) Tarifas')
    n.nuevo('57', '57.1', r, 21)
    n.nuevos('64.b', [f'64.{x}' for x in 'cdefghij'], r, 27, ubicacion=n.parte('64.b')['ubicacion'].split(' · CAP')[0] + ' · CAPÍTULO IV')
    n.nuevo('72', '72.1', r, 30)
    n.pasa('73', -1, r, 31, '"En la modalidad', modo='despues')
    n.pasa('79.1', 1, r, 34, '"Las modalidades')
    x = n.texto('82').split('\n')
    x[-2], x[-1] = re.sub(r'; y,$', ';', x[-2]), re.sub(r'\.$', '; y,', x[-1])
    n.poner('82', k, r[35][0][0], '\n'.join([*x, r.saca(35, r'"16\. Operar')[1]]), True)
    n.pasa('83', 1, r, 36, '"Cuando se presuma')
    n.nuevo('86.e', '86.f', r, 39)
    n.frase('88', r, 40, 'movilidad activa; y,\nl) ', 'movilidad activa;\nl) ')
    n.pasa('88', 'l) ', r, 40, r'"l\) Controlar')
    n.pasa('93', -1, r, 42, '"Como requisito', modo='despues')
    n.pasa('96', -1, r, 44, '"Para la obtención', modo='despues')
    n.nuevo('101.a', '101.b', r, 48)
    n.pasa('179', -1, r, 50, '"En ningún caso', modo='despues')
    n.pasa('179.b', 3, r, 51, '"En ningún caso')
    n.nuevo('181', '181.1', r, 53)
    n.pasa('185', 'd) ', r, 54, r'"d\) Formar')
    n.pasa('193', -1, r, 56, '"En ejercicio', modo='despues')
    n.frase('194', r, 57, 'Seguridad Vial; y,\n17) ', 'Seguridad Vial;\n17) ')
    n.pasa('194', '17) Iniciar', r, 57, r'"18\) No mantener', r'(?m)^c\) Sustitúyase', modo='despues')
    n.pasa('194', -1, r, 57, '"En caso de reincidencia')
    n.nuevo('196.b', '196.c', r, 60)
    n.frase('204', r, 62, 'ciclo paseos ciudadanos; y,\n', 'ciclo paseos ciudadanos;\n')
    n.pasa('204', 'g) ', r, 62, r'"g\) A ser')
    n.frase('205', r, 64, 'disposiciones de seguridad expedidas', 'disposiciones de seguridad y emisiones expedidas')
    n.nuevo('214.z', '214.z.1', r, 67)
    for nombre, o in (('Segunda', 70), ('Trigésima Cuarta', 72), ('Cuadragésima Octava', 73), ('Quincuagésima Novena', 74), ('Sexagésima Tercera', 75), ('Sexagésima Séptima', 76), ('Sexagésima Octava', 77)):
        n.disp('general', nombre, k, *r.saca(o, rf'"{nombre}\.'))
    n.frase('Disposición general Séptima', r, 71, 'priorizando la prevención', 'priorizando la disminución de índices de siniestralidad, prevención')
    n.disp('transitoria', 'Octogésima', k, *r.saca(78, r'"Octogésima\.'))
    exige(k, 108, 'PRIMERA. - Deróguese el artículo 86.b de la Ley Orgánica de Transporte Terrestre')
    n.quita(['86.b', *(f'Disposición general {x}' for x in ('Trigésima Tercera', 'Trigésima Quinta', 'Quincuagésima Tercera')), *(f'Disposición transitoria {x}' for x in ('Décima Cuarta', 'Décima Novena', 'Trigésima Quinta'))], k, 108, 'la Ley reformatoria de 2026')
    exige(k, 89, 'toda referencia al "Plan Nacional de Movilidad y Logística del Transporte y Seguridad Vial" se entenderá sustituida por "Plan Nacional de Seguridad Vial"')
    for p in n.partes:
        if not p['derogado'] and 'Plan Nacional de Movilidad y Logística' in p['versiones'][-1]['texto']:
            n.anotar(p['num'] or p['etiqueta'], k, 89, 'La Ley reformatoria de 2026 dispuso que toda referencia al «Plan Nacional de Movilidad y Logística del Transporte y Seguridad Vial» se entienda hecha al «Plan Nacional de Seguridad Vial».')


class Transporte(LeyRO):
    MIOS, DESDE = MIOS, {COIP: '2014-08-10', COESCOP: '2017-12-18', COGEP: '2016-05-22'}


def lotttsv():
    n = Transporte('LOTTTSV', NOMBRE, O, original())
    if 'Derógase el literal e) del artículo 139' not in ' '.join(c.hojas('ro2009-503')[4]):
        raise ValueError('La ley derogatoria de 2009 no está en la página 5')
    n.inciso('139', 'ro2009-503', 5, 'e) El conductor de transporte público de servicio colectivo', '')
    _hasta_2011(n)
    _hasta_2018(n)
    _de_2021(n)
    _de_2023_a_2025(n)
    _de_2026(n)
    return n
