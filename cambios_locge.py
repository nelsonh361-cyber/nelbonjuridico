"""Ley Orgánica de la Contraloría General del Estado (Ley 2002-73, R.O. 595-S, 12/06/2002), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
El Código Orgánico de la Función Judicial (R.O. 544-S, 09/03/2009) no cambia ninguna palabra de esta ley: sus 28 reformas son a otras.
"""
import re

import cambios_losncp as l
import consolidar as c
from nucleo import lector

NOMBRE = 'Ley Orgánica de la Contraloría General del Estado'
O, L04, L06, LOSNCP = 'ro2002-595-S', 'ro2004-404', 'ro2006-267', '395-S'
S09, L09, SP, COPCI = 'ro2009-644-S', 'ro2009-1-S', 'ro2010-294-2S', 'ro2010-351-S'
COIP, COMF, COGEP, COIP15, APP = 'ro2014-180-S', '332-2S', 'ro2015-506-S', 'ro2015-598-3S', '652-S'
COA, ANTI, CN26, CN56, TRANSP = '31-2S', '392-2S', 'ro2021-556-S', 'ro2021-573-4S', '245-2S'
AHORRO, LAVADO, CN48, INTEG, S52 = '496-2S', 'ro2024-610-4S', 'ro2024-631-2S', '68-3S', '96-EC'
CONTRA, BANCOS, UNIF = '140-4S', 'ro2025-142-6S', 'ro2026-316-5S'
c.DOCS.update({
    O: ('2002-06-12', 'Ley 2002-73, Suplemento del R.O. 595', c.CORTE + 'ZWY0MzBkOWYtYjM0MC00ZThhLWJkMDctZTVkOWNlMDAzYWViLnBkZiJ9'),
    L04: ('2004-08-23', 'Ley 2004-42, R.O. 404', c.CORTE + 'YTljM2IyY2MtNTM0Zi00NmQ3LTkxYzItNmIxZGI4YWExOGJiLnBkZiJ9'),
    L06: ('2006-05-10', 'Ley 2006-44, R.O. 267', c.CORTE + 'NGU1OGUxOTctMjFhZS00ZGNlLThjN2EtNmY2MGVhODYwNTVkLnBkZiJ9'),
    S09: ('2009-07-29', 'Sentencia 003-09-SIN-CC, Suplemento del R.O. 644', c.CORTE + 'YTRhMDliZjAtNmFlMy00NGFiLTlmM2UtOTllNWFlOGU3NWVjLnBkZiJ9'),
    L09: ('2009-08-11', 'Ley reformatoria a la LOCGE, Suplemento del R.O. 1', c.CORTE + 'NTFlYjc3Y2UtMDE0My00OWRlLWE0OTMtMGUzOGY0Y2E5YjVmLnBkZiJ9'),
    SP: ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', c.CORTE + 'NmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),
    COPCI: ('2010-12-29', 'Código Orgánico de la Producción, Suplemento del R.O. 351', c.CORTE + 'ODk5N2JjYTAtOTQ3MC00NWNlLWFjYjktZTZhN2RmNDRkMzRiLnBkZiJ9'),
    COIP: ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', c.CORTE + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    COGEP: ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', c.CORTE + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    COIP15: ('2015-09-30', 'Ley reformatoria del COIP, Tercer Suplemento del R.O. 598', c.CORTE + 'YjRhYmVjNzQtZDJkNS00YzZiLTgzNDQtZDVjZDI4M2YzZDgxLnBkZiJ9'),
    CN26: ('2021-10-12', 'Resolución 10-2021 de la Corte Nacional de Justicia, Suplemento del R.O. 556', c.CORTE + 'MTI3ZDVkNGMtN2E5My00M2UyLWI5MGQtMDI4YTJiYWU2NmU1LnBkZiJ9'),
    CN56: ('2021-11-09', 'Resolución 12-2021 de la Corte Nacional de Justicia, Cuarto Suplemento del R.O. 573', c.CORTE + 'YjIxZDg2NzMtZTJiNC00YjM1LTliNjctMmE0NGI4ZmE3OTE4LnBkZiJ9'),
    LAVADO: ('2024-07-29', 'Ley contra el Lavado de Activos, Cuarto Suplemento del R.O. 610', c.CORTE + 'YTU3YjIwNmUtOGIyZS00ODg4LWI5N2YtYzAxZGU4NTBkZTljLnBkZiJ9'),
    CN48: ('2024-08-28', 'Resolución 13-2024 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 631', c.CORTE + 'NmIwM2E2NzgtNWI2MS00Njk1LWI4OTItODg1NTIzYTc4YmZjLnBkZiJ9'),
    BANCOS: ('2025-10-13', 'Ley reformatoria del Código Orgánico Monetario y Financiero, Sexto Suplemento del R.O. 142', c.CORTE + 'ZjU4MDExMGMtZjJmNC00ZTQzLWEyM2QtMTA5OGExNjkwOWZlLnBkZiJ9'),
    UNIF: ('2026-07-01', 'Ley sobre el uso delictivo de uniformes e insignias, Quinto Suplemento del R.O. 316', c.CORTE + 'YTNmNWFiODAtODA2ZC00NGRkLWIzMzUtNGI1OGMxODkyYjgzLnBkZiJ9'),
})
# Reformas que empezaron a regir después de publicarse, según su disposición final.
for _k, _v in ((COIP, '2014-08-10'), (COGEP, '2016-05-22'), (LAVADO, '2025-07-29')):
    if c.RIGE.setdefault(_k, _v) != _v:
        raise ValueError(f'{_k}: otro programa le puso otra fecha de vigencia ({c.RIGE[_k]})')

