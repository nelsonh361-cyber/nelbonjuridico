"""Base de búsqueda (SQLite): leyes de la carpeta LEYES y ediciones del Registro Oficial."""
import datetime
import json
import os
import re
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

from . import conocidas
from . import lector

AQUI = Path(__file__).resolve().parents[1]
DATOS = Path(os.environ.get('LEYES_DATOS') or AQUI / 'datos')
LEYES = DATOS / 'sin-carpeta'  # la app en línea no lee PDF de ninguna PC
VERSION = '5'  # subirla obliga a leer de nuevo todos los PDF
ESCRIBIR = threading.RLock()
_LISTAS = set()  # bases ya preparadas en esta sesión
INI, FIN = '\x02', '\x03'  # marcas de lo resaltado; la ventana las convierte

ESQUEMA = '''
CREATE TABLE IF NOT EXISTS ajuste(clave TEXT PRIMARY KEY, valor TEXT);
CREATE TABLE IF NOT EXISTS doc(id INTEGER PRIMARY KEY, ruta TEXT UNIQUE, huella TEXT, nombre TEXT, sigla TEXT, tipo TEXT, vigente INTEGER,
  hasta TEXT, publicacion TEXT, reforma TEXT, reforma_txt TEXT, paginas INTEGER, ocr INTEGER, repetida INTEGER DEFAULT 0, error TEXT);
CREATE TABLE IF NOT EXISTS trozo(id INTEGER PRIMARY KEY, doc INTEGER, orden INTEGER, etiqueta TEXT, num TEXT, epigrafe TEXT, ubicacion TEXT, texto TEXT, pagina INTEGER);
CREATE INDEX IF NOT EXISTS trozo_doc ON trozo(doc, orden);
CREATE VIRTUAL TABLE IF NOT EXISTS indice USING fts5(etiqueta, epigrafe, texto, tokenize="unicode61 remove_diacritics 2");
CREATE TABLE IF NOT EXISTS edicion(id INTEGER PRIMARY KEY, titulo TEXT, numero INTEGER, categoria TEXT, fecha TEXT, enlace TEXT, sumario TEXT,
  pdf TEXT, interesa INTEGER DEFAULT 0, leida INTEGER DEFAULT 0, paginas INTEGER, error TEXT);
CREATE VIRTUAL TABLE IF NOT EXISTS indice_ro USING fts5(titulo, sumario, tokenize="unicode61 remove_diacritics 2");
CREATE TABLE IF NOT EXISTS reforma(id INTEGER PRIMARY KEY, edicion INTEGER, sigla TEXT, articulos TEXT, pagina INTEGER, extracto TEXT, detalle TEXT, UNIQUE(edicion, sigla));
CREATE TABLE IF NOT EXISTS copia(url TEXT PRIMARY KEY, directa TEXT, fuente TEXT, titulo TEXT, subida TEXT, sigla TEXT, reforma TEXT, reforma_txt TEXT,
  paginas INTEGER, error TEXT, leida TEXT);
'''
# Columnas que no tenían las bases anteriores. origen: 'pc' (carpeta LEYES) o 'linea' (copia de un sitio del Estado).
AGREGADAS = [('reforma', 'detalle', 'TEXT'), ('doc', 'origen', "TEXT DEFAULT 'pc'"), ('doc', 'fuente', 'TEXT'), ('doc', 'subida', 'TEXT')]


def _preparar(con):
    con.execute('PRAGMA journal_mode=WAL')
    con.executescript(ESQUEMA)
    for tabla, columna, tipo in AGREGADAS:
        if columna not in [c[1] for c in con.execute(f'PRAGMA table_info({tabla})')]:
            con.execute(f'ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}')


@contextmanager
def abrir(ruta=None):
    ruta = Path(ruta or DATOS / 'leyes.db')
    ruta.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(ruta, timeout=30, uri=True)
    con.row_factory = sqlite3.Row
    try:
        if ruta not in _LISTAS or not con.execute("SELECT 1 FROM sqlite_master WHERE name='copia'").fetchone():
            with ESCRIBIR:  # una sola vez, aunque varios hilos la abran juntos
                _preparar(con)
                _LISTAS.add(ruta)
        yield con
        con.commit()
    finally:
        con.close()


