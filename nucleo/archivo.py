"""Catálogo de todo lo publicado: Registro Oficial (2001 en adelante) y archivo de la Asamblea Nacional (1830 en adelante).

Va aparte de `leyes.db`: solo atiende lo anterior a `registro.DESDE` y completa el enlace al PDF de lo demás.
"""
import concurrent.futures
import contextlib
import datetime
import hashlib
import html
import json
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request

import pymupdf

from . import base
from . import lector
from . import ocr
from . import registro

PRIMERO = 2001
POR_PAGINA = 12
NOMBRES = {'registro oficial': 'Registro Oficial', 'suplemento': 'Suplemento', 'edicion especial': 'Edición Especial', 'edicion constitucional': 'Edición Constitucional', 'edicion juridica': 'Edición Jurídica'}
_TARJETA = re.compile(r"class='card__title_post_imagen'>(.*?)</h4>.*?class='card__title_numero_imagen'>(.*?)</h4>.*?class='txt_fecha_post_imagen'>(.*?)</p>(.*?)<a href='([^']+)'[^>]*data-post-id='(\d+)'", re.S)


@contextlib.contextmanager
def abrir(ruta=None):
    ruta = ruta or base.DATOS / 'archivo.db'
    ruta.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(ruta, timeout=30)
    con.row_factory = sqlite3.Row
    con.executescript('''CREATE TABLE IF NOT EXISTS edicion(id INTEGER PRIMARY KEY, lista TEXT, titulo TEXT, fecha TEXT, paginas INTEGER, pdf TEXT, sumario TEXT, leida INTEGER DEFAULT 0, error TEXT, enviada TEXT, enlace TEXT, intentos INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS edicion_fecha ON edicion(fecha);
        CREATE TABLE IF NOT EXISTS mes(lista TEXT, mes TEXT, cuantas INTEGER, visto TEXT, PRIMARY KEY(lista, mes));
        CREATE TABLE IF NOT EXISTS gasto(dia TEXT PRIMARY KEY, filas INTEGER);''')
    tiene = {r[1] for r in con.execute('PRAGMA table_info(edicion)')}
    for c in ('enlace TEXT', 'intentos INTEGER DEFAULT 0'):
        if c.split()[0] not in tiene:
            con.execute(f'ALTER TABLE edicion ADD COLUMN {c}')
    try:
        with con:
            yield con
    finally:
        con.close()


def leer_tarjetas(texto, lista):
    """Ediciones de una página de la lista mensual."""
    sale = []
    for t, n, f, resto, url, i in _TARJETA.findall(texto):
        limpio = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
        m = re.search(r'(\d{1,2}) (?:de )?(\w+) (?:de(?:l)? )?((?:19|20)\d{2})', limpio(f).lower())
        numero = re.search(r'N\D{0,4}(\d+(?:-\w+)?)', limpio(n).split('-', 1)[-1])
        url = re.sub(r'^http://', 'https://', url)
        if not m or m[2] not in lector.MESES or not url.startswith(registro.PDF_SITIO):
            continue
        p = re.search(r'(\d+)\s*P[ÁA]GINAS', resto)
        sale.append({'id': int(i), 'lista': lista, 'titulo': f"{limpio(t) or NOMBRES[lista]}{f' No. {numero[1]}' if numero else ''}", 'pdf': url,
                     'fecha': f'{m[3]}-{lector.MESES.index(m[2]) + 1:02}-{int(m[1]):02}', 'paginas': int(p[1]) if p else None})
    return sale


def leer_mes(ids, lista, pedir=registro._pedir):
    hallados = {}
    for pagina in range(1, 80):
        r = json.loads(pedir(f'{registro.SITIO}wp-admin/admin-ajax.php', {'action': 'get_term_post_kilur_con_imagen', 'year_id': ids[0], 'mes_id': ids[1], 'id_carpeta': ids[2], 'name_folder': ids[3], 'page': pagina}))
        texto = r.get('data') or ''
        nuevas = [e for e in leer_tarjetas(texto, lista) if e['id'] not in hallados]
        hallados |= {e['id']: e for e in nuevas}
        if not nuevas or texto.count('data-post-id') < POR_PAGINA:
            break
    return list(hallados.values())


