"""Decreto Ejecutivo 308, Reglamento Codificado de Regulación de Precios de Derivados de Hidrocarburos (Segundo Suplemento del R.O. 589, 28/06/2024), con todas sus versiones por fecha.

El decreto y casi todas sus reformas se publicaron como imagen: se transcribieron a la vista en `fuentes/transcripcion-CLAVE.txt`.
Las fórmulas van en una sola línea: la raya de quebrado es «/» y los subíndices quedan junto a su letra (PTn-1, PPImgn).
El Decreto 242 está en la misma publicación que el 243 (`fuentes/ro-185-S.pdf`), pero rige desde otro día: por eso tiene clave propia.
"""
import re

import consolidar as c
from cambios_coescop import CORTE, Codigo, _LEIDOS, pasaje, transcrito

NOMBRE = 'Decreto Ejecutivo 308, Reglamento Codificado de Regulación de Precios de Derivados de Hidrocarburos'
O, D488, D20, D83, D126, D209, D242, D278, D303, D390, D444, D468, D531, D557 = (
    'ro2024-589-2S', 'ro2024-713-4S', 'ro2025-51-6S', 'ro2025-100-3S', 'ro2025-124-4S', 'ro2025-164-7S', 'ro2025-185-S', 'ro2026-202-3S', 'ro2026-224-6S', 'ro2026-290-7S', 'ro2026-323-4S', 'ro2026-344-6S', 'ro2026-408-5S', 'ro2026-429-4S')
c.DOCS.update({
    O: ('2024-06-28', 'Decreto Ejecutivo 308, Segundo Suplemento del R.O. 589', CORTE + 'icm8iLCJ1dWlkIjoiNWRiZTA3OGItYjQ5ZC00N2ExLThiMGEtOWNjZDkxZTE5ZDAzLnBkZiJ9'),
    D488: ('2024-12-30', 'Decreto Ejecutivo 488, Cuarto Suplemento del R.O. 713', CORTE + 'icm8iLCJ1dWlkIjoiZjM3MDU2ZTYtYjVlNS00OTI2LThlOTMtNTJmMWFlNWM5OGYxLnBkZiJ9'),
    D20: ('2025-06-03', 'Decreto Ejecutivo 20, Sexto Suplemento del R.O. 51', CORTE + 'icm8iLCJ1dWlkIjoiOTNmNTM5OTctNGEzOC00MTI0LWFlMzAtNzIzOGUzOTIwMWFlLnBkZiJ9'),
    D83: ('2025-08-12', 'Decreto Ejecutivo 83, Tercer Suplemento del R.O. 100', CORTE + 'icm8iLCJ1dWlkIjoiYTY4YmZhN2MtODE0Ni00ZjZlLWIyNjYtMGVhODFlZjRhM2FiLnBkZiJ9'),
    D126: ('2025-09-15', 'Decreto Ejecutivo 126, Cuarto Suplemento del R.O. 124', CORTE + 'icm8iLCJ1dWlkIjoiY2I4MGY1MTktOWNiZC00ZGFkLTkwYWEtOTljMDk0Yzk3MjA4LnBkZiJ9'),
    D209: ('2025-11-14', 'Decreto Ejecutivo 209, Séptimo Suplemento del R.O. 164', CORTE + 'icm8iLCJ1dWlkIjoiMmFkN2U0YWQtMWEwYi00YjY3LThmMzAtOGIxZDdjMmViN2I4LnBkZiJ9'),
    D242: ('2025-12-16', 'Decreto Ejecutivo 242, Suplemento del R.O. 185', CORTE + 'icm8iLCJ1dWlkIjoiYzRjMzNiMmUtYWVmOS00MDY0LWJjMTAtYzA4ZTkyOGI4ZjA2LnBkZiJ9'),
    D278: ('2026-01-13', 'Decreto Ejecutivo 278, Tercer Suplemento del R.O. 202', CORTE + 'icm8iLCJ1dWlkIjoiOTFiZTI5NTUtNzgzYi00NmQ5LTgxMjUtYzc2MzQ2MGM1ZTM0LnBkZiJ9'),
    D303: ('2026-02-12', 'Decreto Ejecutivo 303, Sexto Suplemento del R.O. 224', CORTE + 'icm8iLCJ1dWlkIjoiYmY2YjJkNzAtZjAxMi00ZmE0LTljYjUtYzA3MDQ2MzRmNzRhLnBkZiJ9'),
    D390: ('2026-05-22', 'Decreto Ejecutivo 390, Séptimo Suplemento del R.O. 290', CORTE + 'icm8iLCJ1dWlkIjoiYThjNTQ3NjAtOGMwMi00ZGFiLTlmZmUtZWFkYzAwNzExYzIwLnBkZiJ9'),
    D444: ('2026-07-10', 'Decreto Ejecutivo 444, Cuarto Suplemento del R.O. 323', CORTE + 'icm8iLCJ1dWlkIjoiYTE3OGQ2MDAtNDU4Ny00Yjg0LWJkZTAtYzEwZWIyMmY5MThkLnBkZiJ9'),
    D468: ('2026-08-11', 'Decreto Ejecutivo 468, Sexto Suplemento del R.O. 344', CORTE + 'icm8iLCJ1dWlkIjoiOWY0NTlkODUtNzQzMi00MWIyLWI3NDgtNWRhOWRjNGRhYjIxLnBkZiJ9'),
    D531: ('2026-11-12', 'Decreto Ejecutivo 531, Quinto Suplemento del R.O. 408', CORTE + 'icm8iLCJ1dWlkIjoiNzI2NzIwYWYtNjUxNS00MmZkLWJmMDYtNjMwZjkzZjlmZDZmLnBkZiJ9'),
    D557: ('2026-12-15', 'Decreto Ejecutivo 557, Cuarto Suplemento del R.O. 429', CORTE + 'icm8iLCJ1dWlkIjoiZjBmY2RhMDktMmVjYy00MzNlLWI4MzctMDhkOWQwMWY1Y2QxLnBkZiJ9'),
})
# Cada decreto dice en su disposición final el día y la hora desde que rige, a veces antes de publicarse.
# Los que rigen «desde su suscripción» (488 y 557) llevan, como en las otras normas, la fecha de publicación.
c.RIGE.update({D20: '2025-06-04', D126: '2025-09-13', D209: '2025-11-12', D242: '2025-12-12', D278: '2026-01-12', D444: '2026-07-12', D468: '2026-08-12'})
DESDE_2027 = '2027-01-01'  # Decreto 557, disposición derogatoria
_OTRAS = 'Disposiciones de los decretos que reforman este Reglamento'


