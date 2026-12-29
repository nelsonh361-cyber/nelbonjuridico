"""Informes para la persona que aprueba cada norma: `python revision.py [SIGLA]`.

Lee en línea la copia pública solo para comparar; no la guarda.
"""
import difflib
import json
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

import consolidar as c
from nucleo import lector

COPIAS = {'RGLOSNCP': c.SERCOP + '08/REGLAMENTO-DE-LA-LEY-ORGANICA-SISTEMA-NACIONAL-CONTRATACION-PUBLICA.pdf',
          'NCI': c.SERCOP + '01/ACUERDO-No.-004-CG-2023-Normas-de-control-interno-para-las-entidades-organimos-del-sector-publico.pdf',
          'LOSNCP': 'https://portal.compraspublicas.gob.ec/sercop/wp-content/uploads/2025/12/LOSNCP-20251007.pdf',
          'SERCOP-2026-0006': None, 'SERCOP-2026-0001': None}
FUERA = {'RGLOSNCP': ['Las disposiciones transitorias del Decreto 461 (R.O. 337-3S, pág. 72). La primera y la segunda dan 120 y 140 días para los modelos y el Portal. **La tercera cambia la aplicación del Reglamento:** trata las garantías cuando participan empresas públicas de telecomunicaciones con contratos aún no suscritos al 30/07/2026.',
                      'La disposición general del Decreto 295 (R.O. 215-2S, pág. 4), sobre controles internos del artículo 129, numeral 2.'],
         'NCI': ['Los considerandos del Acuerdo 004-CG-2023.', 'Las fechas mostradas son las de publicación. Los acuerdos 023-CG-2025 y 077-CG-2025 rigen desde su suscripción: 19/06/2025 y 21/10/2025.'],
         'LOSNCP': ['Los considerandos, las disposiciones derogatorias de 2008 y las transitorias propias de cada ley reformatoria, entre ellas las del 7 de octubre de 2025.',
                    'La copia del SERCOP llega al 07/10/2025: la reforma del 09/12/2026 (artículos 35.1, 71 y 107) aparece aquí como diferencia.',
                    'El Suplemento 392-2S se publicó el 17/02/2021 y rige desde el 16/08/2021; el artículo 58A, desde el 07/07/2018.',
                    'La sentencia 52-25-IN/25 anuló la Ley de Integridad Pública: del 03 al 06/10/2025 se muestra el texto anterior a esa ley.'],
         'SERCOP-2026-0006': ['Los considerandos.', 'La Resolución R.E-SERCOP-2026-0007 aparece como aviso en el artículo 10, no como texto.'],
         'SERCOP-2026-0001': ['Las páginas de firmas, portada e índice.', 'Se muestra por páginas. Las tablas del anexo salen como texto corrido: véalas en el documento oficial.']}
FORMA = re.compile(r'^(?:articulo|art|(?:(?:primer|segundo|tercer|noveno) suplemento ?)?(?:(?:titulo|capitulo|seccion|paragrafo) .*)?|pagina \d+.*|)$')


def dia(f):
    return '/'.join(reversed(f.split('-')))


def referencia(sigla):
    pedido = urllib.request.Request(COPIAS[sigla], headers={'User-Agent': 'Mozilla/5.0 (compatible; consulta-normativa)'})
    with tempfile.TemporaryDirectory() as d:
        f = Path(d, 'copia.pdf')
        f.write_bytes(urllib.request.urlopen(pedido, timeout=45).read())
        textos, _ = lector.paginas(f)
    partes = lector.trozos(lector.limpiar(textos))
    for t in partes:
        t['texto'] = re.sub(r'Nota:.*?(?:(?:primer|segundo|tercer|cuarto|quinto|sexto|s[ée]ptimo|octavo|noveno|d[ée]cimo)? ?suplemento\)\.?|(?:del?) 20\d\d ?\.?(?! ?,? ?\())', '', t['texto'], flags=re.S | re.I)
    return partes


def informe(sigla):
    n = json.loads((c.NORMAS / f'{sigla}.json').read_text('utf8'))
    fondo = []
    for x in c.comparar(c.vigente(n), referencia(sigla)) if COPIAS[sigla] else []:
        cambios = [k for k in x['cambios'] if not (FORMA.match(k[1]) and FORMA.match(k[2]))]
        if x['falta_en'] or cambios:
            fondo.append({**x, 'cambios': cambios})
    s = [f"# Revisión: {n['nombre']}", '',
         f"Texto armado desde {len(n['fuentes'])} publicaciones oficiales. Última reforma: {dia(n['ultima_reforma'])}. Estado: **{n['estado']}**.", '', '## 1. Diferencias con la copia que publica el SERCOP', '']
    if not COPIAS[sigla]:
        s += ['No hay otra copia con que comparar. Lea el texto junto al documento oficial:', '', *[f"- [{f['nombre']}]({f['url']})" for f in n['fuentes']]]
    else:
        s += [
         f'Se compararon {sum(bool(a["num"]) for a in n["articulos"])} artículos, palabra por palabra. Estos {len(fondo)} tienen alguna diferencia:', '',
         '| Art. | Dónde | En la app (Registro Oficial) | En la copia del SERCOP |', '|---|---|---|---|']
    for x in fondo:
        for antes, mio, otro in x['cambios'] or [('todo el artículo', '', f"falta en {x['falta_en']}")]:
            s.append(f"| {x['num']} | …{antes} | {mio[:160] or '(nada)'}{'…' if len(mio) > 160 else ''} | {otro[:160] or '(nada)'}{'…' if len(otro) > 160 else ''} |")
    cambiados = [(a, k) for a in n['articulos'] for k, v in enumerate(a['versiones']) if v['manual']]
    s += ['', '## 2. Cambios parciales por revisar', '', 'El decreto cambia solo una parte del artículo, o su página es una imagen que se transcribió. Compare lo resaltado con el Registro Oficial.', '']
    for a, k in cambiados:
        v, nombre = a['versiones'][k], f"Art. {a['num']}" if a['num'] else a['etiqueta']
        s.append(f"### {nombre}, {dia(v['desde'])}")
        s.append(f"[{v['fuente']['nombre']}, pág. {v['fuente']['pagina']}]({v['fuente']['url']}#page={v['fuente']['pagina']})")
        s.append('')
        if k == 0:
            s += ['Artículo nuevo, transcrito de la imagen:', '', *[f'> {x}' + '\n>' for x in v['texto'].split('\n')], '']
            continue
        viejo, nuevo = a['versiones'][k - 1]['texto'].split('\n'), v['texto'].split('\n')
        for x in difflib.ndiff(viejo, nuevo):
            if x[:2] in ('- ', '+ '):
                s.append(f"- {'**Antes:**' if x[0] == '-' else '**Ahora:**'} {x[2:]}")
        s.append('')
    s += ['## 3. Lo que no está en el texto', '', *[f'- {x}' for x in FUERA[sigla]], '',
          f'Para aprobar: `python consolidar.py aprobar {sigla} "Nombre de quien revisó"`.', '']
    Path(c.AQUI, f'revision-{sigla}.md').write_text('\n'.join(s), 'utf8', newline='\n')
    print(sigla, len(fondo), 'artículos con diferencias;', len(cambiados), 'cambios por revisar')
    for x in fondo:
        print(x['num'], x['falta_en'] or '', [(b[:70], d[:70]) for _, b, d in x['cambios']][:4])


if __name__ == '__main__':
    for s in sys.argv[1:] or COPIAS:
        informe(s)
