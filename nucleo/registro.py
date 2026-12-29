"""Trae del sitio oficial (registroficial.gob.ec) los sumarios y los PDF que pueden reformar leyes.

Solo usa páginas públicas, una petición a la vez y con pausa. No entra a Fielweb ni a Lexis.
"""
import datetime
import email.utils
import gzip
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from . import base
from . import conocidas
from . import lector
from . import reformas

SITIO = 'https://www.registroficial.gob.ec/'
PDF_SITIO = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
LISTAS = {'registro oficial': '245427-2', 'suplemento': '255776-2', 'edicion especial': '261974-2', 'edicion constitucional': '267099-2', 'edicion juridica': '266381-2'}
DESDE = '2025-02-25'  # primera descarga; el sitio no entrega sumarios anteriores
PAUSA = 0.8
MESES = [m.capitalize() for m in lector.MESES]

# Temas de interés del proyecto: se marcan como de interés aunque no reformen una ley suya.
_TEMAS = re.compile(r'contratacion publica|sercop|compras publicas|policia nacional|seguridad ciudadana|orden publico|servicio publico|servidor(?:es|as) public|'
                    r'combustible|hidrocarburo|gasolina|diesel|transito|vehicul|transporte terrestre|bienes del sector publico|contraloria|viatico|'
                    r'finanzas publicas|presupuesto general|estado de excepcion|cotopaxi|latacunga|isspol|remuneracion|jornada laboral|feriado|firma electronica')
_AJENO = re.compile(r'condecora|embajador|ordenanza|canton |iglesia|evangelic|religios|club |liga |deportiv|personeria|fundacion|asociacion|federacion|organismo de evaluacion')
# Solo se descargan para leerlas enteras: leyes, reformas a leyes o reglamentos y sentencias que anulan normas.
_LEY = re.compile(r'^(?:asamblea nacional |funcion legislativa |presidencia de la republica )?["“]?(?:ley\b|codigo\b|decreto[- ]ley)')
_REFORMA = re.compile(r'(?:reform|derog|sustituy|modific|prorrog|amplia|suspend|sin efecto)\w*[^.;]{0,140}?(?:\bley\b|codigo organico|codigo del|decreto ejecutivo|normas de control|estatuto del regimen)')
_SENTENCIA = re.compile(r'declara[^.;]{0,60}inconstitucional|-i[na]/\d+[^.]{0,60}.{0,60}se acepta')


# Un decreto puede reformar varios reglamentos sin que el sumario lo diga, y las copias codificadas cuentan
# como reforma los precedentes obligatorios de la Corte Nacional: esas ediciones se leen siempre.
_SIEMPRE = re.compile(r'^decretos?(?: ejecutivos?| ley)? ?:?$|precedente jurisprudencial obligatorio|\br\.? ?e\.? ?-? ?sercop ?-')
INTERES = '3'  # subirla vuelve a clasificar los sumarios guardados


class SinConexion(Exception):
    pass


class NoExiste(ValueError):
    """El sitio respondió que ese documento no está: es un problema de ese enlace, no de la conexión."""


TOPE = 120_000_000  # bytes
ANFITRIONES = ('www.registroficial.gob.ec', 'registroficial.gob.ec', 'esacc.corteconstitucional.gob.ec')


def permitida(url):
    p = urllib.parse.urlsplit(url)
    return p.scheme == 'https' and p.hostname in ANFITRIONES


