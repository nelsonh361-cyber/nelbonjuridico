"""Convierte un PDF de ley en artículos con su página."""
import re
import threading
import unicodedata
from collections import Counter

import pymupdf

from . import conocidas
from . import ocr

UNO = threading.RLock()  # PyMuPDF no admite varios hilos a la vez
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
ROMANOS = 'I II III IV V VI VII VIII IX X XI XII'.split()
LIGADURAS = str.maketrans({'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl', '\u00ad': '', '\u00a0': ' ', '\u2003': ' ', '\u2002': ' '})
# Algunos PDF guardan el texto en la zona privada de Unicode: \uf041 es una "A".
LIGADURAS = {**LIGADURAS, **{0xF000 + n: bytes([n]).decode('cp1252', 'ignore') for n in range(0x20, 0x100)}}

_PIE = re.compile(r'^(https?://edicioneslegales\.com\.ec/?.*|P[áa]g(?:ina|\.)? ?\d+ de \d+|\d+ de \d+|Todos los derechos reservados\. Prohibida.*'
                  r'|Piense en el medio ambiente.*|Este documento ha sido descargado de las bases de datos de LEXIS.*|www\.lexis\.com\.ec)$', re.I)
_ART = re.compile(r'^\s*(?:Art(?:[íi]culo|s?\s?\.)|ART(?:[ÍI]CULO|\.))\s*(\(?\.\.+\)?(?:\s*\(\d+\))?|[Ii]nnumerado|\.?\d+(?:\.\d+)*(?:[-.]?[a-zA-Z](?=\.))?)\s*(.*)$')
_NCI = re.compile(r'^\s*(\d{3}-\d{2}|(?:[1-6]00|40\d|410)(?!-))\s+(?:- )?([A-ZÁÉÍÓÚÑ].*)$')  # 402-01 y también el grupo 402
_DISP = re.compile(r'^\s*((?:DISPOSICI[ÓO]N(?:ES)?|Disposici[óo]n(?:es)?)\s+(?:GENERAL|TRANSITORIA|REFORMATORIA|DEROGATORIA|FINAL|INTERPRETATIVA|General|Transitoria|Reformatoria|Derogatoria|Final|Interpretativa)\w*)\b(.{0,60})$')
_TITULO = re.compile(r'^\s*((?:LIBRO|T[ÍI]TULO|CAP[ÍI]TULO|SECCI[ÓO]N|PAR[ÁA]GRAFO|Libro|T[íi]tulo|Cap[íi]tulo|Secci[óo]n|Par[áa]grafo)\s+(?:[IVXLC]+|\d+|[ÚUúu]nic[oa]|ÚNIC[OA]|(?i:preliminar|primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|quint[oa]|sext[oa]|s[ée]ptim[oa]|octav[oa]|noven[oa]|d[ée]cim[oa]))(?![a-zA-Záéíóú]).{0,160})$')


def sin_tildes(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))


def normal(t):
    return re.sub(r'\s+', ' ', sin_tildes(t).lower())


def fecha_iso(t):
    """Primera fecha del texto en AAAA-MM-DD, o None."""
    t = normal(t)
    m = re.search(r'\b(\d{4})-(\d{2})-(\d{2})\b', t)
    if m:
        return m[0]
    m = re.search(r'\b(\d{1,2})[-.]([ivx]+)[-.](\d{4})\b', t)
    if m and m[2].upper() in ROMANOS:
        return f'{m[3]}-{ROMANOS.index(m[2].upper()) + 1:02}-{int(m[1]):02}'
    m = re.search(r'\b(\d{1,2})(?: de |-)([a-z]{3,10})\.?(?:,? del? |-| )(\d{4})\b', t)
    if m:
        for i, mes in enumerate(MESES):
            if mes.startswith(m[2]) or (m[2] == 'setiembre' and i == 8):
                return f'{m[3]}-{i + 1:02}-{int(m[1]):02}'
    return None


