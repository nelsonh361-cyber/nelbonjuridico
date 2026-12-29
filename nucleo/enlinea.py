"""Busca en línea, en sitios públicos del Estado, la copia más nueva de cada ley y la verifica.

Solo usa búsquedas que esos sitios ofrecen a cualquiera (el buscador de archivos de WordPress y
el catálogo de la Defensoría Pública). No entra a Fielweb ni a Lexis, no usa claves y hace una
petición a la vez por sitio. Para leer una copia la baja a un archivo temporal que se borra;
en LEYES solo se guarda algo con `descargar`, cuando el usuario lo pide.
"""
import collections
import concurrent.futures
import datetime
import html
import http.client
import json
import re
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import base
from . import conocidas
from . import lector

# Instituciones que publican leyes y responden a la búsqueda (comprobado el 13/12/2026).
SITIOS = {
    'SERCOP': 'portal.compraspublicas.gob.ec/sercop',
    'Presidencia de la República': 'www.presidencia.gob.ec',
    'Secretaría de Planificación': 'planificacion.presidencia.gob.ec',
    'Superintendencia de Economía Popular': 'www.seps.gob.ec',
    'Ministerio de Telecomunicaciones': 'www.telecomunicaciones.gob.ec',
    'Servicio de Derechos Intelectuales': 'www.derechosintelectuales.gob.ec',
    'Aduana del Ecuador': 'www.aduana.gob.ec',
    'ISSPOL': 'www.isspol.org.ec',
    'ISSFA': 'www.issfa.mil.ec',
    'Tribunal Contencioso Electoral': 'www.tce.gob.ec',
    'Cancillería': 'www.cancilleria.gob.ec',
    'Protección de Derechos de Quito': 'proteccionderechosquito.gob.ec',
    'Ministerio del Trabajo': 'www.trabajo.gob.ec',
    'Agencia Nacional de Tránsito': 'www.ant.gob.ec',
    'Ministerio de Producción': 'www.produccion.gob.ec',
    'Servicio de Atención Integral (SNAI)': 'www.atencionintegral.gob.ec',
    'Consejo de Participación Ciudadana': 'www.cpccs.gob.ec',
    'Corporación Financiera Nacional': 'www.cfn.fin.ec',
    'Ministerio de Ambiente y Energía': 'www.ambienteyenergia.gob.ec',
}
DEFENSORIA = 'biblioteca.defensoria.gob.ec'
ANFITRIONES = {d.split('/')[0].removeprefix('www.') for d in SITIOS.values()} | {DEFENSORIA}
# Lo que se pregunta en cada sitio para cada ley. La ley y su reglamento comparten palabras.
PALABRAS = {
    'LOSNCP': ['contratacion publica', 'losncp'], 'RGLOSNCP': ['contratacion publica', 'losncp'], 'LOCGE': ['contraloria general'], 'RGLOCGE': ['contraloria general'],
    'LRTI': ['regimen tributario'], 'RALRTI': ['regimen tributario'], 'COPLAFIP': ['finanzas publicas'], 'RGCOPLAFIP': ['finanzas publicas'],
    'LOSEP': ['servicio publico', 'losep'], 'RGLOSEP': ['servicio publico', 'losep'], 'RGBIENES': ['control bienes'], 'CARRERA PN': ['carrera profesional'],
    'COESCOP': ['seguridad ciudadana', 'coescop'], 'COOTAD': ['organizacion territorial', 'cootad'], 'LOTTTSV': ['transporte terrestre'], 'COIP': ['integral penal', 'coip'],
    'COGEP': ['general de procesos', 'cogep'], 'COA': ['organico administrativo', 'coa'], 'CNA': ['ninez'], 'CT': ['codigo del trabajo'], 'CTRIB': ['tributario'],
    'CC': ['codigo civil'], 'ERJAFE': ['regimen juridico', 'erjafe'], 'NCI': ['control interno'], 'CRE': ['constitucion'], 'DE 308': ['derivados hidrocarburos', 'decreto 308'],
}
PAUSA = 0.6
POR_LEY, POR_SITIO = 8, 2  # copias que se leen por ley, de la subida más reciente a la más antigua
TOPE = 60_000_000
AGENTE = {'User-Agent': 'Mozilla/5.0 (BuscadorDeLeyes; uso personal)'}