def ajuste(con, clave, valor=None):
    if valor is not None:
        con.execute('INSERT OR REPLACE INTO ajuste VALUES(?,?)', (clave, str(valor)))
        return valor
    f = con.execute('SELECT valor FROM ajuste WHERE clave=?', (clave,)).fetchone()
    return f and f[0]


# ---------- leer la carpeta LEYES ----------

def _borrar(con, doc):
    con.execute('DELETE FROM indice WHERE rowid IN (SELECT id FROM trozo WHERE doc=?)', (doc,))
    con.execute('DELETE FROM trozo WHERE doc=?', (doc,))
    con.execute('DELETE FROM doc WHERE id=?', (doc,))


def guardar(con, d, **campos):
    """Guarda un documento ya leído con sus artículos. Devuelve su número."""
    campos = {**{k: d[k] for k in ('nombre', 'sigla', 'tipo', 'hasta', 'publicacion', 'reforma', 'reforma_txt', 'paginas', 'ocr')}, **campos}
    doc = con.execute(f"INSERT INTO doc({','.join(campos)}) VALUES({','.join('?' * len(campos))})", (*campos.values(),)).lastrowid
    for orden, t in enumerate(d['trozos']):
        n = con.execute('INSERT INTO trozo(doc,orden,etiqueta,num,epigrafe,ubicacion,texto,pagina) VALUES(?,?,?,?,?,?,?,?)',
                        (doc, orden, t['etiqueta'], t['num'], t['epigrafe'], t['ubicacion'], t['texto'], t['pagina'])).lastrowid
        con.execute('INSERT INTO indice(rowid,etiqueta,epigrafe,texto) VALUES(?,?,?,?)', (n, t['etiqueta'], t['epigrafe'], t['texto']))
    return doc


def indexar(avance=lambda texto: None, leyes=None, db=None):
    """Lee solo los PDF nuevos o cambiados. La carpeta de leyes nunca se modifica."""
    leyes = Path(leyes or LEYES)
    if not leyes.is_dir():
        return {'nuevas': [], 'quitadas': [], 'errores': []}
    archivos = {f.relative_to(leyes).as_posix(): f for f in leyes.rglob('*') if f.suffix.lower() == '.pdf'}
    cambios = {'nuevas': [], 'quitadas': [], 'errores': []}
    with ESCRIBIR, abrir(db) as con:
        if ajuste(con, 'version') != VERSION:
            for (d,) in con.execute('SELECT id FROM doc').fetchall():
                _borrar(con, d)
            con.execute('DELETE FROM copia')  # las de internet se vuelven a leer en la próxima consulta
            con.execute("DELETE FROM ajuste WHERE clave LIKE 'linea%'")
            ajuste(con, 'version', VERSION)
        antes = {r['ruta']: r for r in con.execute("SELECT id, ruta, huella FROM doc WHERE origen='pc'")}
        for ruta in antes.keys() - archivos.keys():
            _borrar(con, antes[ruta]['id'])
            cambios['quitadas'].append(ruta)
        pendientes = []
        for ruta, f in sorted(archivos.items()):
            e = f.stat()
            huella = f'{e.st_size}-{e.st_mtime_ns}'
            if ruta not in antes or antes[ruta]['huella'] != huella:
                pendientes.append((ruta, f, huella))
        for i, (ruta, f, huella) in enumerate(pendientes, 1):
            avance(f'Leyendo {i} de {len(pendientes)}: {f.name}')
            con.commit()  # no retener la base mientras se lee un PDF largo
            antigua = 'leyes antiguas' in ruta.lower() or 'vigente hasta' in ruta.lower()
            try:
                d = lector.leer(f, DATOS / 'ocr' / f'{huella}.json')
            except Exception as e:
                if ruta in antes:
                    _borrar(con, antes[ruta]['id'])
                con.execute('INSERT INTO doc(ruta,huella,nombre,sigla,tipo,vigente,error) VALUES(?,?,?,?,?,?,?)',
                            (ruta, '', f.stem, '', 'documento', int(not antigua), str(e) or type(e).__name__))
                cambios['errores'].append(f.name)
                continue
            if ruta in antes:
                _borrar(con, antes[ruta]['id'])
            guardar(con, d, ruta=ruta, huella=huella, vigente=int(not antigua))
            cambios['nuevas'].append(f.name)
            con.commit()
        # De dos copias vigentes de la misma ley se busca en la de última reforma más reciente.
        con.execute("UPDATE doc SET repetida=0 WHERE origen='pc'")
        vistas = set()
        for r in con.execute("SELECT id, sigla FROM doc WHERE origen='pc' AND vigente=1 AND sigla<>'' ORDER BY reforma DESC, publicacion LIKE '%-%', id").fetchall():
            if r['sigla'] in vistas:
                con.execute('UPDATE doc SET repetida=1 WHERE id=?', (r['id'],))
            vistas.add(r['sigla'])
    return cambios