def paginas(pdf, cache_ocr=None):
    """Texto de cada página; las escaneadas pasan por OCR. Devuelve (textos, cuántas por OCR)."""
    with UNO, pymupdf.open(pdf) as doc:
        if doc.needs_pass:
            raise RuntimeError('El PDF tiene contraseña')
        textos, escaneadas = [], []
        # En las copias de Lexis "Art. 7" viene después de su primera línea: se ordena por posición.
        ordenar = 'bases de datos de LEXIS' in re.sub(r'\s+', ' ', doc[0].get_text()) if len(doc) else False
        for n, p in enumerate(doc):
            t = (_por_posicion(p) if ordenar else p.get_text()).translate(LIGADURAS)
            textos.append(t)
            if len(t.strip()) < 260:
                area = sum(abs(pymupdf.Rect(i['bbox']) & p.rect) for i in p.get_image_info())
                if area > 0.3 * abs(p.rect):
                    escaneadas.append(n)
    if escaneadas:
        for n, t in ocr.leer_paginas(pdf, escaneadas, cache_ocr).items():
            if len(t) > len(textos[n]):
                textos[n] = t
    return textos, len(escaneadas)


def _por_posicion(pagina):
    """Líneas de arriba abajo, uniendo los pedazos que están a la misma altura."""
    pedazos = [(l['bbox'], ''.join(x['text'] for x in l['spans'])) for b in pagina.get_text('dict')['blocks'] for l in b.get('lines', [])]
    filas = []
    for caja, t in sorted(pedazos, key=lambda x: (x[0][1] + x[0][3]) / 2):
        medio = (caja[1] + caja[3]) / 2
        if filas and abs(filas[-1][0] - medio) < 4:
            filas[-1][1].append((caja[0], t))
        else:
            filas.append((medio, [(caja[0], t)]))
    return '\n'.join(' '.join(t.strip() for _, t in sorted(f)) for _, f in filas)


def limpiar(textos):
    """Quita encabezados y pies repetidos. Devuelve [[líneas] por página]."""
    hojas = [[re.sub(r'[ \t]+', ' ', x).strip() for x in t.split('\n')] for t in textos]
    cuenta = Counter(re.sub(r'\d+', '#', x) for h in hojas for x in set([*h[:4], *h[-4:]]) if len(x) > 8)
    repetidas = {x for x, c in cuenta.items() if len(hojas) >= 6 and c > 0.4 * len(hojas)}
    return [[x for x in h if x and not _PIE.match(x) and not (re.sub(r'\d+', '#', x) in repetidas and not _ART.match(x))] for h in hojas]


def _numero(t):
    m = re.match(r'\.?(\d+)', t)
    return int(m[1]) if m else None


def _es_articulo(m, previo):
    """Distingue el inicio de un artículo de una cita que cayó al inicio de la línea."""
    n, resto = _numero(m[1]), m[2]
    cerca = previo is None and (n or 0) <= 3 or previo is not None and n is not None and previo <= n <= previo + 12
    if n is None:
        return bool(re.match(r'[.\s]*[-–—]|\(?[A-Z(]', resto))
    if re.match(r'\.?\s?[-–—]|\.\s*[-–—]', resto):
        return True
    if not resto or re.match(r'\.?$', resto):
        return cerca
    return cerca and bool(re.match(r'[.:]\s*["“(A-ZÁÉÍÓÚ¿]', resto))


def _epigrafe(resto):
    """"Interpretación.- Los procedimientos…" -> "Interpretación"."""
    t = re.sub(r'^[\s.:]*[-–—]*\s*', '', re.sub(r'\s+', ' ', resto))
    m = re.match(r'([A-ZÁÉÍÓÚÑ¿][^.:]{2,160}?)\s?\.?\s?[-–—](?=[\s(A-Z])', t)
    if m and len(m[1].split()) <= 20:
        return m[1].strip()
    m = re.match(r'([A-ZÁÉÍÓÚÑ][^.:,;]{2,70})\.\s+(?=[A-ZÁÉÍÓÚÑ(])', t)
    return m[1].strip() if m and len(m[1].split()) <= 7 else ''