_ESCANEADAS = {ANTI, AHORRO, BANCOS, UNIF}
_LEIDAS = {}
_TITULO = re.compile(r'(TITULO|CAPITULO|Sección) \w+$')
_ORDINAL = re.compile(r'(PRIMERA|SEGUNDA|TERCERA|CUARTA|QUINTA|SEXTA)\.-')

# Frases que siguen en el mismo párrafo: el renglón terminó justo en un punto y la lectura las separa (visto en cada página).
_SEGUIDAS = {
    '8': ['administrativa, financiera, operativa'], '9': ['Constituyen elementos del control interno'], '31': ['responsabilidades civiles culposas, por el perjuicio'],
    '41': ['Esta disposición se aplicará'], '45': ['o de consultas absueltas'], '63': ['Interpuesto el recurso de revisión'], '65': ['Dichos informes también'],
    '68': ['Además, observará lo previsto'], '90': ['De ser necesario, los plazos'], '99': ['1429, publicada en el Registro'],
    '100': ['“práctica de auditorías a”', '“glosará de inmediato', '“determinará la responsabilidad', '“el órgano pertinente encargado'],
}


# ---------- leer ----------

def renglones(clave):
    """[(página, renglón)] sin encabezados. No usa c.hojas(): ese quita los renglones que terminan en «Registro Oficial», y aquí son texto."""
    if clave not in _LEIDAS:
        archivo = c.FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
        textos, _ = lector.paginas(archivo, c.AQUI / '.bitacora' / 'ocr' / f'{clave}.json')
        sale = []
        for n, h in enumerate(lector.limpiar(textos), 1):
            for x in h:
                if x.strip() in (str(n), str(n - 1)) or l._ENCABEZADO.match(x) or re.match(r'.{0,30}Suplemento N\S+ ?\d+ ?- ?Registro Oficial$|Registro Oficial ?- ?.{0,30}Suplemento N\S+ ?\d+$|\w+ \d{1,2} de \w+ de 20\d\d$', x):
                    continue
                sale.append((n, x))
        _LEIDAS[clave] = sale
    return _LEIDAS[clave]


