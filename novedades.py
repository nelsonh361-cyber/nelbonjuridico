"""Revisa el Registro Oficial en esta PC y envía las novedades a la app en Cloudflare.

    python novedades.py                      revisa (si pasó hora y media) y envía lo que cambió
    python novedades.py enviar               solo envía
    python novedades.py archivo [MINUTOS]    amplía el archivo histórico: catálogo, sumarios antiguos y envío
    python novedades.py crear-admin CORREO   muestra el enlace para crear la cuenta de administrador
    python novedades.py sembrar RUTA/leyes.db   primera vez: aprovecha lo que ya leyó el Buscador de escritorio

Solo salen de la PC las normas de `normas/` y datos del Registro Oficial. La dirección de la app está en
`nube/direccion.txt` y su clave en `nube/clave_carga.txt`.
"""
import contextlib
import datetime
import functools
import hashlib
import json
import logging
import logging.handlers
import re
import shutil
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import consolidar
from nucleo import archivo, base, conocidas, enlinea, registro

AQUI = Path(__file__).resolve().parent
NUBE = AQUI / 'nube'
HORAS_RO, HORAS_COPIAS = 1.5, 24  # la tarea corre cada 2 horas; el margen evita saltarse una vuelta
CON_COPIA = ['RGLOSNCP', 'NCI']  # solo para comparar la fecha de reforma con la que declaran otras instituciones
LOTE = 500
CUPO_DEROGADAS = 70_000  # con más filas escritas en el día, los textos derogados esperan al siguiente
AJENO = re.compile(r'\blexis(?!\w)|fiel ?web|fiel ?magister|ediciones ?legales|dominiumdata', re.I)
log = logging.getLogger('leyes')


def en_pausa():
    """Con el archivo nube/EN_PAUSA, la PC sigue leyendo el Registro Oficial pero no sube nada."""
    return (NUBE / 'EN_PAUSA').exists()


def leer_normas():
    return {d['sigla']: d for d in (json.loads(f.read_text('utf8')) for f in sorted((AQUI / 'normas').glob('*.json')))}


def ajeno(dato):
    """¿Nombra o enlaza una plataforma jurídica?"""
    return bool(AJENO.search(json.dumps(dato, ensure_ascii=False)))


