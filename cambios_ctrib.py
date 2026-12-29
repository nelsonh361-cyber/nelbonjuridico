"""Código Orgánico Tributario, antes Código Tributario (codificación 2005-009, Suplemento del R.O. 38, 14/06/2005), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió en `fuentes/transcripcion-CLAVE-ctrib.txt`.
La Ley Reformatoria para la Equidad Tributaria salió en el Tercer Suplemento del R.O. 242, que el Registro Oficial no tiene en línea. Se usa el
ejemplar firmado que publicó la propia Asamblea Constituyente, conservado por web.archive.org: las páginas que se citan son las de ese ejemplar.
"""
import re

import consolidar as c
from cambios_coescop import parrafos
from cambios_losncp import Ley

NOMBRE = 'Código Orgánico Tributario'
O, F70, F126, EQ = 'ro2005-38-S', 'ro2005-70', 'ro2005-126', 'ro2007-242-3S'
I08, JUD, EMP, L09, LDL = 'ro2008-392-2S', 'ro2009-544-S', '48-S', 'ro2009-94-S', 'ro2012-797-2S'
SP, COPCI, COIP, COMF, INC14, COGEP = 'ro2010-294-2S', 'ro2010-351-S', 'ro2014-180-S', '332-2S', 'ro2014-405-S', 'ro2015-506-S'
EQF, SOL, COA, REA, FOM, TRAM = 'ro2016-744-S', 'ro2016-759-S', '31-2S', '150-2S', '309-S', 'ro2018-353-2S'
SIMP, S47, S8, DES, N09, DL742, EFI, N12 = 'ro2019-111-S', 'ro2021-162-EC', 'ro2022-13-EC', 'ro2021-587-3S', 'ro2023-372', 'ro2023-335-S', 'ro2023-461-S', 'ro2024-610'
N08, INTEG, TRAN, S52, REF, D10 = 'ro2025-61-2S', '68-3S', 'ro2025-112-3S', '96-EC', 'ro2026-392-9S', 'ro2009-10'
_V = c.CORTE
c.DOCS.update({
    O: ('2005-06-14', 'Codificación 2005-009, Suplemento del R.O. 38', _V + 'MzQxOTdmMDEtOGM0YS00Y2QyLTgyNjMtMGUwZTQ2YjZiZTM0LnBkZiJ9'),
    F70: ('2005-07-28', 'Fe de erratas, R.O. 70', _V + 'YzA5ZWQyNzktZTg4OS00ZjdmLThiYjEtNzFjYmVhZGU1MTNhLnBkZiJ9'),
    F126: ('2005-10-17', 'Fe de erratas, R.O. 126', _V + 'ODZlMTUwZjItNTgzNS00Yjc5LWEzMDktZjYxZTNiYTMxZTQ2LnBkZiJ9'),
    EQ: ('2007-12-29', 'Ley Reformatoria para la Equidad Tributaria, Tercer Suplemento del R.O. 242 (ejemplar firmado de la Asamblea Constituyente)',
         'https://web.archive.org/web/20090306041157/http://www.asambleaconstituyente.gov.ec:80/documentos/ley_equidad_tributaria_final.pdf'),
    I08: ('2008-07-30', 'Ley reformatoria e interpretativa a la Ley de Régimen Tributario Interno y al Código Tributario, Segundo Suplemento del R.O. 392', _V + 'OWUyZTczZGItNzYxZS00OWRkLWI1NzYtZTVkNGY0NjI0MzgwLnBkZiJ9'),
    JUD: ('2009-03-09', 'Suplemento del R.O. 544', 'https://www.wipo.int/wipolex/es/legislation/details/11438'),
    L09: ('2009-12-23', 'Ley reformatoria a la Ley de Régimen Tributario Interno y a la Ley para la Equidad Tributaria, Suplemento del R.O. 94', _V + 'NzJhODBmZmQtYjY5NS00MjA1LWI1OGYtOWYwYTIyNmNlMmUzLnBkZiJ9'),
    D10: ('2009-08-24', 'Decreto Ejecutivo 10, R.O. 10', _V + 'MTVlMWZhNTAtNDY4YS00YzQ0LWEyYTktMzQ4OWM1MDFmZmQ0LnBkZiJ9'),
    SP: ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', _V + 'NmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),
    COPCI: ('2010-12-29', 'Código Orgánico de la Producción, Suplemento del R.O. 351', _V + 'ODk5N2JjYTAtOTQ3MC00NWNlLWFjYjktZTZhN2RmNDRkMzRiLnBkZiJ9'),
    LDL: ('2012-09-26', 'Ley para la Defensa de los Derechos Laborales, Segundo Suplemento del R.O. 797', _V + 'YTEzMjRiNDYtOTBjNy00NjBlLTg5OTItOTIxMGVmOGI1MzI3LnBkZiJ9'),
    COIP: ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', _V + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    INC14: ('2014-12-29', 'Ley de Incentivos a la Producción y Prevención del Fraude Fiscal, Suplemento del R.O. 405', _V + 'OGRmZjFhODMtMDI4ZS00OThiLTg0OGUtYWZlNTkyMmNjY2Q5LnBkZiJ9'),
    COGEP: ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', _V + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    EQF: ('2016-04-29', 'Ley para el Equilibrio de las Finanzas Públicas, Suplemento del R.O. 744', _V + 'NGJmY2U4NDUtM2U4My00MDVjLWJiNmEtNjNjMzg4NWM3NDFlLnBkZiJ9'),
    SOL: ('2016-05-20', 'Ley de Solidaridad por el Terremoto, Suplemento del R.O. 759', _V + 'NTU1NzliYzQtNmFiNS00YmJkLTk1YWYtODJkY2I2ZjkzMzE5LnBkZiJ9'),
    TRAM: ('2018-10-23', 'Ley para la Optimización y Eficiencia de Trámites Administrativos, Segundo Suplemento del R.O. 353', _V + 'MTczOTI0N2UtNWY2Yi00ZGYyLTk0NTAtNWQ5MThhZTk1NGY4LnBkZiJ9'),
    SIMP: ('2019-12-31', 'Ley de Simplificación y Progresividad Tributaria, Suplemento del R.O. 111', _V + 'M2I1YWQ3ZTAtNWVjMC00OWViLTkxZWYtNWU2NTdkZGZiNWI1LnBkZiJ9'),
    S47: ('2021-04-23', 'Sentencia 47-15-IN/21, Edición Constitucional del R.O. 162', _V + 'YzM2OTUwOTItNzM4MC00YWZkLThlZDYtMTRlODZjZDgxYmQ2LnBkZiJ9'),
    DES: ('2021-11-29', 'Ley para el Desarrollo Económico y Sostenibilidad Fiscal, Tercer Suplemento del R.O. 587', _V + 'M2E4YTNiNTktNzQ0My00ZmU0LWFlMmMtOWZjNjljODI1MDhkLnBkZiJ9'),
    S8: ('2022-03-10', 'Sentencia 8-19-CN/22, Edición Constitucional del R.O. 13', _V + 'MDExYTNmMGItMzU0Zi00NTUzLWE5MzgtNGM1MjRmYWJiYTc4LnBkZiJ9'),
    DL742: ('2023-06-20', 'Decreto Ley para el Fortalecimiento de la Economía Familiar, Suplemento del R.O. 335', _V + 'YTIwMjE1YjMtYmY4OS00MDQ4LWE5MDQtNTE5MGYyYWY5MDkwLnBkZiJ9'),
    EFI: ('2023-12-20', 'Ley de Eficiencia Económica y Generación de Empleo, Suplemento del R.O. 461', _V + 'MmZiYzQ0ODYtOWUwNS00YjJkLWI0MzQtYWJjMGM5NjkyY2RhLnBkZiJ9'),
    N09: ('2023-08-10', 'Resolución 09-2023 de la Corte Nacional de Justicia, R.O. 372', _V + 'ZTE1ZDVmZTItNzA1OC00NjA2LWI2NjAtZTYzNDBkNmUwZjMxLnBkZiJ9'),
    N12: ('2024-07-29', 'Resolución 12-2024 de la Corte Nacional de Justicia, R.O. 610', _V + 'MjhmODEzNzAtYTkyZC00NTQ4LTk5MTAtOGE0MWY3MWE5ZTA0LnBkZiJ9'),
    N08: ('2025-06-17', 'Resolución 08-2025 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 61', _V + 'YzU4Mzg2MTItZTZhYy00ZTY0LWI1OGQtNzBjZGRkYWVkN2NhLnBkZiJ9'),
    TRAN: ('2025-08-28', 'Ley Orgánica de Transparencia Social, Tercer Suplemento del R.O. 112', _V + 'M2U4ZDA4ODQtMThkMC00MjBiLWE1M2ItYjE5MDNmMDM1OTllLnBkZiJ9'),
    REF: ('2026-10-19', 'Ley reformatoria del Código Tributario, Noveno Suplemento del R.O. 392', _V + 'NzI2MjZkZTUtZTIzMi00MmQ3LWI4ZGYtMzM5NDlkMjk3YWRmLnBkZiJ9'),
})
# Rigen después de publicarse, según su disposición final (Equidad: final Primera, el día siguiente).
for _k, _dia in ((EQ, '2007-12-30'), (COIP, '2014-08-10'), (COGEP, '2016-05-22'), (COA, '2018-07-07')):
    if c.RIGE.setdefault(_k, _dia) != _dia:
        raise ValueError(f'{_k}: otro programa le puso otra fecha de vigencia ({c.RIGE[_k]})')