class Decreto(Codigo):
    def __init__(self):
        transcrito(O, 'ANEXO 1')
        super().__init__('DE 308', NOMBRE, O, _LEIDOS[O], 'Dado en el Palacio')
        pagina, t = transcrito(O, 'ANEXO 1')
        self._nueva('', 'Anexo 1', t, O, pagina, 'Anexo')
        for p in self.partes:
            if p['num'] and not p['epigrafe']:
                p['epigrafe'] = re.match(r'Artículo \d+\.- (.+?)\.-', p['versiones'][0]['texto'])[1]

    def poner(self, num, clave, pagina, texto, manual=False):
        antes = self.parte(num)['epigrafe']
        super().poner(num, clave, pagina, texto, manual)
        self.parte(num)['epigrafe'] = antes

    def tramo(self, num, clave, pagina, empieza, sigue, texto):
        """Cambia desde el renglón que empieza así hasta antes del que empieza con `sigue` (o hasta el final)."""
        x = self.texto(num).split('\n')
        i = [n for n, y in enumerate(x) if y.startswith(empieza)]
        if len(i) != 1:
            raise ValueError(f'DE 308 {num}: {len(i)} renglones empiezan con «{empieza[:50]}»')
        j = next(n for n in range(i[0] + 1, len(x)) if x[n].startswith(sigue)) if sigue else len(x)
        x[i[0]:j] = texto.split('\n') if texto else []
        self.poner(num, clave, pagina, '\n'.join(x), True)

    def general(self, nombre, clave, empieza, termina=None, tras=None):
        """Disposición general nueva (con `tras`) o sustituida."""
        pagina, t = transcrito(clave, empieza, termina)
        if tras:
            self.tras(f'Disposición general {tras}', f'Disposición general {nombre}', t, clave, pagina)
        else:
            self.poner(f'Disposición general {nombre}', clave, pagina, t)

    def quita(self, nombre, clave, pagina):
        self.deroga(f'Disposición general {nombre}', clave, pagina, f'Disposición general {nombre}.- Eliminada por el {c.DOCS[clave][1]}.')

    def propia(self, decreto, etiqueta, clave, hallado):
        """Disposición del decreto reformatorio, que no entra en el Reglamento pero fija precios o plazos."""
        self._nueva('', f'Decreto {decreto}, disposición {etiqueta}', hallado[1], clave, hallado[0], _OTRAS)


def de308():
    n = Decreto()
    _2024_2025(n)
    _2025_diesel(n)
    _2026(n)
    return n