def _huella(dato):
    return hashlib.sha256(json.dumps(dato, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:32]


# ---------- revisar ----------

def revisar(forzar=False):
    """Actualiza la base de esta PC. Devuelve los problemas; lo ya guardado nunca se pierde."""
    fallas = []
    for clave, horas, hacer in [('ro_revisado', HORAS_RO, registro.actualizar), (f'linea:{CON_COPIA[0]}', HORAS_COPIAS, lambda: enlinea.actualizar(siglas=CON_COPIA))]:
        try:
            if forzar or enlinea.vieja(clave, horas):
                hacer()
        except Exception as e:  # sin conexión o sitio con cambios: no detiene lo demás
            log.warning('%s: %s', clave, e)
            fallas.append(f'{clave}: {e}')
    return fallas


# ---------- lo que se envía ----------

def _hasta_hoy(a, dia):
    """El artículo sin lo ya publicado que empieza a regir después; de eso queda un aviso. Al llegar el día, cambia la huella y se vuelve a enviar."""
    rigen = [v for v in a['versiones'] if v['desde'] <= dia]
    if not rigen or len(rigen) == len(a['versiones']):
        return a
    v = a['versiones'][len(rigen)]
    nota = {'texto': f"Desde el {base._dia(v['desde'])} este artículo dirá otra cosa: {v['fuente']['nombre']}.", 'desde': v['desde'], **{k: v['fuente'][k] for k in ('nombre', 'url', 'pagina')}}
    return {**a, 'versiones': rigen, 'derogado': bool(rigen[-1].get('sin')), 'nota': a.get('nota') or nota}


def partes_de(norma, dia=None):
    """Artículos listos para la app. La versión vigente va aparte; las demás, con su texto."""
    sale, dia = [], dia or datetime.date.today().isoformat()
    for a in (_hasta_hoy(x, dia) for x in norma['articulos']):
        versiones = [{'desde': v['desde'], **{k: v[k] for k in ('publicado', 'sin') if v.get(k)}, **({'epigrafe': consolidar._titulo(v['texto'])} if a['num'] and a['num'][0].isdigit() and len(a['versiones']) > 1 else {}), **{k: v['fuente'][k] for k in ('nombre', 'url', 'pagina')}, **({'texto': v['texto']} if n else {})} for n, v in enumerate(reversed(a['versiones']))]
        sale.append({**{k: a[k] for k in ('num', 'etiqueta', 'epigrafe', 'ubicacion', 'derogado')}, 'texto': a['versiones'][-1]['texto'], 'versiones': versiones, 'nota': a.get('nota')})
    if ajeno(sale):
        raise ValueError(f"{norma['sigla']}: el texto menciona una plataforma jurídica. Revíselo antes de enviarlo.")
    return sale


def _reformas(con, sigla, desde):
    sale = []
    for r in base.reformas_de(con, sigla, desde):
        detalle = {a: [p, x[:400]] for a, (p, x) in json.loads(r['detalle'] or '{}').items()}
        x = {**{k: r[k] for k in ('titulo', 'fecha', 'articulos', 'pagina', 'pdf', 'enlace')}, 'extracto': (r['extracto'] or '')[:400], 'detalle': detalle}
        if ajeno(x):  # el aviso se conserva; el pasaje se lee en el PDF oficial
            x.update(extracto='Vea el texto en el Registro Oficial.', detalle={}, **{k: None for k in ('pdf', 'enlace') if ajeno(x[k])})
        sale.append(x)
    return sale


@functools.cache
def _vigencia():
    """Cuándo rigió cada constitución de 1830 a hoy y sus reformas (lo escribe exportar_vigencia.py)."""
    return json.loads((AQUI / 'fuentes' / 'vigencia-cre.json').read_text('utf8'))


def _vispera(dia):
    return (datetime.date.fromisoformat(dia) - datetime.timedelta(1)).isoformat()


def _estado_historico(sigla, norma):
    """Una constitución anterior: pudo regir varias veces, y no todas sus reformas se hallaron en línea."""
    v, veces = _vigencia(), []
    for t in v['tramos']:
        if t['sigla'] == sigla:
            if veces and veces[-1][1] == t['desde']:
                veces[-1][1] = t['hasta']
            else:
                veces.append([t['desde'], t['hasta']])
    detalle = 'Rigió ' + '; '.join(f'del {base._dia(a)} al {base._dia(_vispera(b))}' for a, b in veces)
    reformas = [{'titulo': r['que'], 'fecha': r['fecha'], 'articulos': '', 'pagina': None, 'pdf': None, 'enlace': r['url'], 'detalle': {},
                 'extracto': '' if r['aplicada'] else 'El texto que se muestra no incluye ningún cambio por esto.'} for r in v['reformas'][sigla]]
    return {'estado': 'Derogada', 'detalle': detalle + ('' if norma['estado'] == 'aprobada' else '. Texto sin revisar por una persona'), 'reforma': norma['ultima_reforma'], 'reformas': reformas}


def estado(con, sigla, norma):
    """Estado de una ley según lo revisado en esta PC."""
    if not norma:
        desde = base.ajuste(con, 'ro_desde')
        return {'estado': 'Solo avisos', 'detalle': f"Texto en preparación. Se muestra lo que publicó el Registro Oficial desde el {base._dia(desde)}" if desde else 'Texto en preparación', 'reforma': None,
                'reformas': _reformas(con, sigla, '1900-01-01')}
    if sigla in _vigencia()['reformas']:
        return _estado_historico(sigla, norma)
    if norma.get('rigio'):
        r = norma['rigio']
        ultimo = (datetime.date.fromisoformat(r['hasta']) - datetime.timedelta(1)).isoformat()
        return {'estado': 'Derogada', 'detalle': f"Rigió del {base._dia(r['desde'])} al {base._dia(ultimo)}. La reemplazó {r['por']}" + ('' if norma['estado'] == 'aprobada' else '. Texto sin revisar por una persona'),
                'reforma': norma['ultima_reforma'], 'reformas': []}
    v = base.verificar(con, sigla, norma['ultima_reforma'])
    aprobada, desde = norma['estado'] == 'aprobada', base.ajuste(con, 'ro_desde')
    if v['estado'] == 'sin comprobar' and desde and norma['ultima_reforma'] < desde <= norma.get('cotejada', ''):
        w = base.verificar(con, sigla, desde)  # lo publicado desde que la PC revisa el Registro Oficial
        v = {**w, 'texto': f"{w['texto']}. Lo anterior se cotejó con otra copia, del {base._dia(norma['cotejada'])}"}
    e = 'Posible reforma, en revisión' if v['estado'] == 'atrasada' else ('Vigente' if aprobada else 'Sin reformas detectadas') if v['estado'] == 'al dia' else 'Sin verificar'
    return {'estado': e, 'detalle': v['texto'] + ('' if aprobada else '. Texto sin revisar por una persona'), 'reforma': norma['ultima_reforma'], 'reformas': _reformas(con, sigla, norma['ultima_reforma'])}


def _derogada(norma):
    return bool(norma.get('rigio')) or norma.get('sigla') in _vigencia()['reformas']


def familias(normas):
    """{sigla: [{sigla, desde, hasta}]}: la norma vigente y las que reemplazó, en orden, para saber cuál regía en una fecha."""
    sale = {}
    for sigla, n in normas.items():
        if n.get('rigio') and n['rigio']['sigue'] in normas:
            sale.setdefault(sigla.rsplit('-', 1)[0], []).append({'sigla': sigla, 'desde': n['rigio']['desde'], 'hasta': n['rigio']['hasta']})
    for actual, antes in sale.items():
        antes.sort(key=lambda x: x['desde'])
        antes.append({'sigla': actual, 'desde': antes[-1]['hasta'], 'hasta': None})
    tramos = _vigencia()['tramos']
    if all(t['sigla'] is None or t['sigla'] in normas for t in tramos):
        sale['CRE'] = tramos
    return sale


def leyes_de(normas):
    sale = []
    with base.abrir() as con:
        anteriores = {s: n['nombre'] for s, n in normas.items() if _derogada(n)}
        for sigla, nombre in {**conocidas.NOMBRE, **anteriores}.items():
            n = normas.get(sigla)
            sale.append({'sigla': sigla, 'nombre': n['nombre'] if n else nombre, 'huella': _huella(partes_de(n)) if n else None, 'aprobada': bool(n and n['estado'] == 'aprobada'), 'revisado_el': n and n['revisado_el'],
                         'fuentes': [{k: f[k] for k in ('fecha', 'nombre', 'url')} for f in n['fuentes']] if n else [], **estado(con, sigla, n)})
        ajustes = {'revisado': base.ajuste(con, 'ro_revisado'), 'desde': base.ajuste(con, 'ro_desde'), 'hasta': con.execute('SELECT max(fecha) FROM edicion').fetchone()[0]}
    if ajustes['revisado']:
        ajustes['revisado'] = datetime.datetime.fromisoformat(ajustes['revisado']).astimezone(datetime.timezone.utc).isoformat(timespec='seconds')
    sale.sort(key=lambda x: (x['huella'] is None, x['sigla']))
    return {'leyes': sale, 'alias': {**conocidas.ALIAS, **{s.upper(): s for s in anteriores}}, 'familias': familias(normas), 'cotejadas': {s: n['cotejada'] for s, n in normas.items() if n.get('cotejada')}, **ajustes}


def ediciones():
    with base.abrir() as con:
        leyes = {}
        for e, s in con.execute('SELECT edicion, sigla FROM reforma ORDER BY sigla'):
            leyes.setdefault(e, []).append(s)
        pdfs = archivo.pdfs()
        filas = [{**{k: r[k] for k in ('id', 'titulo', 'fecha', 'sumario', 'enlace')}, 'pdf': r['pdf'] or pdfs.get(r['id']), 'tipo': archivo.tipo_de(r['categoria']), 'clases': archivo.clases_de(r['sumario']), 'interesa': bool(r['interesa']), 'leyes': leyes.get(r['id'], [])} for r in con.execute('SELECT * FROM edicion ORDER BY id')]
    for f in filas:
        if ajeno(f):
            f.update(sumario='Vea el sumario en el Registro Oficial.', **{k: None for k in ('pdf', 'enlace') if ajeno(f[k])})
    return [{**f, 'huella': _huella(f)[:12]} for f in filas]


# ---------- hablar con la app ----------

class _SinDesvios(urllib.request.HTTPRedirectHandler):
    """La clave solo viaja a la dirección configurada."""

    def redirect_request(self, *args):
        return None


class App:
    def __init__(self, direccion=None, clave=None):
        self.direccion = (direccion or (NUBE / 'direccion.txt').read_text('utf8')).strip().rstrip('/')
        self.clave = (clave or (NUBE / 'clave_carga.txt').read_text('utf8')).strip()
        if not self.direccion.startswith('https://') and not re.match(r'http://(?:localhost|127\.0\.0\.1)(?::\d+)?$', self.direccion):
            raise ValueError('La dirección de la app debe empezar con https://')

    def pedir(self, dato=None):
        cuerpo = None if dato is None else json.dumps(dato, ensure_ascii=False).encode()
        r = urllib.request.Request(self.direccion + '/api/carga', data=cuerpo, headers={'Authorization': f'Bearer {self.clave}', 'Content-Type': 'application/json', 'User-Agent': 'LeyesEnLinea-PC'})
        try:
            with urllib.request.build_opener(_SinDesvios).open(r, timeout=120) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            try:
                motivo = json.loads(e.read()).get('error')
            except ValueError:
                motivo = ''
            raise RuntimeError(f'La app respondió {e.code}: {motivo or e.reason}') from e
        except OSError as e:
            raise RuntimeError(f'No se pudo hablar con la app: {e}') from e


def enviar(app):
    """Envía solo lo que cambió. Los estados van al final: sin ellos, la app no muestra completo un texto nuevo."""
    normas, tiene = leer_normas(), app.pedir()
    datos = leyes_de(normas)
    if not datos['revisado']:
        raise RuntimeError('Todavía no se ha revisado el Registro Oficial en esta PC.')
    r = {'normas': [], 'ediciones': 0}
    for ley in datos['leyes']:
        if ley['huella'] and tiene['leyes'].get(ley['sigla']) != ley['huella']:
            if _derogada(normas[ley['sigla']]) and archivo.gastado() >= CUPO_DEROGADAS:  # una reforma vigente no espera; un texto derogado, sí
                ley['huella'] = tiene['leyes'].get(ley['sigla'])
                continue
            archivo.gastado(app.pedir({'accion': 'norma', 'sigla': ley['sigla'], 'huella': ley['huella'], 'partes': partes_de(normas[ley['sigla']])}).get('escritas', 0))
            r['normas'].append(ley['sigla'])
    datos['leyes'] = [x for x in datos['leyes'] if x['huella'] or not _derogada(normas.get(x['sigla'], {}))]
    estan = {x['sigla'] for x in datos['leyes']}
    datos['familias'] = familias({s: n for s, n in normas.items() if s in estan})
    faltan = [e for e in ediciones() if tiene['ediciones'].get(str(e['id'])) != e['huella']]
    for i in range(0, len(faltan), LOTE):
        if archivo.gastado() >= archivo.CUPO_NOVEDADES:  # sigue cuando se renueve el cupo, a las 19h00 de Ecuador
            log.info('Cupo del día completo: quedan %s ediciones por enviar', len(faltan) - i)
            faltan = faltan[:i]
            break
        archivo.gastado(app.pedir({'accion': 'ediciones', 'filas': faltan[i:i + LOTE]}).get('escritas', 0))
    r['ediciones'] = len(faltan)
    app.pedir({'accion': 'estados', **datos})
    return r


@contextlib.contextmanager
def turno(nombre='novedades'):
    """Una sola revisión a la vez en esta PC. Si el programa se corta, Windows suelta el candado solo."""
    import msvcrt  # solo existe en Windows, y solo hace falta para revisar
    base.DATOS.mkdir(parents=True, exist_ok=True)
    with open(base.DATOS / f'{nombre}.lock', 'a+') as f:
        f.seek(0)
        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as e:
            raise RuntimeError('Ya hay otra revisión en marcha en esta PC.') from e
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


# ---------- primera vez ----------

def sembrar(origen):
    """Copia sumarios y reformas del Registro Oficial ya leídos. Nada de la carpeta LEYES ni de otras copias."""
    with base.ESCRIBIR, base.abrir() as con:
        if con.execute('SELECT 1 FROM edicion').fetchone():
            raise SystemExit('Esta PC ya tiene datos: no se cambia nada.')
        con.execute('ATTACH DATABASE ? AS viejo', (Path(origen).resolve().as_uri() + '?mode=ro',))
        for tabla, filtro in {'ajuste': "clave LIKE 'ro\\_%' ESCAPE '\\' OR clave IN ('detector','interes')", 'edicion': '1', 'reforma': '1'}.items():
            campos = ','.join(c[1] for c in con.execute(f'PRAGMA viejo.table_info({tabla})'))
            con.execute(f'INSERT INTO main.{tabla}({campos}) SELECT {campos} FROM viejo.{tabla} WHERE {filtro}')
        con.execute('INSERT INTO indice_ro(rowid,titulo,sumario) SELECT id,titulo,sumario FROM main.edicion')
        con.commit()
        con.execute('DETACH DATABASE viejo')
    textos = Path(origen).resolve().parent / 'textos'
    if textos.is_dir():
        shutil.copytree(textos, base.DATOS / 'textos', dirs_exist_ok=True)


def ampliar(minutos):
    """Catálogo completo, sumarios antiguos y envío. Trabaja unos minutos y sigue en la próxima vuelta."""
    fin = time.monotonic() + minutos * 60
    seguir = lambda: time.monotonic() < fin
    avance = lambda t: log.debug(t)
    with turno('archivo'):
        app, problema, pausa = None if en_pausa() else App(), None, en_pausa()
        try:
            if archivo.catalogar(avance, seguir) and archivo.catalogar_asamblea(avance, seguir):
                leidas = 1
                while leidas and seguir():  # se envía de a poco: lo leído ya se puede buscar
                    leidas = archivo.leer_antiguas(avance, seguir, limite=300)
                    if not pausa:
                        archivo.enviar(app, ajeno)
                    log.info('Archivo: %s sumarios antiguos leídos', leidas)
        except registro.SinConexion as e:
            problema = str(e)
        if pausa:
            log.info('En pausa: no se sube nada a la nube')
            if problema:
                raise RuntimeError(problema)
            return None
        enviadas, faltan = archivo.enviar(app, ajeno)
    log.info('Archivo: %s publicaciones enviadas, %s por enviar', enviadas, faltan)
    if problema:
        raise RuntimeError(problema)


def main(args):
    base.DATOS.mkdir(parents=True, exist_ok=True)
    salidas = [logging.handlers.RotatingFileHandler(base.DATOS / 'novedades.log', maxBytes=300_000, backupCount=1, encoding='utf8')]
    if sys.stderr:  # la tarea programada corre sin ventana
        salidas.append(logging.StreamHandler())
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', handlers=salidas)
    if args[:1] == ['sembrar'] and len(args) == 2:
        return sembrar(args[1])
    if args[:1] == ['crear-admin'] and len(args) == 2:
        app = App()
        token = app.pedir({'accion': 'crear-admin', 'correo': args[1]})['token']
        print(f'Abra este enlace antes de 48 horas para crear la cuenta:\n{app.direccion}/#activar={token}')
        return None
    if args[:1] == ['archivo'] and len(args) <= 2:
        return ampliar(int(args[1]) if len(args) == 2 else 50)
    if args not in ([], ['enviar']):
        sys.exit(__doc__)
    with turno():
        fallas = [] if args else revisar()
        if en_pausa():
            log.info('En pausa: no se sube nada a la nube')
            if fallas:
                sys.exit('Con problemas: ' + '; '.join(fallas))
            return None
        r = enviar(App())
    log.info('Enviado: normas %s, %s ediciones', ', '.join(r['normas']) or 'sin cambios', r['ediciones'])
    if fallas:
        sys.exit('Con problemas: ' + '; '.join(fallas))
    return None


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Exception as e:
        log.error('No se completó: %s', e, exc_info=not isinstance(e, RuntimeError))
        sys.exit(1)