def catalogar(avance, seguir=lambda: True, ruta=None):
    """Lee las listas mensuales, de hoy hacia atrás. Los dos últimos meses se releen siempre: siguen creciendo."""
    enlaces, hoy = registro.Enlaces(), datetime.date.today()
    meses = [f'{a}-{m:02}' for a in range(hoy.year, PRIMERO - 1, -1) for m in range(12, 0, -1) if (a, m) <= (hoy.year, hoy.month)]
    with abrir(ruta) as con:
        vistos = {(r['lista'], r['mes']) for r in con.execute('SELECT lista, mes FROM mes WHERE visto>=?', (hoy.isoformat(),))} | {(r['lista'], r['mes']) for r in con.execute('SELECT lista, mes FROM mes') if r['mes'] not in meses[:2]}
    for mes in meses:
        for lista in registro.LISTAS:
            if (lista, mes) in vistos:
                continue
            if not seguir():
                return False
            ids = enlaces._arbol(lista).get(mes)
            filas = leer_mes(ids, lista) if ids else []
            avance(f'{mes} {lista}: {len(filas)}')
            with abrir(ruta) as con:
                for e in filas:
                    con.execute('''INSERT INTO edicion(id,lista,titulo,fecha,paginas,pdf) VALUES(:id,:lista,:titulo,:fecha,:paginas,:pdf)
                        ON CONFLICT(id) DO UPDATE SET titulo=excluded.titulo, fecha=excluded.fecha, paginas=excluded.paginas, pdf=excluded.pdf''', e)
                con.execute('INSERT OR REPLACE INTO mes VALUES(?,?,?,?)', (lista, mes, len(filas), hoy.isoformat()))
    return True


# ---------- archivo de la Asamblea Nacional ----------

ASAMBLEA = 'https://archivo.asambleanacional.gob.ec'
# Las leyes sueltas empiezan en 1979; de antes solo hay actas de los congresos y asambleas.
SERIES = {
    'ley': {'names': 58679}, 'resolucion': {'names': 410}, 'decreto': {'names': 'Auténticos Decreto'},
    **{f'acta {a}': {'onlyMedia': 1, 'startDate': f'{a}-01-01', 'endDate': f'{b}-12-31', 'rangeType': 'inclusive'} for a, b in ((1830, 1860), (1861, 1884), (1885, 1898), (1899, 1925), (1926, 1950), (1951, 1978))},
}
_LETRAS = {'ley': 'Ley', 'resolucion': 'Resolución', 'decreto': 'Decreto', 'acta': 'Acta'}


def _asamblea(datos):
    url = f'{ASAMBLEA}/index.php/informationobject/browse?' + urllib.parse.urlencode({'topLod': 0, 'sort': 'identifier', **datos})
    for intento in (1, 2, 3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=90) as r:
                texto = r.read(20_000_000).decode('utf8', 'replace')
            time.sleep(registro.PAUSA)
            return texto
        except OSError as e:
            if intento == 3:
                raise registro.SinConexion('El archivo de la Asamblea no respondió') from e
            time.sleep(5 * intento)


def _fecha(t):
    """Las leyes vienen como mes/día/año; las actas, como año-mes-día."""
    m = re.search(r'\b(1[89]\d\d|20\d\d)-(\d\d)-?(\d\d)\b', t)
    if m:
        a, mes, dia = int(m[1]), int(m[2]), int(m[3])
    else:
        m = re.search(r'\b(\d\d)/(\d\d)/(1[89]\d\d|20\d\d)\b', t)
        if not m:
            return None
        mes, dia, a = int(m[1]), int(m[2]), int(m[3])
        if mes > 12:
            mes, dia = dia, mes
    try:
        return datetime.date(a, mes, dia).isoformat()
    except ValueError:
        return None


def leer_asamblea(texto, lista):
    """Documentos de una página de resultados. Una ley sin PDF queda como referencia: su título, su fecha y su ficha."""
    sale = []
    for a in re.findall(r'<article.*?</article>', texto, re.S):
        limpio = lambda x: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()
        ficha, foto = re.search(r'href="/index\.php/([\w-]+)"', a), re.search(r'src="(/uploads/r/[\w./-]+)_142\.jpg"', a)
        titulo, ref, p = re.search(r'title="([^"]*)"', a), re.search(r'text-primary">([^<]*)<', a), re.search(r'<p>(.*?)</p>', a, re.S)
        fecha = _fecha(' '.join(re.findall(r'text-muted">\s*([^<]{6,40}?)\s*<', a)))
        if not ficha or not titulo or not fecha or not foto and lista == 'acta':
            continue
        nombre, clave = limpio(titulo[1]), limpio(ref[1]) if ref else ''
        if lista == 'acta' and ('ACUERDO' in nombre.upper() or fecha > '1978-12-31'):
            continue
        sale.append({'id': 10 ** 10 + int(hashlib.sha256(ficha[1].encode()).hexdigest()[:9], 16), 'lista': lista, 'fecha': fecha, 'paginas': None,
                     'titulo': (nombre.capitalize() if lista == 'acta' else f'{_LETRAS[lista]} {clave}').strip(), 'sumario': limpio(p[1]) if p else '',
                     'pdf': f'{ASAMBLEA}{foto[1]}.pdf' if foto else None, 'enlace': f'{ASAMBLEA}/index.php/{ficha[1]}'})
    return sale


