"""Detecta qué leyes conocidas reforma un texto del Registro Oficial.

Es una ayuda por patrones de texto, no una lectura jurídica: el programa siempre la
muestra como "posible reforma" con la página para comprobarla.

Cómo lee: una reforma nombra la ley de dos maneras. En bloque ("En la Ley X efectúense las
siguientes reformas: 1. Sustitúyase el artículo 3…") o artículo por artículo ("Agréguese al
artículo 71 de la Ley X…"). Lo que solo cita una ley ("de conformidad con…") no cuenta.
"""
import re
import unicodedata

from . import conocidas
from . import lector

_RAIZ = r'(?:sustituy|substituy|reemplac|reform|modifi[qc]|agr?eg|incorpor|anad|inclu|insert|elimin|suprim|derog)'  # "agéguese" sale así en el R.O. 425
_MANDA = (r'\b(?:' + _RAIZ + r'[a-z]*se|se (?:reforma|sustituye|deroga|agrega|incorpora|modifica|elimina|suprime|anade|incluye)n?'
          r')\b')
VERSION = '13'  # subirla vuelve a analizar lo ya descargado, sin bajarlo otra vez
_NORMA = r'(?:ley|codigo|reglamento|decreto|acuerdo|resolucion|estatuto|normas|codificacion)\b'
_CITA = re.compile(r'(?:de conformidad (?:con|a)|conforme|segun|de acuerdo (?:con|a)|en virtud de|al amparo de|(?:previst|establecid|senalad|dispuest|determinad|contemplad|referid|contenid|exigid|requerid)[oa]s? (?:en|por)|en concordancia con|en aplicacion de)[^.;:]{0,110}$')
_SIGUIENTES = r'siguientes? (?:reforma|modificacion|cambio|disposicion(?:es)? reformatoria)'
_BLOQUE_ANTES = re.compile(r'(?:(?:reform|modifi[qc])[a-z]*se(?: en)?|reformas?|reformatori[ao]s?|modificaci(?:on|ones))(?: parcial(?:es)?)? ?(?:al?|del?|para|en)?(?: la| el| las)? ?["“]?$')
_BLOQUE = re.compile(r'(?:\b(?:en|a|al|del?)(?: la| el| las)? )(' + _NORMA + r')[^;:"“”]{0,260}?(?:' + _SIGUIENTES + r'|(?:efectu|realic|introdu)\w*se (?:las |los )?(?:siguiente|reforma|modifica|cambio)\w*)')
_SIGUIENTES_A = re.compile(_SIGUIENTES + r'(?:es|s)? (?:al?|del?|en)(?: la| el| las)? (' + _NORMA + ')')
# "En el Código X, incorpórese…" y el subtítulo "De las reformas al Código X. Artículo 7.- Agréguese…".
_ORDEN_DIRECTA = re.compile(r'[ ,(]{0,3}(?:(?:[a-z]+|publicad[oa][^;:"“”]{0,120})[ ,)]{1,3})?' + _MANDA)
_TRAS_SUBTITULO = re.compile(r'[^;:]{0,60}?\b(?:art(?:iculo|\.) ?\w+ ?\.? ?[-–—.]|primer[oa]\b|1\.)')
_PRECEDENTE = re.compile(r'precedente jurisprudencial obligatorio')
_INCONST = re.compile(r'(?:\bdeclarar|\bse declara) (?:la |su )?inconstitucional\w*[^.;]{0,260}$')
# Cambia el efecto sin tocar las palabras: "se amplía el término previsto en el artículo 10 de la Resolución X".
_PLAZO = re.compile(r'(?:\bse (?:dispone la (?:ampliacion|prorroga|suspension)|amplian?|prorrogan?|suspenden?|dejan? sin efecto)|\b(?:ampliar|prorrogar|suspender|dejar sin efecto) )(?:[^.;]|\bn(?:ro|o)\.){0,170}$')
_ARTS = re.compile(r'\bart(?:iculos?|s?\.) ?(\d+(?:\.\d+)*(?:[-.][a-z]\b)?)((?:(?:,| y| e|, y) ?(?:el |del )?(?:art(?:iculo|\.) ?)?\d+(?:\.\d+)*)*)')


def _clave(a):
    return [int(x) if x.isdigit() else 0 for x in re.split(r'[.-]', a)]


