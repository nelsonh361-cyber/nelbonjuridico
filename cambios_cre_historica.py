"""Las constituciones del Ecuador anteriores a la de 2008, con sus reformas, y cuál regía en cada fecha.

    python -X utf8 cambios_cre_historica.py      escribe normas/CRE-AAAA.json en estado borrador

El texto sale siempre de los documentos de `fuentes/`; aquí solo están las fechas, los pocos arreglos de
numeración (cada uno se aplica exactamente una vez, o falla) y la lista de reformas.
Cada constitución queda con su preámbulo, un trozo por artículo, uno por disposición transitoria y el cierre
(«Expedición y promulgación») con la fecha y las firmas.
"""
import html
import re

import pymupdf

import consolidar as c
from nucleo.lector import LIGADURAS, UNO

NOMBRE = 'Constitución Política de la República del Ecuador de {}'
CANCILLERIA = 'https://web.archive.org/web/{}id_/http://cancilleria.gob.ec/wp-content/uploads/2013/06/constitucion_{}.pdf'
CERVANTES_1845 = 'https://web.archive.org/web/20170407032130id_/http://www.cervantesvirtual.com/obra-visor/constitucion-de-la-republica-del-ecuador-sancionada-por-la-convencion-nacional-en-el-ano-de-1845/html/7c0829b6-97fb-413f-a169-b32f15e6f75c_2.html'

# año de la sigla: (año del archivo, captura, publicada o promulgada, empezó a regir, cómo se dice en la app)
TEXTOS = {
    1830: (1830, '20130820163325', '1830-09-23', '1830-09-23', 'promulgada en Riobamba el 23 de septiembre de 1830'),
    1835: (1835, '20130820224501', '1835-08-13', '1835-08-13', 'promulgada en Quito el 13 de agosto de 1835'),
    1843: (1843, '20130820173303', '1843-04-01', '1843-04-01', 'promulgada en Quito el 1 de abril de 1843'),
    1845: (1845, None, '1845-12-08', '1845-12-08', 'promulgada en Cuenca el 8 de diciembre de 1845'),
    1851: (1851, '20130820204358', '1851-02-27', '1851-02-27', 'promulgada en Quito el 27 de febrero de 1851'),
    1852: (1852, '20130820162036', '1852-09-06', '1852-09-06', 'promulgada en Guayaquil el 6 de septiembre de 1852'),
    1861: (1861, '20130820160849', '1861-04-10', '1861-04-10', 'promulgada en Quito el 10 de abril de 1861'),
    1869: (1869, '20130820180411', '1869-08-11', '1869-08-11', 'promulgada en Quito el 11 de agosto de 1869'),
    1878: (1878, '20130820171105', '1878-04-06', '1878-04-06', 'promulgada en Ambato el 6 de abril de 1878'),
    1884: (1884, '20130820183045', '1884-02-13', '1884-02-13', 'promulgada en Quito el 13 de febrero de 1884'),
    1897: (1897, '20130820140218', '1897-01-14', '1897-01-14', 'promulgada en Quito el 14 de enero de 1897'),
    1906: (1906, '20130820150317', '1906-12-23', '1906-12-23', 'promulgada en Quito el 23 de diciembre de 1906'),
    1929: (1928, '20130820212714', '1929-03-26', '1929-03-26', 'promulgada en Quito el 26 de marzo de 1929'),
    1945: (1945, '20130820184605', '1945-03-06', '1945-03-06', 'promulgada en Quito el 6 de marzo de 1945'),
    1946: (1946, '20130820182012', '1946-12-31', '1946-12-31', 'promulgada en Quito el 31 de diciembre de 1946'),
    1967: (1967, '20130820214457', '1967-05-25', '1967-05-25', 'expedida el 25 de mayo de 1967'),
    1979: (1978, '20130820224338', '1979-03-27', '1979-08-10', 'aprobada por referéndum, R.O. 800'),
    1998: (1998, '20130820225737', '1998-08-11', '1998-08-10', 'R.O. 1'),
}


def _clave(anio):
    return f'cre-{TEXTOS[anio][0]}'


for _a, (_f, _marca, _sale, _rige, _como) in TEXTOS.items():
    c.DOCS[_clave(_a)] = (_sale, f'Constitución de {_a}, {_como}', CANCILLERIA.format(_marca, _f) if _marca else CERVANTES_1845)
    if _rige != _sale:
        c.RIGE[_clave(_a)] = _rige


# ---------- leer ----------

ORDINAL = r'(?:(?:d[ée]cim|vig[ée]sim|trig[ée]sim|cuadrag[ée]sim)[oa]? ?)?(?:primer|segund|tercer|cuart|quint|sext|s[ée]ptim|octav|noven|d[ée]cim|und[ée]cim|duod[ée]cim|vig[ée]sim|trig[ée]sim|cuadrag[ée]sim)[oa]'
ARTICULO = re.compile(r'(Art(?:[íi]culo|\.)?) ?(\d+|final) ?\.? ?-+', re.I)
DISPOSICION = re.compile(rf'({ORDINAL})(?: ?\.? ?-|\.)|(\d{{1,2}})\. ?-?', re.I)
RANGOS = (r'(?:primera|segunda|tercera) parte\b|parte\b', r't[íi]tulo\b', r'cap[íi]tulo\b', r'secci[óo]n\b', r'par[áa]grafo\b|[IVX]+\. ')
SUELTO = re.compile(r'pre[áa]mbulo|disposici|art[íi]culos? (?:final|transitorio)', re.I)
CENTRADO = re.compile(r'(?:PRIMERA|SEGUNDA|TERCERA) PARTE$|T[IÍ]TULO (?:[IVX]+|PRELIMINAR)$|SECCI[OÓ]N [IVX]+$|PREAMBULO$|DISPOSICI[OÓ]N(?:ES)? (?:GENERAL|TRANSITORIA)\w*$')
CIERRE = re.compile(r'(?:Dad[ao],? en |Luis Mejía Montesdeoca|PALACIO NACIONAL)')


# Descuidos de imprenta de los archivos. Cada uno se corrige una sola vez, o la construcción falla.
ARREGLOS = {  # archivo: [(cómo sale el renglón, cómo debe leerse)]
    'cre-1835': [('Art. 14. El Gobierno', 'Art. 14.- El Gobierno'), ('Art. 25. El Senado', 'Art. 25.- El Senado'), ('Art. 85. Para la defensa', 'Art. 85.- Para la defensa')],
    'cre-1884': [('Artículo 25.- Se prohíbe la fundación', 'Artículo 35.- Se prohíbe la fundación')],
    'cre-1978': [('Art 2.- Es función', 'Art. 2.- Es función'), ('Art 86.- El número', 'Art. 86.- El número')],
}
TITULOS = {'cre-1967': ['Sección primera. De los actos legislativos en general', 'Capítulo VI. De la Junta Nacional de Planificación y Coordinación']}  # títulos impresos con letra de texto
PARTIR = {'cre-1998': ['Artículo 31.-']}  # empieza en el mismo renglón en que termina el anterior


def _arreglar(clave, filas):
    for viejo, nuevo in ARREGLOS.get(clave, []):
        x, = [x for x in filas if x['texto'].startswith(viejo)]
        x['texto'] = nuevo + x['texto'][len(viejo):]
        x['negra'] = x['negra'] and ARTICULO.match(nuevo)[0]
    for t in TITULOS.get(clave, []):
        x, = [x for x in filas if x['texto'] == t]
        x.update(grande=True, tam=14.5)
    for t in PARTIR.get(clave, []):
        x, = [x for x in filas if x['texto'].endswith(' ' + t)]
        filas.insert(filas.index(x) + 1, {**x, 'texto': t, 'negra': t, 'partida': True})
        x['texto'] = x['texto'][:-len(t)].strip()
    return filas


def _espacios(t):
    return re.sub(r'\s+', ' ', t).strip()