def catalogar_asamblea(avance, seguir=lambda: True, ruta=None, pedir=_asamblea):
    """Una sola vez por serie: es un archivo histórico que ya no cambia."""
    for serie, datos in SERIES.items():
        with abrir(ruta) as con:
            if con.execute("SELECT 1 FROM mes WHERE lista='asamblea' AND mes=?", (serie,)).fetchone():
                continue
        datos, lista, vistas = dict(datos), serie.split()[0], {}
        if isinstance(datos.get('names'), str):
            m = next((u for u, x in re.findall(r'<a [^>]*href="([^"]*names=\d+[^"]*)"[^>]*>(.*?)</a>', pedir({'onlyMedia': 1, 'startDate': '1830-01-01', 'endDate': '2000-12-31'}), re.S) if datos['names'] in html.unescape(x)), None)
            if not m:
                raise ValueError(f'El archivo de la Asamblea no muestra la serie {serie}')
            datos['names'] = int(re.search(r'names=(\d+)', m)[1])
        for pagina in range(1, 101):
            if not seguir():
                return False
            texto = pedir({**datos, 'page': pagina})
            vistas |= {e['id']: e for e in leer_asamblea(texto, lista)}
            avance(f'Asamblea, {serie}, página {pagina}: {len(vistas)}')
            if texto.count('<article') < 100:
                break
        with abrir(ruta) as con:
            for e in vistas.values():
                con.execute('INSERT OR IGNORE INTO edicion(id,lista,titulo,fecha,paginas,pdf,sumario,enlace,leida) VALUES(:id,:lista,:titulo,:fecha,:paginas,:pdf,:sumario,:enlace,1)', e)
            con.execute("INSERT OR REPLACE INTO mes VALUES('asamblea',?,?,?)", (serie, len(vistas), datetime.date.today().isoformat()))
    return True


# ---------- sumarios antiguos ----------

_GUIA = re.compile(r'(?:[.…·]\s*){3,}\s*\d{0,4}')
_CUERPO = re.compile(r'^(?:considerando|resuelve|visto|vistos|antecedentes|exposici[oó]n de motivos)\s*:?\s*$|^(?:el (?:ilustre )?concejo |la asamblea nacional$|que,? |art(?:[íi]culo|\.) ?1\b)', re.I)
_CABEZA = re.compile(r'registro\s+oficial\s+(?:n|--|–|-)|n[º°]\s*\d+\s*(?:-|–|--)+\s*registro|^\s*p[áa]gs?\.?\s*$|^(?:lunes|martes|mi[ée]rcoles|jueves|viernes|s[áa]bado|domingo),? \d', re.I)


