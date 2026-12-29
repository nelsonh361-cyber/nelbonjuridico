"""El Reglamento General a la LOSNCP de 2022 (Decreto 458, R.O. 87-2S), con todas sus reformas en orden de fecha.

Rigió del 20/08/2022 (dos meses después de publicado, según el Decreto 488) al 28/10/2025 (Decreto 193).
El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Los decretos publicados como imagen se leyeron varias veces, a distinto tamaño, y cada palabra es la que dio la mayoría:
esa lectura está en `fuentes/transcripcion-CLAVE.txt`. Lo que aun así quedó mal leído se corrige en `_letras` y en ERRATAS.
"""
import re

import consolidar as c
from nucleo import lector

SIGLA = 'RGLOSNCP-2022'
NOMBRE = 'Reglamento General a la Ley Orgánica del Sistema Nacional de Contratación Pública (2022)'
c.DOCS.update({
    '87-2S': ('2022-06-20', 'Decreto Ejecutivo 458, Segundo Suplemento del R.O. 87', c.CORTE + 'YTFmYTg1NWUtMTJmZC00MzBmLTg1ZTYtOTQ1MTg1NzRlMzRkLnBkZiJ9'),
    '104-2S': ('2022-07-13', 'Decreto Ejecutivo 488, Segundo Suplemento del R.O. 104', c.CORTE + 'YjBjNTUzYzEtYTE1MS00MDZjLWFhODctOWUwYWNlMWQwNzdhLnBkZiJ9'),
    '138-S': ('2022-08-31', 'Decreto Ejecutivo 550, Suplemento del R.O. 138', c.CORTE + 'ZGQxYjk0OTAtZmRhNi00ZTUxLWI0ZjEtYmRkNDhjOWRkZmMwLnBkZiJ9'),
    '171-2S': ('2022-10-18', 'Decreto Ejecutivo 572, Segundo Suplemento del R.O. 171', c.CORTE + 'NzRlZGU1OTEtZTNmZi00NjljLWFiMmItN2ZiZjhmNjllNWQ4LnBkZiJ9'),
    '174-S': ('2022-10-21', 'Decreto Ejecutivo 581, Suplemento del R.O. 174', c.CORTE + 'MjZmZjI2MTctMjMxZi00ZjY0LTkyYTEtNDhlNDEwZTFmOWJlLnBkZiJ9'),
    '186-3S': ('2022-11-10', 'Decreto Ejecutivo 586, Tercer Suplemento del R.O. 186', c.CORTE + 'MjkwMmIzYjItZTJkNS00ODFkLTlkNmItZGMwYTY2YzZkYTAzLnBkZiJ9'),
    '253-S': ('2023-02-17', 'Decreto Ejecutivo 649, Suplemento del R.O. 253', c.CORTE + 'NDg0NGMxNzItMmFhMS00NzM3LTkxZTctYzRmNjAwMmZkOWE5LnBkZiJ9'),
    '381-3S': ('2023-08-24', 'Decreto Ejecutivo 847, Tercer Suplemento del R.O. 381', c.CORTE + 'YzkzYWQzZWEtYTA5Mi00MTkwLThkOGQtMGU1ZTkxZDgyODc0LnBkZiJ9'),
    '524-3S': ('2024-03-22', 'Decreto Ejecutivo 206, Tercer Suplemento del R.O. 524', c.CORTE + 'ZTYyNmE2ZDAtNTQ5Ny00OWMyLWI1OTUtM2RiOTE4NDIxZmU4LnBkZiJ9'),
    '539-2S': ('2024-04-15', 'Fe de erratas del Decreto 206, Segundo Suplemento del R.O. 539', c.CORTE + 'NmZjZDljOGUtMzAzMC00ZGYwLWI2MTEtNDg0Y2M3MTFmZDM5LnBkZiJ9'),
    '549-3S': ('2024-05-01', 'Decretos Ejecutivos 238 y 239, Tercer Suplemento del R.O. 549', c.CORTE + 'ZTYwMWFlOGYtMjMzZC00MWYxLWIyZWYtYmQzYjFkMzc1Yjk4LnBkZiJ9'),
    '600-3S': ('2024-07-15', 'Decreto Ejecutivo 333, Tercer Suplemento del R.O. 600', c.CORTE + 'MDkzMzc4ZmMtYWU3NC00NjI2LWJjZDctYjBhMzc2NzUwNTgyLnBkZiJ9'),
    '19-5S': ('2025-04-14', 'Decreto Ejecutivo 595, Quinto Suplemento del R.O. 19', c.CORTE + 'MjFjZTQxZTgtMmZiNy00NTAzLWE3MzgtZGFjODUyZWE4N2JjLnBkZiJ9'),
    '44-5S': ('2025-05-22', 'Decreto Ejecutivo 636, Quinto Suplemento del R.O. 44', c.CORTE + 'ODU0YjMyMDAtMzJjYS00NTM5LTg2ODUtMDk1YWJiOGViZDQyLnBkZiJ9'),
    '87-3S': ('2025-07-23', 'Decreto Ejecutivo 57, Tercer Suplemento del R.O. 87', c.CORTE + 'NzI2NmFjNjctOWI5Mi00ODM1LWJhYTItNjBjNTBhNmMwN2M5LnBkZiJ9'),
    '96-4S': ('2025-08-05', 'Fe de erratas del Decreto 57, Cuarto Suplemento del R.O. 96', c.CORTE + 'MDY5ZDhmYTAtYzgyMS00NzZjLWIzMWItNzVjZjllZjAyZjlkLnBkZiJ9'),
})
# La disposición final decía «un mes»; el artículo 14 del Decreto 488 la cambió a «dos meses» antes de que rigiera.
c.RIGE.update({'87-2S': '2022-08-20', '104-2S': '2022-08-20'})


# ---------- leer ----------

ESCANEADAS = {'87-2S', '104-2S', '138-S', '171-2S', '174-S', '186-3S', '253-S', '524-3S', '549-3S', '600-3S', '19-5S', '44-5S', '96-4S'}
_LEIDOS = {}
ERRATAS = {  # {clave: {página: [(cómo quedó leído, cómo dice la página)]}}
    '87-2S': {
        21: [('sus subsidiarias y empresas l) Empresas públicas mercantiles,', 'l) Empresas públicas mercantiles, sus subsidiarias y empresas de economía mixta;'), ('d) Ferias inclusivas; de economía mixta;', 'd) Ferias inclusivas;'), ('4. ínfima', '4. Ínfima')],
        23: [('terminación del contrato; Cualquier documento requerido que suponga autorización para la realización de los 25.', 'terminación del contrato; y,\n25. Cualquier documento requerido que suponga autorización para la realización de los')],
        30: [('utilizan de "normalizados", "categorizados" o forma indistinta las palabras "homologados", "estandarizados",', 'utilizan de forma indistinta las palabras "homologados", "estandarizados", "normalizados", "categorizados" o')],
        40: [("Y' 7.", 'y,\n7.')], 41: [('relacionadps', 'relacionados')], 43: [('c ntratación', 'contratación')], 61: [('podrá: l) declarar desierto, 0 2)', 'podrá: 1) declarar desierto, o 2)')], 62: [('Se;undo', 'Segundo')], 69: [('sobre l,', 'sobre 1,'), ('sobres I y', 'sobres 1 y')],
        93: [('En caso dg', 'En caso de')], 27: [('todos los documentos presentado', 'todos los documentos presentados')], 47: [('relativa a las etapas el', 'relativa a las etapas del')],
        53: [('incorporación de nuevo productos', 'incorporación de nuevos productos')], 91: [('mínimo de tres (3) máximo', 'mínimo de tres (3) y máximo')],  # tapado por la rúbrica del pie
        101: [('. Original', '1. Original')], 51: [('catálogo electrónico. n', 'catálogo electrónico.')], 73: [('conforme 10 10 previsto', 'conforme lo previsto')], 99: [('contratante: 10', 'contratante:')], 132: [('\n353.- Suspensión', '\nArtículo 353.- Suspensión')],
        105: [('Pr = l/Co+p3Dl/Do+p4El/Eo... pnzl/Zo + pxXl/Xo).', 'Pr = Po(p1B1/Bo+p2C1/Co+p3D1/Do+p4E1/Eo... pnz1/Zo + pxX1/Xo).'), ('Pr Valor', 'Pr = Valor'), ('pl = Coeficiente', 'p1 = Coeficiente')],
        106: [('Bl = Sueldos', 'B1 = Sueldos'), ('CI, DI, EI,...ZI', 'C1, D1, E1,...Z1'), ('XI = Índice', 'X1 = Índice')],
    },
    # Los números de orden que quedaron al margen, y palabras que la lectura votada perdió. Cada una se miró en la página.
    '524-3S': {
        47: [('recurrir a fuentes', 'recurrir a otras fuentes'), ('2. artículo. En ningún', 'artículo. En ningún'), ('someterán las normas', 'someterán a las normas')], 48: [('3. Pública, los requisitos', 'Pública, los requisitos'), ('artículo 2 de la no se', 'artículo 2 de la LOSNCP, no se')],
        49: [('4. 5. 6. de la Ventanilla', 'de la Ventanilla')], 50: [('7. 8. como peculado', 'como peculado')], 51: [('b. i) Adquisición', 'i) Adquisición')], 52: [('fecha y hora de: l) apertura', 'fecha y hora de: 1) apertura')], 55: [('regule el Esta', 'regule el SERCOP. Esta')], 59: [('presentes futuros', 'presentes y futuros')],
        54: [('asociaciones. el', 'asociaciones, el')], 62: [('0,000013', '0,000015'), ('Estado, fin de que', 'Estado, a fin de que'), ('información y o documentación', 'información y/o documentación')], 63: [('Art. 70 1. . - Informe', 'Art. 70.1.- Informe')], 66: [('lafecha limite', 'la fecha límite')], 67: [('ambiental 10 largo', 'ambiental a lo largo')],
        74: [('adquisición, desarrollo, mantenimiento', 'adquisición, desarrollo, mantenimiento')], 76: [('O. por el PIE', '0.0000005 por el PIE'), ('así como informe', 'así como un informe'), ('platqfonnas', 'plataformas')],
        78: [('Amhito', 'Ámbito')], 79: [('l. 2. 3. 4. 5. 6. La máxima', '1. La máxima')],
        90: [('fisiccunente', 'físicamente'), ('directcunente', 'directamente')], 92: [('"Publicación o, conforme', '"Publicación", o, conforme')], 91: [('l. 2 3. 4. De forma', '1. De forma'), ('platqforma', 'plataforma')], 93: [('TÍTULO r', 'TÍTULO V'), ('"Publicación o, conforme', '"Publicación", o, conforme')], 94: [('b. "En los contratos', '"En los contratos')], 95: [('103. 104. 105. por el', 'por el'), ('no mayor diez', 'no mayor a diez')],
        99: [('competente: o.', 'competente; o,')], 97: [('técnicos conforme las', 'técnicos conforme a las'), ('Cada una de las partes nombrará', '1. Cada una de las partes nombrará'), ('EI tercer miembro será', '2. EI tercer miembro será'), ('Cuando un miembro de la JRD deba ser sustituido por fallecimiento, renuncia o 4.', '4. Cuando un miembro de la JRD deba ser sustituido por fallecimiento, renuncia o'), ('nombrado de la forma', 'nombrado de la misma forma')],
        98: [('108. 109. 110. 111. 5. Cuando', '5. Cuando')], 101: [('compras públicas de fármacos', 'compras públicas de fármacos')],
    },
    '600-3S': {46: [('rejerencial', 'referencial'), ('sinuden', 'simulen'), ('existan u lugar', 'existan a lugar')], 48: [('"Publicación " siendo', '"Publicación", siendo')]},
    '253-S': {7: [('al menos "A \'', 'al menos "A"')]},
    '138-S': {4: [('l) Contratación directa:', '1) Contratación directa;')], 8: [('Sistema "Nacional', 'Sistema Nacional')], 13: [('I x 1.000 000', '1 x 1.000')], 16: [("'Nacional", 'Nacional')]},
    '104-2S': {5: [('economiq', 'economía'), ('a través del Portal publicará', 'a través del Portal COMPRASPÚBLICAS, publicará')]},
}