# ---------- leer ----------

# De qué páginas se lee cada publicación y cómo: altura del encabezado, y una sola columna desde 2020.
_VIEJO, _DOS, _UNA = dict(tope=66), dict(tope=86), dict(medio=None, tope=75, piso=812, salto=2.05)
PAGINAS = {O: (2, 42, _VIEJO), F70: (40, 40, _VIEJO), F126: (40, 40, _VIEJO), I08: (7, 9, _VIEJO), EMP: (23, 25, _VIEJO), L09: (1, 9, _VIEJO), LDL: (6, 6, _DOS), COIP: (121, 144, _DOS), COMF: (83, 90, _DOS),
           INC14: (4, 15, _DOS), COGEP: (62, 71, _DOS), EQF: (10, 12, _DOS), SOL: (7, 11, _DOS), COA: (45, 51, _DOS), FOM: (26, 32, _DOS), TRAM: (23, 23, _DOS), SIMP: (22, 27, _DOS), S8: (52, 52, dict(medio=None, tope=75, piso=790, salto=1.6)), INTEG: (146, 147, _UNA), TRAN: (57, 58, _UNA),
           SP: (35, 35, _VIEJO), COPCI: (43, 43, _VIEJO)}
_LEIDAS = {}


def leida(clave, sufijo='-ctrib', paginas=None):
    """[(página, párrafo)]: de su transcripción si la publicación es una imagen; si no, del PDF."""
    if (clave, sufijo) not in _LEIDAS:
        archivo = next((a for a in (c.FUENTES / f'transcripcion-{clave}{sufijo}.txt', c.FUENTES / f'transcripcion-{clave}.txt') if a.is_file()), None)
        if archivo:
            sale, pagina = [], 0
            for x in archivo.read_text('utf8').split('\n'):
                if m := re.fullmatch(r'\[\[p(\d+)\]\]', x.strip()):
                    pagina = int(m[1])
                elif x.strip():
                    sale.append((pagina, x.strip()))
        else:
            desde, hasta, modo = (paginas or PAGINAS)[clave]
            sale = parrafos(clave, desde, hasta, **modo)
        _LEIDAS[clave, sufijo] = sale
    return _LEIDAS[clave, sufijo]


def limpia(t):
    """Sin las comillas que abren y cierran el texto que manda la orden."""
    t = re.sub(r'^["“”\'\s]+', '', t.strip())
    t = re.sub(r'\s+“$', '', t)
    if t.count('”') > t.count('“') or t.count('"') % 2 or re.search(r'[^”"]*”$', t) and '“' not in t:
        t = re.sub(r'\s*([.;,]?)\s*[”"]\s*([.;,]*)\s*$', lambda m: m[1] or m[2][:1], t)
    return t.strip()


def toma(clave, empieza, termina=None, sufijo='-ctrib', paginas=None):
    """(página, texto) desde `empieza` (incluido) hasta `termina` (sin incluirlo). `empieza` debe estar una sola vez; si no, se da con su orden: (orden, empieza)."""
    orden, empieza = empieza if isinstance(empieza, tuple) else (None, empieza)
    junto, inicio = '', []
    for n, x in leida(clave, sufijo, paginas):
        inicio.append((len(junto), n))
        junto += x + '\n'
    if junto.count(orden or empieza) != 1:
        raise ValueError(f'{clave}: «{(orden or empieza)[:80]}» aparece {junto.count(orden or empieza)} veces')
    a = junto.index(empieza, junto.index(orden) if orden else 0)
    b = junto.find(termina, a + len(empieza)) if termina else junto.index('\n', a)
    if b < 0:
        raise ValueError(f'{clave}: no se halló el final «{termina[:80]}»')
    return next(n for i, n in reversed(inicio) if i <= a), limpia(junto[a:b])


# ---------- el código ----------

_CABEZA = re.compile(r'(LIBRO|T[IÍií]TULO|T[ií]tulo|Cap[ií]tulo|CAP[IÍ]TULO|Secci[oó]n|Par[aá]grafo) (?:[IVXL]+|PRIMERO|SEGUNDO|TERCERO|CUARTO|QUINTO|Primero|Segundo|Tercero|Cuarto|Quinto|\d+[ao]?)\s?\.?$')
_NIVEL = {'LIBRO': 0, 'TITULO': 1, 'CAPITULO': 2, 'SECCION': 3, 'PARAGRAFO': 4}
_ROTULO = re.compile(r'^(?:Art[íi]culo|Art)\s?\.?\s*-?\s*(?:[Xx]{2,3}|\(\s*\.[. ]*\)|\(?…\)?|\d+(?:\.\d+)*(?: ?[A-Z](?=\.))?|[-–])?\s*\.?\s*[-–]*\s*')


def separa(lista, corte=r'Art\. (\d+)\s?\.\s?-'):
    """[(número, ubicación, página, texto)] de una codificación publicada con sus libros, títulos y capítulos."""
    from nucleo import lector
    arbol, espera, partes = {}, None, []
    for n, t in lista:
        m, art = _CABEZA.match(t), re.match(corte, t)
        if m:
            espera = _NIVEL[lector.sin_tildes(m[1]).upper()]
            arbol = {k: v for k, v in arbol.items() if k < espera} | {espera: t}
        elif art:
            partes.append([art[1], ' · '.join(arbol[k] for k in sorted(arbol)), n, [t]])
            espera = None
        elif espera is not None:
            arbol[espera] += f' {t}'
        elif partes:
            partes[-1][3].append(t)
    return [(a, b, n, '\n'.join(t)) for a, b, n, t in partes]