def _2024_2025(n):
    n.general('Décima Cuarta', D488, 'DÉCIMA CUARTA. -', 'Artículo 2.-')
    n.general('Vigésima', D488, 'VIGÉSIMA. -', 'Artículo 3.-', tras='Décima Novena')
    n.general('Vigésima Primera', D488, 'VIGÉSIMA PRIMERA. -', tras='Vigésima')
    pagina, t = transcrito(D20, 'Artículo 6.-', 'B).-')
    n.poner('6', D20, pagina, t)
    n.general('Décima Séptima', D20, 'DÉCIMA SÉPTIMA:', 'C).-')
    n.general('Vigésima Segunda', D20, 'VIGÉSIMA SEGUNDA. -', 'VIGÉSIMA TERCERA', tras='Vigésima Primera')
    n.general('Vigésima Tercera', D20, 'VIGÉSIMA TERCERA. -', 'DISPOSICIÓN FINAL', tras='Vigésima Segunda')
    # Decreto 83: sin rebaja en el jet fuel y otra fórmula para las gasolinas extra
    n.tramo('1', D83, 11, '1.2.2. ', None, '')
    n.tramo('2', D83, 12, '2.2.2. ', '2.2.3. ', transcrito(D83, '2.2.2. Precio', 'C).-')[1])
    n.tramo('2', D83, 12, '2.3. ', '2.3.1. ', transcrito(D83, 'Como resultado de la aplicación', 'DISPOSICIONES GENERALES')[1] + '\n2.3. Gasolinas mayores a 85 RON')
    n.propia('83 de 2025', 'general Primera', D83, transcrito(D83, 'Primera.- El rubro', 'Segunda.-'))
    n.propia('83 de 2025', 'general Segunda', D83, transcrito(D83, 'Segunda.- Los costos', 'DISPOSICIONES TRANSITORIAS'))
    n.propia('83 de 2025', 'transitoria Primera', D83, transcrito(D83, 'Primera.- La Agencia', 'Segunda.-'))
    n.propia('83 de 2025', 'transitoria Segunda', D83, transcrito(D83, 'Segunda.- Hasta que', 'Tercera.-'))
    n.propia('83 de 2025', 'transitoria Tercera', D83, transcrito(D83, 'Tercera.- Para lo que resta'))


def _2025_diesel(n):
    # Decreto 126: el diésel deja de tener precio fijo
    n.tramo('2', D126, 32, '2.1.1. ', '2.2. ', transcrito(D126, '2.1.1. Cálculo', 'B).-')[1])
    n.cambiar('2', D126, 32, 'COpn-1 + CK + CF n-1 + Ct n-1', 'COpn-1 + CK + Ct n-1')
    n.tramo('6', D126, 35, '6.2 ', None, '')
    n.general('Segunda', D126, 'SEGUNDA.- La Agencia', 'E).-')
    n.quita('Décima Sexta', D126, 35)
    n.quita('Décima Séptima', D126, 35)
    n.quita('Vigésima Segunda', D126, 35)
    n.propia('126 de 2025', 'transitoria Primera', D126, transcrito(D126, 'PRIMERA.- Se establece', 'SEGUNDA.-'))
    n.propia('126 de 2025', 'transitoria Segunda', D126, transcrito(D126, 'SEGUNDA.- EP Petroecuador'))
    # Decreto 209: cambia dos componentes del numeral 2.2.2 por uno; la ecuación no la tocó
    n.tramo('2', D209, 4, 'COpn-1 = ', 'CK = ', transcrito(D209, 'CuIn= ', 'Artículo 2.-')[1])
    n.tramo('2', D209, 4, 'Ct n-1 = ', 'Consideraciones:', '')
    n.tramo('2', D209, 4, '2.2.4.2. ', '2.2.5. ', transcrito(D209, '2.2.4.2. ', 'DISPOSICIONES TRANSITORIAS')[1])
    n.propia('209 de 2025', 'transitoria Primera', D209, transcrito(D209, 'PRIMERA. -', 'SEGUNDA.-'))
    n.propia('209 de 2025', 'transitoria Segunda', D209, transcrito(D209, 'SEGUNDA.-'))
    # Decreto 242
    pagina, t = transcrito(D242, ', sin considerar RVO', 'Incorpórese en el primer')
    viejo = 'PM = Precio Marcador Diesel Ultra Low Sulfur Colonial 62 Pipe USGC (Costa del Golfo de los EE.UU.)'
    n.cambiar('2', D242, pagina, viejo, viejo + t)
    pagina, t = transcrito(D242, ', de los cuales se restará', 'DISPOSICIÓN TRANSITORIA')
    viejo = 'se tomará el promedio simple de los 20 últimos registros disponibles del marcador internacional'
    n.cambiar('2', D242, pagina, viejo + '.', viejo + t)
    for nombre, empieza, termina in (('Primera', 'PRIMERA.-', 'SEGUNDA.-'), ('Segunda', 'SEGUNDA.-', 'TERCERA.-'), ('Tercera', 'TERCERA.-', None)):
        n.propia('242 de 2025', f'transitoria {nombre}', D242, transcrito(D242, empieza, termina))