def _letras(t):
    """Errores repetidos del reconocimiento de letras: "EI" por "El", "10 que" por "lo que", "ve:" por "vez"…"""
    for a, b in (
            (r'\bE[Il/](?=\s)', 'El'), (r'\bUnic', 'Únic'), (r'\be[Ii/](?=\s)', 'el'), (r'\b([0O])(?= (?:lo|10|2\)))', 'o'), (r'(?<=\s)a/(?=\s)', 'al'), (r'\bdc\b', 'de'), (r'\b([Uu]na) (?:ve|se):', r'\1 vez'), (r'\bJue:', 'Juez'), (r'(?<=\s)_?v(?=\s)', 'y'),
            (r'(?<!artículo )(?<!numeral )(?<!número )(?<![\d.$] )(?<![\d$])\b10(?=\s(?!días|horas|años|meses|por ciento|de |y |hasta |a |del )[a-záéíóúñ])', 'lo'), (r'(?<=[a-záéíóú,]) 10(?=\s(?:que|cual|siguiente|declarará|se)\b)', ' lo'),
            (r'\bcaho\b', 'cabo'), (r'\b1 8(?= (?:y|del)\b)', '18'), (r'\b23 1(?= del)', '231'), (r'\b10(?=\s(?:Civil|Contencioso)\b)', 'lo'), (r'\bartículo I I\b', 'artículo 11'), (r'\b(artículo|numeral|número|incisos?|numerales|números|sobres?|Artículo) [Il]\b(?!\))', r'\1 1'), (r'\bde I (?=día)', 'de 1 '), (r'\(\s?[lI]\s?\)', '(1)'), (r'\b[Il] x [lI1]\.\s?000', '1 x 1.000'), (r'\((\d) (\d) ?(\d?)\)', r'(\1\2\3)'), (r'\( ?1 80 ?\)', '(180)'),
            (r'\b(artículos?|Art\.|número) (\d) (\d) (\d)\b', r'\1 \2\3\4'), (r'\b(artículos?|Art\.|número) (\d) (\d\d?)\b', r'\1 \2\3'), (r'\b(artículos?|Art\.|número) (\d\d) (\d)\b', r'\1 \2\3'),
            (r'\b(\d+)\. ?[lI]\b', r'\1.1'), (r'(?<=\d)\(\)', '0'), (r'(?<=\s)[.,](?=JRD|Juntas)', ''), (r'\b(la|de|su|en|para|el|lo)\.(?=f)', r'\1 '),
            (r'COMPRAS ?P[UÚ]BLICAS', lambda m: m[0].replace('U', 'Ú')), (r'(?<=[a-záéíóúñ)])\. (?=(?!y/o)[a-záéíóú])', ', '), (r'\b([TC])([ií])tulo\b', lambda m: m[1] + ('í' if m[1] == 'T' else 'i') + 'tulo'), (r'\bCap[ií]tulo\b', 'Capítulo'),
            (r'\b([Aa])rticulo', r'\1rtículo'), (r'\bPolicia\b', 'Policía'), (r'\bIndice\b', 'Índice'), (r'\bAmbito\b', 'Ámbito'), (r'\bfisic', 'físic'), (r'\bjuridic', 'jurídic'), (r'\bespecific([ao]s?)\b', r'específic\1'), (r'\bafin(es)?\b', r'afín\1'),
            (r'\bpublico\b', 'público'), (r'\bafínes\b', 'afines'), (r'\bO\. ?0', '0.0'), (r'(?m)^(["“]?)[lI] ?\.(?=\s|$|-)', r'\g<1>1.'), (r'(?m)^[lI] ?[lI1] ?[.,](?=\s)', '11.'), (r'(?m)^(["“]?)[l1I],', r'\g<1>1.'), (r'(?m)^(\d),(?=\s[A-ZÁÉÍÓÚ])', r'\1.'),
            (r'(?<=[a-záéíóú)]): (?=(?:y/o|y|o|salvo|sin perjuicio|para|así|siempre y|a excepción|ni|de todo lo|procurando que|además|el que|quien|sin que)\b)', '; '), (r'(?m)(?<=[a-záéíóúA-ZÚ)]): (y|o)([,.]?)$', lambda m: f'; {m[1]},'), (r'\s+(["”])(?=\s*(?:$|[.,;\n]))', r'\1'), (r'\. ?-(?=[A-ZÁÉÍÓÚ])', '.- '), (r'(?<=[a-záéíóú])\. -(?=\s)', '.-'),
    ):
        t = re.sub(a, b, t)
    return t


def _listas(lineas):
    """En las enumeraciones, "h)" después de "a)" es "b)", y los dos puntos antes del literal siguiente son punto y coma."""
    antes = signo = None
    for i, x in enumerate(lineas):
        m = re.match(r'(["“]?)([a-zñ]|\d{1,2})([.)])(?=\s)', x)
        if not m:
            continue
        previa = next((j for j in range(i - 1, -1, -1) if lineas[j]), i)
        actual = m[2]
        if actual == 'h' and antes == 'a' and signo == m[3]:
            actual = 'b'
            lineas[i] = f'{m[1]}b{x[len(m[1]) + 1:]}'
        if actual == '1' and antes == 'k':  # la letra ele, leída como uno
            actual = 'l'
            lineas[i] = f'{m[1]}l{x[len(m[1]) + 1:]}'
        sigue = antes and (antes.isdigit() and actual.isdigit() and int(actual) == int(antes) + 1 or not antes.isdigit() and not actual.isdigit() and ord(actual) == ord(antes) + 1)
        if sigue and lineas[previa].endswith(':'):
            lineas[previa] = lineas[previa][:-1] + ';'
        antes, signo = actual, m[3]
    return lineas


def _digital(clave):
    """{página: texto} de un decreto con letra digital: los renglones vacíos del PDF separan los párrafos."""
    textos, _ = lector.paginas(c.FUENTES / f'ro-{clave}.pdf', c.AQUI / '.bitacora' / 'ocr' / f'{clave}.json')
    textos = [re.sub(r'[\x00-\x09\x0b-\x1f]', ' ', t) for t in textos]
    cabeza = re.compile(r'(?:Lunes|Martes|Miércoles|Jueves|Viernes),? \d+ de \w+ del? \d{4}|.*Suplemento N[º°] ?\d+(?: ?- ?Registro Oficial)?|[\u0370-\u03ff\ue000-\uf8ff\s]+')
    return {n: '\n'.join(re.sub(r'\s+', ' ', x).strip() for x in t.split('\n') if not x.strip() or x.strip() not in (str(n), str(n - 1)) and not cabeza.fullmatch(x.strip())) for n, t in enumerate(textos, 1)}  # algunas páginas llevan además la numeración del decreto


# En la letra cursiva el punto y coma se leyó como dos puntos. Se miró cada caso en la página; los dos puntos verdaderos no están aquí.
PUNTO_Y_COMA = {
    '253-S': {5: ['fortuito: debidamente']},
    '524-3S': {51: ['reclamos presentados:'], 69: ['de artesano: por'], 73: ['de armamento: y'], 74: ['operación: que', 'hardware: y'], 76: ['seleccionado: señalando', 'jurídico: el valor'], 78: ['exterior: acuñación', 'conmemorativas: refinamiento', 'preciosos: investigaciones'], 82: ['inclusión: sin'], 87: ['incluido en el contrato: (iii)', 'incluidos en el contrato: (iv)', 'cronograma: (v)'], 97: ['Pública: 10 previsto']},
}


def documento(clave, desde=1, hasta=None):
    """[(página, renglón)] de una publicación, ya corregida. Un renglón vacío es fin de párrafo."""
    if clave not in _LEIDOS:
        if clave in ESCANEADAS:
            partes = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{clave}.txt').read_text('utf8'))
            paginas = {int(n): t for n, t in zip(partes[1::2], partes[2::2])}
        else:
            paginas = _digital(clave)
        sale = []
        for n, t in paginas.items():
            signos = [(x, x.replace(':', ';')) for x in PUNTO_Y_COMA.get(clave, {}).get(n, [])]
            for mal, bien in ERRATAS.get(clave, {}).get(n, []) + signos:
                t, veces = re.subn(_flexible(mal), lambda _, x=bien: x, t)
                if veces != 1:
                    raise ValueError(f'{clave}, página {n}: «{mal[:60]}» aparece {veces} veces')
            sale += [(n, x.strip()) for x in (_letras(t) if clave in ESCANEADAS else t).split('\n')]
        if clave in ESCANEADAS:
            sale = list(zip([n for n, _ in sale], _listas([x for _, x in sale])))
        _LEIDOS[clave] = sale
    return [(n, x) for n, x in _LEIDOS[clave] if n >= desde and (hasta is None or n <= hasta)]


_ROTULO = re.compile(r'["“]?(?:\d{1,2}(?:\.\d{1,2})?[.)]-?|[a-zñ][.)]|[-•·]|\(?[ivx]{2,4}\)|[ivx]{1,4}\.)\s')


def unir(lineas):
    """Vuelve a armar los párrafos: uno nuevo empieza después de un renglón vacío o con un numeral."""
    sale, previa, vacio, ultimo = [], '', False, {True: '', False: ''}
    for x in lineas:
        if not x:
            vacio = True
            continue
        m = None if x.startswith('- ') and previa.endswith('.') else _ROTULO.match(x + ' ')  # "Epígrafe." y "- Texto" en renglones distintos
        este = re.sub(r'\W', '', m[0]) if m else ''
        otro = ultimo[este.isdigit()]
        seguido = este and otro and (este.isdigit() and int(este) == int(otro) + 1 or len(este) == len(otro) == 1 and este.isalpha() and ord(este) == ord(otro) + 1)
        rotulo = m and (seguido or re.search(r'(?:[.:;”"\'´]|[,;:] ?[yoe],?)$', previa))
        # Un renglón vacío a mitad de frase es un salto de página o un espacio del papel, no un párrafo.
        corte = vacio and not x.startswith('- ') and re.search(r'[.:;”"\'´]$|[,;:] ?[yoe],?$', previa) and not (x[0].islower() and not m)
        if sale and not rotulo and not corte:
            sale[-1] = sale[-1][:-1] + x if re.search(r'[a-záéíóúñ]-$', sale[-1]) and x[0].islower() else f'{sale[-1]} {x}'
        else:
            sale.append(x)
            if este:
                ultimo[este.isdigit()] = este
        previa, vacio = x, False
    t = c.ordenar('\n'.join(sale))
    t = re.sub(r'(?<=[a-z])/ (?=[a-z])', '/', re.sub(r'\( (?=\d)', '(', t))
    return re.sub(r'(?<=[a-záéíóú)])\. ?- (?=[A-ZÁÉÍÓÚ])', '.- ', re.sub(r' +([,;.])(?=\s|$)', r'\1', t))


def _flexible(marca):
    return r'\s+'.join(re.escape(p) for p in marca.split())