class Tributaria(Ley):
    """Ley tributaria: las órdenes se dan por el comienzo de cada inciso, y una versión puede regir desde un día propio."""

    def _arma(self, sigla, nombre, clave, partes):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes, self.dia = sigla, nombre, c.DOCS[clave][0], [clave], [], None
        for num, ubicacion, pagina, texto in partes:
            self._nueva(num, f'Art. {num}', texto, clave, pagina, ubicacion)

    def _version(self, clave, texto, pagina, manual):
        v = c.Norma._version(clave, texto, pagina, manual)
        if getattr(self, 'dia', None) and v['desde'] != self.dia:
            v.update(desde=self.dia, publicado=c.DOCS[clave][0])
        return v

    def poner(self, num, clave, pagina, texto, manual=False):
        """Dos órdenes de la misma publicación son una versión, salvo que rijan desde días distintos."""
        p = self.parte(num)
        v, nueva = p['versiones'][-1], self._version(clave, texto.strip(), pagina, manual)
        if v['fuente']['ro'] == clave and v['desde'] != nueva['desde']:
            p['versiones'].append(nueva)
        else:
            super().poner(num, clave, pagina, texto, manual)
        self.fecha = max(self.fecha, c.DOCS[clave][0])
        p['derogado'] = False

    # --- órdenes ---

    def pag(self, clave, orden):
        """La página donde está escrita la orden."""
        return toma(clave, orden, sufijo=self.SUFIJO, paginas=self.PAGINAS)[0]

    def toma(self, clave, empieza, termina=None):
        return toma(clave, empieza, termina, self.SUFIJO, self.PAGINAS)

    def todo(self, num, clave, empieza, termina=None, titulo=None):
        """El artículo se sustituye completo. `titulo`: el nombre que ya tenía, si la orden no lo repite."""
        pagina, t = self.toma(clave, empieza, termina)
        self.poner(num, clave, pagina, self.rotula(num, t, titulo))

    @staticmethod
    def rotula(num, t, titulo=None):
        return f'Art. {num}.- ' + (f'{titulo}.- ' if titulo else '') + _ROTULO.sub('', t, count=1)

    def nuevo(self, tras, num, clave, empieza, termina=None, ubicacion=None):
        pagina, t = self.toma(clave, empieza, termina)
        self._nueva(num, f'Art. {num}', self.rotula(num, t), clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def sin_num(self, tras, etiqueta, clave, empieza, termina=None, ubicacion=None):
        """Artículo innumerado: el Registro Oficial lo publica como «Art. (…)»."""
        pagina, t = self.toma(clave, empieza, termina)
        cuerpo = _ROTULO.sub('', t, count=1)
        self._nueva('', etiqueta, f'Art. (...).- {cuerpo}', clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)
        self.parte(etiqueta)['epigrafe'] = c._titulo(f'Art. 1.- {cuerpo}'.split('\n')[0])

    def cambia(self, num, clave, orden, viejo, nuevo, veces=1):
        """Unas palabras por otras; la orden tiene que estar escrita en la publicación."""
        self.cambiar(num, clave, self.pag(clave, orden), viejo, nuevo, veces)

    def pone(self, num, clave, donde, empieza, termina=None, modo='cambia', cuantos=1, antes='', cierre=''):
        """El inciso que empieza por `donde` (o en ese orden) cambia por el pasaje, o el pasaje entra antes o después."""
        pagina, t = self.toma(clave, empieza, termina)
        self.lineas(num, clave, pagina, donde, antes + t + cierre, modo, cuantos)

    def final(self, num, clave, empieza, termina=None):
        self.pone(num, clave, -1, empieza, termina, 'despues')

    def quita(self, num, clave, orden, donde, cuantos=1):
        self.lineas(num, clave, self.pag(clave, orden), donde, '', 'cambia', cuantos)

    def fuera(self, nums, clave, orden, verbo='Derogado', pagina=None):
        """Artículos derogados, suprimidos o eliminados."""
        pagina = pagina or self.pag(clave, orden)
        for num in nums:
            rotulo = f'Art. {num}.-' if num[0].isdigit() else 'Art. (...).-' if 'innumerado' in num else f'{num}.-'
            self.deroga(num, clave, pagina, f'{rotulo} {verbo} por: {c.DOCS[clave][1]}.')
            self.parte(num)['epigrafe'] = verbo

    def en_toda(self, clave, pagina, cambios):
        """Cambio general de nombre: «donde diga X, dirá Y». Devuelve los artículos tocados."""
        tocados = []
        for p in [p for p in self.partes if not p['derogado']]:
            viejo = nuevo = p['versiones'][-1]['texto']
            for a, b in cambios:
                nuevo = re.sub(a, b, nuevo)
            if nuevo != viejo:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)
                tocados.append(p['num'] or p['etiqueta'])
        return tocados

    def anotar(self, num, clave, pagina, texto):
        """Un aviso no es una reforma: no mueve la fecha de la última."""
        fecha, vistas = self.fecha, list(self.fuentes)
        c.Norma.anotar(self, num, clave, pagina, texto)
        self.fecha, self.fuentes = fecha, vistas if clave in vistas else [*vistas, clave]


INN = 'Art. innumerado (después del {}){}'
GENERALES = 'Disposiciones generales'


class Codigo(Tributaria):
    SUFIJO, PAGINAS = '-ctrib', PAGINAS

    def __init__(self):
        lista = [(n, t) for n, t in leida(O) if not re.match(r'En adelante cítese|Esta ley, sus reformas y derogatorias', t)]
        i = next(i for i, (_, t) in enumerate(lista) if t == 'LIBRO PRIMERO')
        f = next(i for i, (_, t) in enumerate(lista) if t == 'ARTICULOS FINALES')
        g = next(i for i, (_, t) in enumerate(lista) if t == 'DISPOSICION GENERAL UNICA')
        u = next(i for i, (_, t) in enumerate(lista) if t == 'DISPOSICION TRANSITORIA')
        z = next(i for i, (_, t) in enumerate(lista) if t == 'LA COMISION DE LEGISLACION Y CODIFICACION' and i > u)
        partes = separa(lista[i:f]) + [(a, 'Artículos finales', n, t) for a, _, n, t in separa(lista[f:g])]
        self._arma('CTRIB', NOMBRE, O, partes)
        if [p['num'] for p in self.partes] != [str(x) for x in range(1, 367)]:
            raise ValueError('CTRIB: falta o sobra algún artículo del 1 al 366')
        self._nueva('', 'Disposición general Primera', '\n'.join(t for _, t in lista[g + 1:u]), O, lista[g + 1][0], GENERALES)
        self.parte('Disposición general Primera')['epigrafe'] = 'Fondo de Estabilización Petrolera'
        self._nueva('', 'Disposición transitoria', '\n'.join(t for _, t in lista[u + 1:z]), O, lista[u + 1][0], 'Disposición transitoria')