def renglones(pdf):
    """Cada renglón con su página, su lugar y su letra: los títulos van en letra grande y los rótulos en negrita."""
    filas, tam = [], {}
    with UNO, pymupdf.open(pdf) as doc:
        for n, p in enumerate(doc, 1):
            trozos = [s for b in p.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans'] if s['text'].strip()]
            hoja = []
            for s in sorted(trozos, key=lambda s: s['origin'][1]):
                if hoja and s['origin'][1] - hoja[-1][1] < 5:
                    hoja[-1][2].append(s)
                else:
                    hoja.append((n, s['origin'][1], [s]))
                tam[round(s['size'], 1)] = tam.get(round(s['size'], 1), 0) + len(s['text'])
            filas += hoja
    cuerpo, sale = max(tam, key=tam.get), []
    for n, y, trozos in filas:
        grupos = [[]]
        for s in sorted(trozos, key=lambda s: s['bbox'][0]):
            if grupos[-1] and s['flags'] & 16 and ARTICULO.fullmatch(s['text'].strip()):  # empieza a mitad de renglón
                grupos.append([])
            grupos[-1].append(s)
        for g in grupos:
            t, fin, negra = '', None, ''
            for s in g:
                t += (' ' if fin is not None and s['bbox'][0] - fin > 1.2 and not t.endswith(' ') else '') + s['text'].translate(LIGADURAS)
                fin = s['bbox'][2]
            for s in g:
                if not s['flags'] & 16:
                    break
                negra += s['text']
            u, letra = g[-1], 'tiro' if 'Times' in g[-1]['font'] else 'helv'
            grande = bool(g[0]['flags'] & 16) and g[0]['size'] > cuerpo + .5
            sale.append({'pag': n, 'y': y, 'x0': g[0]['bbox'][0], 'x1': u['bbox'][2] - pymupdf.get_text_length(' ', letra, u['size']) * (len(u['text']) - len(u['text'].rstrip())),
                         'sangria': len(t) - len(t.lstrip()), 'texto': _espacios(t), 'negra': _espacios(negra), 'grande': grande and not g[0]['flags'] & 2, 'portada': grande and bool(g[0]['flags'] & 2),
                         'tam': g[0]['size'], 'letra': letra, 'partida': g is not grupos[0]})
    return sale


def _corta(a, b, izq, der):
    """El renglón `a` terminó antes de tiempo: la primera palabra de `b` habría cabido, así que `b` abre párrafo."""
    if abs(a['x0'] - b['x0']) > 10 and not a['partida']:
        return True
    borde = der - (b['x0'] - izq if b['x0'] - izq > 10 else 0)
    return a['x1'] + pymupdf.get_text_length(' ' + b['texto'].split()[0], b['letra'], b['tam']) < borde - 2


def _pegar(a, b):
    return a + b if a.endswith('.-') and not re.match(r'(?:Art|\d)', a.rsplit(' ', 1)[-1]) or a.endswith('-') and b[0].islower() and not a.endswith(' -') else f'{a} {b}'


def piezas(pdf, antiguo=False):
    """[(clase, página, texto)] en orden: 'titulo', 'rotulo' (abre artículo o disposición) y 'parrafo'."""
    filas = _arreglar(pdf.stem, renglones(pdf))
    normales = [x for x in filas if not x['grande'] and not x['portada']]
    izq = sorted(x['x0'] for x in normales)[len(normales) // 5]
    cuenta = {}
    for x in normales:
        cuenta[round(x['x1'])] = cuenta.get(round(x['x1']), 0) + 1
    der = max(k for k, v in cuenta.items() if v > len(normales) / 25)
    sale, previo = [], None
    for x in filas:
        if x['portada'] or re.match(r'(?:CONSTITUCION POLITICA DEL AÑO|Decreto (?:Legislativo|Supremo) 000|1835\.$|CONSTITUCION DE 1835)', x['texto']):
            continue
        t = x['texto']
        if antiguo:  # los títulos solo se distinguen por el espacio de la izquierda
            titulo = x['sangria'] >= 7 and bool(CENTRADO.match(t))
            sigue = bool(previo and sale and sale[-1][0] == 'titulo' and x['sangria'] >= 6 and not ARTICULO.match(t) and (x['pag'] != previo['pag'] and t[:3] in ('De ', 'Del', 'DE ', 'DEL') or 0 < x['y'] - previo['y'] < 17))
            nuevo = titulo or x['sangria'] >= 5 or x['x0'] > izq + 20
        else:
            titulo = x['grande']
            sigue = bool(titulo and previo and previo['grande'] and abs(previo['tam'] - x['tam']) < .3 and _rango(t) is None and not SUELTO.match(t))
            nuevo = previo is None or previo['grande'] or titulo or _corta(previo, x, izq, der) or x['pag'] == previo['pag'] and x['y'] - previo['y'] > 20
        rotulo = not titulo and not sigue and bool(ARTICULO.match(t) if antiguo else x['negra'] and (ARTICULO.match(t) or DISPOSICION.match(x['negra'])))
        if titulo and not sigue:
            sale.append(['titulo', x['pag'], t])
        elif sigue:
            sale[-1][2] += (' ' if not antiguo or not CENTRADO.match(sale[-1][2]) else '. ') + t
        elif rotulo:
            sale.append(['rotulo', x['pag'], t])
        elif nuevo or not sale or sale[-1][0] == 'titulo':
            sale.append(['parrafo', x['pag'], t])
        else:
            sale[-1][2] = _pegar(sale[-1][2], t)
        previo = x
    return sale


def piezas_html(archivo):
    """Lo mismo para la página de la Biblioteca Virtual Cervantes (1845), que viene ya en párrafos."""
    t = re.sub(r'(?s)<(script|style).*?</\1>|<!--.*?-->', '', archivo.read_bytes().decode('utf8'))
    t = re.sub(r'(?i)<(?:br|/?p|/?div|/?h\d|/?li|/?tr)[^>]*>', '\n', re.sub(r'\s+', ' ', t))
    lineas = [_espacios(x) for x in html.unescape(re.sub(r'<[^>]+>', '', t)).split('\n')]
    lineas = [x for x in lineas if x]
    a = next(i for i, x in enumerate(lineas) if x.startswith('EN EL NOMBRE DE DIOS'))
    b = next(i for i, x in enumerate(lineas) if x.startswith('Fundación Biblioteca Virtual'))
    return [['titulo' if re.match(r'(?:Título|Sección) [IVX]+\. ', x) else 'rotulo' if ARTICULO.match(x) else 'parrafo', 1, x] for x in lineas[a:b]]


def _rango(t):
    return next((i for i, p in enumerate(RANGOS) if re.match(p, t, re.I)), None)


def _tildes(t):
    return re.sub('ecima', 'écima', re.sub('eptima', 'éptima', t)) if t.isascii() and len(t) < 9 else t


def _transitorias(niveles):
    return any(re.search('transitori', v, re.I) for v in niveles.values())


def partes(lista, antiguo=False):
    """[{num, etiqueta, ubicacion, texto, pagina}] desde las piezas de `piezas`."""
    sale, niveles, suelto = [], {}, 'Preámbulo'

    def abrir(num, etiqueta, pagina, texto):
        sale.append({'num': num, 'etiqueta': etiqueta, 'ubicacion': ' · '.join(niveles[k] for k in sorted(niveles)), 'pagina': pagina, 'lineas': [texto]})

    for clase, pag, t in lista:
        if clase == 'titulo':
            r = _rango(t)
            if SUELTO.match(t):
                t = {'PREAMBULO': 'Preámbulo'}.get(t, t.capitalize() if t.isupper() else t)
                niveles, suelto = {0: t}, t
            else:
                r = 3 if r is None else r
                niveles = {k: v for k, v in niveles.items() if k < r and not (r < 3 and SUELTO.match(v))}
                niveles[r], suelto = t.rstrip('.'), None
            continue
        if t.startswith('Presidente de la Primera Comisión'):  # aquí termina la exposición de motivos de 1977, que no es parte de la Constitución
            sale, niveles, suelto = [], {}, None
            continue
        if CIERRE.match(t) and sale and any(p['num'] for p in sale) and sale[-1]['etiqueta'] != 'Expedición y promulgación':
            niveles, suelto = {}, None
            abrir('', 'Expedición y promulgación', pag, t)
            continue
        m = ARTICULO.match(t) if clase == 'rotulo' else None
        if m and m[2].isdigit() and not (sale and sale[-1]['etiqueta'] == 'Expedición y promulgación'):
            suelto = None
            abrir(m[2], f'Art. {m[2]}', pag, t)
        elif m and m[2].lower() == 'final':
            niveles = {}
            abrir('', 'Artículo final', pag, t)
        elif clase == 'rotulo' and not m and _transitorias(niveles) or _transitorias(niveles) and re.match(rf'(?:{ORDINAL}\.-|\d+\.{"" if antiguo else "-"} ?)', t, re.I):
            d = DISPOSICION.match(t)
            suelto = None
            t = re.sub(r'^(\d+)\.-? ?', r'\1.- ', t)
            abrir('', f'Disposición transitoria {_tildes(d[1].capitalize()) if d[1] else d[2]}', pag, t)
        elif suelto:
            if sale and sale[-1]['etiqueta'] == suelto:
                sale[-1]['lineas'].append(t)
            else:
                abrir('', suelto, pag, t)
        elif sale:
            sale[-1]['lineas'].append(t)
        else:
            raise ValueError(f'página {pag}: texto sin dueño «{t[:60]}»')
    for p in sale:
        n = p.pop('lineas')
        if len(n) > 1 and (ARTICULO.fullmatch(n[0]) or DISPOSICION.fullmatch(n[0])):  # el rótulo va solo en su renglón
            n[:2] = [f'{n[0]} {n[1]}']
        p['texto'] = '\n'.join(n)
    return sale


# ---------- la norma ----------

class Constitucion(c.Norma):
    """Una constitución completa. Sus artículos no llevan título propio, así que el epígrafe queda vacío."""

    def __init__(self, anio, nombre=None):
        clave = _clave(anio)
        antiguo = anio in (1835, 1979)
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = f'CRE-{anio}', nombre or NOMBRE.format(anio), c.DOCS[clave][0], [clave], []
        lista = piezas_html(c.FUENTES / f'{clave}.html') if anio == 1845 else piezas(c.FUENTES / f'{clave}.pdf', antiguo)
        for p in partes(lista, antiguo):
            p['ubicacion'] = '' if p['ubicacion'] == p['etiqueta'] else p['ubicacion']
            self.partes.append(self._parte(p, self._version(clave, p['texto'], p['pagina'], False)))

    @staticmethod
    def _parte(p, version):
        return {'num': p['num'], 'etiqueta': p['etiqueta'], 'epigrafe': '', 'ubicacion': p['ubicacion'], 'derogado': False, 'versiones': [version]}

    def version(self, num, clave, pagina, texto, desde=None, publicado=None, nombre=None, manual=False, sin=False):
        """Agrega el texto que rigió desde una fecha (la de la publicación, si no se dice otra)."""
        v = self._version(clave, texto.strip(), pagina, manual)
        desde, publicado = desde or v['desde'], publicado or c.DOCS[clave][0]
        v['desde'] = desde
        v.pop('publicado', None)
        if publicado != desde:
            v = {'desde': desde, 'publicado': publicado, **{k: x for k, x in v.items() if k != 'desde'}}
        if nombre:
            v['fuente']['nombre'] = nombre
        if sin:
            v['sin'] = True
        p = self.parte(num)
        if p['versiones'][-1]['desde'] >= desde:
            raise ValueError(f'{self.sigla} {num}: la versión del {desde} no es posterior a la del {p["versiones"][-1]["desde"]}')
        p['versiones'].append(v)
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        self.fecha = max(self.fecha, desde)

    def aviso(self, num, clave, pagina, texto, desde=None):
        fecha, nombre, url = c.DOCS[clave]
        self.parte(num)['nota'] = {'texto': texto, 'desde': desde or c.RIGE.get(clave, fecha), 'nombre': nombre, 'url': url, 'pagina': pagina}


def _plano(t):
    """Solo las palabras, sin el rótulo del artículo ni los números o letras que marcan una lista."""
    t = re.sub(r'^(?:Art(?:[íi]culo|\.)? ?\d+(?:-[A-Z])?|[A-Za-záéíóúÁÉÍÓÚ ]+)\.? ?-+', '', t)
    t = re.sub(r'(?m)^\s*\(?(?:[a-zñ]|\d{1,2})\)?[.)]\s*', '', t)
    return [x for x in c._plano(t) if not re.fullmatch(r'\d{1,2}|[b-df-hj-n]', x)]


# ---------- 1979 y sus codificaciones ----------

CNET = 'https://constitutionnet.org/sites/default/files/'
ASAMBLEA = 'https://archivo.asambleanacional.gob.ec/uploads/r/repositorio-digital/'
c.DOCS.update({
    'cre-1980-reforma': ('1980-04-24', 'Reforma al artículo 1, sancionada el 24 de abril de 1980 (archivo del Congreso, I-79-052)', ASAMBLEA + '2/8/c/28c8356a0944905f6bc27ad9c9085d5793f3697d9bb40bca2cd8fbbb9ddd0f34/I-79-052.pdf'),
    'cre-1979-codificada-1984': ('1984-06-12', 'Codificación de 1984, R.O. 763', CNET + '1978-codificada-en-1984.pdf'),
    'cre-1979-codificada-1993': ('1993-05-05', 'Codificación de 1993, R.O. 183', CNET + '1978-codificada-en-1993.pdf'),
    'cre-1984-ro-569': ('1983-09-01', 'Reforma del R.O. 569, en «El Congreso Nacional del Ecuador 1984/86» (ILDIS)', 'https://ecuador.fes.de/fileadmin/user_upload/pdf/530%20CON8486B1984.pdf'),
    'cre-1979-codificada-1996': ('1996-01-16', 'Reformas del R.O. 863, con el texto y los números de la codificación que el Congreso aprobó el 29 de mayo de 1996', CNET + '1979-reformada-en-1996.pdf'),
    'cre-1979-codificada-1997': ('1997-02-13', 'Codificación de 1997, R.O. 2, con sus reformas hasta enero de 1998', CNET + '1978-codificada-en-1997.pdf'),
    # Ejemplares oficiales escaneados, con los que se cotejó lo anterior.
    'cn-III-95-043': ('1995-01-24', 'Reformas del Suplemento del R.O. 618 (ejemplar del Congreso, III-95-043)', ASAMBLEA + '3/8/a/38a04bd4f8a715af21ac846b104fedd607ad67972b63e3d8204b9cbce415dfde/III-95-043.pdf'),
    'cn-IV-96-075': ('1996-05-29', 'Codificación de 1996 (ejemplar del Congreso, IV-96-075)', ASAMBLEA + '4/0/b/40b3a0a0c65fd6797073b8e477c66a1c7e4c2938988b99e9ab4e07758a23fa03/IV-96-075.pdf'),
    'cn-I-97-052': ('1997-02-13', 'Codificación de 1997 (ejemplar del Congreso, I-97-052)', ASAMBLEA + '0/9/f/09f5d50af10b8041fbb6438ea71592f613e1fba0dfa04fa873f441a1903b5787/I-97-052.pdf'),
})
ORDEN = ['Primera', 'Segunda', 'Tercera', 'Cuarta', 'Quinta', 'Sexta', 'Séptima', 'Octava', 'Novena', 'Décima', 'Undécima', 'Duodécima', 'Decimotercera', 'Decimocuarta', 'Decimoquinta', 'Decimosexta', 'Decimoséptima', 'Decimoctava', 'Decimonovena',
         'Vigésima', 'Vigésima primera', 'Vigésima segunda', 'Vigésima tercera', 'Vigésima cuarta', 'Vigésima quinta']
# Las reformas de 1983 a la segunda parte (arts. 56 a 136) rigieron desde el 10/08/1984, menos las que tocaban la elección de ese año.
ELECCION_1984 = {56, 57, 58, 73, 79, 81, 124}
NOTA = re.compile(r'Nota: |(?:do|ro)(?: (?:do|ro))*$')
RENUMERADA = 'Las codificaciones de 1993 y de 1996 cambiaron los números de los artículos. Por eso, según la fecha, este mismo número puede tratar de otra materia: cada versión muestra lo que decía el artículo con este número en esa época.'


def codificacion(anio):
    """{número o etiqueta: parte} de una codificación. Las notas de reforma van aparte, en 'notas'."""
    sale, n = {}, 0
    for p in partes(piezas(c.FUENTES / f'cre-1979-codificada-{anio}.pdf')):
        lineas = p['texto'].split('\n')
        p['ubicacion'] = '' if p['ubicacion'] == p['etiqueta'] else p['ubicacion']
        p['notas'] = [x for x in lineas if NOTA.match(x)]
        p['texto'] = '\n'.join(x for x in lineas if not NOTA.match(x)).strip()
        if p['num']:
            p['num'] = re.match(r'Art[íi]culo ?(\d+(?:-[A-Z])?)', p['texto'])[1]
            p['etiqueta'] = f"Art. {p['num']}"
        elif p['etiqueta'].startswith('Disposición transitoria '):  # cada codificación escribe los ordinales a su manera
            p['etiqueta'], n = f'Disposición transitoria {ORDEN[n]}', n + 1
        k = p['num'] or p['etiqueta']
        if k == 'Expedición y promulgación' and k in sale:
            p['texto'] = f"{sale.pop(k)['texto']}\n{p['texto']}"
        if k in sale:
            raise ValueError(f'codificación de {anio}: {k} aparece dos veces')
        if k == 'Preámbulo':
            p['texto'] = p['texto'][p['texto'].index('La República del Ecuador, fiel'):]
        # El párrafo con que el Congreso cierra la codificación no es parte de la última transitoria.
        m = re.search(r'\n((?:La presente|Esta) Codificación .*)$', p['texto'], re.S) if not p['num'] and p['etiqueta'] != 'Artículo final' else None
        if m:
            p['texto'] = p['texto'][:m.start()]
            sale['Expedición y promulgación'] = {**p, 'etiqueta': 'Expedición y promulgación', 'ubicacion': '', 'texto': m[1], 'notas': []}
        sale[k] = p
    return sale


MENUDAS = {'el', 'la', 'los', 'las', 'lo', 'le', 'del', 'de', 'al', 'a', 'en', 'se', 'que', 'por', 'su'}
ERRATAS_1996 = {  # la copia de 1996 dice / el ejemplar del Congreso (IV-96-075), mirado hoja por hoja, dice lo mismo que la codificación de 1997
    '1': [('', 'islas')], '3': [('organismo', 'organismos')], '9': [('lo', 'los'), ('empresa', 'expresa')], '16': [('convenio', 'convenios')], '20': [('', 'y mas')], '22': [('', 'sexo idioma'), ('', 'necesarias'), ('', 'y eliminar'), ('a', 'o'), ('las', 'los')],
    '23': [('si', '')], '32': [('la', 'le'), ('derecho', 'derechos'), ('', 'y')], '33': [('personal', 'persona'), ('circunstancia', 'circunstancias')], '40': [('', 'pre'), ('impartan', 'imparta'), ('', 'y'), ('', 'en')],
    '41': [('politecnicas', 'politecnica'), ('pueda', 'puede'), ('le', 'la')], '42': [('detectives', 'directivos')], '43': [('', 'cultural')], '48': [('perjuicios', 'perjuicio')], '55': [('', 'sin'), ('prestar', 'presentar')],
    '66': [('publica', 'publico'), ('el', 'del')], '74': [('o', 'ni')], '77': [('', 'y'), ('la', '')], '81': [('a', 'o'), ('', 'y')], '88': [('', 'o'), ('', 'dentro')], '93': [('par', 'por')], '103': [('', 'y')],
    '123': [('determine', 'determinara')], '124': [('congreso', 'consejo'), ('ella', 'aquella')], '125': [('congreso', 'consejo')], '132': [('a', 'o')], '148': [('las', 'los')], '149': [('relativas', 'respectivas')], '150': [('provincial', 'provincias')],
    '152': [('consejos', 'concejos'), ('regimen', 'regimenes')], '153': [('', 'y'), ('ministerio', 'ministro')], '157': [('propenden', 'propender'), ('', 'y'), ('', 'las')], '158': [('par', 'por'), ('contaran', 'constaran')],
    '159': [('', 'recursos'), ('poblaciones', 'poblacionales'), ('', 'y')], '167': [('reservas', 'reserva')], '174': [('las', 'los'), ('', 'y')], '175': [('resolvera', 'resolver'), ('', 'los')], '177': [('personal', 'persona')],
    '181': [('', 'siempre'), ('presidentes', 'presidente')],
}
TEXTO_1984 = {  # renglones que la copia salta o repite, según la publicación de 1986 del texto de la reforma
    '46': [('a la comunidad cuya propiedad y gestión pertenezcan a la comunidad de personas', 'a la comunidad de personas')], '51': [('la elevación del nivel y la', 'la elevación del nivel de vida y la')],
    '141': [('de quebrantamiento comprendidos en', 'de quebrantamiento constitucional fuere uno de los funcionarios comprendidos en')],
}
TEXTO_1996 = {  # palabras mal copiadas, según el ejemplar del Congreso
    '22': [('económico, labora,', 'económico, laboral,')], '86': [('Bancario d e Presupuesto', 'Bancario y de Presupuesto')], '28': [('cometidos y vicios', 'cometidos vicios'), ('en fin, si hubiere', 'en fin, si se hubiere')], '172': [('El Tribunal a la Sala', 'El Tribunal o la Sala')], '123': [('lo establecido con la Ley', 'lo establecido en la Ley')], '129': [('requisitos quo los', 'requisitos que los')], '144': [('derecho de defensas tendrá', 'derecho de defensa, tendrá')],
    '176': [('acto declarad o', 'acto declarado')], 'Disposición transitoria Cuarta': [('en 1o posterior', 'en lo posterior')], 'Disposición transitoria Séptima': [('ocasionales pava cada', 'ocasionales para cada')],
}


def _fondo(t):
    """Palabras con contenido: dos textos con el mismo fondo no son versiones distintas."""
    return [x for x in _plano(re.sub(r'\bveinte y (?=\w)', 'veinti', t)) if x not in MENUDAS]


def _palabras(textos):
    """{palabra sin tildes: palabras como se escriben} de los textos bien copiados."""
    sale = {}
    for x in re.findall(r'[^\W\d_]+', ' '.join(textos).lower()):
        sale.setdefault(''.join(c._plano(x)), set()).add(x)
    return sale


def _cerca(a, b):
    """Dos palabras que se distinguen en una o dos letras: descuido de quien copió, no reforma."""
    fila = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        otra = [i]
        for j, y in enumerate(b, 1):
            otra.append(min(fila[j] + 1, otra[-1] + 1, fila[j - 1] + (x != y)))
        fila = otra
    return fila[-1] <= (2 if min(len(a), len(b)) > 3 else 1)


def sin_erratas(texto, limpio, palabras, vistas=()):
    """La copia de 1996 perdió tildes y tiene palabras que no existen ("quo" por "que"). Solo esas se corrigen, con la codificación de 1997 al lado; una palabra que existe se deja, aunque en 1997 diga otra cosa."""
    import difflib
    A, B = [list(re.finditer(r'\w+', t)) for t in (texto, limpio)]
    a, b = [[''.join(c._plano(m[0])) for m in x] for x in (A, B)]
    sale, fin = [], 0

    def poner(desde, hasta, nueva):
        nonlocal fin
        sale.append(texto[fin:desde] + nueva)
        fin = hasta

    def como(vieja, nueva):
        return nueva[0].upper() + nueva[1:] if vieja[0].isupper() else nueva[0].lower() + nueva[1:]

    for tipo, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tipo == 'equal':
            for x, y in zip(A[i:j], B[k:l]):
                if x[0].lower() != y[0].lower():
                    poner(x.start(), x.end(), como(x[0], y[0]))
            continue
        otras = [m for m, w in zip(B[k:l], b[k:l]) if not re.fullmatch(r'\d{1,2}|[b-df-hj-n]', w) and limpio[m.end():m.end() + 1] != ')']  # sin las letras de lista
        x, y = a[i:j], [''.join(c._plano(m[0])) for m in otras]
        if (' '.join(x), ' '.join(y)) in vistas and x != y:
            desde = A[i].start() if i < len(A) else len(texto)
            poner(desde, A[j - 1].end() if x else desde, ' '.join(m[0] for m in otras) + (' ' if not x else ''))
            continue
        for n, m in enumerate(A[i:j]):
            w = a[i + n]
            if m[0].lower() in palabras.get(w, ()) or re.fullmatch(r'\d+|[a-zñ]', w):
                continue
            if w in palabras:  # existe, pero le falta la tilde
                poner(m.start(), m.end(), como(m[0], min(palabras[w])))
            elif len(x) == len(y) and _cerca(w, y[n]):
                poner(m.start(), m.end(), como(m[0], otras[n][0]))
    t = re.sub(r' {2,}', ' ', ''.join(sale) + texto[fin:])
    return t if t[-1] in '.;:' or limpio[-1] != '.' else t.rstrip(',') + '.'


# La copia de la codificación de 1993 ya trae la reforma de enero de 1995. Aquí se deshacen sus órdenes (III-95-043), con las palabras de la codificación de 1984: (cómo dice después, cómo decía antes)
ANTES_1995 = {
    '10': [('\nLos ecuatorianos por nacimiento que adquieran una segunda nacionalidad, mantendrán la ecuatoriana.', '')],
    '11': [('declarada judicialmente; y,\n2. Por cancelación', 'declarada judicialmente;\n2. Por adquisición voluntaria de otra nacionalidad, salvo lo dispuesto en el Artículo 9; y,\n3. Por cancelación')],
    '56': [('los candidatos presentados en listas', 'los candidatos presentados por los partidos políticos reconocidos legalmente, en listas')],
    '57': [('podrán ser reelegidos. Deben', 'podrán ser reelegidos después de un período legislativo. Deben'), ('derechos de ciudadanía; y tener treinta', 'derechos de ciudadanía; estar afiliados a uno de los partidos políticos legalmente reconocidos y tener treinta'),
           ('podrán ser reelegidos.\nPara', 'podrán ser reelegidos después de un período legislativo.\nPara'), ('derechos de ciudadanía; tener veinticinco', 'derechos de ciudadanía; estar afiliado a uno de los partidos políticos legalmente reconocidos; tener veinticinco')],
    '63': [('\nLos legisladores no podrán manejar fondos del Presupuesto del Estado, fuera de los expresamente asignados para el desenvolvimiento administrativo de la Función Legislativa.', '')],
    '74': [('y podrá ser reelegido luego de transcurrido un período después de aquel para el que fue elegido.', 'y no podrá ser reelegido.')],
    '75': [('al momento de la elección; y ser elegido', 'al momento de la elección; estar afiliado a uno de los partidos políticos reconocidos legalmente; y ser elegido')],
    '80': [('República:\n1. Quien hubiere ejercido el gobierno de facto;\n2.', 'República:\n1. Quien hubiere ejercido la Presidencia de la República como titular o por subrogación definitiva;\n2. Quien hubiere ejercido el gobierno de facto;\n3.'),
           ('\n8. Los representantes', '\n9. Los representantes'), ('\n7. Quien personalmente', '\n8. Quien personalmente'), ('\n6. Quien fuere ministro o', '\n7. Quien fuere ministro o'), ('\n5. Quien fuere miembro', '\n6. Quien fuere miembro'),
           ('\n4. Quien fuere Ministro', '\n5. Quien fuere Ministro'), ('\n3. Quien hubiere ejercido la Vice', '\n4. Quien hubiere ejercido la Vice')],
    '82': [('y podrá ser reelegido luego de transcurrido un período después de aquel para e que fue elegido.', 'y no podrá ser reelegido.')],
}
ENTEROS_1995 = {'37': '37', '71': '70'}  # la reforma los sustituyó: antes decían lo mismo que en 1984 (con el número de entonces)

# Reformas que la copia de la codificación de 1997 ya trae incorporadas, según las notas que ella misma pone en cada artículo.
REFORMAS_1997 = {'1997-05-27': 'Ley 10, R.O. 73', '1997-06-09': 'Ley 11, Suplemento del R.O. 82', '1997-07-31': 'Reformas del R.O. 120', '1997-09-01': 'Ley 18, Suplemento del R.O. 142', '1997-09-05': 'Ley 19, Suplemento del R.O. 146',
                 '1997-11-21': 'Ley 38, Suplemento del R.O. 199', '1998-01-14': 'Resolución Legislativa, Suplemento del R.O. 235'}
MESES = {m: i for i, m in enumerate('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(), 1)}


def _una_vez(t, a, b):
    if t.count(a) != 1:
        raise ValueError(f'«{a[:60]}» aparece {t.count(a)} veces')
    return t.replace(a, b)


def _reforma_de(notas):
    """Fecha de la última reforma que mencionan las notas, sin contar las fes de erratas."""
    fechas = []
    for x in re.split(r'(?=Nota: )', ' '.join(notas)):
        m = re.search(r'(\d{1,2}) (?:de|del) (\w+) de (199\d)', x)
        if m and 'Errata' not in x and 'resolución del Tribunal' not in x:
            fechas.append(f'{m[3]}-{MESES[m[2].lower()]:02}-{int(m[1]):02}')
    return max(fechas, default=None)


def _numero(k):
    m = re.match(r'(\d+)(?:-([A-Z]))?$', k)
    return (int(m[1]), m[2] or '') if m else None


class Constitucion1979(Constitucion):
    def __init__(self):
        super().__init__(1979)
        self.partes = [p for p in self.partes if p['etiqueta'] != 'Exposición de motivos']

    def poner_parte(self, k, p, clave, **mas):
        """Nueva versión de un artículo o disposición, o la parte misma si todavía no existía ese número."""
        if any(k in (x['num'], x['etiqueta']) for x in self.partes):
            actual = self.parte(k)
            if actual['versiones'][-1].get('sin') or _fondo(actual['versiones'][-1]['texto']) != _fondo(p['texto']):
                self.version(k, clave, p['pagina'], p['texto'], manual=bool(p.get('retocado')), **mas)
            actual['ubicacion'] = p['ubicacion']
            return
        nueva = self._parte(p, self._version(clave, p['texto'], p['pagina'], bool(p.get('retocado'))))
        n = _numero(k)
        if n:
            i = next((i for i, x in enumerate(self.partes) if not x['num'] and i > 0 or x['num'] and _numero(x['num']) > n), len(self.partes))
        else:
            orden = [f'Disposición transitoria {x}' for x in ORDEN]
            i = next((i for i, x in enumerate(self.partes) if x['etiqueta'] == 'Expedición y promulgación' or k in orden and x['etiqueta'] in orden and orden.index(x['etiqueta']) > orden.index(k)), len(self.partes))
        self.partes.insert(i, nueva)
        v = nueva['versiones'][0]
        if mas.get('desde'):
            v['desde'] = mas['desde']
            if mas.get('publicado', mas['desde']) != mas['desde']:
                v['publicado'] = mas['publicado']
        if mas.get('nombre'):
            v['fuente']['nombre'] = mas['nombre']
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        self.fecha = max(self.fecha, v['desde'])

    def quitar_las_que_no_estan(self, estan, clave):
        for p in self.partes:
            k = p['num'] or p['etiqueta']
            if k not in estan and not p['versiones'][-1].get('sin'):
                self.version(k, clave, 1, f"{p['etiqueta']}: ya no consta en la {c.DOCS[clave][1]}.", sin=True)


def _de_1979():
    n = Constitucion1979()
    # 1980: el territorio.
    n.version('1', 'cre-1980-reforma', 2, _una_vez(n.texto('1'), 'El territorio es inalienable e irreductible.', 'El territorio es inalienable e irreductible. Comprende el de la Real Audiencia de Quito con las modificaciones introducidas por los tratados válidos, las islas adyacentes, el Archipiélago de Colón o Galápagos, el mar territorial, el subsuelo y el espacio suprayacente respectivo.'), manual=True)

    # 1983: la reforma del R.O. 569, con el texto que publicó la codificación de 1984.
    clave, cod = 'cre-1979-codificada-1984', codificacion(1984)
    for k, arreglos in TEXTO_1984.items():
        for a, b in arreglos:
            cod[k].update(texto=_una_vez(cod[k]['texto'], a, b), retocado=True)
    como = 'Reforma del R.O. 569 (01/09/1983), con el texto de la codificación de 1984, R.O. 763'
    for k, p in cod.items():
        numero = _numero(k)
        if k in ('10', '144'):  # el antiguo 144 pasó a ser el último inciso del 10 en la codificación, no en la reforma
            n.poner_parte(k, p, clave)
        elif k == '140':  # la codificación se publicó con un error en este artículo, corregido por fe de erratas
            bien = _una_vez(p['texto'], '\n2. Dos por la ciudadanía, designadas por sendos colegios electorales;\n3. Uno integrado por los alcaldes cantonales y otro, por los prefectos provinciales;\n4. Una por las centrales',
                            '\n2. Dos por la Corte Suprema de Justicia;\n3. Dos representantes por la ciudadanía, elegidos por sendos Colegios Electorales: uno integrado por los alcaldes cantonales y otro por los prefectos provinciales;\n4. Una por las centrales')
            n.version(k, 'cre-1984-ro-569', 83, bien, manual=True)
            n.version(k, clave, p['pagina'], p['texto'])
            n.version(k, 'cre-1984-ro-569', 83, bien, desde='1984-07-25', publicado='1984-07-25', nombre='Fe de erratas del R.O. 793, que repuso el texto de la reforma del R.O. 569', manual=True)
        elif numero or k == 'Preámbulo':
            numero = numero or (0, '')
            tarde = 56 <= numero[0] <= 136 and numero[0] not in ELECCION_1984
            n.poner_parte(k, p, clave, desde='1984-08-10' if tarde else '1983-09-01', publicado='1983-09-01', nombre=como)
        else:
            n.poner_parte(k, p, clave)
    n.quitar_las_que_no_estan(cod, clave)

    # 1993: codificación con las reformas de diciembre de 1992; y 1995.
    clave, cod = 'cre-1979-codificada-1993', codificacion(1993)
    de_1984, despues = codificacion(1984), {}
    for k, p in cod.items():
        cambia = _reforma_de(p['notas'])
        if (cambia == '1995-01-24') != (k in ANTES_1995 or k in ENTEROS_1995):
            raise ValueError(f'1995: el artículo {k} no está bien previsto')
        if cambia:
            despues[k], antes = p, p['texto']
            for a, b in ANTES_1995.get(k, []):
                antes = _una_vez(antes, a, b)
            if k in ENTEROS_1995:
                antes = re.sub(r'^Artículo \d+', f'Artículo {k}', de_1984[ENTEROS_1995[k]]['texto'])
            if _fondo(antes) != _fondo(n.texto(k)):
                n.version(k, clave, p['pagina'], antes, manual=True)
        else:
            n.poner_parte(k, p, clave)
    n.quitar_las_que_no_estan(cod, clave)
    for k, p in despues.items():
        n.version(k, clave, p['pagina'], p['texto'], desde='1995-01-24', publicado='1995-01-24', nombre='Reformas del Suplemento del R.O. 618, incorporadas en la codificación de 1993')

    # 1996 y 1997.
    de_1996, de_1997 = codificacion(1996), codificacion(1997)
    clave = 'cre-1979-codificada-1996'
    palabras = _palabras([x['texto'] for y in (de_1984, codificacion(1993), de_1997) for x in y.values()] + [x['versiones'][0]['texto'] for x in Constitucion(1998).partes])
    for k, p in de_1996.items():
        copia = p['texto']
        for a, b in TEXTO_1996.get(k, []):
            p['texto'] = _una_vez(p['texto'], a, b)
        if k in de_1997:
            p['texto'] = sin_erratas(p['texto'], de_1997[k]['texto'], palabras, ERRATAS_1996.get(k, ()))
        p['retocado'] = p['texto'] != copia
        n.poner_parte(k, p, clave)
    n.quitar_las_que_no_estan(de_1996, clave)
    clave = 'cre-1979-codificada-1997'
    for k, p in de_1997.items():
        cuando = _reforma_de(p['notas'])
        if k == '144':  # el Tribunal Constitucional devolvió el artículo a su texto de 1996
            uno, dos = p['texto'].split('\n')
            n.poner_parte(k, {**p, 'texto': uno}, clave)
            n.version(k, clave, p['pagina'], re.sub(r'^«Artículo \.+-', 'Artículo 144.-', dos).strip('».') + '.', desde='1997-07-16', publicado='1997-07-16', nombre='Resolución 056-1-97 del Tribunal Constitucional, R.O. 109, en la copia de la codificación de 1997')
        elif cuando:
            n.poner_parte(k, p, clave, desde=cuando, publicado=cuando, nombre=f'{REFORMAS_1997[cuando]}, en la copia de la codificación de 1997')
        else:
            n.poner_parte(k, p, clave)
    n.version('Expedición y promulgación', 'cn-I-97-052', 62, 'Dada en la ciudad de San Francisco de Quito, Distrito Metropolitano, en la Sala de Sesiones del Plenario de las Comisiones Legislativas del Congreso Nacional de Ecuador, a los dieciséis días del mes de enero de mil novecientos noventa y siete.\nDr. Fabián Alarcón Rivera, Presidente del Congreso Nacional.\nDr. J. Fabrizzio Brito Morán, Secretario General del Congreso Nacional.')
    n.quitar_las_que_no_estan({*de_1997, 'Expedición y promulgación'}, clave)
    n.fuentes += ['cn-III-95-043', 'cn-IV-96-075']
    for p in n.partes:
        if p['num'].isdigit() and 9 <= int(p['num']):
            n.aviso(p['num'], 'cre-1979-codificada-1996', 1, RENUMERADA)
    return n


def _de_1998():
    n = Constitucion(1998)
    n.version('233', 'ro-567-2002', 4, 'Artículo 233.- En cada provincia habrá un consejo provincial, con sede en su capital. Se conformará con el número de consejeros fijados por la ley, en relación directa con su población y desempeñarán sus funciones durante cuatro años. Los mismos serán elegidos por votación popular, directa y secreta, pudiendo ser reelegidos.\n' + n.texto('233').split('\n', 1)[1], manual=True)
    return n


def _de_1845():
    n = Constitucion(1845)
    v = n.parte('49')['versiones'][0]
    v['texto'], v['manual'] = _una_vez(_una_vez(v['texto'], 'a modificaciones, o a ciertas correcciones, se podrá', 'a modificaciones, se podrá'), 'Examinados las', 'Examinadas las'), True
    n.fuentes.append('cre-1845-impreso')
    n.aviso('49', 'cre-1845-impreso', 8, 'Corregido con el impreso oficial de 1845: la copia de la Biblioteca Cervantes agrega «o a ciertas correcciones», que el impreso no trae.')
    return n


def _de_1884():
    n = Constitucion(1884)
    n.aviso('35', 'cre-1884', n.parte('35')['versiones'][0]['fuente']['pagina'], 'La fuente imprime este artículo con el número 25 por error: está entre el 34 y el 36.')
    return n


c.DOCS['cre-1845-impreso'] = ('1845-12-12', 'Impreso oficial de Guayaquil, 1845 (Universidad de Londres)', 'https://repository.london.ac.uk/articles/online_resource/Constitucion_de_la_Republica_del_Ecuador_sancionada_por_la_Convencion_Nacional_en_el_a_o_de_1845/34840089/1')
c.DOCS['ro-567-2002'] = ('2002-05-02', 'Ley 2002-68, R.O. 567', c.CORTE + 'NzVlOGE5ODYtNTI3Yi00YzUzLTg0NDItZTBmZDY0ZGQ5YmNiLnBkZiJ9')


# ---------- reformas ----------

_CN = c.DOCS['cre-1979-codificada-1997'][2]
REFORMAS = {
    'CRE-1861': [
        {'fecha': '1865-10-09', 'que': 'La Cámara de Diputados debatió reformas en octubre de 1865. No hay constancia de que se aprobaran.', 'url': None, 'aplicada': False},
    ],
    'CRE-1869': [
        {'fecha': '1873-08-29', 'que': 'La Cámara de Diputados negó una reforma de los artículos 41, 42, 43 y 52.', 'url': None, 'aplicada': False},
        {'fecha': '1873-09-26', 'que': 'Ley que interpreta los artículos 52, 60 y 80. No cambió sus palabras.', 'url': 'https://lawcat.berkeley.edu/record/367034', 'aplicada': False},
    ],
    'CRE-1884': [
        {'fecha': '1887-08-06', 'que': 'Ley del Congreso de 1887 que reformó varios artículos. Existe una edición de Quito de 1887 que los marca con asterisco; no se halló su texto en línea en un sitio que se pudiera consultar.', 'url': 'https://lawcat.berkeley.edu/record/175275', 'aplicada': False},
    ],
    'CRE-1906': [
        {'fecha': '1939-02-28', 'que': 'El Congreso, que ese mes volvió a poner en vigencia la Constitución de 1906, la ajustó a las instituciones de la época: ocho ministros en vez de cinco, Contraloría en lugar del Tribunal de Cuentas y Procuraduría, entre otros puntos.', 'url': 'https://revistas.usfq.edu.ec/index.php/iurisdictio/article/download/473/575/756', 'aplicada': False},
        {'fecha': '1944-05-28', 'que': 'Entre 1939 y el 28 de mayo de 1944 tuvo más cambios e interpretaciones. Lo dice la comisión que preparó el anteproyecto de 1944, sin enumerarlos.', 'url': 'https://biblioteca.ucuenca.edu.ec/digital/files/original/c3125509a23f177ae56262692ab29c78bb3a311c.pdf', 'aplicada': False},
    ],
    'CRE-1946': [
        {'fecha': '1960-10-25', 'que': 'Reformas publicadas en el Registro Oficial del 25 de octubre de 1960. Constan en el catálogo de la Universidad de California en Berkeley; no se halló su texto en línea.', 'url': 'https://lawcat.berkeley.edu/record/1097032', 'aplicada': False},
    ],
    'CRE-1979': [
        {'fecha': '1979-08-29', 'que': 'La Cámara aprobó cambiar el primer inciso del artículo 59 (duración de sus sesiones). El Presidente la rechazó por completo el 21 de septiembre y no llegó a regir.', 'url': ASAMBLEA + 'e/d/e/edef5aef401d3bd5d19ed053e8cbc947bd84a6a60f8cb51857f1e85ad8e4a573/I-79-008.pdf', 'aplicada': False},
        {'fecha': '1980-04-24', 'que': 'Artículo 1: dice qué comprende el territorio. Es la fecha de la sanción; no se halló el número del Registro Oficial.', 'url': c.DOCS['cre-1980-reforma'][2], 'aplicada': True},
        {'fecha': '1983-09-01', 'que': 'R.O. 569: reforma amplia (94 artículos). Las de la segunda parte rigieron desde el 10 de agosto de 1984, salvo las de la elección de ese año. Se muestra con las palabras de la codificación de 1984.', 'url': c.DOCS['cre-1984-ro-569'][2], 'aplicada': True},
        {'fecha': '1983-09-27', 'que': 'Ley que interpreta el artículo 57, sobre la reelección de diputados. No cambió sus palabras. El archivo del Congreso enlaza por error otro documento.', 'url': None, 'aplicada': False},
        {'fecha': '1984-06-12', 'que': 'R.O. 763: codificación.', 'url': c.DOCS['cre-1979-codificada-1984'][2], 'aplicada': True},
        {'fecha': '1984-07-25', 'que': 'R.O. 793: fe de erratas del artículo 140, sobre el Tribunal de Garantías Constitucionales.', 'url': 'https://revistarfjpuce.edu.ec/index.php/rfj/en/article/download/573/442/2521', 'aplicada': True},
        {'fecha': '1988-09-13', 'que': 'Resolución que interpreta los artículos 101, 109, 111, 116 y 140, sobre hasta cuándo duran los magistrados y otras autoridades. No cambió sus palabras. El 22 de septiembre el Congreso dictó otra sobre sus efectos.', 'url': ASAMBLEA + '1/c/0/1c04e6599e466431f69380191122c8b93c1c0f16d3963a71ba24a0aa33bbfa21/I-88-007-R.pdf', 'aplicada': False},
        {'fecha': '1991-09-27', 'que': 'Resolución que interpreta el segundo inciso del artículo 69. No cambió sus palabras.', 'url': ASAMBLEA + 'c/2/8/c283cefec36a6ea88888b4d3b58ead93545675c12014028009dc95ae1f443d3a/IV-91-011-R.pdf', 'aplicada': False},
        {'fecha': '1992-12-23', 'que': 'Suplemento del R.O. 93: reforma de la Función Judicial (18 artículos). Regía desde esta fecha, pero aquí su texto aparece desde la codificación del 5 de mayo de 1993, porque no se halló la ley en línea.', 'url': None, 'aplicada': True},
        {'fecha': '1993-05-05', 'que': 'R.O. 183: codificación (Ley 25). Cambia los números desde el artículo 60.', 'url': c.DOCS['cre-1979-codificada-1993'][2], 'aplicada': True},
        {'fecha': '1995-01-24', 'que': 'Suplemento del R.O. 618: once artículos, tras la consulta popular de 1994 (doble nacionalidad, candidatos independientes, reelección, presupuesto).', 'url': c.DOCS['cn-III-95-043'][2], 'aplicada': True},
        {'fecha': '1995-01-12', 'que': 'Primer texto de la reforma que salió en el R.O. 863: nacionalidad, derechos, consulta popular y Función Judicial. El Presidente objetó una parte en marzo, así que no rigió como estaba.', 'url': 'https://archivo.asambleanacional.gob.ec/uploads/r/repositorio-digital/4/0/0/400c196d90e1b5a68f265a2926e2084032a2d76e8ec635e7deaaf4d126e2b3cf/III-95-044.pdf', 'aplicada': False},
        {'fecha': '1995-05-17', 'que': 'Segundo texto de esa misma reforma, después de la objeción. Aprobada ese día; rigió desde el 16 de enero de 1996.', 'url': 'https://archivo.asambleanacional.gob.ec/uploads/r/repositorio-digital/2/4/b/24b4e8ff705414af7b6f22c18e3ef2a996d0813337cd288a98b5dd76c70ffa42/III-95-108.pdf', 'aplicada': True},
        {'fecha': '1995-11-08', 'que': 'Otra parte de la reforma del R.O. 863. El Presidente la objetó en parte el 30 de noviembre, así que no rigió como estaba.', 'url': 'https://archivo.asambleanacional.gob.ec/uploads/r/repositorio-digital/1/e/0/1e01fbf7ec4a5b9b91eca2a39622782e895dae3b2344a160e9f702abf31b4cfc/IV-95-015.pdf', 'aplicada': False},
        {'fecha': '1995-12-21', 'que': 'Parte final de la reforma del R.O. 863: amparo, régimen seccional y Tribunal Constitucional, entre otras. Aprobada ese día; rigió desde el 16 de enero de 1996.', 'url': 'https://archivo.asambleanacional.gob.ec/uploads/r/repositorio-digital/d/f/8/df89f0b0ebb4d5993cd3da1f755dd60402c0bb31f6129186164eac4ce0e8869c/IV-95-041.pdf', 'aplicada': True},
        {'fecha': '1996-01-16', 'que': 'R.O. 863: reforma de 110 artículos, aprobada por partes en 1995 (enero, mayo, noviembre y diciembre). Se muestra con el texto y los números de la codificación que el Congreso aprobó el 29 de mayo de 1996.', 'url': c.DOCS['cn-IV-96-075'][2], 'aplicada': True},
        {'fecha': '1996-07-17', 'que': 'El Presidente saliente informa al Congreso entre el 2 y el 10 de agosto. Es la fecha de aprobación; no se halló la de publicación. Aquí aparece desde la codificación de 1997 (artículo 103).', 'url': ASAMBLEA + '8/9/7/897e5cfb2c1fd3437c89c7d25165220dd4b785a3b6ce03b6ae25b243283d2e2d/IV-96-117.pdf', 'aplicada': True},
        {'fecha': '1997-02-13', 'que': 'R.O. 2: codificación, con fes de erratas en los R.O. 13 y 19.', 'url': c.DOCS['cn-I-97-052'][2], 'aplicada': True},
        {'fecha': '1997-05-27', 'que': 'Ley 10, R.O. 73: requisitos de los candidatos, inmunidad de los diputados y Consejo Nacional de Desarrollo.', 'url': _CN, 'aplicada': True},
        {'fecha': '1997-06-09', 'que': 'Ley 11, Suplemento del R.O. 82: quién reemplaza al Presidente. Su disposición transitoria solo se conoce como quedó en enero de 1998.', 'url': _CN, 'aplicada': True},
        {'fecha': '1997-07-16', 'que': 'R.O. 109: el Tribunal Constitucional ordena volver al texto de 1996 en el artículo 144.', 'url': _CN, 'aplicada': True},
        {'fecha': '1997-07-31', 'que': 'R.O. 120: reformas tras la consulta popular de mayo de 1997.', 'url': _CN, 'aplicada': True},
        {'fecha': '1997-09-01', 'que': 'Ley 18, Suplemento del R.O. 142: cómo se eligen los magistrados de la Corte Suprema.', 'url': ASAMBLEA + '7/d/9/7d9e9dd6c977fa89e6c181be0e80c46fb5e2d736447fd7df095702ec154b0f58/II-97-011.pdf', 'aplicada': True},
        {'fecha': '1997-09-05', 'que': 'Ley 19, Suplemento del R.O. 146: Asamblea Nacional.', 'url': ASAMBLEA + '6/5/6/65612ab7d9563a7ecbd1f4e1bac04234dd0e10dcece71d439fd25daf7a342ea0/II-97-023.pdf', 'aplicada': True},
        {'fecha': '1997-11-21', 'que': 'Ley 38, Suplemento del R.O. 199: sectores de la economía, monopolios y huelga en servicios públicos.', 'url': ASAMBLEA + 'f/a/e/fae81f197f1963d0def5639f29be88352df38e2bce62b14e20b8786aaf906ed8/II-97-066.pdf', 'aplicada': True},
        {'fecha': '1998-01-14', 'que': 'Suplemento del R.O. 235: resolución sobre las elecciones de 1998.', 'url': _CN, 'aplicada': True},
        {'fecha': '1998-07-28', 'que': 'Dos años de duración para las autoridades del Congreso (artículo 81-A). Es la fecha de la sanción; no se halló la publicación, y la Constitución de 1998 empezó a regir trece días después.', 'url': ASAMBLEA + '5/a/3/5a3e287c4e9434245238fafe23afbf1be3ec503bb1e9945f12b5dcc3764c23b1/II-98-195.pdf', 'aplicada': False},
    ],
    'CRE-1998': [
        {'fecha': '2002-05-02', 'que': 'Ley 2002-68, R.O. 567: todos los consejeros provinciales se eligen por votación popular (artículo 233).', 'url': c.DOCS['ro-567-2002'][2], 'aplicada': True},
        {'fecha': '2004-05-06', 'que': 'Ley que interpreta el quinto inciso del artículo 208. Es la fecha que da el catálogo del Congreso; no cambió sus palabras.', 'url': None, 'aplicada': False},
    ],
}


# ---------- cuál regía ----------

HASTA = '2008-10-20'  # este día se publicó y empezó a regir la de 2008 (CRE)
TRAMOS = [  # (desde, sigla o None si no regía ninguna con certeza, nota). Las fuentes de cada fecha están en .bitacora/regl/hist/fuentes.md
    ('1830-09-23', 'CRE-1830', 'El Congreso la aprobó el 11 de septiembre y el Presidente la mandó publicar el 23. De septiembre de 1834 a enero de 1835 hubo guerra civil y dos gobiernos a la vez.'),
    ('1835-08-13', 'CRE-1835', 'La Convención la aprobó el 30 de julio y se mandó publicar el 13 de agosto.'),
    ('1843-04-01', 'CRE-1843', 'Algunas listas la cuentan desde el 31 de marzo, cuando se aprobó; se mandó publicar el 1 de abril.'),
    ('1845-06-18', None, 'Cayó el Presidente Flores tras la revolución de marzo y gobernó una junta provisional hasta la nueva Constitución. La última había sido la de 1843.'),
    ('1845-12-08', 'CRE-1845', 'Se aprobó el 3 de diciembre y se mandó publicar el 8.'),
    ('1850-06-10', None, 'Gobierno de hecho de Diego Noboa hasta la Constitución de 1851. La última había sido la de 1845.'),
    ('1851-02-27', 'CRE-1851', 'Se aprobó el 25 de febrero y se mandó publicar el 27.'),
    ('1851-07-17', None, 'Golpe de José María Urbina, que gobernó como jefe supremo hasta la Constitución de 1852. La última había sido la de 1851.'),
    ('1852-09-06', 'CRE-1852', 'Se aprobó el 30 de agosto y se mandó publicar el 6 de septiembre. Es la de 1845 con reformas.'),
    ('1859-08-31', None, 'Renunció el Presidente Robles y hubo hasta cuatro gobiernos a la vez; desde 1860 mandó un gobierno provisional. La última había sido la de 1852.'),
    ('1861-04-10', 'CRE-1861', 'Se aprobó el 10 de marzo y se mandó publicar el 10 de abril.'),
    ('1869-01-16', None, 'Golpe de Gabriel García Moreno, que gobernó de hecho hasta la Constitución de 1869. La última había sido la de 1861.'),
    ('1869-08-11', 'CRE-1869', 'Se aprobó el 9 de junio y se mandó publicar el 11 de agosto, después de una votación popular.'),
    ('1876-12-18', 'CRE-1861', 'El 8 de septiembre de 1876 Guayaquil desconoció la Constitución de 1869, nombró jefe supremo a Ignacio de Veintemilla y puso en vigor la de 1861. El Presidente Borrero siguió gobernando desde Quito, con la de 1869, hasta diciembre.'),
    ('1878-04-06', 'CRE-1878', 'Se mandó publicar el 6 de abril.'),
    ('1882-03-26', None, 'Veintemilla se declaró dictador y siguió una guerra con varios gobiernos hasta la Constitución de 1884. La última había sido la de 1878. El día exacto del golpe no se pudo confirmar en dos fuentes.'),
    ('1884-02-13', 'CRE-1884', 'Se aprobó el 4 de febrero y se mandó publicar el 13.'),
    ('1895-08-23', None, 'Triunfó la revolución liberal, que había empezado en Guayaquil el 5 de junio y desconoció la Constitución anterior. Eloy Alfaro gobernó como jefe supremo hasta la de 1897. La última había sido la de 1884.'),
    ('1897-01-14', 'CRE-1897', 'Se mandó publicar el 14 de enero.'),
    ('1906-01-16', None, 'Alfaro derrocó al Presidente García y gobernó como jefe supremo hasta la nueva Constitución. La última había sido la de 1897.'),
    ('1906-12-23', 'CRE-1906', 'Se aprobó y se mandó publicar el mismo día.'),
    ('1925-07-10', 'CRE-1906', 'Tras la revolución del 9 de julio, la junta de gobierno la declaró vigente en lo que no se opusiera a sus fines. Lo mismo hizo la Asamblea el 9 de octubre de 1928, hasta aprobar la nueva.'),
    ('1929-03-26', 'CRE-1929', 'Se aprobó y se mandó publicar el mismo día.'),
    ('1935-09-26', 'CRE-1906', 'Los militares dieron el poder a Federico Páez, que dejó de lado la de 1929 y declaró vigente la de 1906 en lo que no se opusiera a sus reformas. El general Enríquez hizo lo mismo desde octubre de 1937.'),
    ('1938-12-02', 'CRE-1906', 'La Asamblea aprobó ese día una Constitución nueva y el gobierno dijo aplicarla durante dos meses, pero nunca se publicó en el Registro Oficial. El Congreso la descartó en febrero de 1939, así que aquí se muestra la de 1906. Los historiadores discuten si la de 1938 llegó a regir.'),
    ('1939-02-02', 'CRE-1906', 'El Congreso declaró vigente la de 1906 y no la de 1938. Las fuentes hablan de los primeros días de febrero, sin coincidir en el día.'),
    ('1944-05-29', 'CRE-1906', 'Cayó el Presidente Arroyo del Río. José María Velasco Ibarra anunció que seguía vigente la de 1906, en lo que no se opusiera a la revolución, hasta que se reuniera la Asamblea.'),
    ('1945-03-06', 'CRE-1945', 'Se mandó publicar y cumplir el 6 de marzo. Un autor dice que rigió desde enero de 1946, pero el decreto de promulgación no pone plazo.'),
    ('1946-03-30', None, 'El Presidente Velasco Ibarra desconoció la de 1945 y gobernó de hecho hasta la nueva. No se halló el decreto, por lo que no se puede asegurar qué texto dejó vigente.'),
    ('1946-12-31', 'CRE-1946', 'Se aprobó el mismo día. Dice que rige desde que se publique en el Registro Oficial, y el decreto que ordenó publicarla es de ese día.'),
    ('1947-08-23', 'CRE-1906', 'El coronel Carlos Mancheno derrocó a Velasco Ibarra y declaró vigente la de 1906. Duró diez días.'),
    ('1947-09-02', 'CRE-1946', 'Cayó Mancheno y volvió el orden de la Constitución de 1946.'),
    ('1963-07-11', None, 'Una junta militar derrocó al Presidente Arosemena y gobernó por decretos. Las fuentes no coinciden en si la de 1946 dejó de regir ese día, y no se halló el decreto. La última había sido la de 1946.'),
    ('1966-03-30', 'CRE-1946', 'Cayó la junta el 29 de marzo. El Presidente provisional Clemente Yerovi, y después Otto Arosemena, gobernaron sujetos a la de 1946 hasta la nueva Constitución. No se halló el decreto.'),
    ('1967-05-25', 'CRE-1967', 'Se publicó ese día en el R.O. 133, y desde entonces rigió.'),
    ('1970-06-22', 'CRE-1946', 'Velasco Ibarra asumió todos los poderes, dejó de lado la de 1967 y puso en vigencia la de 1946 (Decreto Supremo 1, R.O. 1 del 22 de junio de 1970).'),
    ('1972-02-15', 'CRE-1945', 'Las Fuerzas Armadas tomaron el poder y declararon vigente la de 1945 en lo que no se opusiera a sus fines (R.O. 1 del 16 de febrero de 1972). Dos obras dicen que se suspendió en 1974; el triunvirato militar la volvió a declarar vigente en enero de 1976.'),
    ('1979-08-10', 'CRE-1979', 'El pueblo la aprobó en referéndum el 15 de enero de 1978 y se publicó el 27 de marzo de 1979 (R.O. 800), pero rigió desde que asumió el nuevo Presidente, el 10 de agosto de 1979.'),
    ('1998-08-10', 'CRE-1998', 'Se aprobó el 5 de junio y se publicó el 11 de agosto (R.O. 1), pero ella misma dice que rige desde que asumió el nuevo Presidente, el 10 de agosto.'),
]


def regia(dia):
    """(sigla o None, nota) de la constitución que regía ese día, antes de la de 2008."""
    halladas = [t for t in TRAMOS if t[0] <= dia < HASTA]
    return halladas[-1][1:] if halladas else None


def revisar(normas):
    """Los tramos van en orden, sus siglas existen y ninguna empieza a usarse antes de que exista su texto."""
    fechas, porsigla = [t[0] for t in TRAMOS], {n.sigla: n for n in normas}
    if fechas != sorted(set(fechas)) or fechas[-1] >= HASTA:
        raise ValueError('Los tramos no están en orden')
    if not {t[1] for t in TRAMOS} - {None} == set(porsigla) or not set(REFORMAS) <= set(porsigla):
        raise ValueError('Hay siglas que sobran o faltan')
    for sigla, n in porsigla.items():
        primera = min(v['desde'] for p in n.partes for v in p['versiones'])
        if next(t[0] for t in TRAMOS if t[1] == sigla) != primera:
            raise ValueError(f'{sigla}: su primer tramo no coincide con su texto ({primera})')


for _a in TEXTOS:  # las que no están arriba no tuvieron reformas de las que se haya hallado constancia
    REFORMAS.setdefault(f'CRE-{_a}', [])
    REFORMAS[f'CRE-{_a}'].sort(key=lambda x: x['fecha'])
REFORMAS = dict(sorted(REFORMAS.items()))


TECLEO = {  # letras cambiadas en la copia, evidentes por la frase. Cada una tiene que aparecer: si no, la copia cambió y hay que mirarla otra vez
    ('CRE-1869', '102'): [('abolido e1 jurado', 'abolido el jurado')],
    ('CRE-1929', '83'): [('Dirigir 2las negociaciones', 'Dirigir las negociaciones')],
    ('CRE-1979', '19'): [('lo previsito en', 'lo previsto en'), ('atención o repuestas', 'atención o respuestas')],
    ('CRE-1979', '27'): [('educación se inspirara en', 'educación se inspirará en')],
    ('CRE-1979', '33'): [('los derechas políticos', 'los derechos políticos')],
    ('CRE-1979', '41'): [('télefagrafistas', 'telegrafistas')],
    ('CRE-1979', '45'): [('justicia social afán de asegurar', 'justicia social a fin de asegurar')],
    ('CRE-1979', '61'): [('Comisiones se ocuparan', 'Comisiones se ocuparán'), ('el ejercicio do cualesquiera', 'el ejercicio de cualesquiera'), ('El sector do la', 'El sector de la')],
    ('CRE-1979', '78'): [('en casó de emergencia', 'en caso de emergencia'), ('para el Estadio', 'para el Estado')],
    ('CRE-1979', '83'): [('en el arden allí', 'en el orden allí')],
    ('CRE-1979', '125'): [('Cooporación Financiera', 'Corporación Financiera'), ('civil y hacendaría', 'civil y hacendaria'), ('acto legistivo', 'acto legislativo')],
    ('CRE-1979', '126'): [('Las Fueras Armadas', 'Las Fuerzas Armadas')],
    ('CRE-1979', '137'): [('juzgar las cunetas', 'juzgar las cuentas')],
}


def _tecleo(normas):
    for (sigla, num), cambios in TECLEO.items():
        parte = next(p for n in normas if n.sigla == sigla for p in n.partes if p['num'] == num)
        for a, b in cambios:
            con = [v for v in parte['versiones'] if a in (v.get('texto') or '')]
            if not con:
                raise ValueError(f'{sigla} {num}: ya no aparece «{a}»')
            for v in con:
                v.update(texto=v['texto'].replace(a, b), manual=True)
    return normas


def historicas():
    """Todas las constituciones de 1830 a 1998, en orden."""
    especiales = {1845: _de_1845, 1884: _de_1884, 1979: _de_1979, 1998: _de_1998}
    return _tecleo([especiales.get(a, lambda a=a: Constitucion(a))() for a in TEXTOS])


if __name__ == '__main__':
    todas = historicas()
    revisar(todas)
    for norma in todas:
        d = norma.guardar()
        print(d['sigla'], sum(bool(p['num']) for p in d['articulos']), 'artículos,', len(d['articulos']), 'partes, última versión', d['ultima_reforma'], d['estado'])