def _2026(n):
    # Decreto 278: la definición de Rtn del numeral 2.2.2 (el 2.1.2 tiene la suya)
    pagina, t = transcrito(D278, 'Rtn = ', 'Artículo 2.-')
    n.cambiar('2', D278, pagina, 'Rtn = Corresponde al promedio simple de los rendimientos de las obligaciones de deuda interna de mediano y largo plazo, de los dos últimos ejercicios fiscales.', t)
    n.general('Vigésima Cuarta', D278, 'VIGÉSIMA CUARTA.-', tras='Vigésima Tercera')
    n.cambiar('2', D303, 11, 'El componente (PTn), en ningún caso podrá ser inferior al precio base del diésel premium de 2,229421 USD/galón sin IVA.', transcrito(D303, 'El componente (PTn)', 'ÚNICA.-')[1])
    n.propia('303 de 2026', 'transitoria única', D303, transcrito(D303, 'ÚNICA.-'))
    # Decreto 390: sector eléctrico
    n.tramo('4', D390, 17, '4.2.1. ', '4.2.2. ', transcrito(D390, '4.2.1. EP', 'Artículo 2.-')[1])
    n.linea('4', D390, -1, transcrito(D390, '4.2.7. Los', 'Artículo 3.-'), 'despues')
    n.general('Décima Tercera', D390, 'DÉCIMA TERCERA.-', 'PRIMERA:')
    n.propia('390 de 2026', 'transitoria Primera', D390, transcrito(D390, 'PRIMERA:', 'SEGUNDA:'))
    n.propia('390 de 2026', 'transitoria Segunda', D390, transcrito(D390, 'SEGUNDA:'))
    # Decretos 444, 468 y 531: mecanismo de ajuste, en la disposición general Tercera del Decreto 83.
    # El 468 y el 531 la citan como del Decreto 308; la única con esos acápites es la que el 444 agregó al 83.
    tercera = 'Decreto 83 de 2025, disposición general Tercera'
    pagina, t = transcrito(D444, 'Tercera. -')
    n.tras('Decreto 83 de 2025, disposición general Segunda', tercera, t, D444, pagina)
    n.tramo(tercera, D468, 4, 'II. Implementación', 'III.Salida', transcrito(D468, 'II. Implementación', 'Artículo 2.-')[1])
    n.tramo(tercera, D468, 4, '2. La variación mensual', '3. El Precio', transcrito(D468, '2. La variación', 'Artículo 3.-')[1])
    n.linea(tercera, D468, -1, transcrito(D468, 'Mientras no se configure', 'DISPOSICIÓN TRANSITORIA'), 'despues')
    n.propia('468 de 2026', 'transitoria única', D468, transcrito(D468, 'Única.-'))
    n.tramo(tercera, D531, 4, '2. La variación del Precio', '3. El Precio', transcrito(D531, '2. La variación', 'DISPOSICIÓN TRANSITORIA')[1])
    n.propia('531 de 2026', 'transitoria única', D531, transcrito(D531, 'Única.-'))
    _decreto_557(n)


def _decreto_557(n):
    k, forma = D557, {'medio': None, 'tope': 75, 'salto': 1.6}
    n.tramo('4', k, 5, '4.2.1. ', '4.2.2. ', pasaje(k, '4.2.1. EP', 'Artículo 2.-', 4, 6, **forma)[1])
    n.cambiar('4', k, 5, '4.2.7. Los precios', '4.2.2. Los precios')
    # Los numerales 4.2.2 a 4.2.6 anteriores se derogan desde el 1 de enero de 2027.
    x = n.texto('4').split('\n')
    i = next(i for i, y in enumerate(x) if y.startswith('4.2.2. Para la determinación'))
    j = next(j for j, y in enumerate(x) if y.startswith('4.2.2. Los precios'))
    v = n._version(k, '\n'.join(x[:i] + x[j:]), 6, True)
    n.parte('4')['versiones'].append({'desde': DESDE_2027, 'publicado': c.DOCS[k][0], **{a: b for a, b in v.items() if a not in ('desde', 'publicado')}})
    n.propia('557 de 2026', 'general única', k, pasaje(k, 'Única.- La Empresa Pública', 'DISPOSICIONES TRANSITORIAS', 4, 6, **forma))
    n.propia('557 de 2026', 'transitoria Primera', k, pasaje(k, 'Primera.- Por una única', 'Segunda.-', 4, 6, **forma))
    n.propia('557 de 2026', 'transitoria Segunda', k, pasaje(k, 'Segunda.- Hasta el 31', 'DISPOSICIÓN DEROGATORIA', 4, 6, **forma))
