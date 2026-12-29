"""Constitución de la República del Ecuador de 2008 (R.O. 449, 20/10/2008), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-CLAVE.txt`.
Las claves llevan el año porque el Registro Oficial vuelve a empezar su numeración con cada gobierno.

No cambiaron nada, porque ganó el No: el referéndum del 5 de febrero de 2023 (Suplemento del R.O. 264, 08/03/2023) y el del 16 de noviembre de 2025 (Cuarto Suplemento del R.O. 177, 03/12/2025).
Prueba de fechas y resultados: `fuentes/ro2018-180-S.pdf`, `ro2019-79-EC-p256a262.pdf` (páginas 256 a 262 de la publicación, que completa pesa 320 MB), `ro2024-498-2S.pdf` (Decreto 163) y `ro2024-554-S.pdf`.
De las sentencias que pesan mucho, `fuentes/` guarda solo las páginas que se usan: el nombre del archivo dice cuáles.
"""
import re

import consolidar as c
from cambios_losncp import Ley, cita

NOMBRE = 'Constitución de la República del Ecuador'
CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
R08, R11, R15, R18, S18, R21, R24, D24 = 'ro2008-449', 'ro2011-490-S', 'ro2015-653-S', 'ro2018-181-S', 'ro2019-79-EC', 'ro2021-377-3S', 'ro2024-508-S', 'ro2024-568-3S'
c.DOCS.update({
    R08: ('2008-10-20', 'R.O. 449', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDZmMTE3NmQtMGMxNC00OTNmLWFhZGYtMjQ0ZmQ0OWQ1OTVmLnBkZiJ9'),
    R11: ('2011-07-13', 'Referéndum del 7 de mayo de 2011, Suplemento del R.O. 490', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2M1YTUwMjYtZTcyMS00NTExLWFlMmEtZGE2MjZlMDllYjUzLnBkZiJ9'),
    R15: ('2015-12-21', 'Enmiendas de la Asamblea Nacional, Suplemento del R.O. 653', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzFhZWNmOTgtMjczYS00MDRmLThmYmEtZTg4N2ZjZTE5NTZmLnBkZiJ9'),
    R18: ('2018-02-15', 'Referéndum del 4 de febrero de 2018, Suplemento del R.O. 181 (resultados: Suplemento del R.O. 180)', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTdmNjhjY2UtMmZmYy00OTExLWFlZDktMmEyYzZhZGZiMzA3LnBkZiJ9'),
    S18: ('2019-04-30', 'Sentencia 018-18-SIN-CC, Edición Constitucional del R.O. 79', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjQzZGNhZWEtY2ZjYy00MDU3LTk3ZjctMDY3MGE1ODJjODczLnBkZiJ9'),
    R21: ('2021-01-25', 'Enmienda de la Asamblea Nacional, Tercer Suplemento del R.O. 377', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2NiNDhjMmUtYjIwNy00YTBhLWFkZTEtMDczNTA2OGEyYzI3LnBkZiJ9'),
    R24: ('2024-02-29', 'Referéndum del 21 de abril de 2024, Suplemento del R.O. 508 (resultados: Suplemento del R.O. 554)', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiM2NkZjMwNGMtMGU4Ny00YThjLThlYzQtNmMzY2RiMTdkODYyLnBkZiJ9'),
    D24: ('2024-05-30', 'Enmienda de la Asamblea Nacional, Tercer Suplemento del R.O. 568', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmE0MDA2ZDgtYThkZi00YzUzLTg0NTItZWFmYzc1NDZjODRhLnBkZiJ9'),
    # Sentencias y dictámenes que interpretan un artículo sin tocar sus palabras
    'ro2008-479-S': ('2008-12-02', 'Sentencia interpretativa 001-08-SI-CC, Suplemento del R.O. 479', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDQ1NDU3ZmUtMmY5OC00ZDEyLTllMDEtNzMwY2Y1NWVjODA4LnBkZiJ9'),
    'ro2009-549-S': ('2009-03-16', 'Sentencia interpretativa 0001-09-SIC-CC, Suplemento del R.O. 549', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWZjZjU1ZjktNjYyMS00NWMzLTlmYWUtNDU5YzQ4ODIwMzQ1LnBkZiJ9'),
    'ro2009-43-S': ('2009-10-08', 'Sentencia interpretativa 0006-09-SIC-CC, Suplemento del R.O. 43', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjllNzAxMWUtNWE1NS00NGI0LWFiYTktMDQ4YjRiMjNhNmI5LnBkZiJ9'),
    'ro2009-50': ('2009-10-20', 'Sentencia interpretativa 0004-09-SIC-CC, R.O. 50', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODczYzEzOWEtZTg5Mi00YjllLWIzNTgtODg3ZjZmMjk1NzAxLnBkZiJ9'),
    'ro2010-294-S': ('2010-10-06', 'Sentencia interpretativa 002-10-SIC-CC, Suplemento del R.O. 294', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWQ5ZGNhZDMtNzhjMy00OTBhLTk0MjQtZTcyMTFmMzJiOGRiLnBkZiJ9'),
    'ro2012-629-S': ('2012-01-30', 'Sentencia interpretativa 001-12-SIC-CC, Suplemento del R.O. 629', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTc2MzE5MDMtMDA3ZS00MTIxLTg0MjItMDQxMzM2NjliMjNlLnBkZiJ9'),
    'ro2017-6-EC': ('2017-07-03', 'Sentencia 001-17-SIO-CC, Edición Constitucional del R.O. 6, tomo I', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGVlZTdiZmMtNDQwOS00ODk4LTllMWEtMWE4OTUwMmUwZTJmLnBkZiJ9'),
    'ro2018-61-EC': ('2018-09-11', 'Sentencia 184-18-SEP-CC, Edición Constitucional del R.O. 61', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTA5MTM4MDMtYmY0Mi00M2Y5LTk5NjAtY2MzOTkyZjY3ODA3LnBkZiJ9'),
    'ro2019-85-EC': ('2019-05-16', 'Dictamen interpretativo 2-19-IC/19, Edición Constitucional del R.O. 85', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTBmMmM2ODgtYmIxNC00YmYxLWE4MGEtZWQ2NzA2YjQ2MmU1LnBkZiJ9'),
    'ro2019-96-EC': ('2019-07-08', 'Sentencias 10-18-CN/19 y 11-18-CN/19, Edición Constitucional del R.O. 96', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDY3MjQyMzEtN2Y2OC00ODNmLWI1Y2UtMzJjYzQ2MmM5NzMwLnBkZiJ9'),
    'ro2020-40-EC': ('2020-03-12', 'Dictamen interpretativo 1-11-IC/20, Edición Constitucional del R.O. 40', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiNjY5NGMxMTEtMjc4ZC00MDc2LWExZDEtMWYwZTE0NmQ5NjMwLnBkZiJ9'),
})
# 2018: la Corte dice que el referéndum tuvo efecto al promulgarse los resultados, el 14 de febrero (E.C. 79, p. 262, párrafo 17).
# 018-18-SIN-CC: tuvo efecto desde que se notificó, el 2 de agosto de 2018 (la misma página).
# 2024: el texto se publicó con la convocatoria (R.O. 508) y rige desde que se publicaron los resultados (R.O. 554).
c.RIGE.update({R18: '2018-02-14', S18: '2018-08-02', R24: '2024-05-09'})
DESDE_2017 = '2017-05-24'  # artículos 114 y 144: Disposición Transitoria Segunda de las enmiendas de 2015


# ---------- la publicación de 2008 ----------

_NOMBRES = r'(?:[Pp]rimer[oa]|[Ss]egund[oa]|[Tt]ercer[oa]|[Cc]uart[oa]|[Qq]uint[oa]|[Ss]ext[oa]|[Ss][ée]ptim[oa]|[Oo]ctav[oa]|[Nn]oven[oa]|[Dd][ée]cim[oa]|[Uu]nd[ée]cim[oa]|[Dd]uod[ée]cim[oa]|[Dd]ecimotercera|[IVX]+)'
_CABEZA = re.compile(rf'(T[IÍ]TULO|CAP[IÍ]TULO|Cap[ií]tulo|Secci[oó]n) {_NOMBRES}$')
_ORDINAL = re.compile(r'([A-ZÉÍÓ]{5,16})\.\s?-\s*(?=[A-ZÁÉÍÓÚ])')


def parrafos():
    """[(página, párrafo)] del R.O. 449 desde el Preámbulo. Un renglón en blanco separa los párrafos en la publicación."""
    import pymupdf
    from nucleo import lector
    sale, abierto = [], False
    with lector.UNO, pymupdf.open(c.FUENTES / f'{R08}.pdf') as doc:
        for n in range(9, 81):
            columnas = ([], [])
            for b in doc[n - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    if l['bbox'][1] > 72:  # más arriba está el encabezado
                        columnas[l['bbox'][0] > 306].append((l['bbox'][1], l['bbox'][0], l['bbox'][2], ''.join(s['text'] for s in l['spans']).translate(lector.LIGADURAS)))
            for columna in columnas:
                filas = []
                for y, x, fin, t in sorted(columna):
                    if filas and abs(filas[-1][0] - y) < 4:
                        filas[-1][1].append((x, fin, t))
                    else:
                        filas.append((y, [(x, fin, t)]))
                borde = max((p[1] for _, f in filas for p in f), default=0)
                for i, (_, f) in enumerate(filas):
                    t = re.sub(r'\s+', ' ', ' '.join(p[2] for p in sorted(f))).strip()
                    if not t:
                        abierto = False
                        continue
                    corto = max(p[1] for p in f) < borde - 25
                    item = re.match(r'(?:\d{1,2}\.|[a-z]\)|Art\. \d+\.-) ', t) and (not sale or re.search(r'(?:[.;:,]| [yo],?)$', sale[-1][1]))
                    # Al cambiar de columna no hay renglón en blanco: manda el final del párrafo anterior.
                    if i == 0 and abierto and re.search(r'[.;:]$', sale[-1][1]) and re.match(r'[A-Z0-9ÁÉÍÓÚ]', t) and sale[-1][2]:
                        abierto = False
                    if _CABEZA.match(t) or not abierto or item:
                        sale.append([n, t, corto])
                    else:
                        anterior = sale[-1][1]
                        sale[-1][1] = anterior[:-1] + t if re.search(r'[a-záéíóúñ]-$', anterior) and t[0].islower() else f'{anterior} {t}'
                        sale[-1][2] = corto
                    abierto = True
    return [(n, t) for n, t, _ in sale]


def original():
    """[(etiqueta, num, ubicación, página, texto)] de la Constitución de 2008."""
    sale, arbol, cabeza, zona = [], {}, None, 'articulos'

    def abrir(etiqueta, num, ubicacion, pagina, texto):
        sale.append([etiqueta, num, ubicacion, pagina, [texto]])

    for pagina, t in parrafos():
        if t == 'PREÁMBULO':
            abrir('Preámbulo', '', 'Preámbulo', pagina, '')
        elif t == 'DISPOSICIONES TRANSITORIAS':
            zona = 'transitorias'
        elif t == 'DISPOSICIÓN DEROGATORIA':
            zona = abrir('Disposición derogatoria', '', 'Disposición derogatoria', pagina, '') or 'derogatoria'
        elif t == 'RÉGIMEN DE TRANSICIÓN':
            zona, arbol = 'transicion', {'T': 'RÉGIMEN DE TRANSICIÓN'}
        elif t == 'DISPOSICIÓN FINAL':
            zona = abrir('Disposición final', '', 'Disposición final', pagina, '') or 'final'
        elif re.match(r'f\.\) ', t):
            break
        elif _CABEZA.match(t):
            clase = t[0].upper()
            for k in 'TCS'['TCS'.index(clase):]:
                arbol.pop(k, None)
            arbol[clase], cabeza = t, clase
        elif zona in ('articulos', 'transicion') and (m := re.match(r'Art\.\s?-?\s?(\d+)\.\s?-\s*', t)):
            cabeza = None
            transicion = zona == 'transicion'
            if not transicion and m[1] in ('11', '73'):  # la publicación trae "EI", con i mayúscula, por "El"
                t = t.replace('.- EI ', '.- El ', 1)
            abrir(f'Régimen de Transición, Art. {m[1]}' if transicion else f'Art. {m[1]}', '' if transicion else m[1], ' · '.join(arbol.values()), pagina, f'Art. {m[1]}.- {t[m.end():]}')
        elif cabeza:
            arbol[cabeza] += ' ' + t
        elif zona == 'transitorias' and (m := _ORDINAL.match(t)):
            abrir(f'Disposición transitoria {m[1].capitalize()}', '', 'Disposiciones transitorias', pagina, t)
        elif sale:
            sale[-1][4].append(t)
    return [(e, n, u, p, '\n'.join(x for x in t if x)) for e, n, u, p, t in sale]


# ---------- piezas ----------

def transcrito(clave, empieza):
    """(página, texto) de una parte de la transcripción; `empieza` es su rótulo, que se quita. Llega hasta el rótulo siguiente."""
    hojas = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{clave}.txt').read_text('utf8'))
    for pagina, texto in zip(hojas[1::2], hojas[2::2]):
        for t in re.split(r'\n(?=Art\. \d|Disposición General|Anexo 3)', texto.strip()):
            if t.startswith(empieza):
                return int(pagina), t[len(empieza):].strip()
    raise ValueError(f'{clave}: no está «{empieza}»')


class Constitucion(Ley):
    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = 'CRE', NOMBRE, '2008-10-20', [R08], []
        for etiqueta, num, ubicacion, pagina, texto in original():
            self._nueva(num, etiqueta, texto, R08, pagina, ubicacion)

    def _nueva(self, num, etiqueta, texto, *resto):
        super()._nueva(num, etiqueta, texto, *resto)
        m = re.match(r'Art\. \d+\.- \(([^)]+)\)', texto)  # solo el Régimen de Transición trae epígrafes
        self.parte(etiqueta)['epigrafe'] = m[1] if m and not num else ''

    def poner(self, num, clave, pagina, texto, manual=False):
        super().poner(num, clave, pagina, texto, manual)
        self.parte(num)['epigrafe'] = ''

    def desde(self, num, dia):
        """Esta versión rige desde un día propio, distinto del resto de su publicación."""
        v = self.parte(num)['versiones'][-1]
        v['desde'], v['publicado'] = dia, c.DOCS[v['fuente']['ro']][0]

    def nuevo(self, etiqueta, clave, pagina, texto, ubicacion, tras):
        """Disposición que no estaba en 2008."""
        self._nueva('', etiqueta, texto, clave, pagina, ubicacion, tras)

    def anotar(self, num, clave, pagina, texto):
        fecha, vistas = self.fecha, list(self.fuentes)
        super().anotar(num, clave, pagina, texto)
        self.fecha, self.fuentes = fecha, vistas if clave in vistas else [*vistas, clave]  # interpretar no es reformar

    def orden(self, num, clave, pagina, prueba, viejo, nuevo):
        """Cambia unas palabras según una orden de reforma; la orden (`prueba`) tiene que estar en esa página."""
        if cita(clave, prueba, desde=pagina, hasta=pagina)[0] != pagina:
            raise ValueError(f'{clave}: la orden «{prueba[:60]}» no está en la página {pagina}')
        self.cambiar(num, clave, pagina, viejo, nuevo)


def _sin_comillas(t):
    return re.sub(r'^["“\s]+|["”.\s]+$', '', t) + '.'


def _pega(t, empieza):
    """Une al párrafo anterior la oración que en la publicación sigue en el mismo renglón."""
    if t.count('\n' + empieza) != 1:
        raise ValueError(f'«{empieza}» no empieza un párrafo')
    return t.replace('\n' + empieza, ' ' + empieza)


# ---------- reformas ----------

def _referendum_2011(n):
    k = R11
    p, t = cita(k, 'La privación de la libertad no será la regla general', 'El artículo 77 numeral 11 dirá', desde=2, hasta=2)
    n.lineas('77', k, p, '1. ', '1. ' + _sin_comillas(t))
    p, t = cita(k, 'La orden de prisión preventiva se mantendrá vigente', 'OPCIÓN', desde=2, hasta=2)
    n.lineas('77', k, p, '9. ', _sin_comillas(t), 'despues')
    p, t = cita(k, 'La jueza o juez aplicará las medidas cautelares alternativas', 'OPCIÓN', desde=2, hasta=2)
    n.lineas('77', k, p, '11. ', '11. ' + _sin_comillas(t))
    p, t = cita(k, 'Art. 179.- El Consejo de la Judicatura se integrará por 5', '"Art. 181.-', desde=3, hasta=4)
    n.poner('179', k, p, _pega(_sin_comillas(t), 'por el Fiscal General'))
    p, _ = cita(k, 'Suprímase el último inciso del artículo 180', desde=4, hasta=4)
    n.lineas('180', k, p, -1, '')
    p, t = cita(k, 'Art. 181.- Serán funciones del Consejo de la Judicatura', 'Suprímase el último inciso', desde=4, hasta=4)
    n.poner('181', k, p, _sin_comillas(t))
    p, t = cita(k, 'Las instituciones del sistema financiero privado, así como las empresas privadas de comunicación', 'En el primer inciso de la DISPOSICIÓN', desde=3, hasta=3)
    n.lineas('312', k, p, 0, 'Art. 312.- ' + _sin_comillas(t))
    p, t = cita(k, 'Las acciones y participaciones que posean las instituciones', 'OPCIÓN', desde=3, hasta=3)
    n.lineas('Disposición transitoria Vigesimonovena', k, p, 0, 'VIGESIMONOVENA.- ' + _sin_comillas(t))
    p, t = cita(k, 'Art. 20.- Se disuelve el actual Pleno', 'OPCIÓN', desde=3, hasta=3)
    n.poner('Régimen de Transición, Art. 20', k, p, _pega(_sin_comillas(t), 'Este Consejo de la Judicatura transitorio').replace('que Ileva a cabo', 'que lleva a cabo'))  # la publicación trae una I mayúscula por l


ENMENDADOS = ['104', '142', '158', '211', '212', '229', '261', '264', '326', '370', '372', '384', 'Disposición transitoria Primera']  # sin 114 ni 144


def _enmiendas_2015(n):
    k = R15
    n.orden('104', k, 2, 'que sean de competencia del correspondiente nivel de gobierno.', 'sobre temas de interés para su jurisdicción.', 'sobre temas de interés para su jurisdicción que sean de competencia del correspondiente nivel de gobierno.')
    n.orden('104', k, 2, 'En el inciso cuarto suprímase la frase “sobre cualquier asunto”', 'convocatoria a consulta popular sobre cualquier asunto.', 'convocatoria a consulta popular.')
    n.orden('114', k, 2, 'suprímase la frase “por una sola vez, consecutiva o no, para el mismo cargo”. Añádase luego de la palabra “podrán” la frase: “postularse para”',
            'podrán reelegirse por una sola vez, consecutiva o no, para el mismo cargo.', 'podrán postularse para reelegirse.')
    n.orden('142', k, 2, 'sustitúyanse las palabras “treinta y cinco” por “treinta”', 'treinta y cinco', 'treinta')
    n.orden('144', k, 2, 'suprímase la frase “por una sola vez”. Añádase luego de la palabra “podrá” la frase: “postularse para”', 'podrá ser reelecto por una sola vez.', 'podrá postularse para ser reelecto.')
    for num in ('114', '144'):
        n.desde(num, DESDE_2017)
    p, t = cita(k, 'Las Fuerzas Armadas tienen como misión fundamental', 'Artículo 6.-', desde=3, hasta=3)
    n.lineas('158', k, p, 1, _sin_comillas(t))
    n.orden('211', k, 3, 'suprímase la frase “, y la consecución de los objetivos de las instituciones del Estado”', ', y la consecución de los objetivos de las instituciones del Estado', '')
    n.orden('212', k, 3, 'suprímanse las palabras “y gestiones” y sustitúyase la palabra “sujetas” por “sujetos”', 'los aspectos y gestiones sujetas a su control', 'los aspectos sujetos a su control')
    n.orden('229', k, 3, 'En el artículo 229, suprímase el tercer inciso.', 'Las obreras y obreros del sector público estarán sujetos al Código de Trabajo.\n', '')
    n.orden('326', k, 3, 'luego de las palabras “o profesionales” inclúyanse las palabras “y demás servidores públicos”', 'o profesionales, se sujetarán', 'o profesionales y demás servidores públicos, se sujetarán')
    p, t = cita(k, 'Bajo este régimen, los servidores públicos', 'Artículo 10.-', desde=3, hasta=3)
    n.cambiar('326', k, p, 'Aquellos que no se incluyen en esta categorización estarán amparados por el Código del Trabajo.', _sin_comillas(t))
    p, t = cita(k, 'Planificar, construir y mantener la infraestructura física y los equipamientos correspondientes', 'Artículo 11.-', desde=3, hasta=3)
    n.cambiar('261', k, p, '6. Las políticas de educación, salud, seguridad social, vivienda.', '6. Las políticas de educación, salud, seguridad social, vivienda. ' + _sin_comillas(t))
    p, t = cita(k, '7. Planificar, construir y mantener la infraestructura', 'Artículo 12.-', desde=3, hasta=3)
    n.lineas('264', k, p, '7. ', _sin_comillas(t))
    p, t = cita(k, 'El Estado garantiza el pago de las pensiones de retiro', 'Artículo 13.-', desde=3, hasta=3)
    n.lineas('370', k, p, -1, _sin_comillas(t), 'despues')
    n.orden('372', k, 3, 'sustitúyase la palabra “provisionales” por la palabra “previsionales”', 'Los fondos provisionales públicos', 'Los fondos previsionales públicos')
    p, t = cita(k, 'La comunicación como un servicio público', 'Artículo 15.-', desde=3, hasta=3)
    n.cambiar('384', k, p, 'Art. 384.- ', f'Art. 384.- {_sin_comillas(t)}\n')
    n.orden('Disposición transitoria Primera', k, 3, 'suprímase la frase “que en ningún caso excederá de ocho años.”', 'regiones autónomas, que en ningún caso excederá de ocho años.', 'regiones autónomas.')
    donde, tras = 'Disposiciones de las enmiendas de 2015', 'Disposición final'
    for etiqueta, empieza, termina in (('disposición transitoria Primera', 'PRIMERA: Las y los obreros', 'SEGUNDA: Las Enmiendas'), ('disposición transitoria Segunda', 'SEGUNDA: Las Enmiendas', 'DISPOSICIÓN GENERAL'),
                                       ('disposición general', 'Las Enmiendas Constitucionales aprobadas por el Pleno', 'DISPOSICIÓN FINAL'), ('disposición final', 'Hágase saber a la Corte Constitucional del contenido', 'Dado en Quito')):
        p, t = cita(k, empieza, termina, desde=3, hasta=3)
        n.nuevo(f'Enmiendas de 2015, {etiqueta}', k, p, t, donde, tras)
        tras = f'Enmiendas de 2015, {etiqueta}'


def _referendum_2018(n):
    k = R18
    p, t = transcrito(k, 'Art. 46, numeral 4, inciso segundo:')
    n.lineas('46', k, p, '4. ', t, 'despues')
    p, t = transcrito(k, 'Art. 112, inciso tercero:')
    n.lineas('112', k, p, -1, t, 'despues')
    n.poner('114', k, *transcrito(k, 'Art. 114.-'))
    p, t = transcrito(k, 'Art. 144, inciso segundo:')
    n.lineas('144', k, p, 1, t)
    p, t = transcrito(k, 'Art. 205, inciso primero:')
    n.lineas('205', k, p, 0, 'Art. 205.- ' + t)
    p, t = transcrito(k, 'Art. 207, inciso tercero:')
    n.lineas('207', k, p, 2, t)
    p, t = transcrito(k, 'Art. 207, inciso cuarto:')
    n.lineas('207', k, p, 2, t, 'despues')
    n.poner('233', k, *transcrito(k, 'Art. 233.-'))
    p, t = transcrito(k, 'Art. 407, inciso segundo:')
    n.lineas('407', k, p, -1, t, 'despues')
    for num in ('114', '233'):
        v = n.parte(num)['versiones'][-1]
        v['texto'] = f'Art. {num}.- {v["texto"]}'
    p, t = transcrito(k, 'Disposición General Primera:')
    n.nuevo('Disposición general Primera', k, p, 'Disposición General Primera: ' + t, 'Disposiciones generales', 'Disposición transitoria Trigésima')
    p, t = transcrito(k, 'Disposición General Segunda:')
    n.nuevo('Disposición general Segunda', k, p, 'Disposición General Segunda: ' + t, 'Disposiciones generales', 'Disposición general Primera')
    donde = 'Disposiciones del referéndum de 2018'
    p, t = transcrito(k, 'Anexo 3, 1.-')
    n.nuevo('Referéndum de 2018, anexo 3, numeral 1', k, p, '1.- ' + t, donde, 'Enmiendas de 2015, disposición final')
    p, t = transcrito(k, 'Anexo 3, 3.-')
    n.nuevo('Referéndum de 2018, anexo 3, numeral 3', k, p, '3.- ' + t, donde, 'Referéndum de 2018, anexo 3, numeral 1')
    n.deroga('Enmiendas de 2015, disposición transitoria Segunda', k, 7, 'Sin efecto: la dejó sin efecto la Disposición General Primera aprobada en el referéndum del 4 de febrero de 2018.')


def _sentencia_018(n):
    """Declaró inconstitucionales por la forma las enmiendas de 2015, menos las de los artículos 114 y 144, y volvió el texto previo."""
    for num in ENMENDADOS:
        previa, enmendada = n.parte(num)['versiones']
        if previa['fuente']['ro'] != R08 or enmendada['fuente']['ro'] != R15:
            raise ValueError(f'CRE {num}: el texto previo a las enmiendas no es el de 2008')
        n.poner(num, S18, 262, previa['texto'], True)
    for etiqueta in ('disposición transitoria Primera', 'disposición general', 'disposición final'):
        n.deroga(f'Enmiendas de 2015, {etiqueta}', S18, 262, 'Sin efecto: la Corte Constitucional declaró inconstitucionales por la forma las enmiendas de 2015 (Sentencia 018-18-SIN-CC).')


def _desde_2021(n):
    p, t = transcrito(R21, 'Art. 272, numeral 4:')
    n.lineas('272', R21, p, -1, t, 'despues')
    k = R24
    p, t = cita(k, 'Art. 79.- La extradición se solicitará', 'ii. Refórmese', desde=25, hasta=25)
    n.poner('79', k, p, _sin_comillas(t))
    p, t = cita(k, '2. Será competente la jueza o juez constitucional especializado del lugar en el que se origina', '[…]', desde=26, hasta=26)
    n.lineas('86', k, p, '2. ', _pega(t, 'La jueza o juez que, pese') + ':')
    p, t = cita(k, 'Las sentencias de primera instancia podrán ser apeladas', 'ii. Refórmese', desde=26, hasta=26)
    n.lineas('86', k, p, 'Las sentencias de primera instancia', _sin_comillas(t))
    p, t = cita(k, 'A fin de contar con el apoyo complementario', 'Artículo 2.- Añádase', desde=23, hasta=24)
    n.lineas('158', k, p, 1, _sin_comillas(t), 'despues')
    p, t = cita(k, 'Disposición General Tercera. - La Corte Constitucional de oficio deberá', 'Artículo 3.- Añádase', desde=24, hasta=24)
    n.nuevo('Disposición general Tercera', k, p, _sin_comillas(t), 'Disposiciones generales', 'Disposición general Segunda')
    donde, tras = 'Disposiciones de la reforma parcial de 2024', 'Referéndum de 2018, anexo 3, numeral 3'
    for etiqueta, empieza, termina in (('disposición transitoria Segunda', 'Disposición Transitoria Segunda. - En el plazo de doscientos', 'Disposición Transitoria Tercera'),
                                       ('disposición transitoria Tercera', 'Disposición Transitoria Tercera.- A partir', 'Artículo 4.- Añádase'), ('disposición final', 'Disposición Final.- Hágase saber', '[[fin]]')):
        p, t = cita(k, empieza, termina if termina != '[[fin]]' else None, desde=24, hasta=24)
        n.nuevo(f'Reforma parcial de 2024, {etiqueta}', k, p, _sin_comillas(t), donde, tras)
        tras = f'Reforma parcial de 2024, {etiqueta}'
    p, t = transcrito(D24, 'Art. 138.-')
    n.poner('138', D24, p, 'Art. 138.- ' + t)


_REELECCION = ('La Corte Constitucional interpretó este artículo (Sentencia 002-10-SIC-CC): las elecciones legislativas y presidenciales que se convoquen por su aplicación «son para completar el resto de los respectivos períodos '
               'sin que pueda entenderse que se trata de un nuevo período regular imputable para el caso de la reelección». ')
_CPCCS = ('La Corte Constitucional interpretó el régimen de transición del Consejo de Participación Ciudadana y Control Social de 2018 junto con los artículos 208, numerales 10, 11 y 12, y 209 (Dictamen 2-19-IC/19): '
          'esas reglas no se aplicaban al Consejo transitorio en el ejercicio de sus competencias extraordinarias; el Consejo definitivo está sujeto a ellas de manera íntegra y «no goza de autotutela para revisar las decisiones tomadas por el Consejo transitorio».')
_ESTRATEGICOS = ('La Corte Constitucional interpretó los artículos 313, 315 y 316 (Sentencia 001-12-SIC-CC): las empresas públicas «únicamente gozan de la facultad de gestionar los sectores estratégicos y/o prestar los servicios públicos, para los que hubieren sido autorizadas», '
                 'sin poder delegarlos a la iniciativa privada; solo el Estado Central, a través de las autoridades de control y regulación competentes, puede autorizar a las empresas públicas o delegar a empresas mixtas o, excepcionalmente, a la iniciativa privada o a la economía popular y solidaria.')


def _interpretaciones(n):
    """Las palabras del artículo no cambiaron; la Corte Constitucional dijo cómo se leen."""
    n.anotar('Régimen de Transición, Art. 21', 'ro2008-479-S', 20, 'La Corte Constitucional interpretó este artículo (Sentencia 001-08-SI-CC): el sorteo que prevé «es el mecanismo válido para designar a las veinte y uno (21) juezas y jueces que ejercerán las funciones de la Corte Nacional de Justicia» '
             'hasta que se hagan las designaciones definitivas, y no hacía falta una ley previa para que esa Corte empezara a funcionar.')
    n.anotar('422', 'ro2009-549-S', 6, 'La Corte Constitucional interpretó el inciso final (Sentencia 0001-09-SIC-CC): se aplica «específicamente y con prevalencia a las demás normas constitucionales, en los casos de controversias relacionadas con la deuda externa», por lo que para ellos no rige el artículo 190. '
             'En los contratos de empréstito internacional, «fallo en conciencia» se entiende como «fallo en equidad».')
    n.anotar('408', 'ro2009-43-S', 30, 'La Corte Constitucional interpretó este artículo (Sentencia 0006-09-SIC-CC): la regla del inciso segundo «no se aplica respecto al espectro frecuencial radioeléctrico», que es recurso natural y sector estratégico. '
             'La empresa pública podrá delegar excepcionalmente a la iniciativa privada la participación en telecomunicaciones.')
    n.anotar('379', 'ro2009-50', 22, 'La Corte Constitucional interpretó este artículo (Sentencia 0004-09-SIC-CC): los bienes culturales patrimoniales en posesión del Estado no son objeto de comercio; los que están en posesión de particulares «pueden ser comercializados», y el Estado tiene posición preferente para adquirirlos.')
    for num in ('130', '148'):
        n.anotar(num, 'ro2010-294-S', 50, _REELECCION + ('La destitución' if num == '130' else 'La disolución') + ' solo puede ejercerse por una sola vez dentro de los tres primeros años del período, y no otra vez en el tiempo que reste después de esas elecciones.')
    n.anotar('146', 'ro2010-294-S', 50, 'La Corte Constitucional interpretó este artículo (Sentencia 002-10-SIC-CC): quien reemplaza al Presidente en caso de ausencia definitiva lo hace por el tiempo que reste del período, «sin que pueda entenderse […] que se trata de un período regular computable para la reelección».')
    for num in ('313', '315', '316'):
        n.anotar(num, 'ro2012-629-S', 7, _ESTRATEGICOS)
    for num in ('208', '209', 'Referéndum de 2018, anexo 3, numeral 3'):
        n.anotar(num, 'ro2019-85-EC', 49, _CPCCS)
    n.anotar('67', 'ro2019-96-EC', 130, 'El texto del inciso segundo no ha cambiado, pero la Corte Constitucional resolvió que no contradice el matrimonio entre personas del mismo sexo: «el derecho al matrimonio reconocido a parejas heterosexuales se complementa con el derecho de parejas del mismo sexo a contraer matrimonio», '
             'y no es necesaria una reforma constitucional a este artículo (Sentencia 11-18-CN/19). El mismo día, la Sentencia 10-18-CN/19 (p. 30) declaró inconstitucionales, con efecto general, las expresiones de la ley que limitaban el matrimonio a un hombre y una mujer.')
    n.anotar('68', 'ro2018-61-EC', 73, 'La Corte Constitucional leyó este artículo junto con el 67 (Sentencia 184-18-SEP-CC): el vínculo filial de una pareja de mujeres en unión de hecho con su hija debe «ser garantizado en forma igualitaria a la protección que se otorga a las familias constituidas por un vínculo matrimonial», '
             'y ordenó inscribir a la niña como hija de sus dos madres.')
    n.anotar('81', 'ro2017-6-EC', 162, 'La Corte Constitucional declaró «la inconstitucionalidad relativa por omisión» de este artículo (Sentencia 001-17-SIO-CC, del 27 de abril de 2017): el Código Orgánico Integral Penal no había creado el procedimiento especial y expedito que aquí se manda. '
             'Dio a la Asamblea Nacional un año, desde la notificación, para crear «un procedimiento unificado, especial y expedito» para juzgar y sancionar estos delitos. Las palabras del artículo no cambiaron.')
    n.anotar('131', 'ro2020-40-EC', 33, 'La Corte Constitucional interpretó la frase «ministras o ministros de Estado» (Dictamen 1-11-IC/20): los secretarios nacionales, ministros sectoriales y ministros coordinadores, siempre que ejerzan la rectoría de las políticas públicas del área a su cargo, '
             'tienen la misma responsabilidad política que los ministros de Estado y pueden ser enjuiciados políticamente.')


def cre():
    n = Constitucion()
    _referendum_2011(n)
    _enmiendas_2015(n)
    _referendum_2018(n)
    _sentencia_018(n)
    _desde_2021(n)
    _interpretaciones(n)
    return n
