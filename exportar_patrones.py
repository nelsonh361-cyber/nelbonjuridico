"""Pasa a la nube los patrones que usa esta PC para leer el Registro Oficial: escribe nube/src/patrones.js.

Se corre cada vez que cambian `nucleo/conocidas.py`, `nucleo/reformas.py`, `nucleo/registro.py` o las clases de `nucleo/archivo.py`.
"""
import json
import re
from pathlib import Path

import novedades
from nucleo import archivo, conocidas, reformas, registro

DESTINO = Path(__file__).resolve().parent / 'nube' / 'src' / 'patrones.js'


def _js(p):
    """Patrón de Python como [texto, banderas] de JavaScript."""
    fuente = p if isinstance(p, str) else re.sub(r'^\(\?[aimsux]+\)', '', p.pattern)
    banderas = '' if isinstance(p, str) else ''.join(l for f, l in ((re.I, 'i'), (re.M, 'm'), (re.S, 's')) if p.flags & f)
    return [fuente, banderas]


def datos():
    suelto = {k.strip('_'): _js(getattr(reformas, k)) for k in ('_MANDA', '_NORMA', '_CITA', '_BLOQUE_ANTES', '_BLOQUE', '_SIGUIENTES_A', '_ORDEN_DIRECTA', '_TRAS_SUBTITULO', '_PRECEDENTE', '_INCONST', '_PLAZO', '_ARTS')}
    suelto |= {k.strip('_'): _js(getattr(registro, k)) for k in ('_TEMAS', '_AJENO', '_LEY', '_REFORMA', '_SENTENCIA', '_SIEMPRE')}
    return {**suelto, 'PLATAFORMA': _js(novedades.AJENO), 'CLASES': {k: _js(p) for k, p in archivo._CLASES.items()}, 'LEYES': [[s, *_js(p)] for s, p in conocidas.PATRON.items()], 'LISTAS': registro.LISTAS}


def texto():
    return '// Lo escribe exportar_patrones.py desde los mismos patrones que usa la PC. No se edita a mano.\nexport default ' + json.dumps(datos(), ensure_ascii=False, indent=1) + ';\n'


if __name__ == '__main__':
    DESTINO.write_text(texto(), 'utf8', newline='\n')
    print(DESTINO)