def crudo(clave, empieza, termina=None, desde=1, hasta=None, incluye=False, cual=None):
    """(página, renglones) desde `empieza` (incluido) hasta `termina` (sin incluirlo, salvo `incluye`)."""
    junto, inicio = '', []
    for n, x in documento(clave, desde, hasta):
        inicio.append((len(junto), n))
        junto += x + '\n'
    halladas = list(re.finditer(_flexible(empieza), junto))
    if not halladas or len(halladas) != 1 and cual is None:
        raise ValueError(f'{clave}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a = halladas[cual or 0].start()
    b = len(junto)
    if termina:
        m = re.compile(_flexible(termina)).search(junto, a + (len(empieza) if incluye else len(empieza) // 2))
        if not m:
            raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
        b = m.end() if incluye else m.start()
    return next(n for i, n in reversed(inicio) if i <= a), junto[a:b].strip().split('\n')


def _comillas(t):
    """Quita las comillas con las que el decreto encierra el texto nuevo, no las que son parte de él."""
    t = re.sub(r'^["“\'\s]+', '', t.strip())
    t = re.sub(r'(?<=[a-záéíóú0-9.,;:)])\s*[”"\'´]+\s*[.,;]?\s*$', lambda m: '”' if t.count('“') > t.count('”') - 1 and m[0].strip()[0] == '”' else ('"' if m[0].strip()[0] == '"' and t.count('"') % 2 == 0 else ''), t)
    return t.strip()


def cita(clave, empieza, termina=None, **k):
    """(página, texto) del documento oficial entre dos marcas, ya en párrafos."""
    pagina, lineas = crudo(clave, empieza, termina, **k)
    return pagina, _comillas(unir(lineas))


# ---------- la norma ----------

_CABEZA = re.compile(r'^["“]?(?:T[ÍI]TULO|CAP[ÍI]TULO|Secci[oó]n|SECCI[OÓ]N|Par[áa]grafo|Apartado) (?:[IVX]+|1+|(?i:primer[oa]|segund[oa]|tercer[oa]|cuart[oa]|quint[oa]|sext[oa]|s[ée]ptim[oa]|octav[oa]|noven[oa]|d[ée]cim[oa]|[úu]nica)(?: [A-Z][a-z]+)?)$')
_NOMBRE = {'T': 'Título', 'C': 'Capítulo', 'S': 'Sección', 'P': 'Parágrafo', 'A': 'Apartado'}
ORDINALES = ['PRIMERA', 'SEGUNDA', 'TERCERA', 'CUARTA', 'QUINTA', 'SEXTA', 'SÉPTIMA']


class Reglamento(c.Norma):
    """El texto de 2022 y las órdenes con las que lo cambian los decretos: por artículo, por inciso y por numeral."""

    def __init__(self):
        k = '87-2S'
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = SIGLA, NOMBRE, c.DOCS[k][0], [k], []
        lineas = documento(k, 18, 136)
        corte = [next(i for i, (q, x) in enumerate(lineas) if q > 133 and x.startswith(m)) for m in ('DISPOSICIONES GENERALES', 'DISPOSICIONES TRANSITORIAS', 'DISPOSICIÓN DEROGATORIA', 'DISPOSICIÓN FINAL', 'Dado en el Palacio')]
        self._articulos(k, lineas[:corte[0]])
        for clase, a, b in (('general', corte[0], corte[1]), ('transitoria', corte[1], corte[2])):
            espera, inicios = 0, []
            for i in range(a + 1, b):
                if espera < 7 and re.match(ORDINALES[espera] + r'\.-', lineas[i][1]):
                    inicios.append(i)
                    espera += 1
            for i, f in zip(inicios, [*inicios[1:], b]):
                nombre = lineas[i][1].split('.')[0].capitalize()
                self._nueva('', f'Disposición {clase} {nombre}', unir([x for _, x in lineas[i:f]]), k, lineas[i][0], 'Disposiciones generales' if clase == 'general' else 'Disposiciones transitorias')
        v = self.parte('269')['versiones'][0]  # las definiciones de la fórmula van una por renglón
        v['texto'] = re.sub(r' (?=(?:p1|p2, p3, p4\.\.\. pn|px) = )', '\n', v['texto'])
        self._nueva('', 'Disposición derogatoria única', unir([x for _, x in lineas[corte[2] + 1:corte[3]]]), k, lineas[corte[2]][0], 'Disposición derogatoria')
        self._nueva('', 'Disposición final', unir([x for _, x in lineas[corte[3] + 1:corte[4]]]), k, lineas[corte[3]][0], 'Disposición final')

    def _articulos(self, k, lineas):
        lugar, titulos, cuerpo, espera, en_titulo = {}, [], [], 1, None

        def cerrar():
            if cuerpo:
                self._nueva(str(espera - 1), f'Art. {espera - 1}', unir([x for _, x in cuerpo]), k, cuerpo[0][0], self._lugar(lugar_de))
        lugar_de = {}
        for p, x in lineas:
            if re.match(rf'(?:Artículo|Art\.) {espera}\s?\.\s?-', x):
                cerrar()
                for letra, numero, nombre in titulos:
                    for menor in 'TCSPA'['TCSPA'.index(letra):]:
                        lugar.pop(menor, None)
                    lugar[letra] = (numero[0].upper() + numero[1:], ' '.join(nombre))
                lugar_de, titulos, cuerpo, en_titulo = dict(lugar), [], [(p, re.sub(rf'^(?:Artículo|Art\.) {espera}\s?\.\s?-\s*', f'Artículo {espera}.- ', x))], None
                espera += 1
            elif _CABEZA.match(x):
                en_titulo = (x[0].upper(), re.sub(r'^1+$', lambda m: 'I' * len(m[0]), x.split(' ', 1)[1]), [])
                titulos.append(en_titulo)
            elif en_titulo:
                en_titulo[2].append(x)
            elif cuerpo:
                cuerpo.append((p, x))
        cerrar()
        if espera != 362:
            raise ValueError(f'El reglamento tiene 361 artículos y se leyeron {espera - 1}')

    @staticmethod
    def _lugar(lugar):
        donde = ', '.join(f'{_NOMBRE[a]} {lugar[a][0]}' for a in 'TCSPA' if a in lugar)
        return f'{donde}. {lugar[[a for a in "TCSPA" if a in lugar][-1]][1]}'

    def _nueva(self, num, etiqueta, texto, clave, pagina, ubicacion, tras=None):
        p = {'num': num, 'etiqueta': etiqueta, 'epigrafe': c._titulo(texto) if num else '', 'ubicacion': ubicacion, 'derogado': False, 'versiones': [self._version(clave, texto, pagina, False)]}
        self.partes.insert(self.partes.index(self.parte(tras)) + 1 if tras else len(self.partes), p)
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        self.fecha = max(self.fecha, c.DOCS[clave][0])

    def poner(self, num, clave, pagina, texto, manual=False):
        """Lo que cambió el Decreto 488 nunca rigió como se publicó en junio: su texto ocupa el lugar del primero."""
        p, antes = self.parte(num), len(self.parte(num)['versiones'])
        super().poner(num, clave, pagina, texto, manual)
        v = p['versiones']
        if len(v) > antes and v[-1]['desde'] == v[-2]['desde']:
            del v[-2]
        v[-1].pop('sin', None)
        if p['derogado']:  # vuelve a tener texto
            p['derogado'], p['epigrafe'] = False, c._titulo(texto) if p['num'] else ''

    def lineas(self, num, clave, pagina, i, texto, modo='cambia', cuantos=1):
        """El inciso `i` (su posición o su comienzo), o los `cuantos` desde él, cambia por `texto`; o el texto entra antes o después."""
        x = self.texto(num).split('\n')
        if isinstance(i, str):
            iguales = [n for n, y in enumerate(x) if y.startswith(i)]
            if len(iguales) != 1:
                raise ValueError(f'{num}: {len(iguales)} incisos empiezan con «{i}»')
            i = iguales[0]
        i = i if i >= 0 else len(x) + i
        x[i + (modo == 'despues'):i + {'cambia': cuantos, 'despues': 1, 'antes': 0}[modo]] = texto.split('\n') if texto else []
        self.poner(num, clave, pagina, '\n'.join(x), True)

    def parrafo(self, num, clave, i, empieza, termina=None, modo='cambia', cuantos=1, **k):
        pagina, t = cita(clave, empieza, termina, **k)
        self.lineas(num, clave, pagina, i, _rotulo(num, t) if modo == 'cambia' and i == 0 else t, modo, cuantos)

    def entero(self, num, clave, empieza, termina, **k):
        """El artículo se sustituye completo."""
        pagina, t = cita(clave, empieza, termina, **k)
        self.poner(num, clave, pagina, _rotulo(num, t))

    def suma(self, tras, num, clave, empieza, termina, ubicacion=None, **k):
        """Artículo nuevo después de otro."""
        pagina, t = cita(clave, empieza, termina, **k)
        self._nueva(num, f'Art. {num}', _rotulo(num, t), clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def serie(self, tras, nums, clave, termina, ubicacion=None, **k):
        """Varios artículos nuevos seguidos. Cada uno empieza con "Art. N" y acaba donde empieza el siguiente."""
        for x, sigue in zip(nums, [*nums[1:], None]):
            self.suma(tras, x, clave, _inicio(clave, x, **k), _inicio(clave, sigue, **k) if sigue else termina, ubicacion, **k)
            tras = x

    def disposicion(self, nombre, clave, empieza, termina, clase='general', **k):
        """Disposición nueva al final de su grupo, o texto nuevo de una que ya existe."""
        pagina, t = cita(clave, empieza, termina, **k)
        etiqueta = f'Disposición {clase} {nombre}'
        if any(p['etiqueta'] == etiqueta for p in self.partes):
            return self.poner(etiqueta, clave, pagina, t)
        grupo = [p for p in self.partes if p['etiqueta'].startswith(f'Disposición {clase} ')]
        self._nueva('', etiqueta, t, clave, pagina, grupo[-1]['ubicacion'], grupo[-1]['etiqueta'])
        return None

    def deroga(self, num, clave, pagina):
        p = self.parte(num)
        self.poner(num, clave, pagina, f"{'Artículo ' + num if p['num'] else p['etiqueta']}.- Eliminado por el {c.DOCS[clave][1]}.".replace('Eliminado', 'Eliminado' if p['num'] else 'Eliminada'), True)
        p['derogado'], p['epigrafe'], p['versiones'][-1]['sin'] = True, 'Eliminado' if p['num'] else 'Eliminada', True

    def anotar(self, num, clave, pagina, texto):
        super().anotar(num, clave, pagina, texto)
        self.fuentes = list(dict.fromkeys(self.fuentes))

    def lugar(self, nums, viejo, nuevo):
        """Cambia el nombre de la sección en la ubicación de esos artículos."""
        for x in nums:
            p = self.parte(x)
            if viejo not in p['ubicacion']:
                raise ValueError(f"{x}: «{viejo}» no está en «{p['ubicacion']}»")
            p['ubicacion'] = p['ubicacion'].replace(viejo, nuevo)


def _inicio(clave, num, **k):
    """Cómo empieza ese artículo en el decreto: "Art. 286.1.- Solicitud"."""
    junto = '\n'.join(x for _, x in documento(clave, k.get('desde', 1), k.get('hasta')))
    halladas = re.findall(rf'(?m)^["“”\s]*((?:Artículo|Art\.) ?{re.escape(num)}(?![\dAB.]*\d)[^\n]{{0,40}})', junto)
    if len(halladas) != 1:
        raise ValueError(f'{clave}: el artículo {num} empieza {len(halladas)} veces')
    return halladas[0]


def _rotulo(num, t):
    """El encabezado de siempre: "Art. 9.I.-" o "Artículo 9.1. -" queda "Artículo 9.1.- "."""
    return re.sub(r'^(?:Art[íi]culo|Art)\s?\.?\s*[-–]?\s*\d+(?:\.\s?\d+)?[AB]?\s*\.?\s*[-–—]*\s*', f'Artículo {num}.- ', t, count=1)


# ---------- 2022: antes de que empiece a regir y en los primeros meses ----------

def _hasta_2022(n):
    k = '104-2S'  # Decreto 488: rige junto con el reglamento, el 20/08/2022
    n.lineas('10', k, 3, 'h) Repuestos o accesorios', 'h) Repuestos o accesorios y proveedor único;')
    n.entero('61', k, 'Artículo 61.- Requisitos', 'Artículo 3.- Sustitúyase')
    n.entero('62', k, 'Artículo 62.- Devolución', 'Artículo 4.- Sustitúyase')
    n.entero('65', k, 'Artículo 65.- Emisión', 'Artículo 5.- Sustitúyase')
    n.parrafo('70', k, '5. ', '5. Contrataciones fuera del ámbito', 'Artículo 6.- Sustitúyase')
    n.parrafo('139', k, 0, 'Artículo 139.- Procedimiento', 'Artículo 7.- Sustitúyase')
    n.parrafo('141', k, '1. ', '1. Se invitará a todos los proveedores', 'Artículo 8.- Sustitúyase', cuantos=2)
    n.parrafo('142', k, '1. ', '1. La entidad contratante, a través del Portal', 'Artículo 9.- Refórmese')
    n.lugar(['196', '197'], 'REPUESTOS O ACCESORIOS', 'REPUESTOS O ACCESORIOS Y PROVEEDOR ÚNICO')
    n.parrafo('274', k, 1, 'La suma total de las cuantías', 'Artículo 11.- Sustitúyase')
    n.entero('329', k, 'Artículo 329.-', 'Artículo 12.- Sustitúyase')
    n.parrafo('343', k, 0, 'Artículo 343.- De la Admisión', 'Artículo 13.- A continuación')
    n.disposicion('Octava', k, 'OCTAVA.- La Contraloría', 'Artículo 14.- En la Disposición', 'transitoria')
    n.cambiar('Disposición final', k, 6, 'un mes', 'dos meses')

    k = '138-S'  # Decreto 550
    n.cambiar('3', k, 4, 'Para la importación de bienes', 'Para la importación de bienes o contratación de servicios')
    n.parrafo('4', k, 0, 'Artículo 4.- De la adquisición de bienes a través', 'Artículo 3.- En el artículo 10')
    x = n.texto('10').split('\n')
    n.parrafo('10', k, '2. Procedimientos de Régimen Común', '2. Procedimientos de Régimen Común', 'Artículo 4.- Sustitúyase', cuantos=x.index('4. Procedimientos Especiales:') - x.index('2. Procedimientos de Régimen Común:'))
    n.entero('42', k, 'Artículo 42.- Fase preparatoria', 'Artículo 5.- Sustitúyase')
    n.entero('44', k, 'Artículo 44.- Determinación', 'Artículo 6.- En el inciso')
    n.lineas('46', k, 5, -1, n.texto('46').split('\n')[-1].rstrip('.') + ' ' + cita(k, 'y no podrán participar', 'Artículo 7.-')[1])
    n.lineas('54', k, 5, -1, '')
    n.parrafo('58', k, 0, 'Artículo 58.- Comisión técnica', '2. Sustitúyase el penúltimo', cuantos=2)
    n.parrafo('58', k, -2, 'Se procurará que los miembros', 'Artículo 9.- En el artículo 74')
    n.cambiar('74', k, 6, 'Servicio Nacional de Compras Públicas', 'Servicio Nacional de Contratación Pública')
    n.cambiar('74', k, 6, 'Las ofertas por parte de los participantes en los procedimientos de contratación pública deben ser presentadas', 'Las ofertas deben ser presentadas por los participantes en los procedimientos de contratación pública')
    n.parrafo('89', k, -1, 'En el caso de adquisición de bienes y/o', 'Artículo 11.- En el artículo 100')
    n.lineas('100', k, 6, 1, '')
    n.lineas('130', k, 6, '9. ', '9. ' + cita(k, 'En todos los casos, la oferta', 'referencial.', incluye=True)[1])
    n.cambiar('136', k, 6, '\nPara que la puja se produzca deberá contarse con al menos dos oferentes que hayan ingresado la oferta económica inicial y presenten sus posturas económicas a la baja durante la fecha y hora programada para la puja.', '')
    n.cambiar('136', k, 6, _entre(n.texto('136').split('\n')[2], ' dentro de ', 14), _entre(n.texto('136').split('\n')[2], ' dentro de ', 14).replace(' dentro de ', ' en '))
    n.cambiar('136', k, 6, '\nPortal COMPRASPÚBLICAS, una vez', '\nEl Portal COMPRASPÚBLICAS, una vez')
    n.cambiar('141', k, 7, 'Valor Agregado Ecuatoriano definido por la entidad', 'Valor Agregado Ecuatoriano')
    n.cambiar('143', k, 7, ' que cumplan los parámetros de contratación preferente e inclusión referidos al tipo de proveedor y localidad', '')
    n.entero('149', k, 'Artículo 149.- Contrataciones', 'Artículo 17.- En el inciso')
    n.cambiar('152', k, 8, 'mínimo tres proformas previo a la adjudicación', 'mínimo tres proformas')
    n.entero('166', k, 'Artículo 166.- Procedimiento', 'Artículo 19.- A continuación')
    n.suma('180', '180.1', k, 'Artículo 180.1.- Excepcionalidad', 'Artículo 20.- En el Título')
    n.lugar(['193'], ' CONSULTAS PUNTUALES Y ESPECÍFICAS', '')
    n.cambiar('195', k, 9, 'Artículo 195.- En las', 'Artículo 195.- Garantías.- En las')
    n.cambiar('198', k, 9, 'la audiencia de negociación', 'la audiencia de preguntas y aclaraciones')
    n.lineas('199', k, 10, 0, n.texto('199') + ' ' + cita(k, 'Asimismo, a excepción de las empresas', 'Artículo 24.-')[1].rstrip('.') + '.')
    # El literal c) no traía "(50%)", que el decreto cita como si estuviera; el texto que manda poner sí lo trae.
    n.cambiar('200', k, 10, 'en una proporción superior al cincuenta por ciento;', 'en una proporción de por lo menos el cincuenta por ciento (50%);')
    n.cambiar('200', k, 10, 'en una proporción superior al cincuenta por ciento (50%)', 'en una proporción de por lo menos el cincuenta por ciento (50%)')
    n.cambiar('201', k, 10, n.texto('201').split('\n')[1], n.texto('201').split('\n')[1].rstrip('.') + ', con la excepción prevista en el artículo 199 de este Reglamento.')
    n.parrafo('201', k, '2. ', '2. Entre personas jurídicas', 'Artículo 26.- En el artículo 202')
    n.parrafo('202', k, 2, 'Exceptúase de esta disposición a las empresas', 'Artículo 27.- En el artículo 204', 'despues')
    n.parrafo('204', k, -1, 'Esta modalidad no podrá ser utilizada', 'Artículo 28.- En el artículo 206')
    n.parrafo('206', k, 0, 'Las asociaciones, consorcios o alianzas', 'Artículo 29.- En el artículo 207', 'despues')
    n.lineas('207', k, 11, 0, 'Artículo 207.- Procedimiento.- ' + cita(k, 'Las contrataciones de bienes, obras y servicios incluidos', 'Artículo 30.-')[1])
    n.cambiar('210', k, 11, 'Artículo 210.- Las contrataciones', 'Artículo 210.- Procedimientos especiales.- Las contrataciones')
    n.cambiar('210', k, 11, 'se regirán al resto de disposiciones', 'se regirán por las disposiciones')
    n.cambiar('232', k, 11, n.texto('232').split('\n')[-1], n.texto('232').split('\n')[-1].rstrip('.') + ' Pública.')
    n.lineas('238', k, 11, -1, n.texto('238').split('\n')[-1].replace('máxima autoridad o su delegado', 'máxima autoridad'))
    n.cambiar('241', k, 11, 'esta prescripción normativa', 'esta norma')
    n.lineas('242', k, 11, 0, n.texto('242').split('\n')[0].replace(' o su delegado', ''))
    n.cambiar('249', k, 11, ' o sus delegados', '')
    n.lineas('250', k, 11, -1, '')
    n.entero('251', k, 'Artículo 251.- Inhabilidad', 'Artículo 38.- En el artículo 254')
    n.cambiar('254', k, 12, 'quien de manera inmediata demandará judicialmente la nulidad del contrato', 'quien analizará la procedencia de demandar judicialmente la nulidad del contrato')
    n.cambiar('257', k, 12, 'una vez que el', 'una vez que la')
    n.cambiar('257', k, 12, 'quince (15) días', 'quince (15) días, contado desde la notificación de la adjudicación')
    n.parrafo('260', k, 1, 'Estas garantías estarán vigentes hasta', 'Artículo 41.- Sustitúyase')
    n.entero('261', k, 'Artículo 261.- Excepción', 'Artículo 42.- En el tercer')
    n.cambiar('265', k, 12, 'será devengado', 'será amortizado')
    n.suma('265', '265.1', k, 'Artículo 265.1.- Anticipo devengado', 'Artículo 44.- En el artículo 287')
    n.anotar('265', k, 16, 'Los proyectos de inversión y los procesos de contratación de las Fuerzas Armadas y la Policía Nacional que iniciaron antes de la promulgación de este reglamento no se sujetan a los porcentajes del artículo 265 (disposición transitoria del Decreto Ejecutivo 550).')
    n.cambiar('287', k, 13, 'hasta el 10% del valor reajustado o actualizado del contrato principal', 'hasta el dos por ciento (2%) del valor del contrato principal')
    n.cambiar('288', k, 13, ', si es que se hubiere contemplado', '')
    n.entero('292', k, 'Artículo 292.- Multas', 'Artículo 47.- En el artículo 312')
    n.lineas('312', k, 14, 0, n.texto('312').split('\n')[0] + ' ' + cita(k, 'La misma deberá ser notificada igualmente', '2. En el segundo inciso')[1])
    n.cambiar('312', k, 14, '48 horas', 'diez días')
    n.lineas('316', k, 14, -1, n.texto('316').split('\n')[-1] + ' ' + cita(k, 'Exceptúese de esta disposición a la recepción presunta', 'Artículo 49.-')[1])
    n.parrafo('319', k, 0, 'Artículo 319. Recepción en bienes', 'Artículo 50.- Sustitúyase', cuantos=3)
    n.parrafo('323', k, '2. ', '2. Una vez que el Notario Público', 'Artículo 51.- En el inciso', cuantos=2)
    n.cambiar('333', k, 14, 'será incluida en el registro de incumplimientos administrado por el Servicio Nacional de Contratación Pública.', cita(k, 'será declarada incumplida mediante resolución', 'Artículo 52.-')[1])
    n.lineas('334', k, 15, '6. ', n.texto('334').split('\n')[6].replace('póliza o pólizas', 'póliza o pólizas o de la garantía o garantías bancarias'))
    n.parrafo('334', k, '6. ', '7. Constancia de la notificación efectuada', '3. Sustitúyase el inciso final', 'despues')
    n.parrafo('334', k, -1, 'Con la información que emita la entidad', 'Artículo 53.- En el Título VI')
    pagina, t = cita(k, 'Artículo (...). Coordinación del Subsistema', 'Artículo 54.- Sustitúyase')
    n._nueva('', INNUMERADO, t, k, pagina, 'Título VI, Capítulo I, Sección Tercera. DEL SUBSISTEMA NACIONAL DE CONTROL', '353')
    n.entero('349', k, 'Artículo 349. Ejercicio', 'Artículo 55.- En la Disposición')
    n.cambiar('Disposición transitoria Primera', k, 16, 'ciento ochenta (180)', 'doscientos cuarenta (240)')
    n.cambiar('Disposición transitoria Segunda', k, 16, 'máximo de 60 días', 'máximo de ciento ochenta (180) días')
    n.cambiar('Disposición transitoria Segunda', k, 16, 'de expedición de la', 'de entrada en vigencia de la')
    for p in n.partes:  # disposición general del Decreto 550
        t = p['versiones'][-1]['texto']
        if 'Ley Orgánica del Servicio Nacional de Contratación Pública' in t:
            n.poner(p['num'] or p['etiqueta'], k, 16, t.replace('Ley Orgánica del Servicio Nacional de Contratación Pública', 'Ley Orgánica del Sistema Nacional de Contratación Pública'), True)

    n.cambiar('192', '171-2S', 3, 'pautaje en medios de comunicación social', 'pautaje en medios de comunicación social, medios digitales, canales digitales de medios de comunicación social y otros no convencionales')

    k, x = '174-S', n.texto('189').split('\n')  # Decreto 581: numeral 8 del artículo 189
    i = next(a for a, y in enumerate(x) if y.startswith('8.'))
    x[i] = _una(x[i], 'definidos de acuerdo al precio establecido en el catálogo electrónico producto del procedimiento', 'los precios referenciales del procedimiento')
    x[i + 1] = _una(x[i + 1], 'establecido en el catálogo electrónico', 'referencial')
    n.poner('189', k, 7, '\n'.join(x[:i + 2] + x[i + 5:]), True)


# ---------- noviembre de 2022 a agosto de 2023 ----------

def _hasta_2023(n):
    k = '186-3S'  # Decreto 586
    n.entero('170', k, 'Artículo 170.- Resolución', 'Artículo 35.- Reemplácese')
    n.parrafo('202', k, '1. ', '1. La máxima autoridad de la entidad contratante', 'TÍTULO VII', cuantos=3)

    k = '253-S'  # Decreto 649
    n.parrafo('98', k, -1, 'El SERCOP de oficio o por requerimiento', 'Artículo 2.- Sustitúyase', 'despues')
    n.parrafo('105', k, '4. ', '4. Por finalizar un nuevo proceso', 'Artículo 3.- Agréguese')
    n.parrafo('119', k, -1, 'En cualquier momento durante la vigencia de la categoría', 'Artículo 4.- Sustitúyase', 'despues')
    n.parrafo('125', k, '3. ', '3. Por resolución motivada', 'Artículo 5.- Sustitúyase')
    n.entero('208', k, 'Art. 208.', 'Artículo 6.- Sustitúyase')
    n.entero('209', k, 'Art. 209.', 'Artículo 7.- Agréguese')
    n.parrafo('212', k, -1, 'Para el caso de los reaseguros', 'El presente Decreto', 'despues')

    k = '381-3S'  # Decreto 847: dice que rige desde su suscripción (19/08/2023); se usa la fecha de publicación
    n.parrafo('3', k, -1, 'En el caso de contrataciones de servicios, necesarias para el patrocinio', 'Artículo 2.- Sustitúyase', 'despues')
    n.entero('62', k, 'Art. 62.- Devolución', 'Artículo 3.- Sustitúyase')
    n.parrafo('171', k, 0, 'Art. 171.- Selección', 'Artículo 4.- Sustitúyase')
    n.entero('172', k, 'Art. 172.- Compras', 'Artículo 5.- Sustitúyase')
    n.parrafo('181', k, 1, 'Las especificaciones técnicas de los fármacos', 'Artículo 6.- Sustitúyase')
    n.entero('182', k, 'Art. 182.- Procedencia', 'Artículo 7.- Sustitúyase')
    n.entero('183', k, 'Art. 183.- Procedencia', 'Artículo 8.- Sustitúyase')
    n.entero('184', k, 'Art. 184.- Adquisición', 'Artículo 9.- Sustitúyase')
    n.entero('186', k, 'Art. 186 Procedimiento', 'Artículo 10.- Sustitúyase')
    n.entero('202', k, 'Art. 202.- Procedimiento', 'Artículo 11.- Sustitúyase')
    n.parrafo('236', k, 3, 'En todos los casos, la resolución que declara', 'Artículo 12.-Sustitúyase')
    n.entero('243', k, 'Art. 243.- Uso', 'Artículo 13.- Sustitúyase')
    n.parrafo('246', k, -1, 'La publicación del informe de emergencia', 'Artículo 14.- A continuación')
    n.serie('286', ['286.1', '286.2', '286.3', '286.4', '286.5', '286.6', '286.7'], k, 'Artículo 15.- Sustitúyase')
    n.entero('290', k, 'Art. 290 Procedimiento', 'Artículo 16.- Sustitúyase')
    n.entero('311', k, 'Art. 311.- Resolución', 'Artículo 17.- Sustitúyase')
    n.entero('344', k, 'Art. 344 Trámite', 'Artículo 18.- A continuación')
    n.disposicion('Sexta', k, 'SEXTA.- En caso de la terminación', 'Artículo 19.- A continuación')
    n.disposicion('Novena', k, 'NOVENA.- A partir', 'DISPOSICIÓN FINAL', 'transitoria')


# ---------- Decreto 206 (22/03/2024) ----------

def _decreto206(n):
    k = '524-3S'
    al_final = lambda num, empieza, termina, **x: n.parrafo(num, k, -1, empieza, termina, 'despues', **x)
    n.suma('1', '1.1', k, 'Art. 1.1.- Principio', 'Sustitúyase el artículo 3 por')
    n.entero('3', k, 'Art. 3.- Contrataciones en el extranjero', 'Sustitúyase el artículo 4 por')
    n.entero('4', k, 'Art. 4. De la adquisición', 'A continuación del artículo 5,')
    n.suma('5', '5.1', k, 'Art. 5.1.- Aplicación', 'Sustitúyase el primer inciso del artículo 6,')
    n.parrafo('6', k, 0, 'Art. 6.- Delegación', 'En el artículo 8, efectúense')
    n.cambiar('8', k, 49, 'en la etapa preparatoria y precontractual', 'hasta la fase precontractual')
    n.parrafo('8', k, '12. ', '13. Verificar que los procedimientos', 'A continuación del artículo 9,', 'despues')
    n.suma('9', '9.1', k, 'Art. 9.1.- Reglas', 'En el artículo 10, efectúense')
    n.parrafo('10', k, 'g) Procedimientos de contratación en situación', 'h) Compra corporativa', 'Sustitúyase el penúltimo inciso por', 'despues')
    n.parrafo('10', k, -2, 'En el caso de procedimientos de contratación por Régimen', '9. Sustitúyase el artículo 11')
    n.entero('11', k, 'Art. 11.- Obligatoriedad', '10. En el artículo 14,')
    n.parrafo('14', k, '4. ', '4. Instrumento de determinación', 'Sustitúyase el numeral 5')
    n.parrafo('14', k, '5. ', '5. Estudios de desagregación', 'Sustitúyase el numeral 16')
    n.parrafo('14', k, '16. ', '16. Oferta del oferente ganador', 'Agréguese a continuación del número 17')
    n.parrafo('14', k, '17. ', '17.1 La resolución', 'Sustitúyase el número 20', 'despues')
    n.parrafo('14', k, '20. ', '20. Contratos complementarios', 'Sustitúyase el numeral 25')
    n.parrafo('14', k, '25. ', '25. Cualquier documento adicional', 'Sustitúyase el penúltimo inciso')
    n.parrafo('14', k, -2, 'Cualquier actuación administrativa que se efectúe', '11. En el primer inciso')
    n.cambiar('15', k, 52, 'etapa precontractual, inclusive hasta la adjudicación,', 'fase precontractual,')
    n.entero('18', k, 'Art. 18.- Obligatoriedad', '13. Sustitúyase el segundo inciso')
    n.parrafo('20', k, 1, 'Los proveedores de obras, bienes y servicios', '14. Sustitúyase el artículo 27')
    n.entero('27', k, 'Art. 27.- Acuerdo', '15. A continuación')
    al_final('35', 'A efectos de la fecha de los distintos', '16. A continuación')
    n.parrafo('37', k, 0, 'Los mecanismos de preferencia también', '17. Sustitúyase', 'despues')
    n.parrafo('39', k, -1, 'Para el caso de los compromisos de asociación', '18. Sustitúyase')
    n.parrafo('40', k, 1, 'La Ley Orgánica del Sistema Nacional de Contratación Pública y este Reglamento General, utilizan', '19. A continuación')
    n.serie('40', ['40.1', '40.2'], k, '20. A continuación')
    n.parrafo('41', k, '2.-', 'Innumerado 2.1. Suscripción', '21. A continuación', 'despues')
    al_final('43', 'Las contrataciones de ínfima cuantía y los procedimientos especiales', '22. Agréguese')
    al_final('44', 'Para los supuestos de contratación bajo', '23. Sustitúyase')
    n.entero('45', k, 'Art. 45.- Certificaciones', '24. Al final')
    al_final('46', 'En el caso de la modalidad contractual ingeniería, procura y construcción, el nivel', '25. A continuación')
    n.serie('46', ['46.1', '46.2'], k, '26. Sustitúyase')
    n.entero('47', k, 'Art. 47.- Estudios', '27. Sustitúyase')
    n.entero('49', k, 'Art. 49.- Determinación', '28. Sustitúyase')
    n.entero('50', k, 'Art. 50.- Monto', '29. Agréguese')
    n.lineas('52', k, 58, '3. ', _renglon(n, '52', '3. ').rstrip(';') + '. ' + cita(k, 'Exceptúese de esta disposición, los contratos', '30. Sustitúyase')[1])
    n.entero('55', k, 'Art. 55.- Modelos', 'Art. 56.- Pliegos')
    n.entero('56', k, 'Art. 56.- Pliegos', 'Art. 56.1.- Pliegos')
    n.suma('56', '56.1', k, 'Art. 56.1.- Pliegos', 'Art. 57.- Beneficiario')
    n.entero('57', k, 'Art. 57.- Beneficiario', '31. En el artículo 58')
    n.parrafo('58', k, 'Conjuntamente con', 'Conjuntamente con la aprobación', 'A continuación del cuarto inciso')
    n.parrafo('58', k, 'En los procesos de contratación cuyo', 'Para el caso de la licitación de seguros, únicamente', 'c. Elimínese el penúltimo', 'despues')
    n.lineas('58', k, 62, -2, '')
    al_final('60', 'La Contraloría General del Estado emitirá los informes de pertinencia para las', '33. Elimínese')
    n.lineas('61', k, 62, 'g. En el caso de procedimientos de emergencia', '')
    n.entero('62', k, 'Art. 62.- Devolución', '35. Elimínese')
    n.deroga('64', k, 62)
    n.entero('65', k, 'Art. 65.- Emisión', '37. Sustitúyase')
    n.entero('67', k, 'Art. 67.- Términos', '38. En el artículo 70')
    n.parrafo('70', k, -1, '8. Las contrataciones en situación', '39. Agréguese', 'despues')
    n.suma('70', '70.1', k, 'Art. 70.1.- Informe', '40. Agréguese')
    al_final('72', 'En el caso de la modalidad contractual ingeniería, procura y construcción, los oferentes', '41. En el artículo 74')
    al_final('74', 'Las ofertas serán presentadas en los modelos', '42. Sustitúyase')
    n.entero('78', k, 'Art. 78.- Integridad', '43. Sustitúyase')
    n.parrafo('79', k, -3, 'Se entenderán por errores de forma', '44. Sustitúyase', cuantos=3)
    n.entero('80', k, 'Art. 80.- Errores', '45. En el artículo 82')
    n.lineas('82', k, 65, '4. ', '')
    n.parrafo('82', k, -1, 'En ningún caso se solicitarán copias', '46. En el artículo 85')
    n.lineas('85', k, 65, 1, '')
    al_final('85', 'El SERCOP regulará en su normativa los instrumentos', '47. A continuación')
    n.suma('86', '86.1', k, 'Art. 86.1. — Evaluación', '48. Sustitúyase')
    n.entero('87', k, 'Art. 87.- Criterios', '49. Sustitúyase')
    n.entero('88', k, 'Art. 88.- Término', '50. Sustitúyase')
    n.parrafo('93', k, 0, 'Art. 93.- Compra', '51. Agréguese')
    al_final('102', 'El SERCOP será responsable de responder los pedidos', '52. En el artículo 106', cual=0)
    n.parrafo('106', k, 1, 'Aquellas entidades contratantes, cuyas', 'Sustitúyase el inciso final por los siguientes')
    n.parrafo('106', k, -1, 'Los convenios marco podrán incluir condiciones', '53. Agréguese')
    al_final('111', 'La Directora o Director General del SERCOP, en coordinación', '54. Agréguese', cual=0)
    al_final('123', 'El SERCOP será responsable de responder los pedidos', '55. Agréguese', cual=1)
    al_final('128', 'La Directora o Director General del SERCOP, en coordinación', '56. Sustitúyase', cual=1)
    n.entero('137', k, 'Art. 137.- Modalidad', '57. En el primer')
    n.lineas('138', k, 69, 0, re.sub(r',? económicas', '', n.texto('138').split('\n')[0], count=1))
    al_final('145', 'Cualquier proveedor podrá participar en este', '59. Sustitúyase')
    n.parrafo('146', k, 0, 'Art. 146.- Publicación', '60. 61. 62.')
    n.parrafo('149', k, '2. ', '2. Serán autorizadas por la máxima', 'Agréguese a continuación del inciso final del artículo 153', cuantos=2)
    al_final('153', 'Para los procedimientos de consultoría, las asociaciones', 'Sustitúyase el artículo 161')
    n.entero('161', k, 'Art. 161.- Procedimiento', '63. Sustitúyase')
    n.entero('167', k, 'Art. 167.- Régimen', '64. Sustitúyase')
    n.entero('169', k, 'Art. 169.- Obligatoriedad', '65. A continuación')
    n.suma('170', '170.1', k, 'Art. 170.1.- Ínfima', '66. A continuación')
    n.parrafo('173', k, 0, 'Progresivamente el SERCOP', '67. A continuación', 'despues')
    n.suma('181', '181.1', k, 'Art. 181.1.- Contratación', '68. Sustitúyase')
    n.lugar(['190', '191'], 'SEGURIDAD INTERNA Y EXTERNA', 'DEFENSA NACIONAL, ORDEN PÚBLICO, PROTECCIÓN INTERNA, SEGURIDAD CIUDADANA, SEGURIDAD INTERNA Y EXTERNA DEL ESTADO, Y REHABILITACIÓN SOCIAL')
    n.entero('190', k, 'Art. 190.- Determinación', '70. Sustitúyase')
    n.entero('191', k, 'Art. 191.- Procedimiento', 'Art. 191.1.- Proveedores')
    n.suma('191', '191.1', k, 'Art. 191.1.- Proveedores', 'Art. 191.2 Confidencialidad')
    n.suma('191.1', '191.2', k, 'Art. 191.2 Confidencialidad', '71. En el artículo 192')
    n.parrafo('192', k, '2. ', '2.1. En el día y hora', '72. A continuación', 'despues')
    n.suma('192', '192.1', k, 'Art. 192.1.- Cumplimiento', '73. A continuación')
    n.suma('193', '193.1', k, 'Art. 193.1.- Consultas', '74. En el artículo 196')
    n.lineas('196', k, 76, '1. ', _una(_renglon(n, '196', '1. '), 'procedimiento especial', 'procedimiento'))
    n.parrafo('196', k, '7. ', '8. Este procedimiento también', '75. Sustitúyase', 'despues')
    n.entero('199', k, 'Art. 199.- Procedencia', 'Art. 200.- Procedimiento')
    n.entero('200', k, 'Art. 200.- Procedimiento', 'Art. 201.- Contrataciones')
    n.entero('201', k, 'Art. 201.- Contrataciones', '76. Elimínese')
    n.deroga('202', k, 78)
    n.deroga('203', k, 78)
    n.entero('207', k, 'Art. 207.- Procedimiento', '78. En el título')
    n.lugar(['208', '209'], 'INSTITUCIONES FINANCIERAS, BANCO CENTRAL DEL ECUADOR Y SEGUROS', 'INSTITUCIONES FINANCIERAS Y SEGUROS')
    n.serie('209', ['209.1', '209.2', '209.3', '209.4', '209.5'], k, '80. En el primer inciso', 'Título IV, Capítulo III, Sección Décimo Tercera. CONTRATACIÓN DEL BANCO CENTRAL DEL ECUADOR')
    n.cambiar('210', k, 81, 'las regulaciones establecidas', 'sus regulaciones específicas establecidas')
    n.parrafo('212', k, 0, 'Art. 212.- Contrato', '82. Agréguese', cuantos=2)
    n.parrafo('218', k, '5. ', '6. Las entidades arrendatarias', '83. A continuación', 'despues')
    n.suma('218', '218.1', k, 'Art. 218.1.- Ínfima', '84. En el artículo 224')
    n.lineas('224', k, 82, 1, '')
    n.parrafo('224', k, -1, 'Se contratarán por feria inclusiva exclusivamente', '85. Agréguese')
    al_final('225', 'Los proveedores que participen en las ferias', '86. Agréguese')
    al_final('226', 'Únicamente podrán participar en la feria', '87. Sustitúyase')
    n.entero('236', k, 'Art. 236.- Regulaciones', '88. Sustitúyase')
    n.entero('237', k, 'Art. 237. Generalidades', '89. Sustitúyase')
    n.entero('238', k, 'Art. 238.- Procedimiento', '90. Sustitúyase')
    n.entero('241', k, 'Art. 241.- Informe', '91. Elimínese')
    # El numeral 91 elimina los artículos 242 a 248 y el 92 vuelve a usar esos números, el mismo día, para otra materia.
    seis, siete = 'Título IV, Capítulo IV, Sección Sexta. CONTRATACIÓN INTEGRAL POR PRECIO FIJO MODALIDAD INGENIERÍA, PROCURA Y CONSTRUCCIÓN', 'Título IV, Capítulo IV, Sección Séptima. COMPRA CORPORATIVA DE ALIMENTACIÓN ESCOLAR'
    for x, sigue in zip(range(242, 249), ['Art. 243.- Precio', 'Art. 244.- Responsabilidad', 'Art. 245.- Escudriñamiento', 'Art. 246.- Liquidación', 'Art. 247.- Variaciones', 'Sección Séptima', 'Art. 248.1.- Adquisición']):
        n.entero(str(x), k, _inicio(k, str(x), desde=86, hasta=89), sigue)
        n.parte(str(x))['ubicacion'] = seis if x < 248 else siete
    n.serie('248', ['248.1', '248.2', '248.3', '248.4'], k, 'Sección Octava')
    n.suma('248.4', '248.5', k, 'Art. 248.5.- Adquisición', 'Sección Novena', 'Título IV, Capítulo IV, Sección Octava. ADQUISICIÓN DE COMBUSTIBLE PARA VEHÍCULOS DE LAS ENTIDADES CONTRATANTES')
    n.serie('248.5', ['248.6', '248.7', '248.8'], k, '93. Sustitúyase', 'Título IV, Capítulo IV, Sección Novena. ADQUISICIÓN DE PASAJES AÉREOS NACIONALES E INTERNACIONALES')
    n.lineas('250', k, 93, -1, _una(n.texto('250').split('\n')[-1], ' durante la etapa precontractual', ''))
    n.parrafo('256', k, 2, 'Los contratos cuya cuantía sea igual', '96. Sustitúyase', cuantos=8)
    n.parrafo('257', k, 1, 'Adjudicado el contrato, la entidad', '97. Sustitúyase')
    n.parrafo('263', k, 2, 'La garantía original de buen uso', '98. En el artículo 265')
    n.parrafo('265', k, 2, 'En los contratos de obras será obligatorio', 'Sustitúyase el último inciso por')
    n.parrafo('265', k, -1, 'Así mismo, si las partes convienen', '99. Sustitúyase')
    n.parrafo('265.1', k, 0, 'Art. 265.1.- Anticipo', '100. En el numeral 16')
    n.lineas('303', k, 94, '16. ', re.sub(r',? y el técnico no interviniente durante la ejecución del contrato', '', _renglon(n, '303', '16. ')))
    al_final('304', 'Las funciones de los fiscalizadores en los contratos de modalidad', 'Sustitúyase el artículo 305')
    pagina, t = cita(k, 'En el contrato se estipulará obligatoriamente', 'Agréguese como inciso final del artículo 309')
    n.poner('305', k, pagina, 'Artículo 305.- Comunicaciones durante la ejecución contractual.- ' + t)
    al_final('309', 'En caso de que las partes no estén de acuerdo', 'A continuación del artículo 319')
    n.suma('319', '319.1', k, 'Art. 319.1.- En caso', 'Sustitúyase el artículo 325')
    n.entero('325', k, 'Art. 325.- Contenido', '106. 107. A continuación')
    n.serie('326', ['326.1', '326.2'], k, 'A continuación del artículo 327,')
    n.serie('327', ['327.1', '327.2'], k, 'Agréguese como inciso final del artículo 328')
    al_final('328', 'Solo se recurrirá a arbitraje', 'Agréguese como inciso final del artículo 340')
    al_final('340', 'El pronunciamiento final del SERCOP', 'Sustitúyase el último inciso del artículo 345', cual=0)
    n.parrafo('345', k, -1, 'El Servicio Nacional de Contratación Pública deberá publicar en el Portal', 'Sustitúyase el artículo 353')
    n.entero('353', k, 'Artículo 353.- Suspensión', 'A continuación del artículo 356')
    n.suma('356', '356.1', k, 'Art. 356.1.- Creación', 'A continuación del artículo 357')
    n.suma('357', '357.1', k, 'Art. 357.1.- Atribuciones', 'Sustitúyase el artículo 360')
    n.entero('360', k, 'Art. 360.- Recurso', 'Elimínese las Disposición')
    marcas = ['NOVENA: ', 'DÉCIMA: ', 'DÉCIMA PRIMERA: ', 'DÉCIMA SEGUNDA: ', 'DÉCIMA TERCERA: ', 'DÉCIMA CUARTA: ', 'Art. 6.- Refórmese el Reglamento a la Ley de Arbitraje']
    for a, b in zip(marcas, marcas[1:]):  # la Novena de 2023 se elimina y su lugar lo toma otra
        n.disposicion(a.strip(' :').title(), k, a, b, 'transitoria', desde=100)
    n.lineas('248.7', '539-2S', 49, 0, _una(n.texto('248.7').split('\n')[0], 'numeral 2 del artículo anterior', 'numeral 1 del artículo anterior'))  # fe de erratas


# ---------- mayo de 2024 a mayo de 2025 ----------

def _hasta_2025(n):
    k = '549-3S'  # Decretos 238 y 239
    n.cambiar('190', k, 3, 'el Ministerio de Defensa Nacional, el Ministerio del Interior', 'el Ministerio de Defensa Nacional, la Casa Militar Presidencial o quien haga sus veces, el Ministerio del Interior')
    n.parrafo('190', k, 'o. ', 'p. Adquisición o suscripción', '3.- Incorpórese', 'despues')
    n.parrafo('190', k, 'p. ', '1.1.- A efecto de cumplir', '4.- Incorpórese como último', 'despues')
    n.parrafo('190', k, -1, 'En el caso de defensa nacional, este régimen', 'DISPOSICIÓN TRANSITORIA', 'despues')
    n.parrafo('57', k, -2, 'La identificación del beneficiario final será presentada', '2. A continuación del tercer inciso', cuantos=2)
    n.parrafo('326.1', k, 2, 'Lo previsto en el inciso anterior no se aplicará', '3. Agréguese como inciso final', 'despues')
    n.parrafo('326.2', k, -1, 'Lo previsto en este artículo no será aplicable', 'DISPOSICIÓN DEROGATORIA', 'despues', desde=14)

    k = '600-3S'  # Decreto 333
    n.parrafo('10', k, 'l) Contrataciones realizadas por el Banco', 'm) Promoción turística', 'Artículo 39.-', 'despues')
    n.cambiar('14', k, 46, 'calificación de ofertas', 'calificación de ofertas' + cita(k, ', o con la adjudicación en el caso', 'Artículo 40.-')[1].rstrip('"'))
    n.cambiar('39', k, 46, ', sucursales o filiales estén domiciliadas', ' esté domiciliada')
    n.parrafo('40.2', k, '9. ', '9. Si el contratista realiza', 'Artículo 42.-')
    n.lineas('47', k, 46, 0, n.texto('47').split('\n')[0] + ' ' + cita(k, 'Este estudio aplicará exclusivamente', 'Artículo 43.-')[1])
    n.parrafo('161', k, 0, 'La convocatoria pública a la que se refiere', 'Artículo 44.-', 'despues')
    n.parrafo('194', k, -1, 'No se podrá contratar a través de este régimen', 'Artículo 45.-')
    n.serie('209.5', ['209.6', '209.7', '209.8', '209.9'], k, 'Artículo 46.-', 'Título IV, Capítulo III, Sección Décimo Cuarta. PROMOCIÓN TURÍSTICA DEL ECUADOR')
    n.lineas('248.6', k, 48, '2. ', _una(_renglon(n, '248.6', '2. '), 'medios transaccionales interbancarios', 'cualquier medio de pago establecido por una entidad bancaria'))
    n.lineas('248.6', k, 48, '3. ', _una(_renglon(n, '248.6', '3. '), 'los medios transaccionales interbancarios', 'cualquier medio de pago establecido por una entidad bancaria'))
    n.parrafo('248.6', k, '4. ', '4. En caso de que la entidad contratante', '4. Agréguese como inciso final')
    n.parrafo('248.6', k, -1, 'La contratación prevista en los numerales', 'Artículo 47.-', 'despues')
    n.parrafo('248.7', k, '1. ', '1. La máxima autoridad de la entidad contratante', 'Artículo 48.-', desde=49)
    n.parrafo('248.8', k, 1, 'Para efectuar el pago a través de estos', '2. En el cuarto inciso', cuantos=2)
    n.cambiar('248.8', k, 49, ' En estos casos, cada adquisición deberá contar con la justificación que el valor del pasaje aéreo es el vigente en el mercado.', '')
    n.deroga('Disposición general Quinta', k, 49)

    n.parrafo('2', '19-5S', -1, 'Se entenderá por financiamiento parcial', 'DISPOSICIÓN TRANSITORIA', 'despues')

    k = '44-5S'  # Decreto 636
    n.parrafo('184', k, 0, 'Adicionalmente, con la finalidad de asegurar', 'Artículo 2.- Sustitúyase', 'despues')
    n.parrafo('236', k, 3, 'La declaratoria de estado de excepción', 'DISPOSICIÓN FINAL', desde=11)


# ---------- Decreto 57 (23/07/2025) y su fe de erratas (05/08/2025) ----------

_ARTICULO = re.compile(r'^["“”\s]*Art[íi]culo\s?\.?\s?(\d+(?:\.\d+)?[AB]?)\s?\.?\s?[-–]')


def _ordenes57():
    """{numeral del artículo 2: [(página, renglón)]}. El PDF parte algunos renglones palabra por palabra: "Artículo" y su número se vuelven a juntar."""
    k, lineas = '87-3S', []
    for p, x in documento(k, 9, 203):
        if lineas and lineas[-1][1] in ('Artículo', '“Artículo') and x[:1].isdigit():
            lineas[-1] = (lineas[-1][0], f'{lineas[-1][1]} {x}')
        else:
            lineas.append((p, x))
    inicios, espera = [], 1
    for j, (_, x) in enumerate(lineas):
        if re.match(rf'{espera}\)(?:\s|$)', x):
            inicios.append(j)
            espera += 1
    if len(inicios) != 187:
        raise ValueError(f'El artículo 2 del Decreto 57 tiene 187 numerales y se leyeron {len(inicios)}')
    fin = next(j for j, (_, x) in enumerate(lineas) if j > inicios[-1] and x.startswith('TÍTULO III'))
    return {n: lineas[a:b] for n, (a, b) in enumerate(zip(inicios, [*inicios[1:], fin]), 1)}


def _piezas(lineas):
    """[(número, página, texto, títulos)] de los artículos que trae una orden. Los títulos van con el artículo que les sigue."""
    sale, titulos, en_titulo = [], [], False
    for p, x in lineas:
        m = _ARTICULO.match(x)
        if m:
            sale.append([m[1], p, [x], titulos])
            titulos, en_titulo = [], False
        elif re.match(r'["“]?(?:Sección|Parágrafo|Cap[íi]tulo) (?:[IVX]+|Únic[oa]|(?:Décimo )?(?:Primer|Segund|Tercer|Cuart|Quint)[oa]?)$', x):
            titulos.append([x.lstrip('“"'), ''])
            en_titulo = True
        elif en_titulo:
            titulos[-1][1] = f'{titulos[-1][1]} {x}'.strip()
        elif sale:
            sale[-1][2].append(x)
    return [(num, p, _comillas(unir(t)), titulos) for num, p, t, titulos in sale]


def _comillado(lineas, cual=0):
    """El texto entre comillas número `cual` de una orden, en párrafos."""
    junto = '\n'.join(x for _, x in lineas)
    trozos, abierto, a = [], 0, 0
    for i, y in enumerate(junto):
        if y == '“':
            abierto += 1
            a = i + 1 if abierto == 1 else a
        elif y == '”' and abierto:
            abierto -= 1
            if not abierto:
                trozos.append(junto[a:i])
    return unir(trozos[cual].strip().split('\n')).strip()


def _decreto57(n):
    k, o = '87-3S', _ordenes57()
    pag = lambda i: o[i][0][0]
    frase = lambda i, num, viejo, nuevo, veces=1: n.cambiar(num, k, pag(i), viejo, nuevo, veces)
    # Órdenes que sustituyen un artículo completo (o su primer inciso) y las que agregan artículos.
    for i, lineas in o.items():
        cabeza = re.sub(r'\s+', ' ', ' '.join(x for _, x in lineas)[:260])
        m = re.match(r'\d+\) (?:Sustitúyase|Reemplácese|Remplácese) el artículo ([\d.]+),? por (?:el|lo) siguiente', cabeza)
        if m:
            (num, p, t, _), = _piezas(lineas)
            if num != m[1]:
                raise ValueError(f'Decreto 57, numeral {i}: dice {m[1]} y trae el {num}')
            n.poner(num, k, p, _rotulo(num, t))
            continue
        m = re.match(r'\d+\) Agrégue(?:n)?se a continuación del artículo ([\d.]+?),? (?:el|los) siguientes?(?: artículos?)?:', cabeza)
        if m and (piezas := _piezas(lineas)):
            tras = m[1]
            for num, p, t, _ in piezas:
                n._nueva(num, f'Art. {num}', _rotulo(num, t), k, p, n.parte(tras)['ubicacion'], tras)
                tras = num
            continue
        if i not in _APARTE57:
            raise ValueError(f'Decreto 57: el numeral {i} no tiene quien lo aplique: {cabeza[:120]}')
    c_ = lambda i, cual=0: _comillado(o[i], cual)

    n.lineas('1', k, pag(1), 0, c_(1), 'despues')
    n.lineas('1.1', k, pag(2), 2, c_(2))
    n.lineas('3', k, pag(4), 4, c_(4))
    n.lineas('4', k, pag(5), 0, _rotulo('4', c_(5)) if c_(5).startswith('Art') else 'Artículo 4.- ' + c_(5))
    n.lineas('7', k, pag(11), 0, _rotulo('7', c_(11)) if c_(11).startswith('Art') else 'Artículo 7.- ' + c_(11))
    n.lineas('9', k, pag(13), '4. ', _una(_renglon(n, '9', '4. '), c_(13) + ' ', ''))
    for p in n.partes:  # numeral 16: nuevo nombre de la sección
        p['ubicacion'] = p['ubicacion'].replace('PORTAL COMPRASPÚBLICAS', 'PORTAL DE CONTRATACIÓN PÚBLICA')
    (num, p, t, _), = _piezas(o[17])
    n._nueva(num, f'Art. {num}', _rotulo(num, t), k, p, n.parte('10')['ubicacion'], '9.3')
    n.lineas('19', k, pag(28), '2. ', _una(_renglon(n, '19', '2. '), ' ' + c_(28), ''))
    n.lineas('24', k, pag(29), 1, c_(29))
    n.lineas('25', k, pag(30), -1, c_(30), 'despues')
    frase(36, '34', 'conforme lo ' + c_(36), 'conforme ' + c_(36, 1))  # al pie de la letra quedaría «conforme lo lo previsto»
    n.lineas('35', k, pag(37), -1, c_(37))
    n.lineas('40.2', k, pag(43), '1. ', _una(_renglon(n, '40.2', '1. '), ', el presente Reglamento y la Normativa Secundaria que expida el SERCOP', ' y el presente Reglamento'))
    n.lineas('40.2', k, pag(43), '4. ', _una(_renglon(n, '40.2', '4. '), 'conforme lo regule el SERCOP.', 'conforme lo regule el Directorio del SERCOP.'))
    n.lineas('43', k, pag(45), _tercero(n, '43'), c_(45), 'despues')
    n.lineas('43', k, pag(45), -1, c_(45, 1))
    n.lineas('46', k, pag(46), -1, _una(n.texto('46').split('\n')[-1], c_(46), c_(46, 1)))
    n.lineas('46.2', k, pag(47), 1, c_(47))
    n.lineas('48', k, pag(49), -1, c_(49), 'despues')
    for i, num in ((52, '52'), (75, '94'), (77, '97'), (85, '113'), (86, '117'), (87, '118'), (96, '133'), (97, '138'), (125, '221'), (133, '248.1')):
        frase(i, num, 'normalizado', 'estandarizado', n.texto(num).count('normalizado'))
    n.lineas('55', k, pag(53), 0, _rotulo('55', c_(53)))
    n.lineas('57', k, pag(56), -1, c_(56), 'despues')
    n.lineas('72', k, pag(57), 0, _rotulo('72', c_(57)))
    n.lineas('74', k, pag(60), 0, _rotulo('74', c_(60)))
    n.lineas('74', k, pag(60), -1, c_(60, 1), 'despues')
    n.lineas('79', k, pag(62), 2, c_(62), cuantos=2)
    n.lineas('80', k, pag(64), -1, _una(n.texto('80').split('\n')[-1], c_(64), '').strip())
    frase(65, '84', 'consultoría, salvo contratación directa que se evalúa por la metodología "Cumple / No Cumple", para', 'consultoría, para')
    frase(66, '85', c_(66), c_(66, 1))
    n.lineas('86', k, pag(68), '1. ', _comillas(c_(68)))
    n.lineas('88', k, pag(71), 0, _rotulo('88', c_(71)))
    n.lineas('107', k, pag(81), 0, _rotulo('107', c_(81)))
    n.lineas('108', k, pag(82), 0, _rotulo('108', c_(82)))
    n.lineas('130', k, pag(94), '10. ', c_(94))
    n.lineas('131', k, pag(95), -1, c_(95))
    _seccion(n, k, o[98], '138', 'Título IV, Capítulo II')
    n.lineas('163', k, pag(109), 4, c_(109, 1), 'despues')
    n.lineas('163', k, pag(109), 2, c_(109), 'despues')
    frase(111, '167', ', de este Reglamento General o en las regulaciones del SERCOP.', ', y del presente Reglamento General.')
    frase(112, '169', c_(112), c_(112, 1))
    frase(112, '169', 'regulados', 'determinados')
    # Numeral 113: toda la Sección Segunda cambia; los artículos 180.1 y 181.1 dejan de constar y la derogatoria quita los 185 a 189.
    _seccion(n, k, o[113], '170.1', 'Título IV, Capítulo III')
    for x in ('180.1', '181.1'):
        n.deroga(x, k, pag(113))
    n.lineas('191', k, pag(114), 2, '')
    n.lineas('194', k, pag(117), -1, c_(117))
    n.lineas('204', k, pag(118), 3, _una(n.texto('204').split('\n')[3], ' ' + c_(118), ''))
    _seccion(n, k, o[120], '209.5', 'Título IV, Capítulo III')
    _seccion(n, k, o[121], '209.9', 'Título IV, Capítulo III')
    n.lineas('210', k, pag(122), 0, _rotulo('210', c_(122)))
    _seccion(n, k, o[123], '213', 'Título IV, Capítulo IV')
    n.lineas('236', k, pag(126), -1, c_(126), 'despues')
    n.lineas('243', k, pag(129), 0, c_(129), 'despues')
    n.lineas('248', k, pag(132), 5, c_(132))
    n.lineas('248.2', k, pag(134), -1, _una(n.texto('248.2').split('\n')[-1], 'y ' + c_(134), c_(134, 1) + '.'))
    n.lineas('248.6', k, pag(137), '4. ', _una(_renglon(n, '248.6', '4. '), ' ' + c_(137), ''))
    n.lineas('248.8', k, pag(138), 1, '')
    n.lineas('248.8', k, pag(138), -1, re.sub(r'(["“]Publicación["”]).*$', r'\1.', n.texto('248.8').split('\n')[-1]))
    _seccion(n, k, o[140], '248.17', 'Título IV')
    frase(141, '255', c_(141), '')
    n.lineas('261', k, pag(143), 'b', c_(143))
    n.lineas('263', k, pag(145), 2, c_(145), 'despues')
    n.lineas('265', k, pag(146), 0, _rotulo('265', c_(146)))
    n.lineas('265', k, pag(146), 1, c_(146, 1))
    n.lineas('266', k, pag(147), 2, _una(n.texto('266').split('\n')[2], ' ' + c_(147), ''))
    n.lineas('266', k, pag(147), -1, c_(147, 1), 'despues')
    n.lineas('293', k, pag(149), -1, c_(149), 'despues')
    n.lineas('295', k, pag(151), 3, c_(151))
    n.lineas('303', k, pag(152), '2. ', c_(152), 'despues')
    n.lineas('310', k, pag(154), 0, c_(154), 'despues')
    frase(155, '317', 'total del contrato', 'de las actividades pendientes de corregirse o ejecutarse,', 2)
    # El «inciso segundo», sin contar los numerales, es el que manda no desconocer la recepción; ahí mismo lo dejó después el Decreto 193.
    n.lineas('323', k, pag(156), 'La entidad contratante en ningún caso', _renglon(n, '323', 'La entidad contratante en ningún caso') + ' ' + c_(156))
    _seccion(n, k, o[160], '335', 'Título V')
    n.lineas('346', k, pag(170), -1, c_(170))
    n.lineas('348', k, pag(172), 0, c_(172), 'despues')
    p = n.parte(INNUMERADO)
    p.update(num='353.2', etiqueta='Art. 353.2')
    t = n.texto('353.2').split('\n')
    n.poner('353.2', k, pag(179), '\n'.join([re.sub(r'^Artículo \(…?\.*\)\.?-?\s*', 'Artículo 353.2.- ', t[0]), c_(180)]), True)
    n.lineas('360', k, pag(183), -1, c_(183), 'despues')
    _tablas57(n)
    for i, nombre in ((184, 'Primera'), (185, 'Cuarta'), (186, 'Quinta')):
        n.poner(f'Disposición general {nombre}', k, pag(i), c_(i))
    n._nueva('', 'Disposición general Séptima', c_(187), k, pag(187), 'Disposiciones generales', 'Disposición general Sexta')

    # Disposición derogatoria primera (páginas 245 y 246)
    fuera = [str(x) for x in (*range(60, 71), '70.1', *range(139, 146), *range(158, 162), 198, *range(224, 236), 40, 87, 92, 185, 186, 187, 188, 189, 206, 223)]
    for x in fuera:
        if not n.parte(x)['derogado']:
            n.deroga(x, k, 245)
    for x in ('Primera', 'Segunda', 'Tercera', 'Octava', 'Novena', 'Décima Tercera', 'Décima Cuarta'):
        n.deroga(f'Disposición transitoria {x}', k, 246)


def _erratas57(n):
    """Fe de erratas del Decreto 57: doce correcciones, cada una con lo que consta y lo que debe decir."""
    k = '96-4S'
    n.cambiar('1', k, 10, 'proyectos y/servicios sociales', 'proyectos y/o servicios sociales')
    n.cambiar('18.2', k, 11, 'Ministerio de Agricultura y Ganadería o quien hiciera sus veces', 'Ministerio de Agricultura y Ganadería o quien hiciere sus veces')
    n.cambiar('36.1', k, 11, 'empresas propiedad y/o dirigidas por mujeres', 'empresas de propiedad y/o dirigidas por mujeres')
    n.cambiar('89', k, 12, 'en términos de valor por dinero, cumpla con', 'en términos de valor por dinero, y cumpla con')
    n.cambiar('129', k, 12, 'sea igual o superior a los diez mil dólares', 'sea superior a los diez mil dólares')
    n.cambiar('162', k, 12, 'sea igual o superior a diez mil dólares', 'sea superior a diez mil dólares')
    n.cambiar('162', k, 13, 'presenten sus ofertas,', 'presenten sus ofertas.')
    n.lugar(['209.10', '209.11', '209.12', '209.13'], 'Sección Décimo Cuarta', 'Sección Décimo Quinta')
    n.cambiar('326.1', k, 13, 'Sin embargo, no siendo aplicable este principio', 'Sin embargo, no será aplicable este principio')
    n.cambiar('343', k, 14, 'el cual estará para los proveedores del Estado', 'el cual estará disponible para los proveedores del Estado')
    n.cambiar('346', k, 14, 'que emita el eludido órgano colegiado para el efecto', 'que emita el aludido órgano para el efecto')
    n.cambiar('352', k, 15, 'se cause grave perjuicio al interés público; y,', 'se cause grave perjuicio al interés público; o,')
    n.cambiar('353', k, 15, 'sin que competencia pueda delegarse', 'sin que esta competencia pueda delegarse')


def _tablas57(n):
    """Las tablas del Decreto 57, en filas. La del artículo 73.1 está publicada como imagen (página 73) y se transcribió de ella."""
    def tabla(num, patron, filas):
        v = n.parte(num)['versiones'][-1]
        v['texto'], veces = re.subn(patron, lambda _: filas, v['texto'])
        if veces != 1:
            raise ValueError(f'{num}: la tabla aparece {veces} veces')

    tabla('72.1', r'Montos: Coeficiente respecto .*?En adelante 6 días ', """Montos: Coeficiente respecto al Presupuesto Inicial del Estado | Término mínimo exigido
0,0000002-0,000002 | 2 días
0,000002-0,000007 | 3 días
0,000007-0,00003 | 4 días
0,00003-0,0002 | 5 días
0.0002-En adelante | 6 días
""")
    cabeza = 'Presupuesto referencial: fracción básica | Exceso hasta | Patrimonio exigido sobre la fracción básica (USD) | Patrimonio exigido sobre el excedente de la fracción básica (USD)'
    comunes = """1'000,000,01 | 5'000.000 incluido | 75.000 | 12,5% sobre el exceso de la fracción básica
5'000,000,01 | 10'000.000 incluido | 625.000 | 15% sobre el exceso de la fracción básica
10'000,000,01 | En adelante | 1'500.000 | 17,5% sobre el exceso de la fracción básica"""
    tabla('73.1', r'(?<=que vaya a realizarse:)\n', f"""
Bienes y/o servicios
{cabeza}
0 | 500.000 incluido | 0 | 5% sobre el exceso de 250,000 incluido
500.000,01 | 1'000.000 incluido | 15.000 | 10% sobre el exceso de la fracción básica
{comunes}
Obras
{cabeza}
0 | 200.000 incluido | NO APLICA | NO APLICA
200.000,01 | 500.000 incluido | 3.000 | 5% sobre el exceso de la fracción básica
500,000,01 | 1'000.000 incluido | 15.000 | 10% sobre el exceso de la fracción básica
{comunes}
""")
    tabla('163.1', r' Pei = \(POEm x 100\) / POEi Donde:\nPei = Puntaje por Evaluación Económica del oferente i\. POEm = (.*?) POEi = ', r'''
Pei = (POEm x 100) / POEi
Donde:
Pei = Puntaje por Evaluación Económica del oferente i.
POEm = Precio de la Oferta Económica más baja.
POEi = ''')
    tabla('163.2', r'\) Donde:\nPTOi = Puntaje Total del Oferente i Pti = Puntaje por Evaluación Técnica del oferente i Pei = Puntaje por Evaluación Económica del oferente i c1 = Coeficiente de ponderación para la evaluación técnica c2 = Coeficiente de ponderación para la evaluación económica ', ''')
Donde:
PTOi = Puntaje Total del Oferente i
Pti = Puntaje por Evaluación Técnica del oferente i
Pei = Puntaje por Evaluación Económica del oferente i
c1 = Coeficiente de ponderación para la evaluación técnica
c2 = Coeficiente de ponderación para la evaluación económica
''')
    tabla('163.2', r'0\.80 <<= c1 <<= 0\.90 0\.10 <<= c2 <<= 0\.20 ', '0.80 ≤ c1 ≤ 0.90\n0.10 ≤ c2 ≤ 0.20\n')
    tabla('74.1', r'Mayor a Hasta Término .*$', """Mayor a | Hasta | Término
0,0000002 | 0,000002 | No menor a 2 días
0,000002 | 0,000007 | No menor a 3 días
0,000007 | 0,00003 | No menor a 5 días
0,00003 | 0,0002 | No menor a 7 días
0,0002 | En adelante | No menor a 10 días""")
    tabla('85.1', r'(?<=Régimen Común) Coeficiente respecto .*?No mayor a 50 % ', """
Coeficiente respecto al presupuesto inicial del Estado: mayor a | Hasta | Monto de experiencia general mínima requerida en relación al presupuesto referencial | Monto de experiencia específica mínima requerida en relación al presupuesto referencial | Monto mínimo requerido por cada contrato en relación al monto determinado en la experiencia mínima general o específica, según corresponda
0 | 0,000002 | No mayor a 10 % | No mayor a 5 % | No mayor a 5 %
0,000002 | 0,000007 | No mayor a 20 % | No mayor a 10 % | No mayor a 10 %
0,000007 | 0,000015 | No mayor a 30 % | No mayor a 15 % | No mayor a 15 %
0,000015 | 0,00003 | No mayor a 40 % | No mayor a 20 % | No mayor a 20 %
0,00003 | 0,0002 | No mayor a 50 % | No mayor a 25 % | No mayor a 25 %
0,0002 | 0,0004 | No mayor a 60 % | No mayor a 30 % | No mayor a 30 %
0,0004 | 0,0007 | No mayor a 70 % | No mayor a 40 % | No mayor a 30 %
Mayor a 0,0007 | | No mayor a 75 % | No mayor a 60 % | No mayor a 50 %
""")


_APARTE57 = {1, 2, 4, 5, 11, 13, 16, 17, 28, 29, 30, 36, 37, 43, 45, 46, 47, 49, 52, 53, 56, 57, 60, 62, 64, 65, 66, 68, 71, 75, 77, 81, 82, 85, 86, 87, 94, 95, 96, 97, 98, 109, 111, 112, 113, 114, 117, 118, 120, 121, 122, 123, 125, 126, 129,
             132, 133, 134, 137, 138, 140, 141, 143, 145, 146, 147, 149, 151, 152, 154, 155, 156, 160, 170, 172, 179, 180, 183, 184, 185, 186, 187}


def _tercero(n, num):
    """Posición del tercer inciso de un artículo, sin contar los numerales."""
    return [i for i, x in enumerate(n.texto(num).split('\n')) if not _ROTULO.match(x)][2]


def _seccion(n, k, lineas, tras, donde):
    """Artículos de una sección nueva o sustituida: los que ya existían cambian de texto y los demás se agregan en su lugar."""
    ubicacion, nombres = n.parte(tras)['ubicacion'], {}
    for num, p, t, titulos in _piezas(lineas):
        for numero, nombre in titulos:
            orden = ['Capítulo', 'Sección', 'Parágrafo']
            clase = numero.split()[0]
            nombres = {a: b for a, b in nombres.items() if orden.index(a) < orden.index(clase)}
            nombres[clase] = (numero, nombre)
        if nombres:
            ubicacion = ', '.join([donde, *(b[0] for b in nombres.values())]) + '. ' + list(nombres.values())[-1][1]
        if any(q['num'] == num for q in n.partes):
            n.poner(num, k, p, _rotulo(num, t))
            n.parte(num)['ubicacion'] = ubicacion
        else:
            n._nueva(num, f'Art. {num}', _rotulo(num, t), k, p, ubicacion, tras)
        tras = num


INNUMERADO = 'Art. innumerado (después del 353)'


def _renglon(n, num, empieza):
    """El inciso vigente que empieza así."""
    return next(x for x in n.texto(num).split('\n') if x.startswith(empieza))


def _una(texto, viejo, nuevo):
    if texto.count(viejo) != 1:
        raise ValueError(f'«{viejo[:60]}» aparece {texto.count(viejo)} veces en «{texto[:80]}»')
    return texto.replace(viejo, nuevo)


def _entre(texto, frase, margen):
    i = texto.index(frase)
    return texto[max(0, i - margen):i + len(frase) + margen]


c.DOCS['673-9S'] = ('2024-10-28', 'Decreto Ejecutivo 436, Noveno Suplemento del R.O. 673', '')  # no está en el sitio oficial, que llega al Octavo Suplemento
AVISO_436 = ('El Decreto Ejecutivo 436 agregó aquí el artículo 219.1, sobre casos especiales de arrendamiento de locales comerciales y contratos de corto plazo. '
             'Su publicación, el Noveno Suplemento del Registro Oficial 673, no aparece en el sitio oficial, por eso su texto no se muestra.')


def _sentencia_52_25(n):
    """La Corte anuló también el reglamento de la Ley de Integridad (Decreto 57): desde ese día vuelve lo que regía antes."""
    if 'El Reglamento General a la Ley Orgánica de Integridad Pública' not in ' '.join(c.hojas('96-EC')[179]):
        raise ValueError('La sentencia no nombra el reglamento en la página 180')
    for p in n.partes:
        previas = [v for v in p['versiones'] if v['fuente']['ro'] not in ('87-3S', '96-4S')]
        if len(previas) == len(p['versiones']):
            continue
        clave, epigrafe = p['num'] or p['etiqueta'], p['epigrafe']
        if not previas or previas[-1].get('sin'):
            if p['versiones'][-1].get('sin'):
                continue
            n.poner(clave, '96-EC', 180, f"{p['etiqueta']}.- Sin efecto: la Corte Constitucional declaró inconstitucional el decreto que lo agregó.", True)
            p['derogado'], p['epigrafe'], p['versiones'][-1]['sin'] = True, 'Sin vigencia', True
        else:
            n.poner(clave, '96-EC', 180, previas[-1]['texto'], True)
            p['derogado'], p['epigrafe'] = False, c._titulo(previas[-1]['texto']) if p['num'] else epigrafe


def rg2022():
    n = Reglamento()
    _hasta_2022(n)
    _hasta_2023(n)
    _decreto206(n)
    _hasta_2025(n)
    _decreto57(n)
    _erratas57(n)
    _sentencia_52_25(n)
    n._nueva('219.1', 'Art. 219.1', AVISO_436, '673-9S', 1, n.parte('219')['ubicacion'], '219')
    n.parte('219.1')['epigrafe'] = 'Casos especiales'
    n.anotar('323', '87-3S', 178, 'El Decreto 57 manda agregar un texto «al final del inciso segundo», sin decir si cuenta los numerales. Aquí va en el inciso que trata de los efectos de la recepción de pleno derecho, donde también lo tiene el reglamento de 2025.')
    for p in n.partes:
        p['ubicacion'] = ' '.join(p['ubicacion'].split())
    return n