def sumario_de(textos, tope=8000):
    """El índice de contenido que trae la edición en sus primeras páginas."""
    lineas = []
    for n, hoja in enumerate(textos[:12]):
        partes = [re.sub(r'\s+', ' ', x).strip() for x in hoja.split('\n')]
        partes = [x for x in partes if x]
        if n == 0:
            inicio = next((i for i, x in enumerate(partes) if re.match(r'(?:sumario|contenido)\b', x, re.I)), None)
            partes = partes[inicio + 1:] if inicio is not None else [x for x in partes if not re.match(r'(?:a[ñn]o\s+[ivx]+|quito|direcci[óo]n|distribuci|sucursal|suscripci|[\d.]+ ejemplares|administraci[óo]n del|presidente\s+constitucional|dr\.|ing\.|director|valor us)', x, re.I)]
        elif not any(re.match(r'p[áa]gs?\.?$', x, re.I) for x in partes[:12]) and len(_GUIA.findall(hoja)) < 2:
            break
        partes = [x for x in partes if not _CABEZA.search(x)]
        fin = next((i for i, x in enumerate(partes) if _CUERPO.search(x)), None)
        lineas += partes[:fin]
        if fin is not None:
            break
    sale, corte, tras_guia = [], True, False
    for x in lineas:
        if tras_guia and re.fullmatch(r'\d{1,4}', x):
            tras_guia = False
            sale[-1] += f' (pág. {x})'
            continue  # número de página; los demás números sueltos son de un acuerdo o resolución
        titulo = x.isupper() and len(x) > 5
        cierra = bool(_GUIA.search(x))
        hoja = re.search(r'\d{1,4}\s*$', _GUIA.search(x)[0]) if cierra else None
        x = re.sub(r'^[-–•\s]+', '', _GUIA.sub('', x)).rstrip()
        if not x and not cierra:  # una viñeta suelta empieza otro título
            corte = True
            continue
        if x:
            if sale and not corte and sale[-1].endswith('-') and x[0].islower():
                sale[-1] = sale[-1][:-1] + x
            elif sale and not corte and not (titulo and not sale[-1].isupper()):
                sale[-1] += ' ' + x
            else:
                sale.append(x)
        if hoja and sale:
            sale[-1] += f' (pág. {hoja[0].strip()})'
        corte, tras_guia = cierra or x.endswith(':'), cierra and not hoja
    return re.sub(r'[\x00-\x08\x0b-\x1f]', '', '\n'.join(sale))[:tope].strip()


def leer_pdf(ruta, cache):
    """Texto de todas las páginas. De las escaneadas solo se transcriben las primeras: ahí está el sumario."""
    with pymupdf.open(ruta) as doc:
        if doc.needs_pass:
            raise RuntimeError('El PDF tiene contraseña')
        textos = [p.get_text().translate(lector.LIGADURAS) for p in doc]
    escaneadas = [n for n, t in enumerate(textos[:3]) if len(t.strip()) < 260]
    if escaneadas and sum(len(t) for t in textos[:2]) < 700:
        for n, t in ocr.leer_paginas(ruta, escaneadas, cache).items():
            if len(t) > len(textos[n]):
                textos[n] = t
    return textos


def leer_antiguas(avance, seguir=lambda: True, ruta=None, limite=None):
    """Lee los sumarios que faltan, de hoy hacia atrás. El texto queda en esta PC; el PDF no se guarda."""
    with abrir(ruta) as con:
        faltan = [dict(r) for r in con.execute('SELECT * FROM edicion WHERE leida=0 AND fecha<? AND intentos<3 ORDER BY fecha DESC, id DESC LIMIT ?', (registro.DESDE, limite or -1))]
    hechas, corte = 0, []

    def leer(e):
        if corte or not seguir():
            return None
        temporal = base.DATOS / 'ocr' / f"tmp-{e['id']}.pdf"
        temporal.parent.mkdir(parents=True, exist_ok=True)
        try:
            cuerpo = registro._pedir(e['pdf'], espera=240)
            if not cuerpo.startswith(b'%PDF'):
                raise ValueError('El sitio no entregó un PDF')
            temporal.write_bytes(cuerpo)
            with lector.UNO:  # PyMuPDF no admite varios hilos a la vez
                textos = leer_pdf(temporal, None)
            registro._guardar_texto(e['id'], textos)
            return e, sumario_de(textos), None
        except registro.SinConexion as x:
            corte.append(x)
            return None
        except Exception as x:
            return e, '', str(x) or type(x).__name__
        finally:
            temporal.unlink(missing_ok=True)

    # Tres descargas a la vez: el sitio responde lento, no la PC.
    with concurrent.futures.ThreadPoolExecutor(3) as grupo:
        for r in grupo.map(leer, faltan):
            if r is None:
                continue
            e, sumario, error = r
            with abrir(ruta) as con:
                con.execute('UPDATE edicion SET sumario=?, leida=?, error=?, intentos=intentos+1 WHERE id=?', (sumario or None, 0 if error else 1, error, e['id']))
            hechas += 1
            avance(f"{e['fecha']} {e['titulo']}: {error or f'{len(sumario)} letras'}")
    if corte:
        raise corte[0]
    return hechas


# ---------- lo que se envía a la app ----------