# ---------- buscar ----------

_VACIAS = set('a al ante con de del el en la las lo los o para por que se su sus un una y e u'.split())


def entender(consulta):
    """Separa sigla, número de artículo y palabras: "losncp art. 71" -> ('LOSNCP', '71', [])."""
    frases = re.findall(r'"([^"]+)"', consulta)
    resto = re.sub(r'"[^"]*"?', ' ', consulta)
    sigla = None
    resto = re.sub(r'\b(DE|CARRERA) (308|PN)\b', r'\1\2', resto, flags=re.I)
    num = None
    m = re.search(r'\bart(?:[íi]culos?|s?\.?)\s*(\d+(?:\.\d+)*(?:[-.]?[a-z]\b)?)', resto, re.I)
    if m:
        num, resto = m[1], resto[:m.start()] + ' ' + resto[m.end():]
    palabras = []
    for p in re.findall(r'\d+(?:[.-]\w+)*|\w+', resto):
        limpia = lector.sin_tildes(p).upper()
        if sigla is None and limpia in conocidas.ALIAS and (p.isupper() or limpia in ('LOSNCP', 'RGLOSNCP', 'LOSEP', 'COIP', 'COOTAD', 'COESCOP', 'COGEP', 'ERJAFE', 'LOTTTSV', 'COPLAFIP', 'RLOSNCP', 'DE308', 'LOCGE', 'RGLOCGE', 'LRTI')):
            sigla = conocidas.ALIAS[limpia]
        elif num is None and sigla and re.fullmatch(r'\d+(?:[.-]\w+)*', p):
            num = p
        else:
            palabras.append(p)
    if num is None and len(palabras) == 1 and re.fullmatch(r'\d{1,4}(?:\.\d+)?', palabras[0]) and not frases:
        num = palabras.pop()
    return sigla, num, [p for p in palabras if lector.sin_tildes(p).lower() not in _VACIAS or len(palabras) == 1], frases


def _raiz(p):
    """Permite plural y singular: "vehículos" encuentra "vehículo" y al revés."""
    q = lector.sin_tildes(p).lower()
    for fin in ('es', 's'):
        if q.endswith(fin) and len(q) - len(fin) >= 4:
            q = q[:-len(fin)]
            break
    return f'"{q}"*' if len(q) >= 4 else f'"{q}"'


def _fts(palabras, frases, union):
    return f' {union} '.join([*(_raiz(p) for p in palabras), *(f'"{f}"' for f in frases)])


_CAMPOS = 't.id, t.etiqueta, t.num, t.epigrafe, t.ubicacion, t.pagina, d.id doc, d.sigla, d.nombre, d.vigente, d.hasta, d.reforma, d.origen, d.fuente, d.ruta'


def _marcar(con, filas):
    """Avisa en la lista qué artículos nombra una reforma posterior a la copia."""
    tocados, sale = {}, []
    for f in map(dict, filas):
        if f['vigente'] and f['sigla'] and f['doc'] not in tocados:
            tocados[f['doc']] = {base_num(a) for r in reformas_de(con, f['sigla'], f['reforma']) for a in r['articulos'].split(', ') if a}
        f['aviso'] = bool(f['num']) and base_num(f['num']) in tocados.get(f['doc'], ())
        sale.append(f)
    return sale


