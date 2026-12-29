"""La LOSNCP desde su publicación (R.O. 395-S, 04/08/2008), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import consolidar as c

NOMBRE = 'Ley Orgánica del Sistema Nacional de Contratación Pública'
_LEIDOS = {}


def _ocr(t):
    """Errores repetidos del reconocimiento de letras en páginas escaneadas."""
    for a, b in ((r'\bE[Il1]\b', 'El'), (r'\be[I1]\b', 'el'), (r'\bdc\b', 'de'), (r'\bsc\b', 'se'), (r'\ba1\b', 'al'), (r'\bde1\b', 'del'), (r'\b10 (?=(?:previsto|determinado|dispuesto|establecido|anterior|que|cual|referente|siguiente|estipulado|señalado)\b)', 'lo '),
                 (r'\bA1 (?=[a-z])', 'Al '), (r'(?<=[a-z])•', ''), (r'\bpor 10\b', 'por lo'), (r'inforrne', 'informe'), (r'norrnativ', 'normativ'), (r'\bPú blica', 'Pública'), (r'ofcrcnte', 'oferente'), (r'debcran', 'deberán'), (r'\beconomia\b', 'economía'), (r'\b([Aa])rticulo', r'\1rtículo'), (r'\bdias\b', 'días'),
                 (r'\bilegitima\b', 'ilegítima'), (r'\bespecificas\b', 'específicas'), (r'\b10 (?=(?:requier|cual\b|prevea|regule|el SERCOP)|que\b)', 'lo '), (r'\b2S\.2', '25.2')):
        t = re.sub(a, b, t)
    return t


# Las claves con año son las más nuevas de este programa; en las otras, algunas marcas usan el encabezado como final.
_ENCABEZADO = re.compile(r'(?:\d+ -+ )?(?:\w+ )?(?:Suplemento -+ )?Registro Oficial N\S+ \d+ -+ .*\d{4}(?: -+ \d+)?$', re.I)


def documento(clave, desde=1, hasta=None):
    """[(página, línea)] de una publicación, sin encabezados."""
    if clave not in _LEIDOS:
        lineas = [(n, x) for n, h in enumerate(c.hojas(clave), 1) for x in h]
        _LEIDOS[clave] = [(n, x) for n, x in lineas if not re.match(r'^(?:\d{1,3}|\d{1,3} d\w? \d{3}|P\w{0,2}[Il1]|(?:Segundo |Tercer |Cuarto )?Suplemento N[Oº°] ?\d+ ?-? ?Registro Oficial|Registro Oficial ?- ?.*Suplemento.*|(?:Lunes|Martes|Miércoles|Jueves|Viernes),? \d+ de \w+ (?:de|del) \d{4})$', x.strip(), re.I)
                          and not (clave.startswith('ro20') and _ENCABEZADO.match(x.strip()))]
    return [(n, x) for n, x in _LEIDOS[clave] if n >= desde and (hasta is None or n <= hasta)]


def _flexible(marca):
    return r'\s+'.join(re.escape(p) for p in marca.split())


def cita(clave, empieza, termina=None, desde=1, hasta=None, incluye=False, cual=None):
    """(página, texto) desde `empieza` (incluido) hasta `termina` (sin incluirlo, salvo `incluye`)."""
    lineas, junto, inicio = documento(clave, desde, hasta), '', []
    for n, x in lineas:
        inicio.append((len(junto), n))
        junto += x + '\n'
    junto = _ocr(junto) if clave in ESCANEADAS else junto
    junto = re.sub(r'(?<=[a-záéíóúñ])(f[il]) (?=[a-záéíóúñ])|\b(f[il]) (?=[a-záéíóúñ])', lambda m: m[1] or m[2], junto)  # "benefi cio"
    halladas = list(re.finditer(_flexible(empieza), junto))
    if not halladas or len(halladas) != 1 and cual is None:
        raise ValueError(f'{clave}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a = halladas[cual or 0].start()
    b = len(junto)
    if termina:
        m = re.compile(_flexible(termina)).search(junto, a + len(empieza) // 2)
        if not m:
            raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
        b = m.end() if incluye else m.start()
    t = c.unir(junto[a:b].strip().split('\n'))
    t = re.sub(r'^["“\s]+', '', t)
    if clave in ESCANEADAS:  # numerales que quedaron en la misma línea
        t = re.sub(r'(?<=[;:.]) (?=\d{1,2}\. ?[A-ZÁÉÍÓÚ][a-zé])', '\n', t)
        t = re.sub(r'(?<=[;:]) ((?:[yo], )?)(?=[a-h]\) [a-z])', lambda m: (' ' + m[1].strip() if m[1] else '') + '\n', t)
    if t.count('”') + t.count('"') > t.count('“') + (t.count('"') - t.count('"') % 2) - 0:
        t = re.sub(r'[”"]\s*([.;,]?)\s*$', r'\1', t)
    return next(n for i, n in reversed(inicio) if i <= a), t.strip()


ESCANEADAS = {'150-2S', '392-2S', '496-2S', '525-S', '758-3S', '38-7S', '425-3S'}


def original():
    """La ley de 2008: páginas 4 a 26 de la publicación."""
    from nucleo import lector
    paginas = [h if 4 <= n <= 26 else [] for n, h in enumerate(c.hojas('395-S'), 1)]
    for h in paginas:  # "Artículo" quedó en una línea y su número en la siguiente
        for i in range(len(h) - 1, 0, -1):
            if h[i - 1].strip() == 'Artículo' and re.match(r'\d+\.-', h[i].strip()):
                h[i - 1:i + 1] = [f'Artículo {h[i].strip()}']
    return [{**t, 'texto': c.ordenar(t['texto'])} for t in lector.trozos(paginas)]


# ---------- piezas ----------

_CABEZAS = re.compile(r'\s*\n?(?:T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N|Sección|Capítulo|Título) (?:[IVXL]+|[A-ZÚ][a-zé]+)\b[^\n]*(?:\n[A-ZÁÉÍÓÚÑ ,;.\-]{4,}$)*$')
ACENTOS = {'SEPTIMA': 'Séptima', 'DECIMA': 'Décima', 'UNDECIMA': 'Undécima', 'DUODECIMA': 'Duodécima'}
ORDINALES = ['PRIMERA', 'SEGUNDA', 'TERCERA', 'CUARTA', 'QUINTA', 'SEXTA', 'SEPTIMA', 'OCTAVA', 'NOVENA', 'DECIMA', 'UNDECIMA', 'DUODECIMA']


def _una(patron, nuevo, texto):
    texto, veces = re.subn(patron, lambda _: nuevo, texto)
    if veces != 1:
        raise ValueError(f'«{patron[:60]}» aparece {veces} veces')
    return texto


def _sin_cabeza(t):
    while True:
        n = _CABEZAS.sub('', t).rstrip()
        if n == t:
            return t
        t = n


def _incisos(texto):
    return texto.split('\n')


class Ley(c.Norma):
    """Norma con las órdenes que usan estas reformas: por inciso, por numeral y por publicación completa."""

    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = 'LOSNCP', NOMBRE, '2008-08-04', ['395-S'], []
        for t in original():
            if t['num']:
                self._nueva(t['num'], f"Art. {t['num']}", _sin_cabeza(t['texto']), '395-S', t['pagina'], t['ubicacion'])
            elif t['etiqueta'].startswith('Disposiciones'):
                clase = 'general' if 'generales' in t['etiqueta'] else 'transitoria'
                trozos = re.split(r'\s*\n?(?=\b(?:' + '|'.join(ORDINALES) + r')\s?(?:\.\s?-|:))', t['texto'])[1:]
                for x in filter(str.strip, trozos):
                    if clase == 'transitoria' and x.startswith('PRIMERA.- El último inciso'):  # aquí empiezan las derogatorias
                        break
                    self._nueva('', f"Disposición {clase} {ACENTOS.get(x.split('.')[0].split(':')[0].strip(), x.split('.')[0].split(':')[0].strip().capitalize())}", x.strip(), '395-S', t['pagina'], f'Disposiciones {clase}es' if clase == 'general' else 'Disposiciones transitorias')
            elif t['etiqueta'].startswith('Disposicion final'):
                self._nueva('', 'Disposición final', re.split(r'\nDad[ao] ', t['texto'])[0].strip(), '395-S', t['pagina'], 'Disposición final')

    def _nueva(self, num, etiqueta, texto, clave, pagina, ubicacion, tras=None):
        p = {'num': num, 'etiqueta': etiqueta, 'epigrafe': c._titulo(texto) if num else '', 'ubicacion': ubicacion, 'derogado': False, 'versiones': [self._version(clave, texto, pagina, False)]}
        self.partes.insert(self.partes.index(self.parte(tras)) + 1 if tras else len(self.partes), p)
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        self.fecha = max(self.fecha, c.DOCS[clave][0])

    def entero(self, num, clave, empieza, termina, **k):
        """El artículo se sustituye completo."""
        pagina, t = cita(clave, empieza, termina, **k)
        self.poner(num, clave, pagina, re.sub(r'^(?:Art[íi]culo|Art)\.?\s*[-–]?\s*[\d.]+[A-Z]?\s*\.?\s*[-–]*\s*', f'Artículo {num}.- ', _sin_cabeza(t), count=1))

    def suma(self, tras, num, clave, empieza, termina, ubicacion=None, **k):
        """Artículo nuevo después de otro."""
        pagina, t = cita(clave, empieza, termina, **k)
        t = re.sub(r'^(?:Art[íi]culo|Art)\.?\s*[-–]?\s*\d[\d.-]*[A-Z]?\s*\.?\s*[-–]*\s*', f'Artículo {num}.- ', _sin_cabeza(t), count=1)
        self._nueva(num, f'Art. {num}', t, clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)

    def parrafo(self, num, clave, i, empieza, termina=None, modo='cambia', cuantos=1, **k):
        """El inciso `i` (o los `cuantos` desde `i`) cambia por la cita, o la cita entra antes o después."""
        pagina, t = cita(clave, empieza, termina, **k)
        self.lineas(num, clave, pagina, i, _sin_cabeza(t), modo, cuantos)

    def lineas(self, num, clave, pagina, i, texto, modo='cambia', cuantos=1):
        x = _incisos(self.texto(num))
        if isinstance(i, str):
            iguales = [n for n, y in enumerate(x) if y.startswith(i)]
            if len(iguales) != 1:
                raise ValueError(f'LOSNCP {num}: {len(iguales)} incisos empiezan con «{i}»')
            i = iguales[0]
        i = i if i >= 0 else len(x) + i
        nuevo = texto.split('\n') if texto else []
        x[i if modo != 'despues' else i + 1:i + cuantos if modo == 'cambia' else i + (modo == 'despues')] = nuevo
        self.poner(num, clave, pagina, '\n'.join(x), True)

    def disposicion(self, nombre, clave, empieza, termina, clase='general', **k):
        """Disposición nueva, o texto nuevo de una que ya existe."""
        pagina, t = cita(clave, empieza, termina, **k)
        etiqueta = f'Disposición {clase} {nombre}'
        if any(p['etiqueta'] == etiqueta and not p['derogado'] for p in self.partes):
            return self.poner(etiqueta, clave, pagina, t)
        grupo = [p for p in self.partes if p['etiqueta'].startswith(f'Disposición {clase} ')]
        self._nueva('', etiqueta, t, clave, pagina, grupo[-1]['ubicacion'], grupo[-1]['etiqueta'])
        return None

    def nombres(self, clave, pagina):
        """Transitorias Tercera y Quinta de 2013: el Instituto pasa a ser el Servicio, y el portal, "portal institucional"."""
        for p in self.partes:
            viejo = p['versiones'][-1]['texto']
            nuevo = re.sub(r'\bInstituto Nacional de Contratación Pública\b', 'Servicio Nacional de Contratación Pública', viejo)
            nuevo = re.sub(r'\b(?:INCOP|INCP)\b', 'SERCOP', nuevo)
            nuevo = re.sub(r'(?i)portal www\.compras ?p[úu]blicas\.gov\.ec', 'portal institucional', nuevo)
            if nuevo != viejo:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)

    def deroga(self, num, clave, pagina, motivo):
        self.poner(num, clave, pagina, motivo, True)
        p = self.parte(num)
        p['derogado'], p['epigrafe'], p['versiones'][-1]['sin'] = True, 'Sin vigencia', True


# ---------- 2008 a 2016 ----------

def _hasta_2016(n):
    n.parrafo('2', '409-S', '8. ', '8. Los que celebren el Estado', '(el resaltado', desde=42)
    n.parrafo('2', '48-S', '8. ', '8. Los que celebren el Estado con entidades', '2. DEROGATORIAS', desde=25, cual=0)
    k = '100-2S'
    n.parrafo('6', k, '9. ', '9a.- Delegación', '2.- Sustitúyase el numeral 15', 'despues')
    n.parrafo('6', k, '15. ', '15. Local.-', '3.- Sustitúyase el numeral 16')
    n.parrafo('6', k, '16. ', '16. Máxima Autoridad:', '4.- Sustitúyase el numeral 21')
    n.parrafo('6', k, '21. ', '21. Origen Nacional:', '5.- Sustitúyase el numeral 22')
    n.parrafo('6', k, '22. ', '22. Participación Local:', 'Artículo 2.- En el artículo 10', cuantos=1)
    n.parrafo('10', k, 0, 'El Servicio Nacional de Contratación Pública (SERCOP).- Créase', '2.- Sustitúyase el segundo inciso')
    n.lineas('10', k, 3, 0, 'Artículo 10.- ' + n.texto('10').split('\n')[0])
    n.parrafo('10', k, 1, 'El Servicio Nacional de Contratación Pública ejercerá la rectoría', '3.- Sustitúyase los numerales 15')
    n.parrafo('10', k, '15. ', '15. Elaborar y publicar las estadísticas', '4.- Luego del numeral 17', cuantos=3)
    n.parrafo('10', k, '17. ', '18. Las demás establecidas en la presente ley', 'Artículo 3.- Al artículo 11', 'despues')
    n.parrafo('11', k, '1. ', '1. El Ministro responsable de la Producción', '2.- Luego del numeral 5')
    n.parrafo('11', k, '5. ', '6. La máxima autoridad del organismo encargado', 'Artículo 4.- Remplácese', 'despues')
    p, t = cita(k, 'Artículo 25.1. Participación Nacional', 'Artículo 25.2. Preferencia')
    n.suma('25', '25.1', k, 'Artículo 25.1. Participación Nacional', 'Artículo 25.2. Preferencia')
    n.suma('25.1', '25.2', k, 'Artículo 25.2. Preferencia', 'Artículo 5.- Sustitúyase el artículo 33')
    n.deroga('25', k, p, 'Artículo 25.- Reemplazado por los artículos 25.1 y 25.2.')
    n.entero('33', k, 'Art 33.- Declaratoria de Procedimiento Desierto', 'Artículo 6.- En el artículo 35')
    n.cambiar('35', k, 4, 'los oferentes', 'los adjudicatarios') if 'al oferente o a los oferentes' not in n.texto('35') else n.cambiar('35', k, 4, 'al oferente o a los oferentes', 'al adjudicatario o a los adjudicatarios')
    n.parrafo('35', k, 1, 'Con la declaratoria de adjudicatario fallido, la máxima', 'Artículo 7.- En el segundo inciso', 'despues')
    n.cambiar('37', k, 4, 'treinta (30) días', 'ocho (8) días')
    n.cambiar('40', k, 4, 'haya determinado la entidad, institución', 'haya determinado la institución')
    n.parrafo('41', k, '2. ', '2. Acreditar antecedentes y experiencia', 'Artículo 10.- En el artículo 47')
    n.parrafo('47', k, 1, 'De existir una sola oferta técnica calificada', 'Artículo 11.- En el Capítulo IV', 'despues')
    n.entero('50', k, 'Artículo 50.- Procedimiento de Cotización', 'Artículo 13.- En el artículo 51')
    n.parrafo('51', k, -2, 'En los casos de los numerales 1 y 3 se podrá contratar', 'Artículo 14.- Sustitúyase el artículo 52')
    n.entero('52', k, 'Art. 52.- Contratación Preferente', 'Artículo 15.- A continuación del artículo 52')
    n.suma('52', '52.1', k, 'Art. 52.1.- Contrataciones de ínfima', 'Artículo 16.- Refórmese el artículo 58', 'Sección II. Ínfima cuantía')
    n.parrafo('58', k, 1, 'Perfeccionada la declaratoria de utilidad pública o de interés social, se buscará', '2. Cámbiese el texto del séptimo')
    n.parrafo('58', k, 6, 'En el supuesto de que no sea posible un acuerdo directo se procederá', 'Artículo 17.- A continuación')
    n.suma('59', '59.1', k, 'Art. 59-1.- Feria Inclusiva', 'Artículo 18.- Agréguese a continuación', 'CAPÍTULO VI. Feria inclusiva')
    n.parrafo('73', k, -1, 'En caso de incumplimiento, el banco, la institución', 'Artículo 19.- En el segundo inciso', 'despues')
    n.cambiar('74', k, 6, 'corregida', 'adjudicada')
    n.cambiar('74', k, 6, '0.000003', '0,000002')
    n.cambiar('81', k, 6, 'a solicitud del contratista notificará', 'a solicitud del contratista notificará obligatoriamente')
    n.parrafo('81', k, -1, 'La entidad contratante declarará la recepción presunta a su favor', 'Artículo 22.- En el artículo 95', 'despues')
    n.cambiar('81', k, 6, 'que dicha recepción se produjo', 'que dicha recepción se produjo' + cita(k, '; la negativa del funcionario será causal', 'Artículo 21.- En el artículo 81')[1].rstrip('”" '))
    n.parrafo('87', k, 0, 'Art. 87.- Normas para la aplicación', '2. Suprímase la siguiente frase', cuantos=2)
    n.lineas('87', k, 6, 0, re.sub(r'^Art\. 87', 'Artículo 87', n.texto('87').split('\n')[0]))
    n.cambiar('88', k, 7, ' Si se sobrepasa el mencionado porcentaje será necesario tramitar un contrato complementario.', '')
    n.parrafo('95', k, 1, 'Si el contratista no justificare la mora o no remediare', '2. El inciso final del artículo 95')
    n.parrafo('95', k, -1, 'Una vez declarada la terminación unilateral, la Entidad', 'Artículo 23.- Refórmese los artículos 87')
    n.parrafo('99', k, -2, 'La máxima autoridad de la entidad, así como los funcionarios o servidores de la misma que', '2. Sustitúyase el último inciso')
    n.parrafo('99', k, -1, 'La Entidad contratante, obligatoriamente seguirá la acción', 'Artículo 25.- Sustitúyase el artículo 102')
    n.entero('102', k, 'Art. 102.- Reclamaciones.-', '2. Art. 103.- Del Recurso')
    n.entero('103', k, 'Art. 103.- Del Recurso.-', 'Artículo 26.- A continuación del Art. 105')
    t6 = 'Título VI. De las infracciones y sanciones'
    n.suma('105', '106', k, 'Artículo 106.- Infracciones de proveedores', 'Artículo 107.- Las infracciones previstas', t6)
    n.suma('106', '107', k, 'Artículo 107.- Las infracciones previstas', 'Artículo 108.- Cuando el Servicio', t6)
    n.suma('107', '108', k, 'Artículo 108.- Cuando el Servicio', 'Artículo 27.- Incorpórense', t6)
    n.disposicion('Séptima', k, 'SÉPTIMA.- En cualquiera de las modalidades', 'OCTAVA.- Acción Pública')
    n.disposicion('Octava', k, 'OCTAVA.- Acción Pública', 'Artículo 28.- Incorpórense')
    n.nombres(k, 8)
    n.parrafo('2', '332-2S', '9. ', '10. Los de contratación que requiera el Banco Central', 'Décima segunda.-', 'despues', desde=86, hasta=87)
    n.suma('58', '58.1', '652-S', 'Art. 58.1.- Adquisición de inmuebles', 'Quinta.- Reformas a la Ley Orgánica de Empresas')
    x = n.texto('2').split('\n')
    x = [a for a in x if a not in ('y,', 'y')]
    i = next(a for a, y in enumerate(x) if y.startswith('8. ')) + 1
    n.lineas('2', '652-S', 14, i, x[i].rstrip('. ') + cita('652-S', '; y, los que realicen las empresas de economía mixta', 'Sexta.- Reformas a la Ley de Minería')[1].join(['', '']))
    n.parrafo('1', '899-S', '8. ', 'Quedan excluidos de esta ley, la contratación', 'CUARTA.- Refórmese en el Código Orgánico de Organización', 'despues', desde=100)


# ---------- 2017 a 2025 ----------

_MALO150 = [('Informaci09', 'información'), ('informaci09', 'información'), ('contractuales: las que', 'contractuales, las que'), (' 10 establecido', ' lo establecido'), ('si 10 hubiere', 'si lo hubiere'), ('capacidad inter operabilidad', 'interoperabilidad')]


def _de150(empieza, termina, antes=''):
    """Páginas 56 y 57 de la ley de 2017: una imagen de mala calidad, corregida palabra por palabra contra la página."""
    t = ' '.join(x for _, x in documento('150-2S', 56, 57))
    t = re.sub(r'\s+', ' ', t)
    for a, b in _MALO150:
        t = t.replace(a, b)
    i = re.search(_flexible(empieza), t)
    if not i:
        raise ValueError(f'150-2S: no se halló «{empieza[:60]}»')
    t = t[i.start():]
    f = re.search(_flexible(termina), t) if termina else None
    t = t[:f.start()] if f else t
    return antes + re.sub(r'(?<=\.) (?=(?:Cuando su|En todos los casos|No se podrá|En este proceso))', '\n', _ocr(t).strip(' "”'))


def _hasta_2025(n):
    k = '966-2S'
    n.cambiar('10', k, 3, n.texto('10').split('\n')[0], n.texto('10').split('\n')[0].rstrip('. ') + ' ' + cita(k, 'y gozará de fuero de Corte Nacional', 'Artículo 2. Agregar como inciso')[1].rstrip('”" '))
    n.parrafo('23', k, -1, 'Los contratistas y funcionarios que elaboren los estudios', 'Artículo 3.- Sustituir en el numeral 3', 'despues')
    n.cambiar('53', k, 3, '0,1%', '0,000007')
    n.lineas('54', k, 3, 0, 'Artículo 54.- Procedimiento de Selección.- ' + cita(k, 'La selección del contratista para la celebración de este tipo', 'Artículo 5. Sustituir el Artículo 58')[1])
    n.suma('58.1', '58.10', k, 'Artículo.- 58.10', 'Artículo 7. Sustitúyase')  # su texto se toma abajo del 58.1 que se renumera
    viejo = n.texto('58.1')
    n.poner('58.10', k, 5, viejo.replace('Artículo 58.1.-', 'Artículo 58.10.-', 1), True)
    marcas = ['Artículo 58.- Declaratoria de utilidad pública', 'Artículo 58.1.- Negociación y precio', 'Artículo 58.2.- Falta de acuerdo', 'Artículo 58.3.- Expropiación parcial', 'Artículo 58.4. Afectación actividades', 'Artículo 58.5.- Ocupación temporal',
              'Artículo 58.6.- Gravámenes', 'Artículo 58.7.- Reversión', 'Artículo 58.8.- Adquisición de bienes públicos', 'Artículo 58.9.- Bienes en el extranjero', 'Artículo 6. Renumerar el Artículo 58.1']
    n.entero('58', k, marcas[0], marcas[1])
    n.entero('58.1', k, marcas[1], marcas[2])
    for i in range(2, 10):
        n.suma(f'58.{i - 1}', f'58.{i}', k, marcas[i], marcas[i + 1])
    n.entero('78', k, 'Artículo 78.- Cesión de los Contratos', 'Artículo 8. Sustituir el Artículo 87')
    n.entero('87', k, 'Artículo 87.- Normas para la aplicación', 'Artículo 9. Sustituir el Artículo 88')
    n.entero('88', k, 'Artículo 88.- Diferencia en cantidades', 'Artículo 10. Sustituir el Artículo 89')
    n.entero('89', k, 'Artículo 89.- Órdenes de trabajo', 'Artículo 11. Sustituir el Artículo 100')
    n.entero('100', k, 'Artículo 100.- Responsabilidad de los Consultores', 'Artículo 12. Sustituir el literal c')
    n.parrafo('106', k, 'c. ', 'c. Proporcionar información falsa', 'Artículo 13. Sustituir la Disposición')
    n.disposicion('Séptima', k, 'SÉPTIMA.- En cualquiera de las modalidades', 'Artículo 14. Añadir la siguiente')
    n.disposicion('Novena', k, 'NOVENA.- Contribución Especial', 'Capítulo II')
    n.suma('58', '58A', '31-2S', 'Artículo 58A', 'SEXTA.- Refórmase en la Ley Orgánica de la Contraloría')
    k = '150-2S'
    n.lineas('2', k, 56, '1. ', _de150('1. Las de adquisición de fármacos y otros bienes', '"? ?2. Sustitúyase el segundo inciso'.replace('"? ?', '')) .rstrip('. "') + ';')
    n.lineas('71', k, 57, 1, _de150('Las multas se impondrán por retardo', '3. En el primer inciso'))
    n.cambiar('Disposición general Segunda', k, 57, 'delegados o agentes de compra.', 'delegados o agentes de compra, excepto en el caso de lo previsto en el numeral 1 del artículo 2 de esta Ley en lo correspondiente a compras realizadas a organismos internacionales.')
    n._nueva('', 'Disposición general Décima', _de150('Toda la información relacionada con los pagos', None, 'Décima.- '), k, 57, 'Disposiciones generales', 'Disposición general Novena')
    n.cambiar('25.2', '309-S', 26, 'reserva de mercado,', 'reserva de mercado, entrega de anticipos,')
    n.disposicion('agregada en 2018', '309-S', 'En los procesos de contratación pública para la provisión de bienes y servicios para proyectos sociales', 'SECCIÓN VIGÉSIMO PRIMERA')
    k = '392-2S'
    n.parrafo('6', k, '9. ', '9.1. Colusión en contratación', 'SEGUNDA.- Refórmase el artículo 10', 'despues')
    n.parrafo('10', k, '16. ', '16. Certificar a los servidores', 'b. Sustitúyase el numeral 18')
    n.parrafo('10', k, '18. ', '18. Requerir la aplicación inmediata', 'TERCERA.- Sustitúyase el artículo 15')
    n.entero('15', k, 'Art. 15.- Subsistema Nacional de Control', 'CUARTA.- Refórmase el artículo 19')
    n.parrafo('19', k, -1, 'Las sanciones por contratista incumplido', 'QUINTA.- A continuación del artículo 22', 'despues')
    n.suma('22', '22.1', k, 'Art. 22.1.- Procedimiento para la obtención', 'SEXTA.- Sustitúyase el artículo 57')
    n.entero('57', k, 'Art. 57.- Declaratoria de emergencia', 'Art. 57.1.- Contrataciones de emergencia')
    n.suma('57', '57.1', k, 'Art. 57.1.- Contrataciones de emergencia', 'Art. 57.2.- Cierre y control')
    n.poner('57.1', k, 24, _una(r'En caso que se requiera determinados actos notariales[\s\S]*?normalidad\.', 'En caso que se requiera determinados actos notariales, y que los servicios notariales en el país no estuviesen disponibles, se utilizarán instrumentos privados, fedatarios administrativos y/o se postergará estas actuaciones, según sea el caso, hasta que estos servicios vuelvan a la normalidad.', n.texto('57.1')))
    n.suma('57.1', '57.2', k, 'Art. 57.2.- Cierre y control', 'SÉPTIMA.- Refórmase el artículo 63')
    n.parrafo('63', k, '5. ', '6. Los oferentes que, con respecto', 'OCTAVA.- Refórmase el', 'despues')
    n.suma('106', '106.1', k, 'Art. 106.1.- Suspensión de los procedimientos', 'NOVENA.- Sustitúyase la Disposición')
    n.disposicion('Primera', k, 'Primera.- Infracciones a la ley', 'LEY ORGÁNICA DE LA CONTRALORÍA')
    n.parrafo('19', '245-2S', '3. ', '4. No cumplir con las disposiciones de transparencia activa', 'CUARTA.- Sustitúyase el artículo 47', 'despues')
    n.entero('25.2', '311-S', 'Artículo 25.2.- Preferencia a bienes', '2. Sustitúyase el artículo 71')
    n.entero('71', '311-S', 'Artículo 71.- De las cláusulas obligatorias', 'DISPOSICIONES TRANSITORIAS')
    n.cambiar('95', '294-EC', 120, ' Tampoco se admitirá acciones constitucionales contra las resoluciones de terminación unilateral del contrato, porque se tienen mecanismos de defensas adecuados y eficaces para proteger los derechos derivados de tales resoluciones, previstos en la Ley.', '')
    k = '496-2S'
    n.suma('1', '1.1', k, 'Artículo.- 1.1.- Objetivos adicionales', 'Art. 1.2.- Prevención de lavado')
    n.suma('1.1', '1.2', k, 'Art. 1.2.- Prevención de lavado', 'Dos.- En el artículo 2')
    n.parrafo('2', k, '2. ', '2. Las contrataciones de obras, bienes y servicios, incluidos', '8. Los que celebren el Estado')
    x = n.texto('2').split('\n')
    i, f = next(a for a, y in enumerate(x) if y.startswith('8. ')), next(a for a, y in enumerate(x) if y.startswith('9. '))
    n.parrafo('2', k, i, '8. Los que celebren el Estado', 'Tres.- En el artículo 5', cuantos=f - i, desde=40)
    n.parrafo('5', k, -1, 'La fase precontractual de los procesos de contratación pública se considera', 'Cuatro.- Sustitúyase', 'despues', desde=40)
    n.parrafo('6', k, '9.1', '9.1. Colusión en contratación', '9.4 Vinculación')
    x = n.texto('6').split('\n')
    i = next(a for a, y in enumerate(x) if y.startswith('9.4'))
    n.parrafo('6', k, i, '9.4 Vinculación', 'Cinco.- En el numeral 20', cuantos=1 + (x[i + 1].startswith('El SERCOP')))
    veinte = next(y for y in n.texto('6').split('\n') if y.startswith('20. '))
    n.lineas('6', k, 41, '20. ', veinte + ' ' + cita(k, 'Una vez calificadas las ofertas éstas serán', 'Seis.- Al final del artículo 10')[1])
    n.parrafo('10', k, -1, 'Todos los documentos que se generen al ejercer', 'Siete.- A continuación del artículo 15', 'despues')
    n.suma('15', '15.1', k, 'Artículo 15.1.- Unidad de Antilavado', 'Artículo 15.2.- Observatorios')
    n.suma('15.1', '15.2', k, 'Artículo 15.2.- Observatorios', 'Ocho.- Sustitúyase el artículo 22.1')
    n.entero('22.1', k, 'Artículo.-22.1.-Procedimiento', 'Nueve.- Agréguese un inciso final')
    n.parrafo('23', k, -1, 'En el caso de la modalidad contractual ingeniería', 'Diez.- En el artículo 31', 'despues')
    n.parrafo('31', k, -1, 'En la convalidación de errores se aplicará', 'Once.- Sustitúyase el artículo 49', 'despues')
    n.entero('49', k, 'Artículo.- 49.- Criterio de redistribución', 'Doce.- Sustitúyase el último inciso')
    n.parrafo('50', k, -1, 'El proveedor que haya sido adjudicado previamente un contrato en una cotización', 'Trece.- Sustitúyase el último inciso')
    n.parrafo('51', k, -1, 'En el caso de obras, mientras no exista recepción provisional', 'Catorce.- A continuación')
    n.suma('56', '56.1', k, 'Artículo.-56.1.- Modalidad de ingeniería', 'Quince.- Inclúyase como inciso final')
    n.parrafo('57.1', k, -1, 'En las contrataciones de obra, incluidas las obras de infraestructura', 'Dieciséis.- En el artículo 63', 'despues')
    n.parrafo('63', k, '2. ', 'Quedan exentas de esta inhabilidad', 'Diecisiete.- Sustitúyase el primer', 'despues')
    n.parrafo('69', k, 0, 'Art. 69.- Suscripción de Contratos', 'Dieciocho.- En el')
    n.lineas('69', k, 52, 0, re.sub(r'^Art\. 69', 'Artículo 69', n.texto('69').split('\n')[0]))
    n.parrafo('72', k, -1, 'En caso de que sea necesario adecuar la voluntad', 'Diecinueve.- Sustituyese', 'despues')
    n.entero('106.1', k, 'Art. 106.1.- Suspensión de los procedimientos', 'Veinte.- Al final del artículo 104')
    n.parrafo('104', k, -1, 'Para acudir a arbitraje será necesario', 'CUARTA.- ', 'despues')
    n.parrafo('2', '525-S', '10. ', '11. Aquellas cuyo objeto sea la promoción', 'CAPÍTULO VIII', 'despues', desde=18)
    n.entero('25.1', '758-3S', 'Art. 25.1.-Participación Nacional', 'DÉCIMA.- Sustitúyase el artículo 25.2')
    n.entero('25.2', '758-3S', 'Art. 25.2.-Preferencia', 'DISPOSICIONES TRANSITORIAS', desde=25)
    n.suma('25.2', '25.3', '38-7S', 'Art. 25.3. Preferencia a la mano de obra', 'CAPÍTULO IV')


# ---------- Ley de Integridad Pública (26/06/2025), anulada el 03/10/2025 ----------

def _integridad(n):
    k, partes, junto, donde = '68-3S', [], '', []
    for p, x in documento(k, 17, 68):
        donde.append((len(junto), p))
        junto += x + '\n'
    junto = junto[junto.index('Artículo 5.- En la Ley Orgánica'):] if 'Artículo 5.- En la Ley Orgánica' in junto else junto
    junto = junto[:re.search(r'CAP[IÍ]TULO III\b', junto).start()]
    pos = 0
    for i in range(1, 36):
        m = re.compile(rf'(?m)^\s*{i}\.\s?(?=(?:Sustit|Agr[eé]g|Elim|En el art))').search(junto, pos)
        if not m:
            raise ValueError(f'Integridad: falta el numeral {i}')
        partes.append(m.start())
        pos = m.end()
    ordenes = {i: junto[a:b] for i, (a, b) in enumerate(zip(partes, [*partes[1:], len(junto)]), 1)}
    antes = {p['num'] or p['etiqueta']: len(p['versiones']) for p in n.partes}
    nuevos = set()

    def pagina(i):
        return min(68, 17 + int(partes[i - 1] / max(1, len(junto)) * 50))

    def texto(t):
        return re.sub(r'[”"]\.?\s*$', '', c.unir([y for y in re.sub(r'^["“\s]+', '', t.strip()).split('\n')])).strip()

    for i, o in ordenes.items():
        plano = re.sub(r'\s+', ' ', o)
        m = re.match(r'\s*\d+\.\s?Sustitúyase el artículo ([\d.]+), por el siguiente: ?', plano)
        cuerpo = o[re.search(r'siguientes?\s*:?\s*(?=["“]?\s*Art)', o).end():] if re.search(r'siguientes?\s*:?\s*(?=["“]?\s*Art)', o) else ''
        if m:
            num = m[1].rstrip('.')
            n.poner(num, k, pagina(i), re.sub(r'^Art(?:[íi]culo|\.)\s*[\d.]+\s*[-–]*\s*', f'Artículo {num}.- ', _sin_cabeza(texto(cuerpo)), count=1))
        elif i == 1:
            n.lineas('1', k, 17, -1, texto(o[o.index('Además, queda'):]), 'despues')
        elif i == 2:
            n.lineas('2', k, 18, '1. ', texto(o[o.index('1. Las de adquisición'):re.search(r'\nb\) En el numeral 3', o).start()]), cuantos=next(a for a, y in enumerate(n.texto('2').split('\n')) if y.startswith('2. ')) - next(a for a, y in enumerate(n.texto('2').split('\n')) if y.startswith('1. ')))
            tres = next(y for y in n.texto('2').split('\n') if y.startswith('3. '))
            n.lineas('2', k, 19, '3. ', tres.rstrip('; ') + ', en los objetos contractuales y para las entidades que defina el Reglamento General;')
            n.lineas('2', k, 19, '7. ', '')
            n.lineas('2', k, 19, -1, texto(o[o.index('Por regla general'):]), 'despues')
        elif i == 16:
            n.cambiar('25.2', k, pagina(i), 'reserva de mercado', 'reserva de mercado en el caso de feria inclusiva')
            sin, veces = re.subn(r'\s*La entidad encargada de la contratación pública mediante la regulación[^.]*\.', '', n.texto('25.2'))
            if veces != 1:
                raise ValueError('25.2: no se halló la frase que se elimina')
            n.poner('25.2', k, pagina(i), sin, True)
        elif i in (17, 25):
            tras, num = {17: ('25.3', '25.4'), 25: ('52.1', '52.2')}[i]
            t = re.sub(r'^Art(?:[íi]culo|\.)\s*[\d.]+\s*[-–]*\s*', f'Artículo {num}.- ', _sin_cabeza(texto(o[re.search(r'Art\. ?' + num.replace('.', r'\.'), o).start():])), count=1)
            n._nueva(num, f'Art. {num}', t, k, pagina(i), n.parte(tras)['ubicacion'], tras)
            nuevos.add(num)
        elif i == 26:
            n.cambiar('54', k, pagina(i), 'Cotización o Licitación', 'Licitación')
        elif i == 27:
            piezas = re.split(r'(?m)^(?=Art\. ?58(?:\.\d+)?\.?\s?[-–])', o)[1:]
            quedan = []
            for x in piezas:
                num = re.match(r'Art\. ?(58(?:\.\d+)?)', x)[1]
                t = re.sub(r'^Art\.\s*[\d.]+\s*[-–]*\s*', f'Artículo {num}.- ', _sin_cabeza(texto(x)), count=1)
                if any(p['num'] == num for p in n.partes):
                    n.poner(num, k, pagina(i), t)
                else:
                    n._nueva(num, f'Art. {num}', t, k, pagina(i), n.parte('58')['ubicacion'], quedan[-1])
                    nuevos.add(num)
                quedan.append(num)
            for p in [p for p in n.partes if p['num'].startswith('58') and p['num'] not in quedan]:
                n.deroga(p['num'], k, pagina(i), f"Artículo {p['num']}.- Reemplazado al sustituirse toda la sección.")
        elif i == 28:
            n.lineas('69', k, pagina(i), 2, '')
        elif i == 31:
            n.cambiar('72', k, pagina(i), n.texto('72').split('.-')[1], ' Contratos Modificatorios')
        elif i == 35:
            n.cambiar('80', k, pagina(i), 'supervisor', 'administrador')
        else:
            raise ValueError(f'Integridad: numeral {i} sin aplicar: {plano[:120]}')
    # La Corte anuló toda la ley por la forma: desde ese día vuelve el texto anterior.
    for p in n.partes:
        clave = p['num'] or p['etiqueta']
        if p['versiones'][-1]['fuente']['ro'] != k:
            continue
        if clave in nuevos:
            n.deroga(clave, '96-EC', 179, f"Artículo {p['num']}.- Sin efecto: la Corte Constitucional declaró inconstitucional la ley que lo agregó.")
        else:
            previa = p['versiones'][antes[clave] - 1]
            n.poner(clave, '96-EC', 179, previa['texto'], True)
            p['derogado'] = False


# ---------- la ley nueva (07/10/2025) ----------

def _nueva_ley(n):
    k = '140-4S'
    lineas = documento(k, 7, 113)
    junto, donde = '', []
    for p, x in lineas:
        donde.append((len(junto), p))
        junto += x + '\n'
    pos, marcas = 0, []
    for num in range(1, 122):
        m = re.compile(rf'(?m)^["“\s]*Art(?:[íi]culo|\.)\s*{num}\s?(?:\.\s?-|-|\.)(?!\s*-?\s*(?:Sustitúyase|Agréguese|Elimínese))').search(junto, pos)
        if not m:
            raise ValueError(f'Ley de 2025: falta el artículo {num}')
        marcas.append((num, m.start()))
        pos = m.end()
    fin = re.compile(r'(?m)^Artículo 6\.- Elimínese').search(junto, pos).start()
    lugar, orden = '', []
    viejas = [p for p in n.partes if p['num']]
    for (num, a), b in zip(marcas, [x[1] for x in marcas[1:]] + [fin]):
        previo = junto[orden[-1][3] if orden else 0:a]
        trozo = junto[a:b]
        corte = re.search(r'(?m)^(?:["”]?\s*Art[íi]culo \d\.- Sustitúyase el T[íi]tulo|["“]?\s*(?:T[ÍI]TULO|T[íi]tulo|CAP[ÍI]TULO|SECCI[ÓO]N|Secci[óo]n|Cap[íi]tulo) (?:[IVXL]+|[A-ZÚ][a-zé]+)\b)', trozo)
        cola = trozo[corte.start():] if corte else ''
        t = c.unir((trozo[:corte.start()] if corte else trozo).strip().split('\n'))
        t = re.sub(r'[”"]\s*\.?\s*$', '', re.sub(r'^["“\s]*Art(?:[íi]culo|\.)\s*\d+\s?(?:\.\s?-|-|\.)\s*', f'Artículo {num}.- ', t, count=1)).strip()
        if num == 1:
            lugar = 'TÍTULO I'
        orden.append((str(num), t, next(p for i, p in reversed(donde) if i <= a), b, lugar))
        cabezas = [re.sub(r'\s+', ' ', x).strip(' "“”') for x in re.findall(r'(?m)^["“]?\s*((?:T[ÍI]TULO|T[íi]tulo|CAP[ÍI]TULO|SECCI[ÓO]N|Secci[óo]n|Cap[íi]tulo) [^\n]+(?:\n(?!Art|["“]?\s*(?:T[ÍI]TULO|CAP|SECC))[^\n]+)?)', cola)]
        lugar = cabezas[-1] if cabezas else lugar
    nuevos = {x[0]: x for x in orden}
    for p in viejas:
        if p['num'] not in nuevos and not p['derogado']:
            n.deroga(p['num'], k, 7, f"Artículo {p['num']}.- Sin vigencia: la reforma del 7 de octubre de 2025 sustituyó los títulos I a VI de la Ley.")
    for num, t, pagina, _, lugar in orden:
        if any(p['num'] == num for p in viejas):
            n.poner(num, k, pagina, t)
            p = n.parte(num)
            p['ubicacion'], p['derogado'] = lugar, False
        else:
            n._nueva(num, f'Art. {num}', t, k, pagina, lugar, str(int(num) - 1))
    for nombre in ('Primera', 'Segunda', 'Tercera', 'Cuarta', 'Quinta', 'Sexta', 'Séptima', 'Octava', 'Décima', 'agregada en 2018'):
        n.deroga(f'Disposición general {nombre}', k, 100, f'Disposición general {nombre}.- Eliminada por la reforma del 7 de octubre de 2025.')
    j = junto[re.search(r'(?m)^Artículo 7\.- Agréguese como disposiciones generales', junto).start():]
    j = j[:re.search(r'DISPOSICIONES REFORMATORIAS', j).start()]
    piezas = re.split(r'(?m)^(?=["“]?(?:Primera|Segunda|Tercera|Cuarta|Quinta|Sexta|Séptima|Octava|Novena|Décima(?: \w+)?|Vigésima(?: \w+)?)\s?\.\s?-)', j)[1:]
    for x in piezas:
        t = re.sub(r'[”"]\s*\.?\s*$', '', c.unir(re.sub(r'^["“]', '', x).strip().split('\n'))).strip()
        nombre = t.split('.')[0].strip()
        pagina = next(p for i, p in reversed(donde) if i <= junto.index(x[:60]))
        etiqueta = f'Disposición general {nombre}'
        if any(p['etiqueta'] == etiqueta and p['derogado'] for p in n.partes):
            n.poner(etiqueta, k, pagina, t)
            n.parte(etiqueta).update(derogado=False, epigrafe='')
        else:
            n._nueva('', etiqueta + (' (2025)' if any(p['etiqueta'] == etiqueta for p in n.partes) else ''), t, k, pagina, 'Disposiciones generales', [p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Disposición general')][-1])


def _2026(n):
    k = '425-3S'
    n.suma('35', '35.1', k, 'Artículo 35.1. - Márgenes', 'SEGUNDA. - Agéguese a continuación')
    n.parrafo('71', k, -1, 'Se exceptúan del procedimiento de pública subasta', 'TERCERA. - Contratación del saldo', 'despues')
    n.parrafo('107', k, -1, 'En el caso de obras públicas de los gobiernos autónomos', 'DISPOSICIÓN FINAL', 'despues', desde=54)


def losncp():
    n = Ley()
    _hasta_2016(n)
    _hasta_2025(n)
    _integridad(n)
    _nueva_ley(n)
    _2026(n)
    return n