TIPO = {'registro oficial': 'registro', 'edicion especial': 'especial', 'edicion constitucional': 'constitucional', 'edicion juridica': 'juridica'}
# Qué clase de normas trae cada edición, según su sumario.
_CLASES = {
    'ley': re.compile(r'(?m)^(?:[\d-]+ )?(?:LEY|C[ÓO]DIGO|CODIFICACI[ÓO]N|CONSTITUCI[ÓO]N)\b(?! DE [ÉE]TICA| DE LA ORDENANZA)|\bLEY(?:ES)?:|(?:FUNCI[ÓO]N LEGISLATIVA|ASAMBLEA (?:NACIONAL|CONSTITUYENTE)|CONGRESO NACIONAL)\b[\s\S]{0,200}?\b(?:LEY|Ley|C[ÓO]DIGO|C[óo]digo|Mandato|MANDATO)\b'),
    'decreto': re.compile(r'\bDECRETOS?\b'), 'acuerdo': re.compile(r'\bACUERDOS?\b'), 'resolucion': re.compile(r'\bRESOLUCI(?:[ÓO]N|ONES)\b'),
    'ordenanza': re.compile(r'(?i)\bordenanzas?\b'), 'sentencia': re.compile(r'\bSENTENCIAS?\b|CORTE CONSTITUCIONAL'),
}


def clases_de(sumario, lista=''):
    if lista in ('ley', 'decreto', 'resolucion', 'acta'):
        return [lista]
    return [k for k, p in _CLASES.items() if p.search(sumario or '')]


CUPO, CUPO_NOVEDADES = 65_000, 80_000  # filas al día; el plan gratis da 100.000 para toda la cuenta, donde también está el bot


def tipo_de(categoria):
    c = lector.normal(categoria or '')
    return next((v for k, v in {'suplemento': 'suplemento', 'especial': 'especial', 'constitucional': 'constitucional', 'juridica': 'juridica'}.items() if k in c), 'registro')


def pdfs(ruta=None):
    with abrir(ruta) as con:
        return dict(con.execute('SELECT id, pdf FROM edicion WHERE fecha>=?', (registro.DESDE,)).fetchall())


def gastado(filas=0, ruta=None):
    """Suma lo escrito hoy (día de Cloudflare, en UTC) y devuelve el total."""
    dia = datetime.datetime.now(datetime.UTC).date().isoformat()
    with abrir(ruta) as con:
        con.execute('INSERT INTO gasto VALUES(?,?) ON CONFLICT(dia) DO UPDATE SET filas=filas+excluded.filas', (dia, filas))
        return con.execute('SELECT filas FROM gasto WHERE dia=?', (dia,)).fetchone()[0]


def enviar(app, ajeno, ruta=None, lote=400, cupo=CUPO):
    """Envía lo anterior a `registro.DESDE` que cambió. Primero lo que ya tiene sumario. Se detiene al llegar al cupo del día."""
    with abrir(ruta) as con:
        filas = [dict(r) for r in con.execute("SELECT * FROM edicion WHERE fecha<? ORDER BY coalesce(sumario, '')='', fecha DESC, id DESC", (registro.DESDE,))]
    faltan, esperan = [], 0
    for f in filas:
        e = {'id': f['id'], 'titulo': f['titulo'], 'fecha': f['fecha'], 'sumario': f['sumario'] or '', 'enlace': f['enlace'], 'pdf': f['pdf'], 'tipo': TIPO.get(f['lista'], f['lista']), 'clases': clases_de(f['sumario'], f['lista']), 'leyes': [], 'interesa': False}
        if ajeno(e):
            e['sumario'] = 'Vea el sumario en el PDF oficial.'
        e['huella'] = hashlib.sha256(json.dumps(e, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
        if e['huella'] == f['enviada']:
            continue
        # Sin sumario solo se hallaría por número: se espera a leerlo, para no gastar dos veces el cupo del día.
        if f['sumario'] is None and f['lista'] in registro.LISTAS and f['leida'] == 0 and f['intentos'] < 3:
            esperan += 0 if f['enviada'] else 1
        else:
            faltan.append(e)
    enviadas = 0
    while enviadas < len(faltan) and gastado(ruta=ruta) < cupo:
        parte = faltan[enviadas:enviadas + lote]
        r = app.pedir({'accion': 'ediciones', 'filas': parte, 'pendientes': esperan + len(faltan) - enviadas - len(parte)})
        gastado(r.get('escritas', 0), ruta)
        with abrir(ruta) as con:
            con.executemany('UPDATE edicion SET enviada=? WHERE id=?', [(e['huella'], e['id']) for e in parte])
        enviadas += len(parte)
    return enviadas, len(faltan) - enviadas
