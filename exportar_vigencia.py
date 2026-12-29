"""Guarda en fuentes/vigencia-cre.json cuándo rigió cada constitución y sus reformas, para no abrir los PDF en cada envío.
Uso: python exportar_vigencia.py, después de cambiar cambios_cre_historica.py."""

import json
from pathlib import Path

import cambios_cre_historica as h

SALIDA = Path(__file__).parent / 'fuentes' / 'vigencia-cre.json'


def armar():
    finales = [t[0] for t in h.TRAMOS[1:]] + [h.HASTA]
    tramos = [{'sigla': s, 'desde': d, 'hasta': f, 'nota': n} for (d, s, n), f in zip(h.TRAMOS, finales)]
    return {'tramos': [*tramos, {'sigla': 'CRE', 'desde': h.HASTA, 'hasta': None}], 'reformas': h.REFORMAS}


if __name__ == '__main__':
    SALIDA.write_text(json.dumps(armar(), ensure_ascii=False, indent=1) + '\n', 'utf8', newline='\n')
    print(SALIDA.name, 'listo')