class _Solo(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not permitida(newurl):
            raise urllib.error.URLError('el sitio envió a otra dirección')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_ABRIR = urllib.request.build_opener(_Solo)


def _pedir(url, datos=None, espera=60):
    for intento in (1, 2, 3):
        try:
            r = urllib.request.Request(url, data=urllib.parse.urlencode(datos).encode() if datos else None, headers={'User-Agent': 'Mozilla/5.0 (BuscadorDeLeyes; uso personal)'})
            with _ABRIR.open(r, timeout=espera) as resp:
                cuerpo = resp.read(TOPE + 1)
            if len(cuerpo) > TOPE:
                raise NoExiste('El archivo es demasiado grande')
            time.sleep(PAUSA)
            return cuerpo
        except NoExiste:
            raise
        except (OSError, ValueError) as e:
            if getattr(e, 'code', None) in (404, 410):
                raise NoExiste('El Registro Oficial ya no tiene ese documento') from e
            if intento == 3:
                raise SinConexion(f'El sitio del Registro Oficial no respondió ({getattr(e, "code", None) or type(e).__name__})') from e
            time.sleep(3 * intento)


def _texto(h):
    h = re.sub(r'<br\s*/?>|</p>|</li>|</h\d>', '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h))
    t = re.sub(r'[ \t\xa0]+', ' ', re.sub(r'[….]{4,}|…+|\.{3,}', ' ', t))
    # Los sumarios vienen con cortes de línea del PDF: se unen los que no cierran frase.
    sale = []
    for x in (x.strip() for x in t.split('\n')):
        if not x:
            continue
        if sale and (x[0].islower() or x.isupper() and sale[-1].isupper() and re.match(r'(?:ASAMBLEA NACIONAL )?(?:LEY|CÓDIGO|DECRETO N)', sale[-1]) and not sale[-1].endswith(':') or not re.search(r'[.:;]$', sale[-1]) and not re.match(r'\d|[A-ZÁÉÍÓÚÑ]{4,}|[A-Z]+-', x)):
            sale[-1] += ' ' + x
        else:
            sale.append(x)
    return '\n'.join(sale)


def leer_canal(xml):
    """Ediciones de una página del canal: [{id, titulo, numero, categoria, fecha, enlace, sumario}]."""
    sale = []
    if isinstance(xml, bytes):
        xml = xml.decode('utf8', 'replace')
    # El sitio a veces publica caracteres de control, que no son XML válido.
    xml = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]', '', re.sub(r'^<\?xml[^>]*\?>', '', xml.lstrip('\ufeff\r\n ')))
    for i in ET.fromstring(xml).iter('item'):
        guid = re.search(r'[?&]p=(\d+)', i.findtext('guid') or '')
        fecha = email.utils.parsedate_to_datetime(i.findtext('pubDate'))
        if not guid:
            continue
        titulo = html.unescape(i.findtext('title') or '').strip()
        cuerpo = i.findtext('{http://purl.org/rss/1.0/modules/content/}encoded') or i.findtext('description') or ''
        n = re.findall(r'\d+', titulo)
        sale.append({'id': int(guid[1]), 'titulo': titulo, 'numero': int(n[-1]) if n else None, 'categoria': (i.findtext('category') or '').strip(),
                     # La hora viene en UTC; Ecuador es UTC-5.
                     'fecha': (fecha - datetime.timedelta(hours=5)).date().isoformat(), 'enlace': i.findtext('link'), 'sumario': _texto(cuerpo)})
    return sale


def interes(titulo, sumario):
    """2: leer el PDF entero; 1: tema de interés; 0: nada. Se decide línea por línea."""
    grado = 0
    # Un título puede venir partido en varias líneas.
    junto = lector.normal(' '.join(sumario.split('\n')))
    for ini, _, _ in conocidas.menciones(junto):
        if re.search(r'(?:\bexpide[n]?|reform\w+|sustituy\w+|derog\w+|modific\w+)(?: (?:parcialmente|al?|del?|el|la|las|los|siguiente))* ?[:"“]? ?$', junto[max(0, ini - 60):ini]):
            return 2
    for x in (lector.normal(x).strip() for x in sumario.split('\n')):
        if _LEY.search(x) or _SENTENCIA.search(x) or _SIEMPRE.search(x):
            return 2
        if _AJENO.search(x):
            continue
        if _REFORMA.search(x) or re.search(r'reform|derog|sustitu|modific|fe de errat', x) and conocidas.menciones(x):
            return 2
        m = re.search(r'\bexpide[n]? (?:el|la|las|los) ', x)
        if m and any(ini == 0 for ini, _, _ in conocidas.menciones(x[m.end():])):
            return 2  # una norma conocida que se expide completa otra vez
        if _TEMAS.search(x):
            grado = 1
    return grado


REPASO, REPASO_LARGO = 10, 150  # días hacia atrás que se releen siempre, y una vez por semana


def sumarios(avance, db=None, pagina=1):
    """Guarda las ediciones nuevas. Relee varios días: el sitio a veces publica tarde, con fecha antigua."""
    nuevas, hoy = 0, datetime.date.today()
    with base.abrir(db) as con:
        cerrado = base.ajuste(con, 'ro_cerrado')  # última fecha hasta la que se terminó de leer sin cortes
        if not cerrado and base.ajuste(con, 'ro_hasta_id'):
            cerrado = con.execute('SELECT max(fecha) FROM edicion').fetchone()[0]
        desde, repaso = base.ajuste(con, 'ro_desde') or DESDE, base.ajuste(con, 'ro_repaso')
    largo = not repaso or (hoy - datetime.date.fromisoformat(repaso)).days >= 7
    limite = desde if not cerrado else max(desde, (datetime.date.fromisoformat(cerrado) - datetime.timedelta(days=REPASO_LARGO if largo else REPASO)).isoformat())
    mayor, menor = None, None
    while True:
        avance(f'Leyendo sumarios del Registro Oficial, página {pagina}' + (f' (nuevas: {nuevas})' if nuevas else ''))
        lote = leer_canal(_pedir(f'{SITIO}feed/' + (f'?paged={pagina}' if pagina > 1 else '')))
        if not lote and pagina == 1:
            raise SinConexion('El Registro Oficial respondió sin ninguna edición')
        if not lote:
            # El sitio no tiene más: no se puede decir que se revisó antes del primer día que entregó completo.
            if menor and not cerrado:
                desde = max(desde, (datetime.date.fromisoformat(menor) + datetime.timedelta(days=1)).isoformat())
            break
        menor = min([menor or '9999', *(e['fecha'] for e in lote)])
        mayor = max([mayor or '', *(e['fecha'] for e in lote)])
        with base.ESCRIBIR, base.abrir(db) as con:
            for e in lote:
                if e['fecha'] < desde or con.execute('SELECT 1 FROM edicion WHERE id=?', (e['id'],)).fetchone():
                    continue
                n = interes(e['titulo'], e['sumario'])
                con.execute('INSERT INTO edicion(id,titulo,numero,categoria,fecha,enlace,sumario,interesa,leida) VALUES(?,?,?,?,?,?,?,?,?)',
                            (e['id'], e['titulo'], e['numero'], e['categoria'], e['fecha'], e['enlace'], e['sumario'], min(n, 1), 0 if n == 2 else 2))
                con.execute('INSERT INTO indice_ro(rowid,titulo,sumario) VALUES(?,?,?)', (e['id'], e['titulo'], e['sumario']))
                nuevas += 1
        # Basta con que toda la página sea anterior al límite: una edición suelta con fecha antigua no corta la lectura.
        if max(e['fecha'] for e in lote) < limite:
            break
        pagina += 1
    with base.ESCRIBIR, base.abrir(db) as con:
        if mayor:
            base.ajuste(con, 'ro_cerrado', max(mayor, cerrado or ''))
        if largo:
            base.ajuste(con, 'ro_repaso', hoy.isoformat())
        base.ajuste(con, 'ro_desde', desde)
    return nuevas


class Enlaces:
    """Enlace oficial de cada PDF, según las listas mensuales del sitio."""

    def __init__(self):
        self.arboles, self.meses = {}, {}

    def _arbol(self, lista):
        if lista not in self.arboles:
            t = _pedir(f'{SITIO}{LISTAS[lista]}/').decode('utf8', 'replace')
            arbol, anio = {}, None
            for m in re.finditer(r'>\s*((?:19|20)\d{2})\s*<|data-year-id="(\d+)" data-mes-id="(\d+)" data-id-carpeta="(\d+)" data-name="(\w+)"', t):
                if m[1]:
                    anio = m[1]
                elif anio and m[5] in MESES:
                    arbol.setdefault(f'{anio}-{MESES.index(m[5]) + 1:02}', (m[2], m[3], m[4], m[5]))
            self.arboles[lista] = arbol
        return self.arboles[lista]

    def _mes(self, lista, mes):
        if (lista, mes) not in self.meses:
            hallados, ids = {}, self._arbol(lista).get(mes)
            pagina = 1
            while ids and pagina < 30:
                r = json.loads(_pedir(f'{SITIO}wp-admin/admin-ajax.php', {'action': 'get_term_post_kilur_con_imagen', 'year_id': ids[0], 'mes_id': ids[1],
                                                                          'id_carpeta': ids[2], 'name_folder': ids[3], 'page': pagina}))
                lote = re.findall(r"href='([^']+)'[^>]*data-post-id='(\d+)'", r.get('data') or '')
                nuevos = {int(i): u for u, i in lote if u.startswith(PDF_SITIO)}
                if not nuevos.keys() - hallados.keys():
                    break
                hallados |= nuevos
                pagina += 1
            self.meses[lista, mes] = hallados
        return self.meses[lista, mes]

    def de(self, edicion):
        cat = lector.normal(edicion['categoria'] + ' ' + edicion['titulo'])
        orden = sorted(LISTAS, key=lambda x: x not in cat) if 'suplemento' not in cat else ['suplemento', *[x for x in LISTAS if x != 'suplemento']]
        f = datetime.date.fromisoformat(edicion['fecha'])
        meses = [f'{f:%Y-%m}', f'{f - datetime.timedelta(days=12):%Y-%m}']
        for lista in orden[:2]:
            for mes in dict.fromkeys(meses):
                u = self._mes(lista, mes).get(edicion['id'])
                if u:
                    return u
        return None


def _texto_de(edicion):
    return base.DATOS / 'textos' / f'{edicion}.json.gz'


def _guardar_texto(edicion, textos):
    _texto_de(edicion).parent.mkdir(parents=True, exist_ok=True)
    _texto_de(edicion).write_bytes(gzip.compress(json.dumps(textos, ensure_ascii=False).encode()))


def _anotar(con, edicion, hallado):
    con.execute('DELETE FROM reforma WHERE edicion=?', (edicion,))
    for r in hallado:
        con.execute('INSERT INTO reforma(edicion,sigla,articulos,pagina,extracto,detalle) VALUES(?,?,?,?,?,?)',
                    (edicion, r['sigla'], r['articulos'], r['pagina'], r['extracto'], json.dumps(r['detalle'], ensure_ascii=False)))


def analizar_de_nuevo(avance, db=None):
    """Si mejoró el detector, repasa los textos guardados sin descargar nada."""
    with base.abrir(db) as con:
        if base.ajuste(con, 'detector') == reformas.VERSION:
            return
        leidas = [tuple(r) for r in con.execute('SELECT id, sumario FROM edicion WHERE leida=1')]
    avance('Analizando de nuevo las reformas guardadas')
    halladas = [(i, reformas.detectar(json.loads(gzip.decompress(_texto_de(i).read_bytes())), s)) for i, s in leidas if _texto_de(i).is_file()]
    with base.ESCRIBIR, base.abrir(db) as con:
        for i, h in halladas:
            _anotar(con, i, h)
        base.ajuste(con, 'detector', reformas.VERSION)


def clasificar_de_nuevo(db=None):
    """Si cambió el criterio de interés, marca para leer las ediciones que antes se dejaron pasar."""
    with base.ESCRIBIR, base.abrir(db) as con:
        if base.ajuste(con, 'interes') == INTERES:
            return
        for e in con.execute('SELECT id, titulo, sumario FROM edicion WHERE leida=2').fetchall():
            if interes(e['titulo'], e['sumario']) == 2:
                con.execute('UPDATE edicion SET leida=0, interesa=1 WHERE id=?', (e['id'],))
        base.ajuste(con, 'interes', INTERES)


def leer_ediciones(avance, db=None, limite=None):
    """Descarga y lee las ediciones con posibles reformas. Guarda el PDF solo si toca una ley conocida."""
    with base.abrir(db) as con:
        faltan = [dict(r) for r in con.execute('SELECT * FROM edicion WHERE leida=0 ORDER BY fecha DESC, id DESC' + (f' LIMIT {int(limite)}' if limite else ''))]
    enlaces, fallas = Enlaces(), 0
    carpeta = base.DATOS / 'registro-oficial'
    carpeta.mkdir(parents=True, exist_ok=True)
    for i, e in enumerate(faltan, 1):
        avance(f"Leyendo edición {i} de {len(faltan)}: {e['titulo']} ({e['fecha']})")
        archivo, error, textos, hallado = carpeta / f"{e['id']}.pdf", None, [], []
        url = e['pdf']
        try:
            url = url or enlaces.de(e)
            if not url:
                raise ValueError('El sitio todavía no muestra el enlace del PDF')
            if not archivo.is_file():
                cuerpo = _pedir(url, espera=240)
                if not cuerpo.startswith(b'%PDF'):
                    raise ValueError('El sitio no entregó un PDF')
                parcial = archivo.with_suffix('.parcial')
                parcial.write_bytes(cuerpo)
                parcial.replace(archivo)
            textos, _ = lector.paginas(archivo, base.DATOS / 'ocr' / f"ro-{e['id']}.json")
            _guardar_texto(e['id'], textos)
            hallado = reformas.detectar(textos, e['sumario'])
        except SinConexion:
            raise
        except NoExiste as x:
            url, error, fallas = None, str(x), fallas + 1  # la próxima vez se busca un enlace nuevo
        except Exception as x:
            error, fallas = str(x) or type(x).__name__, fallas + 1
        with base.ESCRIBIR, base.abrir(db) as con:
            con.execute('UPDATE edicion SET pdf=?, leida=?, paginas=?, error=? WHERE id=?', (url, 0 if error else 1, len(textos) or None, error, e['id']))
            _anotar(con, e['id'], hallado)
        if not hallado and not error:
            archivo.unlink(missing_ok=True)  # se puede volver a bajar del enlace oficial
    return len(faltan), fallas


def actualizar(avance=lambda t: None, db=None):
    analizar_de_nuevo(avance, db)
    nuevas = sumarios(avance, db)
    clasificar_de_nuevo(db)
    leidas, fallas = leer_ediciones(avance, db)
    with base.ESCRIBIR, base.abrir(db) as con:
        base.ajuste(con, 'ro_revisado', datetime.datetime.now().isoformat(timespec='minutes'))
    return {'nuevas': nuevas, 'leidas': leidas, 'fallas': fallas}