def trozos(hojas):
    """Divide en artículos: [{etiqueta, num, epigrafe, ubicacion, texto, pagina}]."""
    res, actual, previo, ubic, vistos, enteros = [], None, None, '', set(), set()
    lineas = [(n, x) for n, h in enumerate(hojas, 1) for x in h]
    nci = sum(bool(_NCI.match(x)) for _, x in lineas) > 20

    def abrir(etiqueta, num, pagina, texto, epigrafe=None):
        nonlocal actual
        actual = {'etiqueta': etiqueta, 'num': num, 'epigrafe': epigrafe, 'ubicacion': ubic, 'lineas': [texto], 'pagina': pagina}
        res.append(actual)

    abrir('Encabezado', '', 1, '', '')
    for pag, x in lineas:
        m = None if nci else _ART.match(x)
        if m and _es_articulo(m, previo):
            n = _numero(m[1])
            num = m[1].strip('.') if n is not None else ''
            if n is None:
                abrir(f'Art. innumerado (después del {previo})' if previo else 'Art. innumerado', '', pag, x)
            elif previo and (n < previo and (num in vistos or n in enteros or n - 1 not in enteros) or n > previo + 150):
                # Otra norma transcrita dentro de esta (resoluciones, transitorias, reformas).
                abrir(f'Art. {num} (otra numeración)', '', pag, x)
            else:
                previo = n
                vistos.add(num)
                enteros.add(n)
                abrir(f'Art. {num}', num, pag, x)
            continue
        m = _NCI.match(x) if nci else None
        if m:
            abrir(f'Norma {m[1]}', m[1], pag, x, m[2].strip())
            continue
        m = _DISP.match(x)
        if m and (m[1].isupper() or len(x) < 60) and not re.match(r'.*[a-z]{4,}.*', m[2]):
            abrir(x.strip(' .-:').capitalize(), '', pag, x, '')
            continue
        m = _TITULO.match(x)
        if m and not x.endswith((',', ';')) and (len(x) < 110):
            ubic = x.strip()
        actual['lineas'].append(x)
    for t in res:
        while len(t['lineas']) > 1 and _TITULO.match(t['lineas'][-1]):
            t['lineas'].pop()
        t['texto'] = re.sub(r'^(Art\. \S+) \.-', r'\1.-', _unir(t.pop('lineas')))
        if t['epigrafe'] is None:
            t['epigrafe'] = _epigrafe(_ART.match(t['texto'].split('\n')[0])[2] if _ART.match(t['texto'].split('\n')[0]) else '')
    res = [t for t in res if t['texto'].strip()]
    if sum(bool(t['num']) for t in res) < 4:  # oficios, manuales, circulares: por página
        return [{'etiqueta': f'Página {n}', 'num': '', 'epigrafe': '', 'ubicacion': '', 'texto': _unir(h), 'pagina': n} for n, h in enumerate(hojas, 1) if h]
    return res


def _unir(lineas):
    """Vuelve a armar los párrafos que el PDF cortó por línea."""
    sale = []
    for x in lineas:
        if not x:
            continue
        nuevo = re.match(r'(?:\d{1,2}[.)]|[a-zñ]{1,2}[.)]|[-•·]|Nota:|Concordancias?:|Que,|\(?[ivx]+\))\s?', x)
        if sale and not nuevo and not re.search(r'[.:;”"]$', sale[-1]):
            sale[-1] = sale[-1][:-1] + x if re.search(r'[a-záéíóúñ]-$', sale[-1]) and x[0].islower() else f'{sale[-1]} {x}'
        else:
            sale.append(x)
    return '\n'.join(sale)