def _fe_de_erratas(n):
    k = F70
    n.pone('104', k, 0, '"Art. 104.- Aceptación tácita.-')
    for num, orden, dias, veces in (('129', '- En el artículo 129, por:', 'treinta días', 1), ('130', '- En los artículos 130 y 131, por:', 'veinte días', 1), ('131', '- En los artículos 130 y 131, por:', 'veinte días', 1), ('163', '- En el artículo 163, por:', 'diez días', 1)):
        n.cambia(num, k, orden, 'ciento veinte días hábiles', dias, veces)
    n.todo('357', k, '"Art. 357.- Procesos por delitos', '\n4.- Suprímase')
    n.quita('Disposición transitoria', k, '4.- Suprímase el Art. 440', 'Art. 440.-')
    k, uno, dos = F126, '1.- Sustitúyase: en el número 3', '2.- Suprímase: el inciso tercero'
    n.cambia('132', k, uno, 'se expedirá en 120 días', 'se expedirá en 30 días')
    n.cambia('216', k, uno, 'veinte y cuatrocientos', 'veinte a cuatrocientos')
    n.cambia('330', k, uno, 'En el caso del artículo 346', 'Salvo el caso del artículo 346')
    n.quita('115', k, dos, 2)
    n.cambia('180', k, dos, 'la Dirección Nacional de Avalúos y Catastros o ', '')
    n.cambia('207', k, dos, ' o Corte Suprema de Justicia', '')
    n.quita('222', k, dos, '4.- ')
    n.quita('265', k, dos, 2)
    n.cambia('285', k, dos, 'la sala de sustanciación', 'la sala')
    n.fuera(['300', '347'], k, dos, 'Suprimido')
    n.cambia('345', k, dos, 'los artículos 15, 342', 'los artículos 342')
    n.quita('351', k, dos, '4. ')


def _equidad(n):
    k = EQ
    n.cambia('21', k, 'Art. 1.- En el primer inciso del Art. 21', 'equivalente al 1.1 veces de la tasa activa referencial', 'equivalente a 1.5 veces la tasa activa referencial')
    n.final('90', k, '"La obligación tributaria así determinada causará un recargo', '\nArt. 3.-')
    n.todo('91', k, '"Forma directa.- La determinación directa', '\nArt. 4.-')
    n.fuera(['102'], k, 'Art. 4.- Suprímase el Art. 102', 'Suprimido')
    n.pone('103', k, -1, 'La inobservancia de las leyes, reglamentos, jurisprudencia', '\nArt. 6.-')
    n.todo('131', k, 'Art. 131.- Determinación complementaria.-', '\nArt. 7.-')
    n.sin_num('233', INN.format(233, ''), k, '"Art. (...) Afianzamiento.-', '\nArt. 8.-')
    n.cambia('313', k, 'Art. 8.- En el Art. 313', 'produzca efectos en el país, por comportar de algún modo evasión tributaria parcial o total', 'produzca efectos en el país')
    n.todo('315', k, '"Art. 315.- Clases de infracciones', '\nArt. 10.-')
    n.cambia('316', k, 'Art. 10.- En el primer inciso del Art. 316', 'de dolo o culpa', 'de dolo')
    n.cambia('316', k, 'Art. 11.- En el inciso segundo del Art. 316', 'La defraudación, los actos', 'En los delitos, los actos')
    n.todo('318', k, '"Art. 318.- Circunstancias agravantes', '\nArt. 13.-')
    n.todo('319', k, '"Art. 319.- Circunstancias atenuantes', '\nArt. 14.-')
    n.todo('320', k, '"Art. 320.- Circunstancias eximentes', '\nArt. 15.-')
    n.todo('323', k, '"Art. 323.- Penas aplicables', '\nArt. 16.-')
    n.pone('324', k, 0, '"Las penas relativas a delitos se gradarán', '\nArt. 17.-', antes='Art. 324.- Gradación de las penas.- ')
    n.todo('325', k, '"Art. 325.- Concurrencia', '\nArt. 18.-')
    n.todo('327', k, '"Art. 327.- Cómplices', '\nArt. 19.-')
    n.fuera(['328'], k, 'Art. 19.- Elimínese el Art. 328', 'Eliminado')
    n.todo('329', k, '"Art. 329.- Cómputo', '\nArt. 21.-')
    marcas = ['"Art. (...).- Clausura del establecimiento.-', 'Art. (...) Suspensión de actividades.-', 'Art. (...) Decomiso.-', 'Art. (...) Incautación Definitiva:', 'Art. (...) Suspensión o Cancelación de inscripciones',
              'Art. (...) Suspensión en el desempeño', 'Art. (...) Destitución de cargos', 'Art. (...) Efectos de la suspensión', 'Art. 22.- Sustitúyase el Art. 330']
    tras = '329'
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.sin_num(tras, INN.format(329, f', {i}'), k, a, '\n' + b)
        tras = INN.format(329, f', {i}')
    n.parte(INN.format(329, ', 4'))['epigrafe'] = 'Incautación Definitiva'
    n.todo('330', k, '"Art. 330.- Penas de prisión', '\nArt. 23.-')
    n.sin_num('330', INN.format(330, ''), k, '"Art. (...) Penas de Reclusión Menor', '\nArt. 24.-')
    n.fuera([str(x) for x in range(331, 338)], k, 'Art. 24.- Elimínense los Arts. 331', 'Eliminado')
    orden = 'Art. 25.- Del Art. 338'
    n.cambia('338', k, orden, 'Por muerte del infractor;', 'Por muerte del infractor; y,')
    n.cambia('338', k, orden, 'Por prescripción; y,', 'Por prescripción.')
    n.quita('338', k, orden, '3. ')
    siguientes = {'339': 27, '340': 28, '341': 29, '342': 30, '343': 31, '344': 32, '345': 33, '346': 34, '349': 35, '351': 37, '352': 39, '358': 45, '359': 47, '362': 50, '363': 51, '364': 52}
    nombres = {'339': 'Muerte del infractor', '340': 'Prescripción de la acción', '341': 'Prescripción de las penas', '342': 'Concepto', '343': 'Defraudación agravada', '344': 'Casos de defraudación', '345': 'Sanciones por defraudación',
               '346': 'Penas especiales', '349': 'Sanciones por Contravenciones', '351': 'Concepto', '352': 'Cumplimiento', '358': 'Acción pública', '359': 'Forma de ejercicio'}
    for num, sig in siguientes.items():
        marca = f'"Art. {num}.- {nombres[num]}' if num in nombres else {'362': '"Art. 362- Competencia', '363': '"Art. 363.- Siempre que', '364': '"Art. 364.-Recursos'}[num]
        n.todo(num, k, marca, f'\nArt. {sig}.-')
    n.fuera(['350'], k, 'Art. 35.- Elimínese el Art. 350', 'Eliminado')
    n.sin_num('351', INN.format(351, ''), k, '"Art. (...) Sanciones por Faltas Reglamentarias', '\nArt. 38.-')
    n.fuera(['353'], k, 'Art. 39.- Elimínese el Art. 353', 'Eliminado')
    pagina, t = n.toma(k, '"El procedimiento se sujetará a las normas de este Código', '\nArt. 41.-')
    n.lineas('354', k, pagina, -1, f"{n.texto('354')} {t}")
    n.pone('355', k, 1, '"Las sanciones por contravenciones y faltas reglamentarias serán impuestas', '\nArt. 42.-')
    n.fuera(['356', '357'], k, 'Art. 42.- Elimínense los Arts. 356 y 357', 'Eliminado')
    n.pag(k, 'Art. 43.- Cámbiese la denominación del Capítulo II'), n.pag(k, 'Art. 48.- Cámbiese la denominación del Capítulo III')
    for nums, viejo, nuevo in ((range(358, 362), 'Capítulo II De la acción penal tributaria', 'Capítulo II De la acción y procedimiento en materia penal tributaria'),
                               (range(362, 365), 'Capítulo III Del procedimiento en materia de faltas reglamentarias', 'Capítulo III Procedimiento para sancionar contravenciones y faltas reglamentarias')):
        for x in nums:
            p = n.parte(str(x))
            if viejo not in p['ubicacion']:
                raise ValueError(f"CTRIB {x}: su capítulo es «{p['ubicacion']}»")
            p['ubicacion'] = p['ubicacion'].replace(viejo, nuevo).replace(' · Sección 1a. Normas generales', '')
    n.sin_num('358', INN.format(358, ''), k, '"Art. (...) Acción Popular', '\nArt. 46.-')
    n.fuera(['360', '361'], k, 'Art. 47.- Elimínense los Arts. 360 y 361', 'Eliminado')
    n.fuera(['365', '366'], k, 'Art. 52.- Elimínense los Arts. 365 y 366', 'Eliminado')
    n.cambia('Disposición general Primera', k, 'Art. 53.- A continuación del Art. 366', 'Art. 367.- ', 'PRIMERA.- ')
    n.fuera(['Disposición transitoria'], k, 'Art. 54.- Elimínese la Disposición Transitoria', 'Eliminada')