def buscar(consulta, doc=None, antiguas=False, limite=60, db=None, origen='pc', ley=None):
    sigla, num, palabras, frases = entender(consulta.strip()[:300])
    sigla = sigla or ley or None
    # 'app': las normas propias y, de las demás leyes, su copia en línea.
    suyo = "(d.origen='propia' OR d.origen='linea' AND d.sigla<>'' AND d.sigla NOT IN (SELECT sigla FROM doc WHERE origen='propia'))" if origen == 'app' else 'd.origen=?'
    donde, args = ['d.error IS NULL', suyo], [] if origen == 'app' else [origen]
    copia = {'linea': 'la copia en línea', 'app': 'el texto'}.get(origen, 'su copia')
    if not antiguas:
        donde.append('d.vigente=1')
    if doc:
        donde.append('d.id=?')
        args.append(int(doc))
    else:
        donde.append('d.repetida=0')
    if sigla:
        donde.append('d.sigla=?')
        args.append(sigla)
    res = {'sigla': sigla, 'num': num, 'aviso': '', 'total': 0, 'filas': []}
    with abrir(db) as con:
        if num and not palabras and not frases:
            filas = con.execute(f"SELECT {_CAMPOS}, substr(t.texto,1,260) trozo FROM trozo t JOIN doc d ON d.id=t.doc WHERE lower(t.num)=lower(?) AND {' AND '.join(donde)} "
                                "ORDER BY d.vigente DESC, d.sigla='', d.sigla, t.orden LIMIT ?", (num, *args, limite)).fetchall()
            if not filas and sigla:
                res['aviso'] = f'El artículo {num} no aparece en {copia} de {sigla}. Puede estar derogado o tener otro número.'
                fila = con.execute(f"SELECT d.reforma FROM doc d WHERE {' AND '.join(donde)}", args).fetchone()
                res['reformas'] = [_del_articulo(x, num) for x in reformas_de(con, sigla, fila and fila[0]) if num.lower() in x['articulos'].split(', ')]
                if res['reformas']:
                    res['aviso'] = f'El artículo {num} no está en {copia} de {sigla}, pero lo nombra una publicación posterior.'
            res['filas'] = _marcar(con, filas)
            res['total'] = len(filas)
            return res
        if num:
            palabras.append(num)
        if not palabras and not frases:
            if sigla:
                fila = con.execute(f"SELECT d.id FROM doc d WHERE {' AND '.join(donde)}", args).fetchone()
                res['doc'] = fila and fila[0]
            return res
        for union in ('AND', 'OR'):
            q = _fts(palabras, frases, union)
            base = f"FROM indice JOIN trozo t ON t.id=indice.rowid JOIN doc d ON d.id=t.doc WHERE indice MATCH ? AND {' AND '.join(donde)}"
            res['total'] = con.execute(f'SELECT count(*) {base}', (q, *args)).fetchone()[0]
            if res['total']:
                # El título del artículo pesa más; la ley codificada va antes que manuales y circulares.
                filas = con.execute(f"SELECT {_CAMPOS}, snippet(indice, 2, ?, ?, '…', 34) trozo {base} "
                                    "ORDER BY d.vigente DESC, bm25(indice, 1, 9, 1) * (CASE WHEN d.tipo='ley' THEN 1.15 ELSE 1 END) LIMIT ?", (INI, FIN, q, *args, limite)).fetchall()
                res['filas'] = _marcar(con, filas)
                if union == 'OR' and len(palabras) + len(frases) > 1:
                    res['aviso'] = 'Ningún artículo tiene todas las palabras. Estos tienen alguna.'
                break
    return res


# ---------- reformas posteriores a la copia ----------

def base_num(n):
    m = re.match(r'\d+', n or '')
    return m[0] if m else ''