def detectar(paginas, sumario=''):
    """[{sigla, articulos, pagina, extracto, detalle: {artículo: [página, extracto]}}] según los textos por página."""
    partes, originales, donde, largo = [], [], [], 0
    for n, p in enumerate(paginas, 1):
        junta = re.sub(r'-\n(?=[a-záéíóúñ])', '', p)
        t = lector.normal(junta) + ' '
        # El mismo texto con tildes y mayúsculas, letra por letra, para mostrarlo.
        o = re.sub(r'\s+', ' ', unicodedata.normalize('NFC', junta)) + ' '
        donde.append((largo, n))
        partes.append(t)
        originales.append(o if len(o) == len(t) else t)
        largo += len(t)
    texto, original = ''.join(partes), ''.join(originales)
    m = re.search(r'\bconsiderando ?:', texto)
    portada = min(donde[min(3, len(donde) - 1)][0] if len(donde) > 1 else 3000, m.start() if m else largo) if donde else 0

    def pagina(pos):
        return [n for ini, n in donde if ini <= pos][-1]

    def pasaje(pos, atras=220):
        corte = max(texto.rfind(x, max(0, pos - atras), pos) for x in ('. ', '; ', '" ', '” '))
        ini = corte + 2 if corte >= 0 else max(0, pos - 100)
        return original[ini:pos + 480].strip(' -')

    halla = {}

    def anotar(sigla, pos, arts=()):
        r = halla.setdefault(sigla, {'pos': pos, 'arts': set(), 'firme': False, 'detalle': {}})
        if arts and not r['firme']:
            r['pos'], r['firme'] = pos, True
        r['arts'].update(arts)
        for a in arts:
            r['detalle'].setdefault(a, [pagina(pos), pasaje(pos)])

    def considerando(pos):
        """¿Está dentro de un "Que, el artículo 65 de la Ley X dispone…"?"""
        m = re.search(r'(?:[;:.,”"]|^|\by|considerando)\s*que,? (?:[^;]{0,330})$', texto[max(0, pos - 340):pos])
        return bool(m) and not re.search(r'\b(?:resuelve|decreta|acuerda|expide|expedir|reforme(?:n)?se|sustituya(?:n)?se|agregue(?:n)?se)\b', m[0])

    menciones = conocidas.menciones(texto)
    inicio = {ini: s for ini, _, s in menciones}
    # En qué ley está cada tramo del texto: (posición, sigla o None si es otra norma).
    tramos = [(m.start(), None) for m in re.finditer(r'\bconsiderando ?:', texto)]
    for m in [*_BLOQUE.finditer(texto), *_SIGUIENTES_A.finditer(texto)]:
        s = inicio.get(m.start(1)) or next((x for i, x in inicio.items() if m.start(1) - 45 <= i <= m.start(1) + 45), None)
        if not _CITA.search(texto[max(0, m.start() - 120):m.start()]):
            tramos.append((m.start(), s))
            if s:
                anotar(s, m.start())
    for ini, fin, s in menciones:
        antes = texto[max(0, ini - 230):ini]
        if (_CITA.search(antes) and not _PLAZO.search(antes)) or considerando(ini):
            continue
        if _BLOQUE_ANTES.search(antes) and (ini < portada or re.search(r'(?:reform|modifi[qc])[a-z]*se(?: en)?(?: la| el| las)? ?$|\b(?:expide(?:n|se)?|expidense|expedir|resuelve|decreta|acuerda)\b', antes)):
            tramos.append((ini, s))
            anotar(s, ini)
        elif re.search(r'\b(?:en|al?)(?: el| la| los| las)? $', antes) and _ORDEN_DIRECTA.match(texto, fin) or \
                re.search(r'\b(?:reformas?|reformatorias?|modificaciones) (?:al?|en)(?: el| la)? ["“]?$', antes) and _TRAS_SUBTITULO.match(texto, fin) and re.search(_MANDA, texto[fin:fin + 260]):
            tramos.append((ini, s))
            anotar(s, ini)
        elif _INCONST.search(antes) and s != 'CRE':
            m = re.search(r'art(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)[^.;]{0,60}$', antes)
            anotar(s, ini, [m[1]] if m else [])
        elif _PLAZO.search(antes):
            m = re.search(r'art(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)(?:[^.;]|\bn(?:ro|o)\.){0,60}$', antes)
            anotar(s, ini, [m[1]] if m else [])
    for linea in map(lector.normal, sumario.split('\n')):
        if re.search(r'declara\w*[^.;]{0,60}inconstitucional', linea):
            for ini, _, s in conocidas.menciones(linea):
                m = re.search(r'\bart(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)[^.;]{0,60}$', linea[:ini])
                if m and s != 'CRE':
                    anotar(s, next((i for i, _, x in menciones if x == s), 0), [m[1]])
        # También cuando se expide completo de nuevo: reemplaza al anterior.
        for m in re.finditer(r'(?:reform|modific|expid|codific)\w* (?:parcial(?:mente|es)? )?(?:al?|del?|el|la|las|los)(?: la| el| las| los)? ', linea):
            nombradas = conocidas.menciones(linea[m.end():m.end() + 260])
            if nombradas and nombradas[0][0] <= 3 and 'reglamento' not in linea[:m.start()]:
                # La página útil es la primera mención después del sumario.
                s = nombradas[0][2]
                anotar(s, next((i for i, _, x in menciones if x == s and len(donde) > 1 and i >= donde[1][0]), 0))
    if _PRECEDENTE.search(lector.normal(sumario)):
        # La Corte Nacional fija cómo se aplica un artículo; las copias codificadas lo cuentan como reforma.
        for p in re.finditer(r'(?:declara\w*|establec\w*|aprob\w*|punto de derecho)', texto):
            for ini, _, s in menciones:
                if 0 < ini - p.start() < 1500 and s != 'CRE' and not considerando(ini):
                    m = re.search(r'\bart(?:iculos?|s?\.) ?(\d+(?:\.\d+)*)[^.;]{0,60}$', texto[max(0, ini - 110):ini])
                    if m:
                        anotar(s, ini, [m[1]])
    tramos.sort(key=lambda x: x[0])
    # Si la edición trae una sola norma, lo que no dice a qué ley se refiere es de la ley del título.
    una = re.match(r'\W*(?:(?:asamblea nacional|funcion legislativa|presidencia de la republica)\W+)?(?:decreto n\S+ \d+ )?(?:ley|se expiden) ', lector.normal(sumario))
    titulo = re.findall(r'reforma(?:s|toria)? (?:al?|del?|a los?) [^.;]{0,200}', lector.normal(sumario)) if una and len(sumario) < 450 else []
    principal = next((s for _, _, s in conocidas.menciones(titulo[0])), None) if len(titulo) == 1 else None

    for m in _ARTS.finditer(texto):
        antes = re.split(r'[.;"“”] ', texto[max(0, m.start() - 190):m.start()])[-1]
        despues = texto[m.end():m.end() + 230]
        if re.match(r'\s?\.? ?[-–—]', despues):  # "Artículo 12.- …" es de la norma que reforma
            continue
        orden = re.search(_MANDA, antes) or re.match(r'[^.;"“”]{0,170}?' + _MANDA, despues)
        if not orden or _CITA.search(antes):
            continue
        mandos = list(re.finditer(_MANDA, antes))
        if not mandos and re.search(r'\bque,? (?:en )?(?:el|la|los|las)\b[^.;]{0,80}$', antes):
            continue  # considerando: "que el artículo 45… establece que…"
        medio = re.search(_NORMA + r'.*', antes[mandos[-1].end():]) if mandos else None
        if medio:  # "sustitúyase en la Ley X el artículo 5": la norma va antes del artículo
            nombradas = conocidas.menciones(medio[0])
            if not nombradas or nombradas[0][0] > 3 or re.search(r'interpretativa|reformatoria', medio[0]):
                continue
            anotar(nombradas[0][2], m.start(), [m[1], *re.findall(r'\d+(?:\.\d+)*', m[2])])
            continue
        arts = [m[1], *re.findall(r'\d+(?:\.\d+)*', m[2])]
        nuevo = re.match(r'[^"“]{0,200}siguientes? articulos?[^"“]{0,40}["“] ?art(?:iculo|\.) ?(\d+\.\d+)', despues)
        if nuevo:
            arts.append(nuevo[1])
        otra = re.match(r'[^.;:"“”]{0,90}?\b(?:de la|del|de las) (?=' + _NORMA + r')', despues)
        if otra:
            s = inicio.get(m.end() + otra.end())
            if s is None and re.match(r'(?:ley|codigo|reglamento)(?: |,)(?=[a-z])(?!y |que |se |el |la |por )', texto[m.end() + otra.end():][:60]):
                continue  # reforma otra norma que el programa no conoce
        else:
            s = None
        if s is None:
            previos = [x for p, x in tramos if p <= m.start()]
            s = previos[-1] if previos and previos[-1] else principal
        if s and not (s == 'CRE' and not otra):
            anotar(s, m.start(), arts)
    if 'CRE' in halla and not re.search(r'(?:enmienda|reforma)\w* (?:parcial )?(?:constitucional|a la constitucion)', lector.normal(sumario) + texto[:portada]):
        del halla['CRE']  # casi siempre es una cita, no una reforma

    sale = []
    for s, r in halla.items():
        sale.append({'sigla': s, 'articulos': ', '.join(sorted(r['arts'], key=_clave)), 'pagina': pagina(r['pos']), 'extracto': pasaje(r['pos']), 'detalle': r['detalle']})
    return sale
