"""Arma la consulta pública: una página sin cuentas ni servidor, que solo muestra las normas de `normas/`.

    python consulta.py        escribe la carpeta publica/
    python consulta.py ver    además la abre en http://127.0.0.1:8792

Las rutas son relativas: funciona en la raíz de un sitio o dentro de una carpeta.
"""
import collections
import datetime
import functools
import http.server
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import novedades
from nucleo import base, conocidas

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / 'publica'
VACIAS = set('a al ante con de del el en la las lo los o para por que se su sus un una y e u'.split())


def _json(ruta, dato):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(dato, ensure_ascii=False, separators=(',', ':')), 'utf8', newline='\n')


def _palabras(t):
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c)).lower()
    return {p for p in re.findall(r'[a-z0-9]+', t) if p not in VACIAS and (len(p) > 1 or p.isdigit())}


def _lugar(nombre):
    """La Constitución primero; después códigos, leyes y lo demás, por su nombre."""
    clases = ('Constitución', 'Código', 'Ley')
    return next((i for i, c in enumerate(clases) if nombre.startswith(c)), len(clases)), nombre


def _inicio(texto):
    t = re.sub(r'^(?:Art[íi]culo|Art\.)\s*[\d.]+[^\n]{0,12}?[-–—]\s*', '', texto).replace('\n', ' ').strip()
    return t if len(t) <= 130 else t[:130].rsplit(' ', 1)[0] + '…'


def norma_publica(norma):
    """Cada artículo con todas sus versiones, de la más nueva a la más vieja. La página decide cuál rige según el día."""
    fuentes, lugar = [], {}

    def fuente(v):
        clave = (v['nombre'], v['url'])
        if clave not in lugar:
            lugar[clave] = len(fuentes)
            fuentes.append(list(clave))
        return lugar[clave]

    partes = []
    for i, p in enumerate(novedades.partes_de(norma, '9999-12-31')):
        versiones = [{'desde': v['desde'], **{k: v[k] for k in ('publicado', 'sin') if v.get(k)}, 'epigrafe': v.get('epigrafe', p['epigrafe']), 'f': fuente(v), 'pagina': v['pagina'], 'texto': v.get('texto', p['texto'])} for v in p['versiones']]
        partes.append({'clave': p['num'] or f'~{i}', 'num': p['num'], 'etiqueta': p['etiqueta'], 'ubicacion': p['ubicacion'], 'versiones': versiones, **({'nota': p['nota']} if p['nota'] else {})})
    return {'sigla': norma['sigla'], 'nombre': norma['nombre'], 'documentos': fuentes, 'publicaciones': sorted(([f['fecha'], f['nombre'], f['url']] for f in norma['fuentes'])), 'partes': partes}


def ficha(norma):
    s, historica = norma['sigla'], novedades._vigencia()['reformas']
    f = {'sigla': s, 'nombre': norma['nombre'], 'archivo': s.replace(' ', '-'), 'reforma': norma['ultima_reforma'], 'aprobada': norma['estado'] == 'aprobada', 'revisado_el': norma['revisado_el']}
    if s in historica:
        c = novedades._estado_historico(s, {**norma, 'estado': 'aprobada'})
        f |= {'estado': 'Derogada', 'detalle': c['detalle'], 'reformas': [{'titulo': r['titulo'], 'fecha': r['fecha'], 'url': r['enlace'], 'aviso': r['extracto']} for r in c['reformas']]}
    elif norma.get('rigio'):
        r = norma['rigio']
        f |= {'estado': 'Derogada', 'detalle': f"Rigió del {base._dia(r['desde'])} al {base._dia(novedades._vispera(r['hasta']))}. La reemplazó {r['por']}"}
    return f


def indice(normas, fichas, dia):
    """Palabra -> artículos que rigen y la tienen, en archivos por las dos primeras letras. Los que la llevan en el título van aparte."""
    titulos, cubos = [], collections.defaultdict(lambda: collections.defaultdict(lambda: ([], [])))
    for n, f in enumerate(fichas):
        if f.get('estado') == 'Derogada':
            continue
        for i, p in enumerate(novedades.partes_de(normas[f['sigla']], dia)):
            if p['derogado'] or p['versiones'][0]['desde'] > dia:
                continue
            titulo = p['epigrafe'] or ''
            aqui, en_titulo = len(titulos), _palabras(titulo)
            titulos.append([n, p['num'] or f'~{i}', p['etiqueta'], titulo or _inicio(p['texto'])])
            for w in _palabras(p['texto']) | en_titulo:
                cubos[w[:2]][w][w in en_titulo].append(aqui)
    return titulos, cubos


def armar(salida=SALIDA, dia=None):
    dia, normas = dia or datetime.date.today().isoformat(), novedades.leer_normas()
    fichas = [ficha(normas[s]) for s in sorted(normas, key=lambda s: _lugar(normas[s]['nombre']))]
    fichas = [f for f in fichas if f.get('estado') != 'Derogada'] + sorted((f for f in fichas if f.get('estado') == 'Derogada'), key=lambda f: f['sigla'], reverse=True)
    if salida.exists():
        shutil.rmtree(salida)
    (salida / 'letras').mkdir(parents=True)
    for f in (AQUI / 'consulta').iterdir():
        shutil.copy(f, salida / f.name)
    for f in ('texto.js', 'pdf.js', 'icono.svg', 'iconos.svg', 'icono-180.png', 'letras/archivo.woff2', 'letras/hanken.woff2'):
        shutil.copy(AQUI / 'web' / f, salida / f)
    shutil.copy(AQUI / 'nube' / 'src' / 'buscar.js', salida / 'buscar.js')
    (salida / 'estilo.css').write_text((AQUI / 'web' / 'estilo.css').read_text('utf8').replace('url(/letras/', 'url(letras/'), 'utf8', newline='\n')
    for f in fichas:
        _json(salida / 'datos' / 'normas' / f"{f['archivo']}.json", norma_publica(normas[f['sigla']]))
    titulos, cubos = indice(normas, fichas, dia)
    for c, palabras in cubos.items():
        _json(salida / 'datos' / 'indice' / f'{c}.json', palabras)
    _json(salida / 'datos' / 'titulos.json', titulos)
    alias = {k: s for k, s in {**conocidas.ALIAS, **{s.upper(): s for s in normas}}.items() if s in normas}
    _json(salida / 'datos' / 'leyes.json', {'leyes': fichas, 'alias': alias, 'familias': novedades.familias(normas), 'cubos': sorted(cubos), 'armada': dia})
    return fichas


if __name__ == '__main__':
    fichas = armar()
    archivos = [f for f in SALIDA.rglob('*') if f.is_file()]
    print(f'{len(fichas)} normas, {len(archivos)} archivos, {sum(f.stat().st_size for f in archivos) / 1e6:.1f} MB en {SALIDA.name}/')
    if sys.argv[1:] == ['ver']:
        print('http://127.0.0.1:8792 (Ctrl+C para cerrar)')
        http.server.SimpleHTTPRequestHandler.protocol_version = 'HTTP/1.1'  # con 1.0, Windows a veces corta los archivos grandes
        http.server.ThreadingHTTPServer(('127.0.0.1', 8792), functools.partial(http.server.SimpleHTTPRequestHandler, directory=SALIDA)).serve_forever()