def _del_articulo(r, num):
    """Pasaje y página que hablan de ese artículo, si la reforma lo nombra."""
    detalle = json.loads(r.get('detalle') or '{}')
    clave = next((a for a in detalle if a.lower() == num.lower()), None) or next((a for a in detalle if base_num(a) == base_num(num)), None)
    if clave:
        r['pagina'], r['extracto'] = detalle[clave]
    return r


# Avisos del detector que se leyeron en el Registro Oficial y no reforman esa ley: (sigla, id de la edición).
DESCARTADAS = {
    ('COPLAFIP', 314576),  # Decreto del 02/04/2026: cambia el artículo 2 del Decreto Ejecutivo 124 y solo cita el artículo 74 del Código (p. 3)
}


def reformas_de(con, sigla, desde):
    """Ediciones posteriores a la última reforma que ya trae la copia."""
    if not sigla:
        return []
    return [dict(r) for r in con.execute(
        'SELECT r.id, r.articulos, r.pagina, r.extracto, r.detalle, e.id edicion, e.titulo, e.fecha, e.enlace, e.pdf FROM reforma r JOIN edicion e ON e.id=r.edicion '
        'WHERE r.sigla=? AND e.fecha>? ORDER BY e.fecha DESC', (sigla, desde or '9999')) if (sigla, r['edicion']) not in DESCARTADAS]


def verificar(con, sigla, reforma):
    """¿La copia está al día? Dos pruebas: el Registro Oficial y la fecha que declaran las demás copias.

    estado: 'al dia', 'atrasada' o 'sin comprobar'. Nunca dice 'al dia' si falta revisar algo.
    """
    if not sigla or not reforma:
        return {'estado': 'sin comprobar', 'texto': 'La copia no indica hasta qué reforma llega' if sigla else 'El programa no controla las reformas de este documento'}
    faltan = reformas_de(con, sigla, reforma)
    if faltan:
        una = len(faltan) == 1
        return {'estado': 'atrasada', 'texto': ('Hay una publicación posterior que puede reformarla: ' if una else f'Hay {len(faltan)} publicaciones posteriores que pueden reformarla. La última: ')
                + f"{faltan[0]['titulo']}, {_dia(faltan[0]['fecha'])}"}
    otra = con.execute("SELECT max(reforma) FROM (SELECT reforma FROM copia WHERE sigla=? AND error IS NULL UNION ALL SELECT reforma FROM doc WHERE sigla=? AND vigente=1)", (sigla, sigla)).fetchone()[0]
    if otra and otra > reforma:
        return {'estado': 'atrasada', 'texto': f'Existe otra copia con reformas hasta el {_dia(otra)}'}
    desde, hasta, revisado = ajuste(con, 'ro_desde'), con.execute('SELECT max(fecha) FROM edicion').fetchone()[0], ajuste(con, 'ro_revisado')
    if not desde or not hasta or not revisado:
        return {'estado': 'sin comprobar', 'texto': 'Falta revisar el Registro Oficial'}
    if reforma < desde:
        return {'estado': 'sin comprobar', 'texto': f'El Registro Oficial se revisó solo desde el {_dia(desde)}'}
    pendientes = con.execute('SELECT count(*) FROM edicion WHERE leida=0 AND fecha>?', (reforma,)).fetchone()[0]
    if pendientes:
        return {'estado': 'sin comprobar', 'texto': f'Faltan {pendientes} PDF del Registro Oficial por leer'}
    if datetime.datetime.now() - datetime.datetime.fromisoformat(revisado) > datetime.timedelta(hours=36):
        return {'estado': 'sin comprobar', 'texto': f'El Registro Oficial se revisó por última vez el {_dia(revisado)}'}
    iguales = con.execute('SELECT count(DISTINCT fuente) FROM copia WHERE sigla=? AND reforma=? AND error IS NULL', (sigla, reforma)).fetchone()[0]
    return {'estado': 'al dia', 'texto': f'Registro Oficial revisado del {_dia(reforma)} al {_dia(hasta)}' + (f'. Es la fecha más nueva que publican {iguales} instituciones' if iguales > 1 else '')}


def _dia(f):
    return '/'.join(reversed(f[:10].split('-')))