def datos(archivo, textos, hojas):
    """Nombre, sigla, fechas y vigencia según la primera página y el nombre del archivo."""
    nombre_archivo = re.sub(r'\.pdf$', '', archivo, flags=re.I)
    inicio = re.sub(r'\s+', ' ', ' '.join(textos[:2]))[:6000]
    # Solo el título: los considerandos ya nombran otras leyes.
    portada = re.split(r'\bconsiderando|\bel pleno\b|\ben ejercicio de|\ben uso de', normal(' '.join(' '.join(h) for h in hojas[:2])[:900]))[0]
    nombre = re.sub(r'(?i)[-_ ]*(?:v\d+)?[-_]?signed|\(\d\)|_?\d{6,}', ' ', nombre_archivo)
    d = {'sigla': '', 'nombre': re.sub(r'[_\s]+', ' ', nombre).strip(' -_'), 'publicacion': '', 'reforma': None, 'reforma_txt': '', 'hasta': None, 'tipo': 'documento'}
    codificada = re.search(r'Normativa: ?Vigente|[úu]ltima (?:reforma|modificaci[óo]n): ?\d|Estado: ?(?:Vigente|Reformado)', inicio, re.I)
    m = re.search(r'Año [IVX]+ ?[-–] ?N[º°o] ?(\d+)[^“"]{0,160}?(Quito,[^“"]{5,60}?\d{4})', inicio[:500])
    if codificada:
        d['tipo'] = 'ley'
        for sigla, patron in conocidas.PATRON.items():
            if patron.search(portada):
                halla = conocidas.menciones(portada)
                d['sigla'] = halla[0][2]
                break
        m2 = re.search(r'[ÚU]ltima [Rr]eforma: ?(.{5,110}?\d{1,2}[-.][IVX]+[-.]\d{4})', inicio) or re.search(r'[úu]ltima (?:reforma|modificaci[óo]n): ?(\d{4}-\d{2}-\d{2})', inicio, re.I) \
            or re.search(r'[ÚU]ltima modificaci[óo]n: ?(\d{1,2}-\w{3}\.?-\d{4})', inicio)
        if m2:
            d['reforma_txt'], d['reforma'] = m2[1], fecha_iso(m2[1])
        m3 = re.search(r'((?:\w+ )?(?:Suplemento|Edici[óo]n \w+)? ?(?:del )?Registro Oficial No\. ?\d+ ?, \d{1,2} de \w+ (?:de )?\d{4})', inicio) \
            or re.search(r'Fecha de publicación: ?(\d{4}-\d{2}-\d{2})', inicio, re.I) or re.search(r'(Registro Oficial Suplemento \d+ de \d{1,2}-\w{3}\.?-\d{4})', inicio)
        if m3:
            d['publicacion'] = m3[1].strip()
    elif m:
        d['tipo'] = 'registro'
        d['publicacion'] = f'Registro Oficial N.º {m[1]}, {m[2]}'
        d['reforma'] = fecha_iso(m[2])
        for sigla, patron in conocidas.PATRON.items():
            if re.search(r'expid\w+ (?:el|la|las|los) (?:' + patron.pattern + ')', portada):
                d['sigla'], d['tipo'] = sigla, 'ley'
    m = re.search(r'\bDE[-_ ]?308\b', nombre_archivo)
    if m:
        d['sigla'], d['tipo'] = 'DE 308', 'ley'
    if d['sigla']:
        d['nombre'] = conocidas.NOMBRE[d['sigla']]
    m = re.search(r'vigente hasta (\d{4}-\d{2}-\d{2})', nombre_archivo)
    if m:
        d['hasta'] = m[1]
    return d


def leer(pdf, cache_ocr=None):
    textos, por_ocr = paginas(pdf, cache_ocr)
    hojas = limpiar(textos)
    d = datos(pdf.name, textos, hojas)
    return {**d, 'paginas': len(textos), 'ocr': por_ocr, 'trozos': trozos(hojas)}
