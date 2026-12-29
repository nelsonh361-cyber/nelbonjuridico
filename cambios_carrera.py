"""Reglamento de Carrera Profesional de la Policía Nacional (Acuerdo MDI-DMI-2025-0075, Tercer Suplemento del R.O. 77, 09/07/2025).

El texto sale siempre de los documentos de `fuentes/`. Hasta diciembre de 2026 no se halló ninguna reforma.
"""
import re

import consolidar as c
from cambios_coescop import CORTE, Codigo, parrafos

NOMBRE = 'Reglamento de Carrera Profesional de la Policía Nacional'
O = 'ro2025-77-3S'
c.DOCS.update({
    O: ('2025-07-09', 'Acuerdo MDI-DMI-2025-0075, Tercer Suplemento del R.O. 77', CORTE + 'icm8iLCJ1dWlkIjoiZGY3NjZmYWEtZThmYS00ZWY2LWEwYTYtNDE0YWZmYjFhOGIwLnBkZiJ9'),
})
# Su disposición final segunda dice que rige desde que se suscribió (21/05/2025); como en los demás casos así, se usa la fecha de publicación.

# Dónde está cada tabla: página y altura. «filas»: las celdas unidas van hacia la derecha; en las demás, hacia abajo.
_TABLAS = {22: [(113, 490)], 28: [(487, 709)], 29: [(116, 570)], 30: [(113, 756)], 34: [(110, 248), (314, 509)], 37: [(292, 362)], 40: [(113, 533), (667, 748)], 41: [(226, 273), (418, 453), (486, 532)], 42: [(113, 183), (339, 408), (564, 645), (700, 770)],
           44: [(335, 586)], 45: [(113, 265)], 49: [(461, 509)], 50: [(113, 334)], 59: [(630, 688)], 63: [(119, 166)], 84: [(428, 523)], 88: [(525, 573)], 106: [(473, 520)]}


def _tabla(filas, pagina):
    sale, antes = [], None
    for f in filas:
        f = [None if x is None else re.sub(r'\s+', ' ', x).strip() for x in f]
        if len(f) > 1 and f[0] and not any(f[1:]) and pagina == 84:  # el título de la tabla
            sale.append(f[0])
            continue
        for i, x in enumerate(f):
            if x is None:
                f[i] = ('' if pagina == 40 else f[i - 1]) if pagina in (40, 50) and i else antes[i]
        sale.append(' | '.join(f))
        antes = f
    return '\n'.join(sale)


def _tablas():
    import pymupdf
    from nucleo import lector
    sale = {}
    with lector.UNO, pymupdf.open(c.FUENTES / f'{O}.pdf') as doc:
        for n, alturas in _TABLAS.items():
            halladas = doc[n - 1].find_tables().tables
            if [tuple(round(x) for x in (t.bbox[1], t.bbox[3])) for t in halladas] != alturas:
                raise ValueError(f'Las tablas de la página {n} no son las revisadas')
            sale[n] = [(*t.bbox, _tabla(t.extract(), n)) for t in halladas]
    return sale


def carrera():
    texto = parrafos(O, 7, 119, medio=None, tope=75, piso=790, tablas=_tablas(), guiones=_GUIONES)
    i = next(i for i, (_, t) in enumerate(texto) if t.startswith('EXPEDIR EL REGLAMENTO'))
    return Codigo('CARRERA PN', NOMBRE, O, texto[i + 1:], 'COMUNÍQUESE Y PUBLÍQUESE')


_GUIONES = set()