def articulo(id_trozo, db=None):
    with abrir(db) as con:
        f = con.execute(f'SELECT {_CAMPOS}, t.texto, t.orden, d.publicacion, d.reforma_txt, d.tipo, d.subida FROM trozo t JOIN doc d ON d.id=t.doc WHERE t.id=?', (id_trozo,)).fetchone()
        if not f:
            return None
        a = dict(f)
        for clave, orden in (('anterior', a['orden'] - 1), ('siguiente', a['orden'] + 1)):
            v = con.execute('SELECT id, etiqueta, epigrafe FROM trozo WHERE doc=? AND orden=?', (a['doc'], orden)).fetchone()
            a[clave] = dict(v) if v else None
        a['reformas'] = []
        mia = con.execute("SELECT reforma FROM doc WHERE origen='pc' AND sigla<>'' AND sigla=? AND vigente=1 AND repetida=0", (a['sigla'],)).fetchone()
        a['mia'] = mia and mia[0]  # hasta dónde llega el PDF de la carpeta LEYES
        if a['vigente']:
            for r in reformas_de(con, a['sigla'], a['reforma']):
                toca = a['num'] and base_num(a['num']) in {base_num(x) for x in r['articulos'].split(', ')}
                a['reformas'].append({**(_del_articulo(r, a['num']) if toca else r), 'toca': bool(toca)})
            a['control'] = verificar(con, a['sigla'], a['reforma'])
        return a


def leyes(db=None):
    with abrir(db) as con:
        desde = ajuste(con, 'ro_desde') or ''
        pendientes = con.execute('SELECT count(*) FROM edicion WHERE leida=0').fetchone()[0]
        sale = []
        for r in con.execute("SELECT d.*, (SELECT count(*) FROM trozo t WHERE t.doc=d.id AND t.num<>'') articulos FROM doc d WHERE d.origen='pc' ORDER BY vigente DESC, sigla='', sigla, nombre, repetida"):
            d = dict(r)
            d.pop('huella')
            d['reformas'] = reformas_de(con, d['sigla'], d['reforma']) if d['vigente'] and not d['repetida'] else []
            d['control'] = verificar(con, d['sigla'], d['reforma']) if d['vigente'] and not d['repetida'] else None
            d['hueco'] = bool(d['sigla'] and d['reforma'] and desde and d['reforma'] < desde)
            sale.append(d)
        return {'leyes': sale, 'pendientes': pendientes, 'desde': desde}


def indice_de(doc, db=None):
    with abrir(db) as con:
        return [dict(r) for r in con.execute('SELECT id, etiqueta, epigrafe, ubicacion, pagina FROM trozo WHERE doc=? ORDER BY orden', (doc,))]


def ediciones(consulta='', solo_interes=True, limite=80, db=None):
    with abrir(db) as con:
        _, num, palabras, frases = entender(consulta[:300]) if consulta.strip() else (None, None, [], [])
        crudas = [p for p in re.findall(r'\w+', consulta) if lector.sin_tildes(p).lower() not in _VACIAS]
        if crudas:
            base = 'FROM indice_ro JOIN edicion e ON e.id=indice_ro.rowid WHERE indice_ro MATCH ?'
            args = [_fts(crudas if not frases else palabras, frases, 'AND')]
        else:
            base, args = 'FROM edicion e WHERE 1', []
            if solo_interes:
                base += ' AND (e.interesa=1 OR e.id IN (SELECT edicion FROM reforma))'
        total = con.execute(f'SELECT count(*) {base}', args).fetchone()[0]
        filas = [dict(r) for r in con.execute(f'SELECT e.* {base} ORDER BY e.fecha DESC, e.id DESC LIMIT ?', (*args, limite))]
        for f in filas:
            f['reformas'] = [dict(r) for r in con.execute('SELECT sigla, articulos, pagina FROM reforma WHERE edicion=?', (f['id'],))]
        return {'total': total, 'filas': filas, 'desde': ajuste(con, 'ro_desde'), 'hasta': con.execute('SELECT max(fecha) FROM edicion').fetchone()[0], 'revisado': ajuste(con, 'ro_revisado')}
