"""Código Orgánico de las Entidades de Seguridad Ciudadana y Orden Público (Suplemento del R.O. 19, 21/06/2017), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-CLAVE.txt`. Del R.O. 131-3S (90 MB) se guardan solo las páginas 66 a 77.
"""
import re

import consolidar as c
from cambios_losncp import Ley, cita


# ---------- publicaciones con letra digital: los párrafos se separan por el espacio entre renglones ----------

_LIGA = re.compile(r'(?<=[a-záéíóúñA-Z])(f[il]) (?=[a-záéíóúñ])|(?<![A-Za-záéíóúñ])(f[il]) (?=[a-záéíóúñ])')  # "benefi cio"
_ITEM = re.compile(r'(?:\d{1,2}(?:\.\d+)*\s?[.)]-?|[a-zñ]\s?[.)]|[ivx]+[.)]|Art(?:ículo|\.) \d+(?:\.\d+)*\s?\.) ?\S')


def parrafos(clave, desde, hasta, medio=297, tope=84, piso=800, salto=1.45, zonas=None, tablas=None, guiones=(), dudas=None):
    """[(página, párrafo)]. `medio` separa las dos columnas; None si la página es de una sola.

    zonas: {página: [(y0, y1)]} franjas de una sola columna. tablas: {página: [(x0, y0, x1, y1, filas)]}, su texto ya en filas.
    guiones: palabras que sí llevan guion y quedaron cortadas al final del renglón.
    """
    import pymupdf
    from nucleo import lector
    sale = []
    archivo = c.FUENTES / (f'{clave}.pdf' if clave[0].isalpha() else f'ro-{clave}.pdf')
    with lector.UNO, pymupdf.open(archivo) as doc:
        for n in range(desde, hasta + 1):
            franjas = (zonas or {}).get(n, [])
            cuadros = (tablas or {}).get(n, [])
            columnas = {}

            def lugar(x, y):
                """Orden de lectura: cada franja entera y, entre ellas, primero la columna izquierda."""
                for i, (a, b) in enumerate(franjas):
                    if y < a:
                        return 2 * i, int(medio is not None and x > medio)
                    if y <= b:
                        return 2 * i + 1, 0
                return 2 * len(franjas), int(medio is not None and x > medio)

            for x0, y0, x1, y1, filas in cuadros:
                columnas.setdefault(lugar(x0, y0 + 1), []).append((y0 + 1, x0, x1, filas, 0))
            for b in doc[n - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    x0, y0, x1, y1 = l['bbox']
                    y = l['spans'][0]['origin'][1]
                    if y0 > tope and y1 < piso and l['dir'] == (1.0, 0.0) and not any(a - 5 <= x0 and x1 <= d + 9 and b_ <= y <= e + 3 for a, b_, d, e, _ in cuadros):
                        t = ''.join(s['text'] for s in l['spans']).translate(lector.LIGADURAS)
                        if t.strip():
                            columnas.setdefault(lugar(x0, y), []).append((y, x0, x1, t, max(s['size'] for s in l['spans'])))
            for _, columna in sorted(columnas.items()):
                filas = []
                # El sello de agua repite pedazos de los renglones que cruza: sobran los que caben dentro de otro.
                columna = [p for i, p in enumerate(columna) if not p[4] or not any(i != j and q[4] and abs(q[0] - p[0]) < 4 and q[1] - 4 <= p[1] and p[2] <= q[2] + 4 and (q[2] - q[1] > p[2] - p[1] + 0.01 or j < i) for j, q in enumerate(columna))]
                for y, x, fin, t, alto in sorted(columna):
                    if filas and abs(filas[-1][0] - y) < 4 and alto and filas[-1][2]:
                        filas[-1][1].append((x, fin, t))
                    else:
                        filas.append((y, [(x, fin, t)], alto))
                borde = max((p[1] for _, f, alto in filas for p in f if alto), default=0)
                antes = None
                for y, f, alto in filas:
                    if not alto:  # tabla
                        sale.append([n, f[0][2], True])
                        antes = -999
                        continue
                    t = re.sub(r'\s+', ' ', ' '.join(p[2].strip() for p in sorted(f))).strip()
                    t = _LIGA.sub(lambda m: m[1] or m[2], t)
                    corto = max(p[1] for p in f) < borde - 12
                    item = bool(_ITEM.match(t))
                    if re.match(r'(?:Art[íi]culo|Art\.) \d+(?:\.\d+)*\s?\.\s?-', t):
                        nuevo = True
                    elif antes is None and sale and ' | ' in sale[-1][1].split('\n')[-1]:  # después de una tabla
                        nuevo = True
                    elif antes is None:  # cambio de columna o de página
                        cerrado = not sale or bool(re.search(r'(?:[.;:][”"]?|; [yo],?)$', sale[-1][1]))
                        nuevo = cerrado and (sale == [] or sale[-1][2] or item)
                        if cerrado and not nuevo and re.match(r'[A-ZÁÉÍÓÚ“"]', t):
                            if dudas is not None:
                                dudas.append((n, sale[-1][1][-60:], t[:60]))
                            nuevo = True
                    else:
                        nuevo = y - antes > salto * alto or item and (sale[-1][2] or bool(re.search(r'(?:[.;:,]| [yo],?)$', sale[-1][1])))
                    if nuevo or not sale:
                        sale.append([n, t, corto])
                    else:
                        a = sale[-1][1]
                        if re.search(r'[a-záéíóúñ]-$', a) and t[0].islower():
                            junta = a.split()[-1] + t.split()[0]
                            sale[-1][1] = a + t if junta.strip('.,;:') in guiones else a[:-1] + t
                            if dudas is not None:
                                dudas.append((n, 'guion', junta))
                        else:
                            sale[-1][1] = f'{a} {t}'
                        sale[-1][2] = corto
                    antes = y
    return [(n, t) for n, t, _ in sale]


def _tabla(cabeza, *filas):
    """Las celdas unidas de la publicación se repiten en cada fila."""
    sale, antes = [cabeza], None
    for f in filas:
        celdas = [x.strip() for x in f.split('|')]
        celdas = [x or antes[i] for i, x in enumerate(celdas)]
        sale.append(' | '.join(celdas))
        antes = celdas
    return '\n'.join(sale)


# ---------- la publicación de 2017 ----------

NOMBRE = 'Código Orgánico de las Entidades de Seguridad Ciudadana y Orden Público'
CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjo'
O, L19, L20, L22, L23, L24, F24, P26, U26, S18 = 'ro2017-19-S', 'ro2019-107-S', 'ro2020-244-S', 'ro2022-131-3S', 'ro2023-279-S', 'ro2024-488-3S', 'ro2024-496-S', 'ro2026-275-4S', 'ro2026-316-5S', 'ro2018-61-EC-sin012'
c.DOCS.update({
    O: ('2017-06-21', 'Suplemento del R.O. 19', CORTE + 'icm8iLCJ1dWlkIjoiNjY4ZTBhYzYtZTg2MS00M2U1LTk0NmYtNzViY2M1MmVhY2Q2LnBkZiJ9'),
    S18: ('2018-09-11', 'Sentencia 012-18-SIN-CC, Edición Constitucional del R.O. 61', CORTE + 'icm8iLCJ1dWlkIjoiMDY4YTYwMmUtOTVkNy00MWE2LWEyZDEtZDUyN2Q0M2Y1ODdmLnBkZiJ9'),
    L19: ('2019-12-24', 'Ley reformatoria del COIP, Suplemento del R.O. 107', CORTE + 'icm8iLCJ1dWlkIjoiYTIwNDJjMmUtYTAwYy00NGI2LTkyYzAtOWU5MTY3ZDlkMGUxLnBkZiJ9'),
    L20: ('2020-07-13', 'Ley reformatoria del COESCOP, Suplemento del R.O. 244', CORTE + 'gInJvIiwgInV1aWQiOiAiYTkyZWFiMDgtMmI0ZC00NjAzLWI5MjYtODlkYTU1ZGU0MjBhLnBkZiJ9'),
    L22: ('2022-08-22', 'Ley que regula el uso legítimo de la fuerza, Tercer Suplemento del R.O. 131', CORTE + 'icm8iLCJ1dWlkIjoiNDAxZmZkZGMtNThlMS00N2ZhLWJiYzUtYjk5ZDY3NTBkM2FjLnBkZiJ9'),
    L23: ('2023-03-29', 'Ley reformatoria a varios cuerpos legales para la seguridad integral, Suplemento del R.O. 279', CORTE + 'icm8iLCJ1dWlkIjoiYzJkNTM5MDEtNDdiNS00ZTMzLTg3ZDctYzI2MmVhZWYwYjYyLnBkZiJ9'),
    L24: ('2024-01-30', 'Ley para la Gestión Integral del Riesgo de Desastres, Tercer Suplemento del R.O. 488', CORTE + 'icm8iLCJ1dWlkIjoiYjRhMDNlOWMtMzZjMy00ZTg0LTk4NDItOWMyZDdiNDZiYTUxLnBkZiJ9'),
    F24: ('2024-02-09', 'Ley de Vigilancia y Seguridad Privada, Suplemento del R.O. 496', CORTE + 'icm8iLCJ1dWlkIjoiNGFjY2ZmYmMtNjE3Zi00ZGRhLWI0YjMtNmU3YWZkZTZkYmFjLnBkZiJ9'),
    P26: ('2026-04-29', 'Ley para el Fortalecimiento del Sistema Penitenciario, Cuarto Suplemento del R.O. 275', CORTE + 'icm8iLCJ1dWlkIjoiNmIyNjhjMGYtYjgxYy00MGY3LThjMmEtZTM1Mzg1NzIzMmEyLnBkZiJ9'),
    U26: ('2026-07-01', 'Ley sobre uniformes e identificaciones institucionales, Quinto Suplemento del R.O. 316', CORTE + 'icm8iLCJ1dWlkIjoiYTNmNWFiODAtODA2ZC00NGRkLWIzMzUtNGI1OGMxODkyYjgzLnBkZiJ9'),
})
# 2017: disposición final, ciento ochenta días desde su publicación. 2019: la ley que reforma, también ciento ochenta días.
# Sentencia 012-18-SIN-CC: «a partir de su aprobación por el Pleno» (p. 81, número 5), que fue el 27 de junio de 2018 (p. 82), antes de publicarse.
c.RIGE.update({O: '2017-12-18', L19: '2020-06-21', S18: '2018-06-27'})
_NRG = 'NIVEL | ROL | GRADOS'
_TABLAS = {
    6: [(314, 596, 530, 680, _tabla('NIVEL DE GESTIÓN | ROL', 'Directivo | Conducción y mando', '| Coordinación operativa', 'Operativo | Supervisión operativa', '| Ejecución operativa'))],
    16: [(81, 97, 515, 440, 'No. | NIVEL | ROL | GRADO | TIEMPO DE SERVICIO (EN AÑOS)\n1. Servidoras o servidores policiales directivos |  |  |  | \n'
          + _tabla('1.1 | Directivo | Conducción y mando | General Superior | Dos (2)', '1.2 | Directivo | Conducción y mando | General Inspector | Tres (3)', '1.3 | | | General de Distrito | Cinco (5)', '1.4 | | Coordinación Operativa | Coronel de Policía | Siete (7)',
                   '1.5 | | | Teniente Coronel de Policía | Siete (7)', '1.6 | | | Mayor de Policía | Siete (7)', '1.7 | | | Capitán de Policía | Siete (7)', '1.8 | | | Teniente de Policía | Cinco (5)', '1.9 | | | Subteniente de Policía | Cuatro (4)')
          + '\n2. Servidores o servidoras policiales técnico operativos |  |  |  | \n'
          + _tabla('2.1 | Técnico operativo | Supervisión Operativa | Suboficial Mayor | Dos (2)', '2.2 | Técnico operativo | Supervisión Operativa | Suboficial Primero | Tres (3)', '2.3 | | | Suboficial Segundo | Cuatro(4)', '2.4 | | Ejecución Operativa | Sargento Primero | Siete (7)',
                   '2.5 | | | Sargento Segundo | Siete (7)', '2.6 | | | Cabo Primero | Siete (7)', '2.7 | | | Cabo Segundo | Cinco (5)', '2.8 | | | Policía | Cuatro (4)'))],
    29: [(133, 128, 461, 271, 'SERVICIO NACIONAL DE MEDICINA LEGAL Y CIENCIAS FORENSES\n'
          + _tabla('Nivel | Rol | CATEGORÍAS', 'Directivo | Conducción y mando | Jefe de Medicina Legal y Ciencias Forenses', '| Coordinación | Jefe Técnico', 'Técnico - Operativo | Supervisión operativa | Especialista', '| Ejecución operativa | Analista', '| | Asistente'))],
    36: [(94, 619, 501, 775, _tabla(_NRG, 'Directivo | Conducción y mando | Jefe de Protección Pública', '| | Subjefe de Protección', '| Coordinación operativa | Inspector de Protección Pública 13ª.', '| | Inspector de Protección Pública 22ª.', '| | Inspector de Protección Pública 31ª.',
                                   'Técnico-operativo | Supervisión operativa | Subinspector de Protección Pública 2ª.', '| Ejecución operativa | Agente de Protección Pública 4ª.', '| | Agente de Protección Pública 3ª.', '| | Agente de Protección Pública 2ª.', '| | Agente de Protección Pública 1ª.'))],
    49: [(96, 312, 486, 481, _tabla('Nivel | Rol | Grado', 'Directivo | Conducción y Mando | Prefecto Comandante', '| | Prefecto Jefe', '| Coordinación | Prefecto.', '| | Subprefecto', '| | Inspector', 'Técnico-Operativo | Supervisión Operativa | Supervisor de aduana 1º.', '| | Supervisor de aduana 2º.',
                                   '| Ejecución de procesos | Vigilante de aduana 1º.', '| | Vigilante de aduana 2º.', '| | Vigilante de aduana 3º.', '| | Vigilante de aduana 4º.')),
         # Sigue en la página 50
         (96, 676, 499, 775, _tabla(_NRG, 'Directivo | Conducción y mando | Prefecto Comandante', '| | Prefecto Jefe', '| Coordinación | Prefecto', '| | Subprefecto', '| | Inspector', 'Técnico-operativo | Supervisión operativa | Subinspector de tránsito 1º.', '| | Subinspsector de tránsito 2º.',
                                   '| Ejecución operativa | Agente de Tránsito 1º.', '| | Agente de Tránsito 2º.', '| | Agente de Tránsito 3º.', '| | Agente de Tránsito 4º.'))],
    50: [(96, 97, 499, 181, ''),
         (96, 478, 499, 610, _tabla(_NRG, 'Directivo | Conducción y mando | Jefe de Seguridad Penitenciaria', '| | Subjefe de Seguridad Penitenciaria', '| Coordinación | Inspector de Seguridad Penitenciaria', 'Técnico-Operativo | Supervisión Operativa | Subinspsector de Seguridad Penitenciaria',
                                   '| Ejecución operativa | Agente de Seguridad Penitenciaria 1º.', '| | Agente de Seguridad Penitenciaria 2º.', '| | Agente de Seguridad Penitenciaria 3º.'))],
    51: [(73, 340, 522, 480, _tabla(_NRG, 'Directivo | Conducción y mando | Jefe de Control Municipal o Metropolitano', '| | Subjefe de Control Municipal o Metropolitano', '| Coordinación | Inspector de Control Municipal o Metropolitano',
                                   'Técnico-Operativo | Supervisión Operativa | Subinspector de control municipal o metropolitano', '| Ejecución Operativa | Agente de Control Municipal o Metropolitano 4º.', '| | Agente de Control Municipal o Metropolitano 3º.', '| | Agente de Control Municipal o Metropolitano 2º.',
                                   '| | Agente de Control Municipal o Metropolitano 1º.')),
         (89, 639, 506, 775, _tabla(_NRG, 'Directivo | Conducción y mando | Jefe de Tránsito', '| | Subjefe de Tránsito', '| Coordinación | Inspector de Tránsito', 'Técnico-Operativo | Supervisión Operativa | Subinspector de Tránsito', '| Ejecución Operativa | Agente de Tránsito 4º.', '| | Agente de Tránsito 3º.',
                                   '| | Agente de Tránsito 2º.', '| | Agente de Tránsito 1º.'))],
    53: [(113, 97, 482, 223, _tabla(_NRG, 'Directivo | Conducción y Mando | Jefe de Bomberos', '| | Subjefe de Bomberos', '| Coordinación | Inspector de Brigada', 'Técnico Operativo | Supervisión Operativa | Subinspector de Estación', '| Ejecución Operativa | Bombero 4º.', '| | Bombero 3º.', '| | Bombero 2º.', '| | Bombero 1º.'))],
}
_ZONAS = {16: [(84, 442)], 29: [(84, 273)], 36: [(617, 800)], 49: [(310, 800)], 50: [(84, 614)], 51: [(84, 800)], 53: [(84, 226)]}
_GUIONES = {'administrativo-disciplinario'}


def _publicado(dudas=None):
    return [(n, t) for n, t in parrafos(O, 4, 63, zonas=_ZONAS, tablas=_TABLAS, guiones=_GUIONES, dudas=dudas) if t]


# ---------- una ley desde sus párrafos ----------

_NIVELES = ('LIBRO', 'TITULO', 'CAPITULO', 'SECCION', 'SUBSECCION', 'PARAGRAFO')
_CABEZA = re.compile(r'(LIBRO|T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N|SUBSECCI[OÓ]N|PAR[AÁ]GRAFO|Libro|T[ií]tulo|Cap[ií]tulo|Secci[oó]n|Subsecci[oó]n|Par[aá]grafo) (?:[IVXL]+|\d+|[A-ZÁÉÍÓÚa-záéíóú]+)\b')
_ARTICULO = re.compile(r'(?:Art[íi]culo|Art\.) (\d+(?:\.\d+)*)\s?\.?\s?[-–]')
_SOLA = re.compile(r'\S+ \S+$')


_ORDINAL = r'(?:(?:D[ée]cim|Vig[ée]sim|Trig[ée]sim)[oa] ?)?(?:Primer|Segund|Tercer|Cuart|Quint|Sext|S[ée]ptim|Octav|Noven|D[ée]cim|Vig[ée]sim|[ÚU]nic)[oa]'
_CLASES = {'G': ('general', 'Disposiciones generales'), 'T': ('transitoria', 'Disposiciones transitorias'), 'R': ('reformatoria', 'Disposiciones reformatorias'), 'D': ('derogatoria', 'Disposiciones derogatorias'), 'F': ('final', 'Disposición final')}
_ZONA = re.compile(r'(?:DISPOSICI[OÓ]N(?:ES)?|Disposici[oó]n(?:es)?) (GENERAL|TRANSITORIA|REFORMATORIA|DEROGATORIA|FINAL|General|Transitoria|Reformatoria|Derogatoria|Final)(?:ES|S|es|s)?\b\s*(.*)$', re.S)
_NOMBRE = re.compile(rf'({_ORDINAL})\s?(?:\.\s?-?|:)\s?-?\s*(?=\S)', re.I)


class Codigo(Ley):
    """Ley armada desde párrafos ya separados: cada parte guarda su libro, título, capítulo y sección."""

    def __init__(self, sigla, nombre, clave, parrafos, fin, transcrito=()):
        """`fin`: con qué empieza el cierre (lugar y fecha). `transcrito`: (página, título) que es de otra ley y está copiado dentro de esta."""
        from nucleo import lector
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = sigla, nombre, c.DOCS[clave][0], [clave], []
        arbol, cabeza, actual, zona, grupo = {}, None, None, None, ''
        for pagina, t in parrafos:
            if re.match(fin, t):
                break
            z = None if (pagina, t) in transcrito else _ZONA.match(t.rstrip('.') if len(t) < 60 else t)
            if z and (not z[2] or _NOMBRE.match(z[2]) or len(t) < 130):
                zona, cabeza, actual = _CLASES[z[1][0].upper()], None, None
                if not z[2] or not _NOMBRE.match(z[2]):
                    grupo = f' · {t}' if z[2] else ''
                    continue
            if zona:
                m = _NOMBRE.match(z[2] if z else t)
                if m:
                    nombre_ = ' '.join(x.capitalize() for x in m[1].split())
                    etiqueta = f'Disposición {zona[0]}' + ('' if zona[0] == 'final' and lector.sin_tildes(nombre_) == 'Unica' else f' {nombre_}')
                    actual = self._abre('', etiqueta, zona[1] + grupo, pagina, t)
                elif _CABEZA.match(t) and len(t) < 130 and zona[0] == 'general':
                    grupo, actual = f' · {t}', None
                elif actual:
                    actual['versiones'][0]['texto'] += '\n' + t
                elif zona[0] == 'final':
                    actual = self._abre('', 'Disposición final', zona[1], pagina, t)
                else:
                    raise ValueError(f'{sigla}, página {pagina}: disposición sin nombre «{t[:80]}»')
                continue
            m = _ARTICULO.match(t)
            if m:
                actual, cabeza = self._abre(m[1], f'Art. {m[1]}', ' · '.join(arbol[k] for k in _NIVELES if k in arbol), pagina, t), None
                continue
            m = _CABEZA.match(t)
            if m and (not re.search(r'[.;:]$', t) or t.isupper()) and len(t) < 260:
                nivel = lector.sin_tildes(m[1]).upper()
                for k in _NIVELES[_NIVELES.index(nivel):]:
                    arbol.pop(k, None)
                arbol[nivel], cabeza, actual = t, nivel, None
            elif cabeza and (_SOLA.match(arbol[cabeza]) or len(t) < 150 and not re.search(r'[.;:,]$', t)):  # el nombre sigue en otro renglón
                arbol[cabeza] += ' ' + t
            elif actual:
                actual['versiones'][0]['texto'] += '\n' + t
            elif self.partes:
                raise ValueError(f'{sigla}, página {pagina}: párrafo sin lugar «{t[:80]}»')

    def _abre(self, num, etiqueta, ubicacion, pagina, texto):
        self._nueva(num, etiqueta, texto, self.fuentes[0], pagina, ubicacion)
        return self.partes[-1]

    def tras(self, etiqueta, nueva, texto, clave, pagina, ubicacion=None):
        """Parte sin número después de otra."""
        self._nueva('', nueva, texto, clave, pagina, ubicacion or self.parte(etiqueta)['ubicacion'], etiqueta)


    def completo(self, num, clave, hallado, tras=None):
        """El artículo entero según `hallado` (página, texto); con `tras`, es un artículo nuevo después de ese."""
        pagina, t = hallado
        t, veces = re.subn(r'^(?:Art[íi]culo|Art)\.?\s*' + re.escape(num) + r'\s*\.?\s*[-–]+\s*', f'Artículo {num}.- ', t, count=1)
        if not veces:
            raise ValueError(f'{self.sigla} {num}: el texto empieza con «{t[:60]}»')
        if tras:
            self._nueva(num, f'Art. {num}', t, clave, pagina, self.parte(tras)['ubicacion'], tras)
        else:
            self.poner(num, clave, pagina, t)

    def linea(self, num, clave, i, hallado, modo='cambia', cuantos=1):
        """Como `parrafo`, con un texto ya hallado (página, texto)."""
        self.lineas(num, clave, hallado[0], i, hallado[1], modo, cuantos)


def pasaje(clave, empieza, termina=None, desde=1, hasta=1, **k):
    """(página, texto) de una publicación con letra digital: del párrafo que empieza así hasta antes del que empieza con `termina`."""
    llave = (clave, desde, hasta, repr(sorted(k.items())))
    if llave not in _LEIDOS:
        _LEIDOS[llave] = parrafos(clave, desde, hasta, **k)
    return _entre(clave, _LEIDOS[llave], empieza, termina)


def transcrito(clave, empieza, termina=None, sufijo=''):
    """Lo mismo, de `fuentes/transcripcion-CLAVE.txt`: un párrafo por renglón. `sufijo`: la parte que transcribió otra norma."""
    llave = clave + sufijo
    if llave not in _LEIDOS:
        hojas = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{llave}.txt').read_text('utf8'))
        _LEIDOS[llave] = [(int(n), t.strip()) for n, h in zip(hojas[1::2], hojas[2::2]) for t in h.split('\n') if t.strip()]
    return _entre(llave, _LEIDOS[llave], empieza, termina)


_LEIDOS = {}


def _entre(clave, lista, empieza, termina):
    plano = [(n, re.sub(r'^["“”\s]+', '', t)) for n, t in lista]
    i = [i for i, (_, t) in enumerate(plano) if t.startswith(empieza)]
    if len(i) != 1:
        raise ValueError(f'{clave}: {len(i)} párrafos empiezan con «{empieza[:70]}»')
    i = i[0]
    j = len(plano)
    if termina:
        j = next((j for j in range(i + 1, len(plano)) if plano[j][1].startswith(termina)), None)
        if j is None:
            raise ValueError(f'{clave}: no se halló el final «{termina[:70]}»')
    t = '\n'.join(x for _, x in lista[i:j]).strip()
    t = re.sub(r'^["“\s]+', '', t)
    if t.count('”') > t.count('“') or t.count('"') % 2:  # la comilla que cierra la orden
        t = re.sub(r'(\.?)[”"]\s*(\.?)$', lambda m: m[1] or m[2], t)
    return plano[i][0], t.strip()


# ---------- las reformas ----------

def _una_col(empieza, termina, desde, hasta):
    return pasaje(P26, empieza, termina, desde, hasta, medio=None, tope=75, salto=2.3)


def coescop():
    n = Codigo('COESCOP', NOMBRE, O, _publicado(), r'Dado y suscrito')
    # 2018: la Corte quitó al alcalde del comité de los bomberos y fijó cómo queda
    n.completo('281', S18, transcrito(S18, 'Art. 281.-', '5. El efecto'))
    # 2019: dos disposiciones generales sobre el uso de la fuerza y otro número en el artículo 61
    n.linea('61', L19, '14. ', pasaje(L19, '15. Realizar operativos de control', 'Artículo 125.-', 22, 23), 'despues')
    tras = 'Disposición general Sexta'
    for rotulo, empieza, termina in (('uso progresivo de la fuerza', 'Disposición General innumerada.- Uso', 'Disposición General innumerada.- Niveles'), ('niveles del uso de la fuerza', 'Disposición General innumerada.- Niveles', 'Artículo 126.-')):
        pagina, t = pasaje(L19, empieza, termina, 22, 23)
        n.tras(tras, f'Disposición general innumerada ({rotulo})', t, L19, pagina)
        tras = f'Disposición general innumerada ({rotulo})'
    # 2020: se deroga todo el Libro III
    for p in [p for p in n.partes if p['ubicacion'].startswith('LIBRO III ')]:
        n.deroga(p['num'], L20, 5, f"Artículo {p['num']}.- Derogado, con todo el Libro III, por el artículo 1 de la Ley Orgánica Reformatoria publicada el 13 de julio de 2020.")
    n.deroga('Disposición transitoria Décima Novena', L20, 6, 'Disposición transitoria Décima Novena.- Suprimida por el artículo 2 de la Ley Orgánica Reformatoria publicada el 13 de julio de 2020.')
    _fuerza(n)
    n.deroga('Disposición transitoria Sexta', L23, 93, 'Disposición transitoria Sexta.- Derogada por el artículo 150 de la Ley Orgánica Reformatoria publicada el 29 de marzo de 2023.')
    n.linea('269', L24, '9. ', transcrito(L24, '10. Ejecutar las órdenes'), 'despues')
    pagina, t = transcrito(F24, 'Regular, supervisar y controlar')
    n.lineas('64', F24, pagina, '13. ', '13. ' + t.rstrip('.') + ';')
    _penitenciario(n)
    _uniformes(n)
    return n


def _fuerza(n):
    """Ley que regula el uso legítimo de la fuerza (2022): disposiciones reformatorias undécima a décima novena y derogatoria."""
    k = L22
    n.linea('6', k, '7. ', transcrito(k, '7. Su accionar', 'DUODÉCIMA.-'))
    n.completo('59', k, transcrito(k, 'Art. 59.-', 'DÉCIMA TERCERA.-'))
    n.completo('61', k, transcrito(k, 'Art. 61.-', 'DÉCIMA CUARTA.-'))
    for num, penultimo, ultimo, nuevo, termina in (('120', '31. ', '32. ', '33. Incumplir', 'DÉCIMA QUINTA.-'), ('121', '22. ', '23. ', '24. Incumplir', 'DÉCIMA SEXTA.-'), ('289', '26. ', '27. ', '28. Incumplir', 'DÉCIMA OCTAVA.-'), ('290', '19. ', '20. ', '21. Incumplir', 'DÉCIMA NOVENA.-')):
        pagina, t = transcrito(k, nuevo, termina)
        for i, viejo, texto in ((penultimo, r'; y,$', ';'), (ultimo, r'\.$', '; y,')):
            linea = next(x for x in n.texto(num).split('\n') if x.startswith(i))
            cambiada, veces = re.subn(viejo, texto, linea)
            if veces != 1:
                raise ValueError(f'COESCOP {num}: el número {i} no termina como dice la orden')
            n.lineas(num, k, pagina, i, cambiada)
        n.lineas(num, k, pagina, ultimo, t, 'despues')
    n.completo('265', k, transcrito(k, 'Art. 265.-', 'DÉCIMA SÉPTIMA.-'))
    n.linea('Disposición general Segunda', k, 1, transcrito(k, 'Las entidades complementarias de seguridad únicamente', 'REFORMAS AL CÓDIGO'), cuantos=2)
    for rotulo in ('uso progresivo de la fuerza', 'niveles del uso de la fuerza'):
        n.deroga(f'Disposición general innumerada ({rotulo})', k, 77, 'Disposición general innumerada.- Derogada por la disposición derogatoria única de la Ley Orgánica que Regula el Uso Legítimo de la Fuerza.')


def _penitenciario(n):
    k = P26
    n.completo('264', k, _una_col('Art. 264.-', 'Artículo 2.- Agréguense', 9, 25))
    for tras, num, sigue in (('264', '264-A', 'Art. 264-B.-'), ('264-A', '264-B', 'Art. 264-C.-'), ('264-B', '264-C', 'Artículo 3.- Sustitúyase')):
        n.completo(num, k, _una_col(f'Art. {num}.-', sigue, 9, 25), tras)
    n.completo('265', k, _una_col('Art. 265.-', 'Artículo 4.- Agréguense', 9, 25))
    letras = ['266-A', '266-B', '266-C', '266-D', '266-E', '266-F', '266-F (1)', '266-G', '266-H', '266-I']
    for i, num in enumerate(letras):
        sigue = f'Art. {letras[i + 1]}.' if i + 1 < len(letras) else 'Artículo 5.- Sustitúyase'
        n.completo(num, k, _una_col(f'Art. {num}.', sigue, 9, 25), letras[i - 1] if i else '266')
    n.parte('266-F (1)')['epigrafe'] = 'Incorporación de servidores policiales y militares'
    n.completo('293', k, _una_col('Art. 293.-', 'Artículo 6.- Sustitúyase', 9, 25))
    n.linea('301', k, 1, _una_col('Con el auto inicial', 'Capítulo II', 9, 25))


def _uniformes(n):
    k = U26
    n.completo('53.1', k, transcrito(k, 'Art. 53.1.', 'Artículo 5. -'), '53')
    n.linea('120', k, '17. ', transcrito(k, '17. No entregar', 'Artículo 6. -'))
    n.linea('121', k, '24. ', transcrito(k, '25. Vender', 'Artículo 7. -'), 'despues')
    n.linea('289', k, '28. ', transcrito(k, '29. No reportar', 'Artículo 8. -'), 'despues')
    n.linea('290', k, '21. ', transcrito(k, '22. Vender', 'Artículo 9. -'), 'despues')
    pagina, t = transcrito(k, 'Disposición General Innumerada. -', 'CAPÍTULO III')
    n.tras('Disposición general Sexta', 'Disposición general innumerada (uniformes y distintivos)', t, k, pagina)