def _hasta_2015(n):
    k = I08
    n.cambia('344', k, 'a) En el numeral 13, sustitúyase', 'establecido en la norma para hacerlo; y,', 'establecido en la norma para hacerlo;')
    n.lineas('344', k, n.pag(k, 'b) En el numeral 14, sustitúyase'), -1, re.sub(r'\.$', '; y,', n.texto('344').split('\n')[-1]))
    n.final('344', k, '“15.- La venta para consumo de aguardiente', '\nArtículo 17.-')
    n.cambia('345', k, 'Artículo 17.- En el primer inciso del artículo 345', 'En los casos establecidos en los numerales 1 al 3', 'En los casos establecidos en los numerales 1 al 3, y 15')
    k = JUD  # página 68: órdenes 2 a 7
    n.fuera(['218', '219', '224', '225', '226'], k, 'Deróganse los artículos 218')
    n.lineas('274', k, 68, 0, '')
    n.lineas('274', k, 68, 0, 'Art. 274.- Efectos.- ' + n.texto('274').split('\n')[0])
    n.lineas('355', k, 68, 0, '')
    n.lineas('355', k, 68, 0, 'Art. 355.- Competencia.- ' + n.texto('355').split('\n')[0])
    n.cambia('248', k, 'En el artículo 248 número 1)', 'Depositando en el Banco Nacional de Fomento, sus sucursales o agencias, en cuenta especial a la orden del Tribunal Distrital de lo Fiscal', 'Depositando en la cuenta bancaria que señale el Consejo de la Judicatura')
    n.cambia('290', k, 'inciso segundo. elimínase la frase', 'el Banco Nacional de Fomento o sus sucursales o agencias, en cuenta especial a la orden del Tribunal Distrital de lo Fiscal', 'la cuenta bancaria que señale el Consejo de la Judicatura')
    n.cambia('279', k, 'inciso segundo. elimínase la frase', ' en la sede del tribunal competente', '')
    n.cambia('286', k, 'en el inciso segundo eliminase la frase', ' en la sede del tribunal competente', '')
    n.cambia('301', k, 'En el artículo 301, donde dice', 'al Tribunal Distrital de lo Fiscal', 'a la salas de lo contencioso tributario de corte provincial')
    n.lineas('301', k, 68, -1, 'Si hay más de dos sala en la corte provincial, conocerá del conflicto la sala que sea asignada por sorteo.', 'despues')
    n.cambia('35', EMP, 'Agregar en el numeral 1 del artículo 35 del Código Tributario', 'las entidades de derecho público y', 'las entidades de derecho público, las empresas públicas constituidas al amparo de la Ley Orgánica de Empresas Públicas y')
    n.pone('344', L09, '15.- ', '“15.- La venta para consumo de aguardiente', '\nDISPOSICIONES TRANSITORIAS')
    n.en_toda(SP, n.pag(SP, 'CUARTA.- En todas las disposiciones legales que diga'), [(r'\bLey Orgánica de Servicio Civil y Carrera Administrativa y de Unificación y Homologación de las Remuneraciones del Sector Público\b', 'Ley Orgánica de Servicio Público'), (r'\bdel sueldo\b', 'de la remuneración'), (r'\bConstitución Política de la República\b', 'Constitución de la República'), (r'\bMinisterio de Economía y Finanzas\b', 'Ministerio de Finanzas'), (r'\bde los servidores públicos\b', 'de las servidoras y servidores públicos')])
    n.en_toda(COPCI, n.pag(COPCI, 'TERCERA.- En toda disposición legal y reglamentaria donde diga: “Corporación Aduanera Ecuatoriana”'), [(r'\bde la Corporación Aduanera Ecuatoriana\b', 'del Servicio Nacional de Aduana del Ecuador'), (r'\ba la Corporación Aduanera Ecuatoriana\b', 'al Servicio Nacional de Aduana del Ecuador'), (r'\bla Corporación Aduanera Ecuatoriana\b', 'el Servicio Nacional de Aduana del Ecuador'), (r'\bCorporación Aduanera Ecuatoriana\b', 'Servicio Nacional de Aduana del Ecuador')])
    n.final('178', LDL, '"En el caso de que se trate del embargo de bienes', '\nArtículo 3.-')

    k = COIP
    n.en_toda(k, n.pag(k, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico'), [(r'\bCódigo de Procedimiento Penal\b', 'Código Orgánico Integral Penal'), (r'\bCódigo Penal\b', 'Código Orgánico Integral Penal')])
    n.todo('315', k, '“Artículo 315.- Clases', '\n2. Sustitúyase el artículo 316')
    n.todo('316', k, '“Artículo 316.- Elementos', '\n3. En el artículo 323')
    n.quita('323', k, '3. En el artículo 323, elimínese el literal i)', 'i) ', 2)
    n.todo('329', k, '“Artículo 329.- Cómputo', '\n5. Sustitúyase el artículo 340')
    n.todo('340', k, '“Artículo 340.- Prescripción', '\n6. Sustitúyase el artículo 341')
    n.todo('341', k, '“Artículo 341.- Prescripción', '\nQUINTA: En la Ley Orgánica de Régimen')
    n.fuera(['318', '319', '320', '324', '325', '326', '327', INN.format(329, ', 3'), '330', INN.format(330, ''), '339', '342', '343', '344', '345', '346', '354', '358', INN.format(358, ''), '359'], k, 'DÉCIMO NOVENA: Deróguense los artículos 318, 319')

    k = COMF
    orden = '1. En el artículo 35 insértese como numeral 5'
    n.cambia('35', k, orden, '\n6. Bajo la condición', '\n8. Bajo la condición')
    n.cambia('35', k, orden, '\n5. Las Naciones Unidas', '\n7. Las Naciones Unidas')
    pagina, cinco = n.toma(k, '“5. Las medidas dispuestas en el proceso de exclusión', '” y, como numeral 6')
    seis = n.toma(k, '“6. El proceso de fusión extraordinario', '”, y reenumérese')[1]
    igual = n.toma(k, 'Igual exención tendrán las cooperativas', ';\n2. En el artículo 43')[1]
    n.lineas('35', k, pagina, '7. Las Naciones', f'{cinco}\n{seis}. {igual};', 'antes')
    orden = '2. En el artículo 43, luego de la frase'
    n.cambia('43', k, orden, 'certificados de abono tributario u otros similares', 'certificados de abono tributario, títulos del Banco Central del Ecuador u otros similares')
    n.cambia('43', k, orden, 'emitidos por el respectivo sujeto activo', 'emitidos por el respectivo sujeto activo y el Banco Central del Ecuador')
    n.final('220', k, '"El Tribunal Distrital de lo Contencioso Tributario no será competente', '\nQuinta.-')

    k, n.dia = INC14, '2014-12-30'  # disposición final: desde el día siguiente al de su publicación
    n.cambia('29', k, '1. Sustitúyase “; y,” en la parte final del segundo inciso', 'se hayan pagado los legados; y,', 'se hayan pagado los legados,')
    n.lineas('29', k, n.pag(k, '2. Sustitúyase al final del numeral 2'), -1, re.sub(r'\.$', '; y,', n.texto('29').split('\n')[-1]))
    n.final('29', k, '“3. Los sustitutos del contribuyente', '\nArtículo 2.-')
    n.pone('152', k, '4. ', '“4. Indicación de la garantía', '\nArtículo 3.-')
    orden = 'Artículo 3.- En el primer inciso del artículo 153'
    n.cambia('153', k, orden, 'seis meses', 'veinte y cuatro meses')
    n.cambia('153', k, orden, 'plazos hasta de dos años', 'plazos hasta de cuatro años')
    n.dia = None


def _hasta_2019(n):
    k = COGEP  # rige desde el 22 de mayo de 2016
    pagina = n.pag(k, 'PRIMERA.- En todas las disposiciones legales o reglamentarias vigentes, sustitúyase')
    n.todo('26', k, '“Art. 26.- Responsable', '\n2. Sustitúyase el numeral cuarto')
    n.pone('143', k, '4. ', '“4. Cuando en igual caso, los documentos', '\n3. Sustitúyase el primer inciso')
    n.pone('158', k, 0, '“Art. 158.- Competencia', '\n4. Agréguese a continuación del artículo 222')
    n.nuevo('222', '222 A', k, '“Art. 222 A.- Las acciones', '\n5. Añádase')
    n.pone('290', k, 1, '“Realizado el depósito, el consignante', '\n6. Sustitúyase el artículo 298', 'antes')
    n.todo('298', k, '“Art. 298- Recurso de Apelación', '\nCUARTA.- Refórmense')
    n.fuera([*map(str, range(229, 234)), INN.format(233, ''), *map(str, range(234, 279)), '291', '292', '293', '294', '296', '299'], k, 'QUINTA.- Deróguense el Capítulo II del Trámite')
    n.en_toda(k, pagina, [(r'\bCódigo de Procedimiento Civil\b', 'Código Orgánico General de Procesos'), (r'\ben la Ley de Casación\b', 'en el Código Orgánico General de Procesos'), (r'(?i)\bjuicio verbal sumario\b', 'procedimiento sumario')])

    k, n.dia = EQF, '2016-04-30'  # disposición final: desde el día siguiente al de su publicación
    n.pone('11', k, 0, '“Las leyes tributarias, sus reglamentos y las circulares', '\n2. En el artículo 107', antes='Art. 11.- Vigencia de la ley.- ')
    n.cambia('107', k, '2. En el artículo 107 numeral 4', '4. Por la prensa;', '4. Por la prensa o gaceta tributaria digital;')
    n.todo('147', k, '“Art. 147.- Plazo y contenido', '\n4. Agréguese como disposición general')
    pagina, t = n.toma(k, '“SEGUNDA.- Se define a la Gaceta', '\nArtículo 8.-')
    n._nueva('', 'Disposición general Segunda', t, k, pagina, GENERALES, 'Disposición general Primera')
    n.parte('Disposición general Segunda')['epigrafe'] = 'Gaceta Tributaria Digital'
    n.dia = None
    # El Código de Procesos (publicado en 2015) empezó a regir después: su versión va en su lugar por la fecha en que rige.
    n.sin_num('86', INN.format(86, ', 2'), SOL, 'Art. (...).- Los plazos y términos de todos los procesos administrativos', '\nSEGUNDA.-')
    n.fuera(['185'], COA, 'TERCERA.- En el ámbito tributario, son aplicables')

    k = REA
    n.sin_num('56', INN.format(56, ''), k, '"Artículo (...).- Extinción de las obligaciones', '\n2. Al final del artículo 92')
    n.final('92', k, '"Las normas de la determinación presuntiva', '\n3. Sustitúyase el artículo 154')
    n.todo('154', k, '"Artículo 154.- Efectos', '\n4. Al final del artículo 156')
    n.final('156', k, '"El plazo para el pago de las cuotas en mora', '\n5. Sustitúyase el artículo 157')
    n.todo('157', k, '"Artículo 157.- Acción coactiva', '\n6. Sustitúyase el artículo 160')
    n.todo('160', k, '"Artículo 160.- Orden de cobro', '\n7. Sustitúyase el tercer inciso')
    n.pone('164', k, 2, '"El coactivado podrá hacer cesar o reemplazar', '\n8. Sustitúyase el segundo inciso')
    n.pone('308', k, 1, '"Las notas de crédito se emitirán', '\n9. Sustitúyase la Disposición General')
    pagina, t = toma(k, '"SEGUNDA.- Se define a la Gaceta', 'en los mismos términos que ésta última tiene')
    n.poner('Disposición general Segunda', k, pagina, t + ' en los mismos términos que ésta última tiene.')

    k = FOM
    n.todo('21', k, '“Art. 21.- Intereses a cargo', '\nSustitúyase el artículo 22')
    n.todo('22', k, '“Art. 22.- Intereses a cargo', '\n2. En el numeral 7')
    n.cambia('150', k, '2. En el numeral 7 del artículo 150', 'Firma autógrafa o en facsímile', 'Firma autógrafa, en facsímile o electrónica')
    n.pone('163', k, 0, '“La citación del auto de pago se efectuará al coactivado', '\nSECCIÓN VIG', antes='Art. 163.- Citación y notificación.- ')
    n.nuevo('52', '52.1', TRAM, '“Art. 52.1.- Se podrán extinguir', '\nSexta.-')
    n.nuevo('30', '30.1', SIMP, '“Art. 30.1.- Derechos', '\nArtículo 46.-')
    n.nuevo('91', '91.1', SIMP, '“Art. 91.1.- Determinación', '\nSección 5ta.')


def _2021(n):
    k = DES
    pagina, t = n.toma(k, ' es la prestación pecuniaria exigida', '\nArtículo 68')
    n.lineas('1', k, pagina, 1, '“Tributo” ' + re.sub(r'\s*"$', '', t))
    n.todo('5', k, '"Art. 5.- Principios', '\nArtículo 69')
    n.nuevo('11', '11.1', k, '"Art. 11.1.- Las resoluciones', '\nArtículo 70')
    n.final('21', k, '"La Administración Tributaria transigir', '\nArtículo 71')
    tras, base = '30.1', re.sub(r' · Capítulo.*', '', n.parte('30.1')['ubicacion'])
    marcas = [*(f'rtículo 30.{i}.- ' for i in range(2, 8)), 'rtículo 72 En']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 2):
        pagina, t = n.toma(k, a, '\nA' + b)
        n._nueva(f'30.{i}', f'Art. 30.{i}', f'Art. 30.{i}.- ' + t[len(a):], k, pagina, f'{base} · Capítulo (...) Seguridad jurídica', tras)
        tras = f'30.{i}'
    n.cambia('37', k, '1. En el numeral 4 elimínese', '4. Remisión; y,', '4. Remisión;')
    n.cambia('37', k, '2. En el numeral 5 elimínese', '5. Prescripción de la acción de cobro.', '5. Prescripción de la acción de cobro; y,\n6.- Por transacción.')
    n.cambia('43', k, '1. En el tercer inciso sustitúyase "títulos', 'títulos del Banco Central del Ecuador', 'títulos valor')
    pagina, t = n.toma(k, '"Asimismo, la obligación tributaria podrá ser extinguida', '\nArtículo 74')
    n.cambiar('43', k, pagina, ' y el Banco Central del Ecuador, o en especies o servicios, cuando las leyes tributarias lo permitan.', '\n' + t + '.')
    pagina, t = n.toma(k, '"También se podrá conceder facilidades', '\nArtículo 75')
    n.lineas('46', k, pagina, -1, n.texto('46').split('\n')[-1] + ' ' + t.rstrip(',') + '.')
    n.pone('49', k, 1, '"La aceptación parcial podrá', '\nArtículo 76')
    n.todo('52', k, '"Art. 52.- Deudas', '\nArtículo 77')
    n.cambia('55', k, 'Artículo 77 En el primer inciso', 'y, en siete años,', 'o')
    inn = INN.format(56, '')
    n.cambia(inn, k, '1. Elimínese la siguiente frase "sumadas', 'sumadas por cada contribuyente ', '')
    n.final(inn, k, '"De manera facultativa las Administraciones', '\nArtículo 79')
    tras, base = inn, re.sub(r' · Sección.*', '', n.parte('56')['ubicacion']) + ' · Sección 6a. De la transacción · '
    marcas = [*(f'Art. 56.{i}.- ' for i in range(1, 17)), 'Artículo 80 En']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        pagina, t = n.toma(k, a, '\n' + b)
        t = re.sub(r'\nParágrafo \d\w\w\.\n.*$', '', t)
        parrafo = 'Parágrafo 1ro. Disposiciones comunes' if i < 7 else 'Parágrafo 2do. De la transacción extraprocesal' if i < 12 else 'Parágrafo 3ro. De la transacción intraprocesal'
        n._nueva(f'56.{i}', f'Art. 56.{i}', t, k, pagina, base + parrafo, tras)
        tras = f'56.{i}'
    n.lineas('67', k, n.pag(k, 'Artículo 80 En el artículo 67'), 0, re.sub(r'(por infracciones de la ley tributaria o sus reglamentos).*$', r'\1 la de transacción dentro de los parámetros legales establecidos; y la de recaudación de los tributos.', n.texto('67').split('\n')[0]))
    n.sin_num('71', INN.format(71, ''), k, '"Art. (...).- Facultad de transigir', '\nArtículo 82')
    n.cambia('74', k, '1. En el inciso primero, sustitúyase el texto "mediante', 'mediante el procedimiento que este Código establece.', 'con las garantías del debido proceso y se desarrollará conforme lo establecido en este Código y disposiciones del Código Orgánico Administrativo de forma supletoria.')
    n.quita('74', k, '2. Elimínese el segundo inciso', 1)
    n.final(INN.format(86, ', 2'), k, '"Igualmente, ante casos de fuerza mayor', '\nArtículo 84')
    n.pone('90', k, 1, '"La obligación tributaria así determinada', '\nArtículo 85')
    n.todo('94', k, '"Art. 94.- Caducidad', '\nArtículo 86')
    n.nuevo('114', '114.1', k, '"Art. 114.1.-', '\nArtículo 87')
    n.quita('140', k, 'Artículo 87 Elimínese el numeral 2', '2.- ')
    n.todo('149', k, '"Art. 149.- Emisión', '\nArtículo 89')
    n.todo('152', k, '"Art. 152.- Compensación', '\nArtículo 90')
    n.todo('153', k, '"Art. 153.- Plazos', '\nArtículo 91')
    n.todo('154', k, '"Concedida la solicitud de facilidades', '\nArtículo 92')
    n.cambia('155', k, 'Artículo 92 En el artículo 155', 'ofrecido de contado', 'del saldo de la obligación')
    pagina, t = n.toma(k, '"Consecuentemente, por el incumplimiento', '\nArtículo 94')
    corte = 'los pagos parciales determinados en la concesión de las mismas.'
    x = n.texto('156').split('\n')[0]
    if corte not in x:
        raise ValueError('CTRIB 156: no está la frase de la orden')
    n.lineas('156', k, pagina, 0, x[:x.index(corte) + len(corte)] + ' ' + t)
    n.todo('161', k, '"Art. 161.- Auto de pago', '\nArtículo 95')
    n.cambia('163', k, 'Artículo 95 Elimínese del segundo inciso', ', y surtirá efecto diez días después de la última publicación', '')
    n.pone('165', k, '4.- ', '"4. Aparejar la coactiva', '\nArtículo 97')
    n.todo('185', k, '"Art. 185.- Base', '\nArtículo 98')
    n.cambia('193', k, '1. En el segundo inciso sustitúyase el texto "convencional', 'convencional permitido por la ley', 'establecido en el artículo 21 de este Código')
    n.pone('193', k, 1, '"El incumplimiento de los pagos parciales', '\nArtículo 99', 'despues')
    n.cambia('196', k, '1. A continuación del texto "oídas', 'oídas y entendidas por los concurrentes', 'oídas y entendidas por los concurrentes quienes podrán mejorar su postura')
    n.cambia('196', k, '2. Sustitúyase el texto "a intervalos', 'a intervalos de cinco minutos cuando menos', 'pudiendo realizar posturas adicionales en caso de que sean iguales')
    n.final('200', k, '"4. El sujeto pasivo coactivado', '\nArtículo 101')
    n.cambia('203', k, '1. Sustitúyase el texto "el valor de la última', 'el valor de la última base de remate', 'hasta el 50% del avalúo del bien')
    n.cambia('203', k, '2. Sustitúyase el texto "a las instituciones', 'a las instituciones de educación, asistencia social o de beneficencia que dispusieren', 'al organismo encargado de la administración de bienes públicos, Servicio de Gestión Inmobiliaria del Sector Público')
    n.fuera(['213'], k, 'Artículo 102 Elimínese el artículo 213', 'Eliminado')
    n.cambia('214', k, 'Artículo 103 Elimínese del artículo 214', ' y su presentación suspenderá el procedimiento de ejecución, sin perjuicio de lo previsto en el artículo 285 de este Código; si se presentaren extemporáneamente, el ejecutor las desechará de plano.', '.')
    n.fuera(['215'], k, 'rtículo 104 Elimínese el artículo 215', 'Eliminado')


def _hasta_2026(n):
    pagina, t = n.toma(S8, '“Art. 164.- Medidas precautelatorias', ' (…)”')
    n.lineas('164', S8, pagina, 0, t, 'cambia', 2)
    n.pone('99', DL742, 0, '“Artículo 99.- Carácter', '\nDISPOSICIONES GENERALES')
    n.nuevo('49', '49.1', EFI, '“Artículo 49.1.- Los sujetos', '\nTITULO')
    antes = n.texto('22')
    n.todo('22', INTEG, 'Art. 22.- Intereses a cargo', '\nDécima sexta.-')
    n.poner('22', S52, 165, antes)  # la inconstitucionalidad por la forma rige desde el 3 de octubre de 2025: vuelve el texto anterior
    n.sin_num('94', INN.format(94, ''), TRAN, '“Artículo (…).- Las máximas autoridades de las entidades públicas', '\nSéptima.-')
    n.parte(INN.format(94, ''))['epigrafe'] = ''

    k = REF
    fin = '\n{}.- '.format
    n.todo('7', k, '"Artículo 7.- Facultad reglamentaria', fin('Cuatro'))
    n.todo('11', k, '"Artículo 11.- Vigencia', fin('Cinco'))
    n.todo('11.1', k, '"Artículo 11.1.- Los actos normativos', fin('Seis'))
    n.pone('30.1', k, '15. ', '"16. A que las administraciones', fin('Siete'), 'despues')
    n.pone('62', k, -1, '"La fijación de un domicilio especial', fin('Ocho'))
    n.sin_num('86', INN.format(86, ', 1'), k, '"Artículo (...).- Rectificación', fin('Nueve'))
    n.pone('91.1', k, 2, '"En los casos en los que la Administración', fin('Diez'))
    n.pone('103', k, '6. ', '"6. Notificar los actos', fin('Once'))
    n.final('107', k, '"Cuando el sujeto pasivo hubiere señalado', fin('Doce'))
    n.sin_num('114.1', INN.format('114.1', ''), k, '"Artículo (...).- La Administración Tributaria deberá', fin('Trece'))
    n.parte(INN.format('114.1', ''))['epigrafe'] = ''
    n.cambia('115', k, 'Trece.- Sustitúyase en el artículo 115', 'acto determinativo de obligación tributaria, por verificación de una declaración, estimación de oficio o liquidación', 'acto administrativo')
    n.pone('123', k, 1, '"Si el contribuyente no recibe la devolución', fin('Quince'))
    n.todo('131', k, '"Artículo 131.- Determinación', fin('Dieciséis'))
    n.todo('132', k, '"Artículo 132.- Plazo', fin('Diecisiete'))
    n.todo('143', k, '"Artículo 143.- Del Recurso', fin('Dieciocho'))
    n.sin_num('143', INN.format(143, ''), k, '"Artículo (...).- Admisibilidad', fin('Diecinueve'))
    n.todo('145', k, '"Artículo 145.- Improcedencia', fin('Veinte'))
    n.fuera(['146'], k, 'Veinte.- Elimínese el artículo 146', 'Eliminado')
    n.todo('147', k, '"Artículo 147.- Plazo', fin('Veintidós'))
    n.sin_num('147', INN.format(147, ''), k, '"Artículo (...).- Negación', fin('Veintitrés'))
    n.pag(k, 'Veintitrés.- Sustitúyanse el primer y segundo inciso')
    n.todo('163', k, '"Artículo 163.- Citación', fin('Veinticuatro'))  # el texto nuevo ya repite el tercer inciso
    n.todo('214', k, '"Artículo 214.- Oportunidad', fin('Veinticinco'))
    n.fuera(['223'], k, 'Veinticinco.- Elimínese el artículo 223', 'Eliminado')
    n.sin_num('305', INN.format(305, ''), k, '"Artículo (...).- En los casos en los que', fin('Veintisiete'))
    n.parte(INN.format(305, ''))['epigrafe'] = ''
    if 'Ley de Casación' in n.texto('309'):  # la orden Veintisiete repite lo que ya mandó el Código General de Procesos
        raise ValueError('CTRIB 309: falta el cambio de 2016')
    n.pone('349', k, 0, '"Art. 349.- Sanciones por contravenciones', fin('Veintinueve'))
    pagina, t = n.toma(k, '"Artículo (...).- Sanciones por faltas', '\nDISPOSICIONES DEROGATORIAS')
    n.lineas(INN.format(351, ''), k, pagina, 0, t.replace('Artículo (...)', 'Art. (...)'))
    n.fuera(['220', '221', '222'], k, 'PRIMERA.- Deróguense del Capítulo II')
    n.fuera(['228'], k, 'SEGUNDA.- Deróguese del Capítulo II')
    n.fuera([str(x) for x in range(280, 286)], k, 'TERCERA.- Deróguense del Capítulo III')
    n.en_toda(k, n.pag(k, 'Uno.- Sustitúyase la denominación "Código Tributario"'), [(r'\bCódigo Tributario\b', 'Código Orgánico Tributario')])


_LEASE = ('El Código Orgánico de la Función Judicial (disposición reformatoria Octava, numeral 1) mandó leer «la jueza o juez de lo contencioso tributario» donde este Código dice «Tribunal Distrital de lo Fiscal», «magistrado», '
          '«ministro de sustanciación», «Tribunal», «Sala» o «Presidente». Aquí se conservan las palabras publicadas, porque las leyes posteriores siguieron nombrando a los tribunales distritales.')


def _avisos(n):
    n.anotar('17', S47, 2, 'La Corte Constitucional (Sentencia 47-15-IN/21) declaró que este artículo no es inconstitucional, siempre que se aplique con la motivación que señala esa sentencia.')
    n.anotar('85', N12, 2, 'Precedente obligatorio de la Corte Nacional de Justicia (Resolución 12-2024): no es eficaz el acto, ni se puede vincular en la ejecución a los responsables solidarios por representación, si no se les notificaron los actos de determinación que se cobran.')
    n.anotar('131', N08, 2, 'Precedente obligatorio de la Corte Nacional de Justicia (Resolución 08-2025): la determinación complementaria puede iniciarse en el plazo de un año desde que se notificó la determinación original; la orden notificada cuando falta menos de un año para la caducidad la interrumpe por un año como máximo.')
    n.anotar('306', N09, 2, 'Precedente obligatorio de la Corte Nacional de Justicia (Resolución 09-2023): el reclamo de pago indebido del numeral 1 procede cuando se pagó por un acto de determinación erróneo y firme, sobre el que no se presentó reclamo.')
    for num in ('142', INN.format(329, ', 8')):
        n.anotar(num, D10, 8, 'El Decreto Ejecutivo 10 fusionó la SENRES con el Ministerio de Trabajo y Empleo y creó el Ministerio de Relaciones Laborales, sin cambiar las palabras de este Código.')
    for p in n.partes:
        if 'nota' not in p and not p['derogado'] and re.search(r'(?i)\b(?:tribunal(?:es)?|ministros? de sustanciación|magistrados?|salas?)\b', p['versiones'][-1]['texto']):
            if p['versiones'][0]['desde'] < '2009-03-09':
                n.anotar(p['num'] or p['etiqueta'], JUD, 68, _LEASE)


def ctrib():
    n = Codigo()
    _fe_de_erratas(n)
    _equidad(n)
    _hasta_2015(n)
    _hasta_2019(n)
    _2021(n)
    _hasta_2026(n)
    _avisos(n)
    return n