_NO_ES = re.compile(r'\b(?:proyecto|reformatoria|reforma a|reformas a|informe|acta|oficio|memorando|matriz|resolucion|convocatoria|contrato|pliego|formulario|instructivo|manual|guia|presentacion|folleto|ordenes de compra|analisis|literal)\b')


class SinConexion(Exception):
    pass


class NoExiste(SinConexion):
    pass


_TURNOS = collections.defaultdict(threading.Lock)  # una petición a la vez por sitio


def _anfitrion(url):
    return (urllib.parse.urlsplit(url).hostname or '').removeprefix('www.')


def permitida(url):
    return url.startswith('https://') and _anfitrion(url) in ANFITRIONES


class _Solo(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not permitida(newurl):
            raise urllib.error.URLError('el sitio envió a otra dirección')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_ABRIR = urllib.request.build_opener(_Solo)


def pedir(url, espera=30, tope=TOPE):
    """Baja una dirección de los sitios de la lista; nunca de otro lugar."""
    if not permitida(url):
        raise ValueError('Esa dirección no es de un sitio de la lista')
    url = urllib.parse.quote(url, safe=":/?&=%#+,;@!$'()*~")
    try:
        with _TURNOS[_anfitrion(url)]:
            with _ABRIR.open(urllib.request.Request(url, headers=AGENTE), timeout=espera) as r:
                if not permitida(r.geturl()):
                    raise ValueError('El sitio envió a otra dirección')
                cuerpo = r.read(tope + 1)
            time.sleep(PAUSA)
    except (OSError, http.client.HTTPException) as e:
        codigo = getattr(e, 'code', None)
        raise (NoExiste if codigo in (404, 410) else SinConexion)(f'el sitio no respondió ({codigo or type(e).__name__})') from e
    if len(cuerpo) > tope:
        raise ValueError('El archivo es demasiado grande')
    return cuerpo


# ---------- buscar en los sitios ----------

def nombre_de(archivo):
    t = lector.normal(re.sub(r'[-_+.]+', ' ', re.sub(r'\.pdf$', '', urllib.parse.unquote(archivo), flags=re.I)))
    return re.sub(r'\s+', ' ', t).strip()


_CON_REGLAMENTO = {'LOSNCP': 'RGLOSNCP', 'LOCGE': 'RGLOCGE', 'LRTI': 'RALRTI', 'COPLAFIP': 'RGCOPLAFIP', 'LOSEP': 'RGLOSEP'}


def sigla_de(titulo):
    """Qué ley parece ser por el nombre del archivo. El contenido lo confirma después."""
    if _NO_ES.search(titulo):
        return None
    m = conocidas.menciones(titulo)
    if m:
        return m[0][2]
    for p in re.findall(r'[a-z]+(?: ?308)?', titulo):
        s = conocidas.ALIAS.get(p.upper().replace(' ', ''))
        if s and p not in ('trabajo', 'civil', 'bienes', 'carrera', 'transito', 'constitucion', 'ct', 'cc'):
            return _CON_REGLAMENTO.get(s, None) if 'reglamento' in titulo else s
    return None


def _wordpress(fuente, texto, cuantos):
    q = urllib.parse.urlencode({'search': texto, 'per_page': cuantos, 'orderby': 'date', 'order': 'desc', '_fields': 'date,source_url,mime_type,title'})
    dato = json.loads(pedir(f'https://{SITIOS[fuente]}/wp-json/wp/v2/media?{q}', tope=5_000_000))
    sale = []
    for x in dato if isinstance(dato, list) else []:
        url = html.unescape(x.get('source_url') or '').replace('http://', 'https://', 1)
        if x.get('mime_type') == 'application/pdf' and permitida(url):
            sale.append({'url': url, 'fuente': fuente, 'titulo': re.sub(r'\s+', ' ', html.unescape((x.get('title') or {}).get('rendered') or '')) or nombre_de(url.rsplit('/', 1)[-1]), 'subida': x['date'][:10]})
    return sale


def _defensoria(_):
    """Catálogo de la biblioteca: los títulos. La dirección del PDF se pide al leerlo."""
    sale = []
    for coleccion in (10, 11, 12):
        t = pedir(f'https://{DEFENSORIA}/handle/37000/{coleccion}/browse?type=title&sort_by=1&order=ASC&rpp=200&etal=-1', tope=5_000_000).decode('utf8', 'replace')
        for m in re.finditer(r'headers="t1"[^>]*>(.*?)</td>.*?href="/handle/(37000/\d+)">(.*?)</a>', t, re.S):
            sale.append({'url': f'https://{DEFENSORIA}/handle/{m[2]}', 'fuente': 'Defensoría Pública', 'titulo': html.unescape(m[3]).strip(), 'subida': ''})
    return sale


def consultar(textos, avance=lambda t: None, cuantos=40):
    """Pregunta a todos los sitios a la vez, uno por uno dentro de cada sitio. Devuelve (hallados, sitios que no respondieron)."""
    def sitio(fuente):
        sale = []
        for texto in textos:
            sale += _wordpress(fuente, texto, cuantos)
        return sale
    hallados, mudos = {}, []
    with concurrent.futures.ThreadPoolExecutor(len(SITIOS) + 1) as grupo:
        tareas = {grupo.submit(sitio, f): f for f in SITIOS} | {grupo.submit(_defensoria, None): 'Defensoría Pública'}
        for n, t in enumerate(concurrent.futures.as_completed(tareas), 1):
            avance(f'Consultando sitios del Estado: {n} de {len(tareas)}')
            try:
                for x in t.result():
                    hallados.setdefault(x['url'], x)
            except (SinConexion, ValueError, KeyError, TypeError):
                mudos.append(tareas[t])
    if len(mudos) == len(tareas):
        raise SinConexion('No hay conexión con los sitios del Estado')
    return list(hallados.values()), mudos


# ---------- leer y verificar ----------

def directa(url):
    """Dirección del PDF. En la Defensoría cambia cuando suben una versión nueva a la misma ficha."""
    if '/handle/' not in url:
        return url
    m = re.search(r'href="(/bitstream/[^"]+\.pdf)"', pedir(url, tope=5_000_000).decode('utf8', 'replace'), re.I)
    if not m:
        raise ValueError('La ficha no tiene un PDF')
    return f'https://{DEFENSORIA}{html.unescape(m[1])}'


def bajar_pdf(url):
    cuerpo = pedir(url, espera=180)
    if not cuerpo.startswith(b'%PDF'):
        raise ValueError('El sitio no entregó un PDF')
    return cuerpo


def leer(cuerpo, titulo):
    """Lee una copia sin dejarla guardada."""
    with tempfile.TemporaryDirectory() as t:
        archivo = Path(t, 'copia.pdf')
        archivo.write_bytes(cuerpo)
        with lector.UNO, lector.pymupdf.open(archivo) as doc:
            if sum(len(doc[n].get_text().strip()) for n in range(min(4, len(doc)))) < 400:
                raise ValueError('Es un escaneo sin texto')
        d = lector.leer(archivo)
    if not d['sigla']:
        d['nombre'] = re.sub(r'[_\s]+', ' ', titulo).strip()
    hoy = datetime.date.today().isoformat()
    if d['reforma'] and d['reforma'] > hoy:
        d['reforma'] = None  # fecha imposible: no sirve para comparar
    return d


def sigla_probable(x):
    return sigla_de(nombre_de(x['titulo'])) or sigla_de(nombre_de(x['url'].rsplit('/', 1)[-1]))


def candidatas(hallados):
    """Las más recientes de cada ley, sin que un solo sitio las acapare: {sigla: [copias]}."""
    grupos = collections.defaultdict(list)
    for x in hallados:
        s = sigla_probable(x)
        if s:
            grupos[s].append(x)
    sale = {}
    for s, lista in grupos.items():
        usadas, elegidas = collections.Counter(), []
        for x in sorted(lista, key=lambda x: x['subida'] or '9999', reverse=True):
            if usadas[x['fuente']] < POR_SITIO and len(elegidas) < POR_LEY:
                usadas[x['fuente']] += 1
                elegidas.append(x)
        sale[s] = elegidas
    return sale


def _examinar(sigla, x, db):
    """Lee una copia si no se había leído ya. Devuelve lo leído, o None."""
    with base.abrir(db) as con:
        ya = con.execute('SELECT directa FROM copia WHERE url=?', (x['url'],)).fetchone()
    if ya and '/handle/' not in x['url']:
        return None
    d, error, pdf = None, None, None
    try:
        pdf = directa(x['url'])
        if ya and ya['directa'] == pdf:
            return None
        d = leer(bajar_pdf(pdf), x['titulo'])
        if d['sigla'] != sigla:
            error = 'El contenido no corresponde a esa ley'
        elif not d['reforma']:
            error = 'No indica hasta qué reforma llega'
    except SinConexion:
        return None  # se vuelve a intentar en la próxima consulta
    except Exception as e:
        error = str(e) or type(e).__name__
    with base.ESCRIBIR, base.abrir(db) as con:
        con.execute('INSERT OR REPLACE INTO copia(url,directa,fuente,titulo,subida,sigla,reforma,reforma_txt,paginas,error,leida) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                    (x['url'], pdf, x['fuente'], x['titulo'], x['subida'], sigla, d and d['reforma'], d and d['reforma_txt'], d and d['paginas'], error, datetime.date.today().isoformat()))
    return None if error else d


def _publicar(sigla, leidas, db):
    """Deja para buscar solo la copia en línea con la reforma más reciente."""
    while True:
        with base.abrir(db) as con:
            m = con.execute("SELECT * FROM copia WHERE sigla=? AND error IS NULL ORDER BY reforma DESC, subida DESC, url LIMIT 1", (sigla,)).fetchone()
            actual = con.execute("SELECT id, ruta, reforma FROM doc WHERE origen='linea' AND sigla=?", (sigla,)).fetchone()
        if not m or actual and actual['ruta'] == m['directa']:
            return
        d = leidas.get(m['url'])
        if not d:
            try:
                d = leer(bajar_pdf(m['directa']), m['titulo'])
            except NoExiste:
                with base.ESCRIBIR, base.abrir(db) as con:
                    con.execute("UPDATE copia SET error='El sitio la retiró' WHERE url=?", (m['url'],))
                continue
            except SinConexion:
                return
        with base.ESCRIBIR, base.abrir(db) as con:
            if actual:
                base._borrar(con, actual['id'])
            base.guardar(con, d, ruta=m['directa'], huella=m['url'], vigente=1, origen='linea', fuente=m['fuente'], subida=m['subida'])
        return


def actualizar(avance=lambda t: None, siglas=None, db=None):
    """Busca y verifica copias de esas leyes, o de todas. Devuelve los sitios que no respondieron."""
    siglas = list(siglas or PALABRAS)
    hallados, mudos = consultar(list(dict.fromkeys(p for s in siglas for p in PALABRAS[s])), avance)
    grupos = {s: c for s, c in candidatas(hallados).items() if s in siglas}
    leidas, hechas, total = {}, 0, sum(len(c) for c in grupos.values())
    with concurrent.futures.ThreadPoolExecutor(5) as grupo:
        tareas = {grupo.submit(_examinar, s, x, db): (s, x) for s, lista in grupos.items() for x in lista}
        for t in concurrent.futures.as_completed(tareas):
            hechas += 1
            avance(f'Verificando copias en línea: {hechas} de {total}')
            if t.result():
                leidas[tareas[t][1]['url']] = t.result()
    for s in siglas:
        _publicar(s, leidas, db)
    with base.ESCRIBIR, base.abrir(db) as con:
        for s in siglas:
            base.ajuste(con, f'linea:{s}', datetime.datetime.now().isoformat(timespec='minutes'))
        if len(siglas) == len(PALABRAS):
            base.ajuste(con, 'linea_todas', datetime.datetime.now().isoformat(timespec='minutes'))
    return mudos


def vieja(clave, horas, db=None):
    """¿Pasaron más de esas horas desde la última consulta?"""
    with base.abrir(db) as con:
        v = base.ajuste(con, clave)
    return not v or datetime.datetime.now() - datetime.datetime.fromisoformat(v) > datetime.timedelta(hours=horas)


# ---------- lo que muestra la ventana ----------

def leyes(db=None):
    """Cada ley que reconoce el programa: su mejor copia en línea frente a la de la carpeta LEYES."""
    sale = []
    with base.abrir(db) as con:
        for sigla, nombre in conocidas.NOMBRE.items():
            d = con.execute("SELECT id, ruta, fuente, subida, reforma, paginas FROM doc WHERE origen='linea' AND sigla=?", (sigla,)).fetchone()
            mia = con.execute("SELECT id, reforma FROM doc WHERE origen='pc' AND sigla=? AND vigente=1 AND repetida=0", (sigla,)).fetchone()
            sale.append({'sigla': sigla, 'nombre': nombre, 'copia': d and {**dict(d), 'control': base.verificar(con, sigla, d['reforma'])}, 'mia': mia and dict(mia),
                         'reformas': base.reformas_de(con, sigla, d['reforma']) if d else [], 'consultada': base.ajuste(con, f'linea:{sigla}'),
                         'leidas': con.execute('SELECT count(*) FROM copia WHERE sigla=?', (sigla,)).fetchone()[0]})
        return {'leyes': sale, 'consultada': base.ajuste(con, 'linea_todas')}


def otras(nombre, db=None):
    """Cualquier otra norma por su nombre: qué copias hay y en qué sitio."""
    palabras = [p for p in re.findall(r'\w+', lector.normal(nombre)) if p not in base._VACIAS][:8]
    if not palabras:
        return {'filas': [], 'mudos': []}
    if len(palabras) == 1 and palabras[0] in ('ley', 'codigo', 'reglamento'):
        raise ValueError('Escriba algo más del nombre, por ejemplo: ley de inteligencia')
    hallados, mudos = consultar([' '.join(palabras)], cuantos=20)
    filas = [x for x in hallados if all(p in nombre_de(x['titulo'] + ' ' + x['url'].rsplit('/', 1)[-1]) for p in palabras)]
    filas.sort(key=lambda x: (x['subida'] or '9998'), reverse=True)
    with base.abrir(db) as con:
        for x in filas:
            d = con.execute("SELECT id FROM doc WHERE origen='linea' AND huella=?", (x['url'],)).fetchone()
            x['doc'] = d and d[0]
    return {'filas': filas[:60], 'mudos': mudos}


def abrir_otra(url, titulo, db=None):
    """Lee una copia elegida por el usuario para verla en la ventana. No la guarda en LEYES."""
    with base.abrir(db) as con:
        ya = con.execute("SELECT id FROM doc WHERE origen='linea' AND huella=?", (url,)).fetchone()
    if ya:
        return ya[0]
    pdf = directa(url)
    d = leer(bajar_pdf(pdf), titulo)
    d['sigla'], d['nombre'] = '', re.sub(r'[_\s]+', ' ', titulo).strip()  # la copia oficial de cada ley conocida la elige _publicar
    with base.ESCRIBIR, base.abrir(db) as con:
        viejo = con.execute('SELECT id FROM doc WHERE ruta=?', (pdf,)).fetchone()
        if viejo:
            return viejo[0]
        return base.guardar(con, d, ruta=pdf, huella=url, vigente=1, origen='linea', fuente=next((f for f, s in SITIOS.items() if _anfitrion(url) == s.split('/')[0].removeprefix('www.')), 'Defensoría Pública'), subida='')