def pasaje(clave, empieza, termina, desde, hasta=None, arreglos=()):
    """(página, texto) entre dos marcas; la primera se incluye y debe aparecer una sola vez.
    `arreglos`: lo que la lectura partió o leyó mal, corregido contra la imagen de la página."""
    junto, inicio = '', []
    for n, x in renglones(clave):
        if desde <= n <= (hasta or desde):
            inicio.append((len(junto), n))
            junto += x + '\n'
    if clave in _ESCANEADAS:
        junto = l._ocr(junto)
    junto = re.sub(r'(?<=[a-záéíóúñ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], junto)  # "certifi cados"
    halladas = list(re.finditer(l._flexible(empieza), junto))
    if len(halladas) != 1:
        raise ValueError(f'{clave}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a = halladas[0].start()
    fin = re.compile(l._flexible(termina)).search(junto, halladas[0].end())
    if not fin:
        raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
    t = c.unir(junto[a:fin.start()].strip().split('\n'))
    t = re.sub(r'\s*[”"]\s*[.;,]*\s*$', '', re.sub(r'^["“\s.]+', '', t)).strip()
    for viejo, nuevo in arreglos:
        t = _una(t, viejo, nuevo)
    return next(n for i, n in reversed(inicio) if i <= a), t


def exige(clave, pagina, orden):
    """La orden que se aplica debe estar en esa página de la publicación."""
    junto = re.sub(r'\s+', ' ', ' '.join(x for n, x in renglones(clave) if n == pagina))
    if not re.search(l._flexible(orden), junto):
        raise ValueError(f'{clave}: en la página {pagina} no está la orden «{orden[:70]}»')


def original():
    """Páginas 2 a 20 de la publicación: [(etiqueta o número, ubicación, página, texto)]."""
    lineas = [(n, x) for n, x in renglones(O) if 2 <= n <= 20]
    lineas = lineas[next(i for i, (_, x) in enumerate(lineas) if x == 'TITULO I'):]
    lineas = lineas[:next(i for i, (_, x) in enumerate(lineas) if x.startswith('Dada, en la ciudad'))]
    for i in range(len(lineas) - 2, -1, -1):  # renglones muy abiertos: "Art." quedó solo y su número en el siguiente
        if lineas[i][1] == 'Art.':
            lineas[i:i + 2] = [(lineas[i][0], f'Art. {lineas[i + 1][1]}')]
    titulos, partes, en_titulo = {}, [], False
    for n, x in lineas:
        m, art, orden = _TITULO.match(x), re.match(r'Art\. (\d+)\.-', x), _ORDINAL.match(x)
        if m:
            nivel = ('TITULO', 'CAPITULO', 'Sección').index(m[1])
            titulos = {k: v for k, v in titulos.items() if k < nivel} | {nivel: x}
            en_titulo = nivel
        elif art or orden:
            clase = 'transitoria' if 'TRANSITORIAS' in titulos.get(1, '') else 'final'
            nombre = art[1] if art else f'Disposición {clase} {orden[1].capitalize()}'
            partes.append([nombre, ' · '.join(titulos[k] for k in sorted(titulos)), n, [x]])
            en_titulo = False
        elif en_titulo is not False:
            titulos[en_titulo] += f' {x}'
        else:
            partes[-1][3].append(x)
    sale = []
    for a, b, n, t in partes:
        t = c.unir(t)
        for x in _SEGUIDAS.get(a, ()):
            t = _una(t, f'\n{x}', f' {x}')
        sale.append((a, b, n, t))
    return sale


# ---------- la ley y sus órdenes ----------

def _una(t, viejo, nuevo):
    if t.count(viejo) != 1:
        raise ValueError(f'«{viejo[:70]}» aparece {t.count(viejo)} veces')
    return t.replace(viejo, nuevo)


class Contraloria(l.Ley):
    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = 'LOCGE', NOMBRE, c.DOCS[O][0], [O], []
        for nombre, ubicacion, pagina, texto in original():
            num = nombre if nombre.isdigit() else ''
            self._nueva(num, f'Art. {num}' if num else nombre, texto, O, pagina, ubicacion)

    def numeral(self, num, clave, pagina, cual, nuevo, incisos=1):
        """Cambia el numeral que empieza por `cual` (con los incisos que tenga). Vacío, lo quita."""
        self.lineas(num, clave, pagina, f'{cual} ', nuevo, 'cambia', incisos)

    def pone_inciso(self, num, i, clave, empieza, termina, desde, hasta=None, modo='cambia', cuantos=1, cierre='', arreglos=()):
        """Un inciso (por su orden o por cómo empieza) cambia por el pasaje, o el pasaje entra antes o después."""
        pagina, t = pasaje(clave, empieza, termina, desde, hasta, arreglos)
        self.lineas(num, clave, pagina, i, t if t.endswith(cierre) else t + cierre, modo, cuantos)

    def entra(self, tras, num, clave, empieza, termina, desde, hasta=None, etiqueta=None, arreglos=(), cierre=''):
        """Artículo nuevo."""
        pagina, t = pasaje(clave, empieza, termina, desde, hasta, arreglos)
        t += cierre
        if num:
            t = _rotulo(num, t)
        self._nueva(num, etiqueta or f'Art. {num}', t, clave, pagina, self.parte(tras)['ubicacion'], tras)

    def todo(self, num, clave, empieza, termina, desde, hasta=None, arreglos=()):
        """El artículo se sustituye completo."""
        pagina, t = pasaje(clave, empieza, termina, desde, hasta, arreglos)
        self.poner(num, clave, pagina, _rotulo(num, t))

    def en_todas(self, clave, pagina, orden, cambios, menos=()):
        """Cambio general de nombres: «en todas las disposiciones legales, donde diga…». Los artículos 99 y 100 no son texto que
        rija: son órdenes ya cumplidas sobre otras leyes, y se dejan como se publicaron."""
        exige(clave, pagina, orden)
        tocadas = []
        for p in self.partes:
            clave_p, viejo = p['num'] or p['etiqueta'], p['versiones'][-1]['texto']
            if p['derogado'] or clave_p in ('99', '100'):
                continue
            nuevo = viejo
            for a, b in cambios:
                nuevo = re.sub(a, b, nuevo)
            if nuevo != viejo:
                self.poner(clave_p, clave, pagina, nuevo, True)
                tocadas.append(clave_p)
        return tocadas


def _rotulo(num, t):
    t, veces = re.subn(r'^(?:Art[íi]culo|Art)\.?\s*' + re.escape(num) + r'\s?\.\s?-+\s*', f'Art. {num}.- ', t, count=1)
    if veces != 1:
        raise ValueError(f'{num}: no empieza con su rótulo: {t[:60]}')
    return t


# ---------- reformas ----------

def _hasta_2009(n):
    k = L04  # rige desde su publicación (art. 12)
    n.pone_inciso('4', 0, k, '“Art. 4.- Régimen de control', 'Art. 2.- En el literal a)', 3, cuantos=2)
    t = _una(n.texto('30'), ' en el 50% o más, con recursos', ', con recursos')
    n.poner('30', k, 3, _una(t, 'los fondos de terceros destinados a sus respectivos beneficiarios', pasaje(k, 'los fondos recaudados a favor de otras', '...”. Art. 3.-', 3)[1]), True)
    n.poner('31', k, 3, _una(_una(n.texto('31'), ' con fines sociales o públicos,', ','), ' en el 50% o más, con recursos', ', con recursos'), True)
    n.pone_inciso('31', 'Tratándose de los magistrados', k, '“Tratándose de los magistrados', 'Art. 5.- Sustitúyase el texto', 3, 4, cierre=';')
    n.pone_inciso('31', '15. ', k, '“15. Actuar coordinadamente', 'Art. 6.- En el numeral', 4)
    n.cambiar('31', k, 4, 'sueldos básicos', 'remuneraciones mensuales unificadas')
    n.cambiar('31', k, 4, '\n36. Ejercer', '\n38. Ejercer')
    n.pone_inciso('31', '35. ', k, '“36. Una vez ejecutoriada', 'Art. 9.- En el inciso', 4, modo='despues', arreglos=[('emita;\ny,', 'emita; y,')])
    n.cambiar('46', k, 4, 'con multa de uno a diez sueldos básicos', 'con multa de una a diez remuneraciones mensuales unificadas')
    n.pone_inciso('70', 0, k, '“Art. 70.- Acción contencioso', 'Art. 11.- Añádase', 4, arreglos=[('Contencioso- Administrativa', 'Contencioso-Administrativa')])
    n.pone_inciso('71', -1, k, '“La Contraloría General del Estado se pronunciará', 'Art. 12.- La presente', 4, modo='despues', cierre='.')

    n.entra('32', '', L06, '"Art. ….- El Contralor General', 'Art. 2.- Derógase el literal d)', 4, etiqueta='Art. innumerado después del 32', cierre='.')
    pagina, t = pasaje(L06, 'De conformidad con las normas establecidas en la Constitución', 'Dada, en la ciudad', 4)
    n._nueva('', 'Disposición general de la Ley 2006-44', t, L06, pagina, 'Disposición general de la Ley 2006-44')

    exige(LOSNCP, 25, '5. Numerales 16 y 35 del Art. 31 de la Ley Orgánica de la Contraloría General del Estado.')
    n.lineas('31', LOSNCP, 25, '16. ', '', cuantos=3)
    n.lineas('31', LOSNCP, 25, '35. ', '')

    exige(S09, 31, '4. Se declara ajustada a la Constitución la siguiente interpretación constitucional condicionada, respecto del inciso segundo parte final del artículo 3')
    n.anotar('3', S09, 31, 'La Corte Constitucional declaró que la parte final del segundo inciso solo es constitucional si se entiende que no se aplica al contrato de concesión: concesionar no transfiere el dominio, y los bienes y recursos concesionados siguen siendo públicos aunque los administre una entidad privada.')

    k = L09  # rige desde su publicación (disposición final)
    n.todo('2', k, '"Art. 2.- Ámbito de aplicación', 'Art. 2.- En el artículo 14', 4)
    t = _una(n.texto('14'), 'que dependerá técnicamente de', 'que dependerá técnica y administrativamente de')
    t = _una(t, ' excepto en los gobiernos seccionales autónomos y en aquellas dependencias en que por estar amparados por contratos colectivos, se sujetarán al Código del Trabajo, en los que lo hará la respectiva corporación,', '')
    n.poner('14', k, 4, t, True)
    n.pone_inciso('14', 0, k, '“Las máximas autoridades de las Unidades', '4. Luego del inciso final', 4, modo='despues', cierre='.')
    n.pone_inciso('14', -1, k, '“Las entidades del sector público deberán prestar', 'Art. 3.- En el texto', 4, modo='despues', cierre='.')
    n.cambiar('31', k, 4, 'destinados a la defensa nacional', 'destinados a la seguridad nacional')
    n.cambiar('46', k, 4, 'servidores de las instituciones del Estado que', 'servidores de las instituciones del Estado, ' + pasaje(k, '“así como personeros, directivos', 'y, reemplazar el texto', 4)[1].rstrip(',') + ', que')
    n.cambiar('46', k, 4, 'una a diez remuneraciones mensuales unificadas del dignatario, autoridad, funcionario o servidor', pasaje(k, '"una a veinte remuneraciones básicas', 'Art. 5.- En el primer inciso', 4)[1])
    n.cambiar('71', k, 4, 'caducará en cinco años', 'caducará en siete años')


def _hasta_2017(n):
    # Cambios generales de nombres. Las otras publicaciones de esos años no mandan ninguno que toque palabras de esta ley.
    n.en_todas(SP, 35, 'CUARTA.- En todas las disposiciones legales que diga:', [
        (r'\bConstitución Política de la República\b', 'Constitución de la República'), (r'\bMinisterio de Economía y Finanzas\b', 'Ministerio de Finanzas'),
        (r'\bde los servidores públicos\b', 'de las servidoras y servidores públicos'), (r'\bcarrera administrativa\b', 'Carrera del Servicio Público'), (r'\bdel Servicio Civil\b', 'de Servicio Público')])
    for num in ('4', '22', '31', '85', '88', 'Disposición transitoria Cuarta'):
        n.anotar(num, SP, 35, 'La Ley Orgánica del Servicio Público mandó escribir «Constitución de la República» donde las leyes decían «Constitución Política de la República», sin ajustar los números: los artículos de la Constitución que aquí se citan son de la de 1998.')
    n.en_todas(COPCI, 43, 'TERCERA.- En toda disposición legal y reglamentaria donde diga: “Corporación Aduanera Ecuatoriana”', [(r'\bCorporación Aduanera Ecuatoriana\b', 'Servicio Nacional de Aduana del Ecuador')])
    n.en_todas(COIP, 121, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico nacional en lo que diga:', [(r'\bCódigo Penal\b', 'Código Orgánico Integral Penal'), (r'\bCódigo de Procedimiento Penal\b', 'Código Orgánico Integral Penal')])
    n.anotar('65', COIP, 121, 'El Código Orgánico Integral Penal mandó poner su nombre donde las leyes decían «Código Penal» y «Código de Procedimiento Penal», sin ajustar los números: los artículos 217, 257 y 296 que aquí se citan son de los códigos anteriores.')
    n.todo('26', COIP, '“Art. 26.-Informes de auditoría', 'DÉCIMO TERCERA:', 129)
    n.todo('30', COMF, '“Art. 30.- Presupuesto', 'Novena.- En la Ley Orgánica de la Economía', 85, 86)
    n.en_todas(COMF, 83, '1. Sustituir “Superintendencia de Bancos y Seguros” y', [(r'\bSuperintendencia de Bancos y Seguros\b', 'Superintendencia de Bancos')])
    exige(COIP15, 4, 'Artículo. 13.- En la Disposición Reformatoria Décimo Segunda, sustitúyase la palabra “plazo” por “término”.')
    n.cambiar('26', COIP15, 4, 'en el plazo máximo de ciento ochenta días', 'en el término máximo de ciento ochenta días')
    n.pone_inciso('4', -1, APP, '“Cuando el Estado o sus instituciones hayan', '4. En la Ley Orgánica del Sistema', 14)
    n.en_todas(COGEP, 62, 'PRIMERA.- En todas las disposiciones legales o reglamentarias vigentes, sustitúyase en lo que diga:', [
        (r'\bCódigo de Procedimiento Civil\b', 'Código Orgánico General de Procesos'), (r'\bde la Ley de la Jurisdicción Contencioso[ -]+Administrativa\b', 'del Código Orgánico General de Procesos'), (r'\ben la Ley de la Jurisdicción Contencioso[ -]+Administrativa\b', 'en el Código Orgánico General de Procesos')])
    n.todo('57', COA, '“Artículo 57.- Ejecución coactiva', 'SÉPTIMA.- Refórmase en el Código', 48)


def _hasta_2024(n):
    k = ANTI
    pagina, t = pasaje(k, 'contratación pública.- La Contraloría General del Estado emitirá un informe', 'DÉCIMA PRIMERA.- A continuación', 25, 27)
    n._nueva('18.1', 'Art. 18.1', 'Art. 18.1.- Informe de pertinencia previo a todos los procesos de ' + t, k, pagina, n.parte('18')['ubicacion'], '18')
    n.pone_inciso('71', 0, k, '"La determinación de responsabilidades', 'DISPOSICIÓN FINAL', 27, modo='despues')
    n.anotar('26', CN26, 14, 'La Corte Nacional de Justicia fijó, como precedente obligatorio, que el plazo o término de este artículo es fatal: si vence, caduca la facultad de la Contraloría y la aprobación tardía del informe es nula. La Contraloría y los tribunales deben declararlo de oficio o a petición de parte.')
    n.anotar('56', CN56, 21, 'La Corte Nacional de Justicia fijó, como precedente obligatorio, que el plazo de ciento ochenta días de este artículo es fatal: si vence, caduca la facultad de la Contraloría para determinar la responsabilidad civil culposa y la resolución tardía es nula.')
    n.pone_inciso('45', '13. ', TRANSP, '“14. No cumplir con las disposiciones', 'SEGUNDA.- En el artículo 42', 30, modo='despues')
    k = AHORRO
    n.todo('18.1', k, '"Art. 18.1.- Informe', 'Dos.- Deróguese el artículo 55', 51, 53)
    exige(k, 53, 'Dos.- Deróguese el artículo 55.')
    n.deroga('55', k, 53, 'Art. 55.- Derogado por la Ley para el Ahorro y la Monetización.')
    n.todo('90', k, '"Art. 90.- Notificaciones', 'QUINTA.- Reformase', 53, 54)
    n.anotar('48', CN48, 25, 'La Corte Nacional de Justicia fijó, como precedente obligatorio, que el plazo de sesenta días del tercer inciso es perentorio, tanto para la destitución como para la multa: si vence, caduca la competencia de la Contraloría y la resolución tardía es nula.')


def _desde_2025(n):
    k = INTEG
    antes = {num: n.texto(num) for num in ('18.1', '30', '39')}
    veinticinco = next(x for x in n.texto('31').split('\n') if x.startswith('25. '))
    n.pone_inciso('31', '25. ', k, '25. Asesorar obligatoriamente', '2. Sustitúyase el artículo 18.1', 133)
    pagina, t = pasaje(k, 'La Contraloría General del Estado realizará los controles', '3. Sustitúyase el artículo 30', 134)
    n.poner('18.1', k, pagina, f'Art. 18.1.- {t}')
    n.todo('30', k, 'Art. 30.- Presupuesto', '4. Sustitúyase el artículo 39', 134, 135, [('ente de control;\ncomo de', 'ente de control; como de'), ('derechos de crédito.\nEn ningún', 'derechos de crédito. En ningún')])
    n.todo('39', k, 'Art. 39.- Determinación de responsabilidades', '5. Agréguese a continuación', 135, 136)
    n.entra('57', '57.1', k, 'Art. 57.1.- De la compensación', 'Quinta.- Refórmese', 136, 137)

    # Publicada en 2024, rige desde el 29 de julio de 2025: un año después (disposición final, página 76).
    k = LAVADO
    exige(k, 76, 'ÚNICA.- Esta Ley entra en vigencia en el plazo de un año posterior a su publicación')
    n.entra('23', '23.1', k, '"Artículo 23.1.- Auditoría forense', 'Artículo 23.2.-', 73, 74)
    n.entra('23.1', '23.2', k, 'Artículo 23.2.- Auditoría forense', 'Artículo 23.3.-', 74)
    n.entra('23.2', '23.3', k, 'Artículo 23.3.- Auditoría informática', 'Dos.- En el artículo 31', 74)
    n.pone_inciso('31', '38. ', k, '"38. Prestar asesoría', 'Tres.- Agregase a continuación', 74, 75, cierre='.')
    n.entra('66', '66.1', k, '"Artículo 66.1.- Examen especial', 'QUINTA.- Refórmese en la Ley', 75, arreglos=[('del 2017 ,', 'del 2017,')])

    # La Corte anuló toda la Ley de Integridad por la forma, con efectos hacia el futuro desde esta publicación (páginas 178 y 179):
    # vuelve el texto anterior. Los efectos retroactivos son solo para lo penal, la niñez y la movilidad humana.
    k = S52
    exige(k, 179, '2. Declarar la inconstitucionalidad por la forma de la Ley Orgánica de Integridad Pública')
    n.lineas('31', k, 179, '25. ', veinticinco)
    for num, t in antes.items():
        n.poner(num, k, 179, t, True)
    n.deroga('57.1', k, 179, 'Art. 57.1.- Sin efecto: la Corte Constitucional declaró inconstitucional la ley que lo agregó.')

    # La ley de contratación pública repite tres de esas cinco reformas; las de los artículos 30 y 39, no.
    k = CONTRA
    n.pone_inciso('31', '25. ', k, '“25. Asesorar obligatoriamente', '2. Sustitúyase el artículo 18.1', 104, 105)
    pagina, t = pasaje(k, '“La Contraloría General del Estado realizará los controles', '3. Agréguese a continuación', 105)
    n.poner('18.1', k, pagina, f'Art. 18.1.- {t}')
    n.parte('18.1')['epigrafe'] = ''  # el texto nuevo no trae título
    n.todo('57.1', k, '“Artículo 57.1.- De la compensación', 'SEGUNDA.- En el Código Orgánico General', 105, 106)
    n.parte('57.1')['derogado'] = False

    n.pone_inciso('2', -1, BANCOS, '"No estarán sujetas al control', 'DISPOSICIONES DEROGATORIAS', 60, modo='despues')
    n.entra('76', '', UNIF, '"Art. - Eliminación controlada', 'DISPOSICIONES GENERALES', 19, 20, etiqueta='Art. innumerado después del 76', arreglos=[
        ('Art. - Eliminación', 'Art. (...). - Eliminación'), ('fisicos', 'físicos'), ('fisica', 'física'), ('auditorias', 'auditorías'), ('de 10 previsto', 'de lo previsto')])


def locge():
    n = Contraloria()
    _hasta_2009(n)
    _hasta_2017(n)
    _hasta_2024(n)
    _desde_2025(n)
    n.fuentes = list(dict.fromkeys(n.fuentes))  # los avisos repiten la publicación
    return n
