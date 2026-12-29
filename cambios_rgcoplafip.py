"""Reglamento General del Código Orgánico de Planificación y Finanzas Públicas (Decreto 489, Segundo Suplemento del R.O. 383, 26/11/2014), con sus reformas.

El texto sale siempre de los documentos de `fuentes/`. Los decretos publicados como imagen están transcritos en `fuentes/transcripcion-….txt`.
"""
import re

import cambios_rg2022  # noqa: F401 (registra 87-2S y 206-3S)
import cambios_rgbienes as g
import consolidar as c
from cambios_rgbienes import pasaje

NOMBRE = 'Reglamento General del Código Orgánico de Planificación y Finanzas Públicas'
D489, D1218, D1417, D58, D248, D617 = 'ro2014-383-2S', 'ro2016-869-2S', 'ro2017-1-S', 'ro2017-36-S', 'ro2018-158-S', 'ro2018-392-S'
D198, D501, D548, D537, D1013, D1093, D1114, D1203 = 'ro2017-124-S', 'ro2018-337-S', 'ro2018-360-2S', 'ro2018-364-S', 'ro2020-195-S', 'ro2020-243-S', 'ro2020-260-2S', 'ro2020-346-S'
D205, D457, D788, D79, D93, D369, D590, D113, D191, D287 = 'ro2021-543-3S', 'ro2022-87-2S', 'ro2023-341-S', 'ro2023-456-S', 'ro2023-465-S', 'ro2024-630-3S', 'ro2025-18-2S', 'ro2025-116-5S', 'ro2025-153-8S', 'ro2026-206-3S'

_SITIO = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
c.DOCS.update({
    'ro2014-383-2S': ('2014-11-26', 'Decreto Ejecutivo 489, Segundo Suplemento del R.O. 383', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDE2YWQxNTctMDRlMC00MWUwLTg0M2YtMjljYjExMzI2MTg4LnBkZiJ9'),
    'ro2016-869-2S': ('2016-10-25', 'Decreto Ejecutivo 1218, Segundo Suplemento del R.O. 869', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTc0MmFlZmYtY2MyMy00MmZlLWJkZDktOTg5MjlmYjAyZjk3LnBkZiJ9'),
    'ro2017-1-S': ('2017-05-25', 'Decreto Ejecutivo 1417, Suplemento del R.O. 1', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTFmNzU0YjItMDIyMC00NTIzLWFiZDItNmY2MzliNGUyMmJiLnBkZiJ9'),
    'ro2017-36-S': ('2017-07-14', 'Decreto Ejecutivo 58, Suplemento del R.O. 36', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiN2UyNzlhMWMtMmFhNS00MmE1LThkOTktNTc1NDM3NmI4YWMxLnBkZiJ9'),
    'ro2018-158-S': ('2018-01-11', 'Decreto Ejecutivo 248, Suplemento del R.O. 158', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjdiYmNiNWUtMDkxZC00NGE0LTlhYTUtMTcxZmQyNDk1MTQxLnBkZiJ9'),
    'ro2018-392-S': ('2018-12-20', 'Decreto Ejecutivo 617, Suplemento del R.O. 392', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjE1ZWY2MzMtNGFkYS00YzU0LThjZDItYmFmZjY3MjE5OTA4LnBkZiJ9'),
    'ro2020-195-S': ('2020-05-04', 'Decreto Ejecutivo 1013, Suplemento del R.O. 195', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiYjEwZGM0NjgtMTUwYy00ZTQ3LWIxZWMtNmNhOGUwZWM1YTZlLnBkZiJ9'),
    'ro2020-260-2S': ('2020-08-04', 'Decreto Ejecutivo 1114, Segundo Suplemento del R.O. 260', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiYWExYjU0NGItNjM3ZS00ZDYwLWJiNDUtOGIyZGQzMzhiZDFiLnBkZiJ9'),
    'ro2020-346-S': ('2020-12-09', 'Decreto Ejecutivo 1203, Suplemento del R.O. 346', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiM2E1ZWZjNTUtY2VlOC00MTk0LWFjNjktM2E3NmNmNTc0YTE1LnBkZiJ9'),
    'ro2021-543-3S': ('2021-09-22', 'Decreto Ejecutivo 205, Tercer Suplemento del R.O. 543', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTI5ZGMwN2UtMzA2OC00MTE1LThkNzctN2E4ZjhhMWM5YjkyLnBkZiJ9'),
    'ro2023-341-S': ('2023-06-28', 'Decreto Ejecutivo 788, Suplemento del R.O. 341', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjBmNzE2YjQtMmZkYi00ZjRiLTlkN2ItZGQ3NDJkODM2NzNhLnBkZiJ9'),
    'ro2023-456-S': ('2023-12-13', 'Decreto Ejecutivo 79, Suplemento del R.O. 456', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiN2MyY2NiNTUtNjNkNi00ZmRjLTgxM2YtZWM4MWYyYjdjNzc1LnBkZiJ9'),
    'ro2023-465-S': ('2023-12-27', 'Decreto Ejecutivo 93, Suplemento del R.O. 465', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWYxNjU3ZjEtYmJmNC00Y2I1LTg3MzYtMDQzYmIxNmIxMGNhLnBkZiJ9'),
    'ro2024-630-3S': ('2024-08-27', 'Decreto Ejecutivo 369, Tercer Suplemento del R.O. 630', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmIwNDNiZjctNTlkNC00NTZkLThkOWYtOGNmNzMxMTIwMmIwLnBkZiJ9'),
    'ro2025-18-2S': ('2025-04-11', 'Decreto Ejecutivo 590, Segundo Suplemento del R.O. 18', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWZiMjcwZTUtMDNmNy00ODdhLTk1NTEtYzJjMjgyNjkxMjQ2LnBkZiJ9'),
    'ro2025-116-5S': ('2025-09-03', 'Decreto Ejecutivo 113, Quinto Suplemento del R.O. 116', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOWJkZjlhNGMtYTc0OC00ZjhkLTk3NmEtMDE0YmQxYzcwMDZhLnBkZiJ9'),
    'ro2025-153-8S': ('2025-10-28', 'Decreto Ejecutivo 191, Octavo Suplemento del R.O. 153', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTRmZTQzMDItMjc2Ni00MzBmLWIyYmEtMTkwM2EwNTAxOTllLnBkZiJ9'),
    'ro2017-124-S': ('2017-11-21', 'Decreto Ejecutivo 198, Suplemento del R.O. 124', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTMwNmI5OGQtNGIzNy00OTRmLWE4OTMtNDEwNmE1YWYwMDNlLnBkZiJ9'),
    'ro2018-337-S': ('2018-09-28', 'Decreto Ejecutivo 501, Suplemento del R.O. 337', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODgzNTRlN2EtYjk2YS00MzBiLWE5ZDEtYWUzOTJlOWYxN2Y3LnBkZiJ9'),
    'ro2018-360-2S': ('2018-11-05', 'Decreto Ejecutivo 548, Segundo Suplemento del R.O. 360', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTE5YTQxYWUtY2NhNC00MWRlLWE0MDItOGIwMzQ5NDE2OGUyLnBkZiJ9'),
    'ro2018-364-S': ('2018-11-09', 'Decreto Ejecutivo 537, Suplemento del R.O. 364', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMThiOGQ2YTEtYzQ0Yy00ZGI2LTk4MDktMjIyODE5Y2Y4ZjQ3LnBkZiJ9'),
    'ro2020-243-S': ('2020-07-10', 'Decreto Ejecutivo 1093, Suplemento del R.O. 243', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiY2MwNzg4Y2MtNzYzOS00N2U0LThlZGUtYjQ2ZjdhOTFjMjI1LnBkZiJ9'),
    'ro2022-87-2S': ('2022-06-20', 'Decreto Ejecutivo 457, Segundo Suplemento del R.O. 87', c.DOCS['87-2S'][2]),  # la misma edición del Decreto 458, que rige desde otra fecha
    'ro2026-206-3S': ('2026-01-19', 'Decreto Ejecutivo 287, Tercer Suplemento del R.O. 206', c.DOCS['206-3S'][2]),
})
g.TRANSCRITAS.update({k: k for k in (D1013, D1093, D1114, D1203, D205, D788, D79, D93, D369, D590, D113, D191)} | {D457: 'rgcoplafip-87-2S', D287: 'rgcoplafip-206-3S'})


class Reglamento(g.Reglamento):
    def sin_numero(self, tras, n, clave, pagina, texto, ubicacion=None, despues=None):
        """Artículo sin número: el `n` de los que van después del artículo `tras`."""
        etiqueta = f'Art. innumerado después del {tras} ({n})'
        texto = re.sub(r'^["“]?Art(?:[íi]culo)?\.?\s?-?\s?\(?\s?(?:…|\.\s?\.\s?\.+|\.{2,})\s?\)?\s?\.?\s?-?\s*', 'Artículo (...).- ', texto.replace('…', '...'), count=1)
        if not texto.startswith('Artículo (...).- '):
            raise ValueError(f'{clave} {etiqueta}: empieza con «{texto[:50]}»')
        previo = despues or (tras if n == 1 else f'Art. innumerado después del {tras} ({n - 1})')
        self._nueva('', etiqueta, texto, clave, pagina, ubicacion or self.parte(previo)['ubicacion'], previo)
        self.partes[-1 if self.partes[-1]['etiqueta'] == etiqueta else self.partes.index(self.parte(etiqueta))]['epigrafe'] = c._titulo(texto.split('\n')[0])

    def varios(self, clave, empieza, termina, desde, hasta, cabeza=r'["“]?Art(?:[íi]culo)?\.?\s?-?\s?\(?\s?(?:…|\.\.+)'):
        """[(página, sección, texto)] de los artículos sin número que trae una orden."""
        todo, dentro, sale, seccion = g.parrafos(clave, desde, hasta), False, [], None
        for n, t, _ in todo:
            if not dentro and t.lstrip('"“ ').startswith(empieza):
                dentro = True
            elif dentro and t.startswith(termina):
                break
            if not dentro:
                continue
            if re.match(r'["“]?(?:SECCIÓN|CAPÍTULO|Capítulo|Sección) [IVX]+\b', t):
                seccion = t.strip('"“” ')
            elif re.match(cabeza, t):
                sale.append([n, seccion, t])
            elif sale:
                sale[-1][2] += '\n' + t
        else:
            raise ValueError(f'{clave}: no se halló el final «{termina}»')
        return [(n, s, g._comillas(t)) for n, s, t in sale]

    def poner(self, num, clave, pagina, texto, manual=False):
        super().poner(num, clave, pagina, texto, manual)
        self.parte(num)['derogado'] = False  # un número derogado puede volver a usarse

    def pone(self, num, clave, empieza, termina, *resto, cruda=False, **k):
        if cruda:  # la publicación trae el número sin la palabra «Artículo»
            pagina, t = pasaje(clave, empieza, termina, k['desde'], k['hasta'])
            return self._nueva(num, f'Art. {num}', f'Artículo {t}', clave, pagina, self.parte(resto[0])['ubicacion'], resto[0])
        return super().pone(num, clave, empieza, termina, *resto, **k)

    def entran(self, tras, clave, piezas, despues=None):
        """Artículos sin número que entran juntos después de `despues` (o del artículo `tras`); los que ya había se recorren."""
        previo = despues or tras
        for i, (pagina, _, t) in enumerate(piezas, 1):
            self.sin_numero(f'{tras} nuevo', i, clave, pagina, t, self.parte(previo)['ubicacion'], previo)
            previo = f'Art. innumerado después del {tras} nuevo ({i})'
        for i, p in enumerate([p for p in self.partes if re.match(rf'Art\. innumerado después del {tras} (?:nuevo )?\(', p['etiqueta'])], 1):
            p['etiqueta'] = f'Art. innumerado después del {tras} [{i}]'
        for p in self.partes:
            p['etiqueta'] = re.sub(r'\[(\d+)\]$', r'(\1)', p['etiqueta'])

    def numerados(self, clave, empieza, termina, desde, hasta, numeros, ubicacion):
        """Una sección o un título completos: cada artículo reemplaza al del mismo número o entra nuevo."""
        piezas = self.varios(clave, empieza, termina, desde, hasta, _SUELTO)
        vistos = [int(re.match(r'\D+(\d+)', t)[1]) for _, _, t in piezas]
        if vistos != list(numeros):
            raise ValueError(f'{clave}: se esperaban {numeros} y hay {vistos}')
        for num, (pagina, seccion, t) in zip(map(str, vistos), piezas):
            t = re.sub(r'^\D+\d+\.?\s?-\s*', f'Artículo {num}.- ', re.sub(r'\.\s?[-–—](?=\s)', '.-', t), count=1)
            if any(p['num'] == num for p in self.partes):
                self.poner(num, clave, pagina, t)
                self.parte(num)['ubicacion'] = ubicacion + seccion
            else:
                self._nueva(num, f'Art. {num}', t, clave, pagina, ubicacion + seccion, str(int(num) - 1))

    def suman(self, clase, clave, pagina, texto):
        """Disposiciones que se agregan a las que ya había."""
        piezas = []
        for x in texto.split('\n'):
            m = re.match(r'["“]?((?:DÉCIM[AO] )?[A-ZÁÉÍÓÚ]{5,})\s?\.\s?[-–—]?', x)
            if m:
                piezas.append([m[1].capitalize(), re.sub(r'\.\s?[–—](?=\s)', '.-', x.lstrip('"“'))])
            else:
                piezas[-1][1] += '\n' + x
        for ordinal, t in piezas:
            grupo = [p for p in self.partes if p['etiqueta'].startswith(f'Disposición {clase} ')]
            self._nueva('', f'Disposición {clase} {ordinal}', g._comillas(t).rstrip('"”').strip(), clave, self.pagina_de(clave, t, pagina), grupo[-1]['ubicacion'], grupo[-1]['etiqueta'])

    @staticmethod
    def pagina_de(clave, texto, pagina):
        """La página donde empieza ese pasaje, desde la dada."""
        return next(p for p, t, _ in g.parrafos(clave, pagina, 999) if texto[12:60] in t[:90])

    def quita(self, num, clave, pagina, motivo):
        self.deroga(num, clave, pagina, f"{'Artículo ' + num if num[0].isdigit() else 'Artículo innumerado'}.- {motivo}")


# Letras mal digitalizadas en la publicación de 2014 («rn» por «m», «l» por «t», «c» por «e») y guiones perdidos al cambiar de renglón.
# «torna de decisiones» (art. 114) se deja: el Decreto 1013 la corrige expresamente.
_LETRAS = (('Ministerio ele Finanzas', 'Ministerio de Finanzas'), ('corno parle del', 'como parte del'), (' corno ', ' como '), ('capacidad dc pago', 'capacidad de pago'), ('ob1igación', 'obligación'), ('reprograrnación', 'reprogramación'),
           ('activos de fas entidades', 'activos de las entidades'), ('lnversiónes', 'Inversiones'), ('en tos planes', 'en los planes'), ('de tos regímenes', 'de los regímenes'), ('ahorroinversión', 'ahorro-inversión'), ('económicoproductivas', 'económico-productivas'))


def _original():
    n = Reglamento('RGCOPLAFIP', NOMBRE, D489)
    for x in g.articulos(D489, 2, 31):
        cabeza, _, resto = x['texto'].partition('\n')
        if x['num']:
            t = re.sub(r'^Artículo\.? (\d+)\s?[.,]?\s?[-–]?\s*', r'Artículo \1.- ', x['texto'])
            for a, b in _LETRAS:
                t = t.replace(a, b)
            n._nueva(x['num'], f"Art. {x['num']}", t.replace('fiscal,- Las', 'fiscal.- Las'), D489, x['pagina'], x['ubicacion'])
        elif cabeza == 'DISPOSICIÓN GENERAL':
            n._nueva('', 'Disposición general Primera', resto, D489, x['pagina'], 'Disposiciones generales')
        elif cabeza == 'DISPOSICIÓN TRANSITORIA':
            n._nueva('', 'Disposición transitoria Primera', resto.split('\nDado')[0], D489, x['pagina'], 'Disposiciones transitorias')
    return n


def _decreto_1218(n):
    k = D1218
    pagina, t = pasaje(k, '“Artículo... .- En la base', 'Artículo 2.- En el segundo', 3, 3)
    n.sin_numero('70', 1, k, pagina, t)
    n.cambiar('130', k, 3, 'plazos menores a 360 días', 'plazos de hasta 360 días')
    n.cambiar('133', k, 3, 'mismos que servirán', 'este último servirá')
    n.cambiar('135', k, 3, 'del producto interno bruto (PIB).', 'del producto interno bruto (PIB); ' + pasaje(k, '“para lo cual, el cálculo', 'Artículo 5.- Suprímase', 3, 3)[1])
    n.cambiar('148', k, 3, ' previo al otorgamiento de la misma,', '')
    x = n.texto('160').split('\n')
    n.lineas('160', k, 3, 2, x[2].replace('Normas Internacionales de Información Financiera (NIIF)', 'Normas Internacionales de Contabilidad del Sector Público (NICSP)'))


_LIBRO1 = 'LIBRO I DE LA PLANIFICACIÓN PARTICIPATIVA PARA EL DESARROLLO'


def _decreto_1417(n):
    k = D1417
    pagina, t = pasaje(k, '“Artículo ….- Visión de largo plazo', 'Artículo 3.- En el Capítulo I', 3, 3)
    n.sin_numero('9', 1, k, pagina, t, n.parte('10')['ubicacion'])
    n.pone('16', k, 'Artículo 16.- De las unidades', 'Artículo 4.- En el Libro I', desde=3, hasta=3)
    for i in range(40, 62):
        n.quita(str(i), k, 3, 'Sustituido por los artículos sin número del capítulo VII que trajo el Decreto Ejecutivo 1417.')
    for i, (pagina, seccion, t) in enumerate(n.varios(k, 'CAPÍTULO VII DE LA INVERSIÓN PÚBLICA', 'Artículo 5.- En el Libro II', 3, 9), 1):
        n.sin_numero('39', i, k, pagina, t, f'{_LIBRO1} · CAPÍTULO VII DE LA INVERSIÓN PÚBLICA · {seccion}')
    orden = {'63': '2.- Sustitúyase el inciso tercero', '98': '4.- Sustitúyase', '99': '5.- Sustitúyase', '101': '6.- Sustitúyase', '102': '7.- Sustitúyase', '109': '9.- Sustitúyase', '115': '10.- Sustitúyase', '116': '11.- Sustitúyase', '119': 'DISPOSICIONES TRANSITORIAS'}
    for num, termina in orden.items():
        n.pone(num, k, f'“Artículo {num}.-', termina, desde=9, hasta=12)
    n.inciso_de('97', k, 2, 'La programación financiera de la ejecución presupuestaria anual, deberá', '3.- Sustitúyase el artículo 98', desde=10, hasta=10)
    pagina, t = pasaje(k, '“Artículo 106.- De la solicitud', '8.- Sustitúyase', 11, 12)
    n.poner('106', k, pagina, t.replace('modificaciones\npresupuestarias del plan anual de inversiones (PAI)-\nLas', 'modificaciones presupuestarias del plan anual de inversiones (PAI).- Las'))


def _decreto_58(n):
    k = D58
    n.cambiar('3', k, 6, 'el Ministerio de Finanzas y el Ministerio Coordinador de la Política Económica elaborarán', 'y el Ministerio de Economía y finanzas elaborarán')
    for p in [p['etiqueta'] for p in n.partes if re.match(r'Art\. innumerado después del (?:9|39) ', p['etiqueta'])]:
        n.quita(p, k, 6 if ' 9 ' in p else 12, 'Suprimido por el Decreto Ejecutivo 58.')
    n.pone('16', k, '“Artículo 16.- De las unidades', '6. Suprímase el Capítulo VII', desde=6, hasta=6)
    piezas = {}
    for pagina, _, t in n.varios(k, 'Capítulo VII DE LA INVERSIÓN PÚBLICA', '7. Sustitúyase el artículo 63', 6, 9, r'Art[íi]cul[oó]\.? \d+\.\s?-'):
        num = re.match(r'\D+(\d+)', t)[1]
        piezas[num] = (pagina, re.sub(r'^\D+\d+\.\s?-\s*', f'Artículo {num}.- ', t))
    if list(piezas) != [str(i) for i in range(40, 62)]:
        raise ValueError(f'Decreto 58: {list(piezas)}')
    for num, (pagina, t) in piezas.items():
        for a, b in (('Banco de Programas y Proyectos. Para', 'Banco de Programas y Proyectos.- Para'), ('(SIPeIP.).-', '(SIPeIP).-'), ('por e1 Ministerio', 'por el Ministerio'), ('la :programación', 'la programación'), ('Programas dé preinversión', 'Programas de preinversión')):
            t = t.replace(a, b)
        n.poner(num, k, pagina, t)
        n.parte(num)['derogado'] = False
    orden = {'63': '8. Sustitúyase', '97': '9. Sustitúyase', '98': '10. Sustitúyase', '99': '11. Sustitúyase', '101': '12. Sustitúyase', '102': '13. Sustitúyase', '106': '14. Sustitúyase', '109': '15. Sustitúyase', '115': '16. Sustitúyase', '116': '17. Sustitúyase', '119': 'DISPOSICIÓN GENERAL ÚNICA'}
    for num, termina in orden.items():
        n.pone(num, k, f'“Artículo {num}.-', termina, desde=9, hasta=12)
    if pasaje(k, 'DISPOSICIÓN GENERAL ÚNICA.- En todas las disposiciones del Reglamento', None, 12, 12)[0] != 12:
        raise ValueError('La disposición general del Decreto 58 no está en la página 12')
    for p in n.partes:
        t = p['versiones'][-1]['texto']
        if 'Ministerio de Finanzas' in t and not p['derogado']:
            n.poner(p['num'] or p['etiqueta'], k, 12, t.replace('Ministerio de Finanzas', 'Ministerio de Economía y Finanzas'), True)


def _decreto_248(n):
    x = n.texto('31').split('\n')
    i = next(i for i, y in enumerate(x) if y.startswith('5. '))
    x[i:] = [pasaje(D248, '“5. Elaborar y aprobar la matriz', 'DISPOSICIÓN DEROGATORIA', 6, 6)[1], *(re.sub(r'^(\d)', lambda m: str(int(m[1]) + 1), y) for y in x[i:])]
    n.poner('31', D248, 6, '\n'.join(x), True)


def _decreto_617(n):
    k = D617
    n.pone('45', k, '“Art. 45.- Definición', '2. Sustitúyase la denominación', desde=33, hasta=33)
    reglas = n.parte('68')['ubicacion'].split(' · ')[:2] + ['CAPÍTULO I DEL COMPONENTE DE POLITICA, DE LA PROGRAMACION FISCAL, Y LAS REGLAS FISCALES', 'SECCIÓN II DE LAS REGLAS FISCALES']
    for i, (pagina, _, t) in enumerate(n.varios(k, 'SECCIÓN II DE LAS REGLAS FISCALES', '4. A continuación del primer', 33, 37), 1):
        n.sin_numero('68', i, k, pagina, t, ' · '.join(reglas))
    pagina, t = pasaje(k, '“Art. (…). En la base de cálculo', '5. A continuación del artículo 91', 37, 37)
    n.sin_numero('70', 2, k, pagina, t)
    for tras, empieza, termina, desde, hasta in (('91', 'Art. (…).- Excedentes al cierre', '6. A continuación del artículo 78', 37, 38), ('78', 'Art. (...).- Marco Fiscal', '7. A continuación del artículo 99', 38, 38),
                                                 ('99', 'Art. (...).- Certificación presupuestaria del', '8. Sustitúyase el artículo 130', 38, 39), ('148', 'Art. (…).- Prohibición de gravación', '19. En el artículo 150', 41, 41)):
        for i, (pagina, _, t) in enumerate(n.varios(k, empieza, termina, desde, hasta), 1):
            n.sin_numero(tras, i, k, pagina, t)
    orden = {'130': '9. Sustitúyase', '132': '10. Sustitúyase', '133': '11. Elimínese', '135': '13. Sustitúyase', '142': '14. Sustitúyase', '143': '15. Sustitúyase', '144': '16. Refórmese', '160': '22. Sustitúyase', '162': '23. Reemplazar', '180': '24. En el segundo inciso'}
    for num, termina in orden.items():
        n.pone(num, k, f"“Art{' ' if num == '180' else '. '}{num}.-", termina, desde=39, hasta=43)
    n.quita('134', k, 40, 'Eliminado por el Decreto Ejecutivo 617.')
    n.cambiar('148', k, 41, 'un convenio de restitución de valores, a fin de que', 'un convenio de restitución de valores y un convenio de agencia fiscal, a fin de que')
    n.cambiar('150', k, 41, 'de pagos realizados por el Estado', 'que el Estado tenga que realizar pagos')
    n.inciso_de('151', k, 1, 'Cuando la ley lo permita, y previa autorización', '21. Sustitúyase', desde=42, hasta=42)
    for p in n.partes:  # numeral 16: nombre de la sección
        p['ubicacion'] = p['ubicacion'].replace('SECCIÓN VI DEL OTORGAMIENTO DE GARANTÍAS', 'SECCIÓN VI DEL OTORGAMIENTO DE GARANTÍAS Y GRAVACIÓN GLOBAL DE RENTAS')
    x = n.texto('181').split('\n')
    n.lineas('181', k, 43, 1, g.l._una(r'fideicomiso público', 'fideicomiso con recursos públicos', x[1]).rstrip('. ') + ', para lo cual emitirá una norma técnica.')


# ---------- decretos publicados como imagen o entre los grandes ----------

def _decreto_198(n):
    n.pone('109', D198, '“Artículo. 109.- De las transferencias', 'Disposición Final.-', desde=2, hasta=2)


def _decreto_501(n):
    x = n.texto('31').split('\n')
    x = [y for y in x if not y.startswith('5. ')]
    if len(x) != len(n.texto('31').split('\n')) - 1:
        raise ValueError('Art. 31: el numeral 5 no está una sola vez')
    n.poner('31', D501, 4, '\n'.join(x), True)


def _decreto_548(n):
    n.inciso_de('148', D548, 0, '“Art. 148.- Convenio de restitución', 'Disposición Final.-', desde=2, hasta=2)
    n.lineas('148', D548, 2, 0, n.texto('148').split('\n')[0].replace('Art. 148.- ', 'Artículo 148.- ', 1))


def _decreto_537(n):
    n.anotar('Art. innumerado después del 70 (1)', D537, 6, 'El Decreto Ejecutivo 537 derogó el Decreto Ejecutivo 1218, que agregó este artículo, sin decir qué pasa con las reformas ya incorporadas. El Decreto Ejecutivo 617, posterior, siguió contando este artículo como vigente.')


def _decreto_1013(n):
    k = D1013
    for num, termina in {'112': 'Artículo 2.- Sustitúyase', '113': 'Artículo 3.- En el artículo 114', '116': 'Artículo 6.- Sustitúyase', '119': 'Artículo 7.- Sustitúyase', '120': 'Artículo 8.- Sustitúyase', '121': 'Artículo 9.- Luego'}.items():
        n.pone(num, k, f'"Art. {num}.-', termina, desde=12, hasta=15)
    n.inciso_de('114', k, 0, '"Art. 114.- Objetivos', 'b) En el numeral 1', desde=12, hasta=13)
    n.lineas('114', k, 12, 0, n.texto('114').split('\n')[0].replace('Art. 114.- ', 'Artículo 114.- ', 1))
    n.cambiar('114', k, 13, 'para la torna de decisiones', 'para la toma de decisiones')
    n.cambiar('114', k, 13, 'grado de eficacia del gasto', 'grado de eficacia y eficiencia del gasto')
    n.cambiar('114', k, 13, 'medidas correctivas; y,', 'medidas correctivas ' + pasaje(k, '"desde el ámbito presupuestario', 'e) En el numeral 8', 13, 13)[1].rstrip('.') + '; y,')
    n.cambiar('114', k, 13, 'el impacto en el cumplimiento', 'el impacto del cumplimiento')
    n.inciso_de('115', k, '3. ', '"3. Políticas', 'b) Sustituir', desde=13, hasta=13)
    n.inciso_de('115', k, '5. ', '"5. Los demás', 'Artículo 5.- Sustitúyase', desde=13, hasta=13)
    a, b = n.varios(k, 'Art. ... (1)', 'DISPOSICIONES FINALES', 14, 16)
    n.sin_numero('121', 1, k, a[0], a[2].replace('Art. ... (1).- ', 'Art. (...).- '))
    n.sin_numero('121', 2, k, b[0], b[2])


def _decreto_1093(n):
    k = D1093
    n.inciso_de('142', k, -1, '"Cuando se trate de operaciones', 'Artículo 2.- Sustitúyase', 'despues', desde=12, hasta=13)
    n.poner('Art. innumerado después del 148 (2)', k, *pasaje(k, '"Artículo (...).- Excepciones', 'DISPOSICIÓN FINAL', 13, 14))


def _decreto_1114(n):
    n.pone('155.1', D1114, '"Artículo 155.1.-', 'CAPÍTULO XII', '155', desde=98, hasta=99)


_FINANZAS = 'LIBRO II DE LAS FINANZAS PÚBLICAS'
_SUELTO = r'["“]?Art(?:[íi]culo)?\.? ?(?:\d+|\(\.\.\.\))\.?\s?-'


def _decreto_1203(n):
    k = D1203
    completos = {'3': 'Artículo 2.- En el', '40': 'Artículo 4.- Deróguese', '42': 'Artículo 6.- Sus', '43': 'Artículo 7.- Sus', '46': 'Artículo 8.- A con', '47': 'Artículo 10.- Sus', '48': 'Artículo 11.- Sus', '52': 'Artículo 12.- Sus', '53': 'Artículo 13.- Sus',
                 '58': 'Artículo 14.- Sus', '62': 'Artículo 15.- Sus', '63': 'Artículo 16.- Sus', '73': 'Artículo 19.- Ree', '75': 'Artículo 20.- A con', '76': 'Artículo 22.- Sus', '77': 'Artículo 23.- Sus', '78': 'Artículo 24.- A con', '80': 'Artículo 26.- Sus',
                 '81': 'Artículo 27.- Sus', '82': 'Artículo 28.- En el', '84': 'Artículo 30.- En el', '87': 'Artículo 33.- A con', '88': 'Artículo 35.- Sus', '90': 'Artículo 36.- A con', '97': 'Artículo 38.- En el', '106': 'Artículo 41.- A con',
                 '107': 'Artículo 43.- Deróguese', '109': 'Artículo 45.- En el', '120': 'Artículo 47.- A con', '124': 'Artículo 49.- Sus', '125': 'Artículo 50.- Sus', '126': 'Artículo 51.- Sus', '127': 'Artículo 52.- Sus', '129': 'Artículo 53.- Ree',
                 '130': 'Artículo 54.- A con', '145': 'Artículo 57.- Ree', '146': 'Artículo 58.- Ree', '158': 'Artículo 59.- Ree', '180': 'Artículo 64.- A con'}
    texto = '\n'.join(t for _, t, _ in g.parrafos(k, 18, 72))
    for num, termina in completos.items():
        cabeza = re.findall(rf'(?m)^"Art(?:[íi]culo)?\.? {num}\.-', texto)
        if len(cabeza) != 1:
            raise ValueError(f'Decreto 1203, artículo {num}: {cabeza}')
        n.pone(num, k, cabeza[0], termina, desde=18, hasta=72)
    n.cambiar('33', k, 19, 'lineamientos técnicos', 'lineamientos y normas técnicas')
    n.quita('41', k, 20, 'Derogado por el Decreto Ejecutivo 1203.')
    n.quita('108', k, 56, 'Derogado por el Decreto Ejecutivo 1203.')
    n.cambiar('83', k, 49, 'Presupuesto Inicial del año anterior', 'Presupuesto codificado al 31 de diciembre del año anterior')
    n.cambiar('85', k, 49, '; y, los consejos sectoriales de política;', ';')
    n.inciso_de('86', k, 0, '"La aplicación de los clasificadores', 'Artículo 32.- Sus', 'despues', desde=49, hasta=49)
    n.inciso_de('99', k, -1, '"Respecto a los proyectos del plan', 'Artículo 39.- A con', 'despues', desde=54, hasta=54)
    n.cambiar('111', k, 57, 'en el gasto de acuerdo', 'en el egreso de acuerdo')
    n.inciso_de('162', k, 0, '"Art. 162.- Estados financieros', 'Artículo 60.- A con', desde=68, hasta=68)
    n.lineas('162', k, 68, 0, n.texto('162').split('\n')[0].replace('Art. 162.- ', 'Artículo 162.- ', 1))

    # Capítulo I del título II: entra completo en lugar del anterior
    for p in [p for p in n.partes if p['etiqueta'].startswith('Art. innumerado después del 68 ')]:
        n.quita(p['etiqueta'], k, 29, 'Sustituido por el capítulo I que trajo el Decreto Ejecutivo 1203.')
        p['etiqueta'] = p['etiqueta'].replace('innumerado después', 'innumerado del Decreto 617 después')
    base = ' · '.join(n.parte('68')['ubicacion'].split(' · ')[:2])
    capitulo, i = f'{base} · CAPÍTULO I DEL COMPONENTE DE POLÍTICA Y PROGRAMACIÓN FISCAL', 0
    for pagina, seccion, t in n.varios(k, 'CAPÍTULO I DEL COMPONENTE DE POLÍTICA Y PROGRAMACIÓN', 'Artículo 18.- Sus', 29, 40, _SUELTO):
        donde = f'{capitulo} · {seccion}' if seccion.startswith('SECCIÓN') else capitulo
        num = re.match(r'\D+(\d+)', t[:20])
        if num:
            n.poner(num[1], k, pagina, re.sub(r'\.\s?-(?=\s)', '.-', t))
            n.parte(num[1])['ubicacion'] = donde
        else:
            i += 1
            n.sin_numero('68', i, k, pagina, t, donde)

    for tras, empieza, termina, desde, hasta in (('46', 'Artículo (...).- Programa de preservación', 'Artículo 9.- Sus', 22, 23), ('75', 'Artículo (...).- Plazos de entrega', 'Artículo 21.- Sus', 42, 44), ('78', 'Artículo (...).- Techos', 'Artículo 25.- Sus', 45, 46),
                                                 ('87', 'Artículo (...).- Anexos', 'Artículo 34.- Sus', 50, 50), ('91', 'Artículo (...).- Asignación', 'Artículo 37.- Sus', 52, 53), ('105', 'Artículo (...).- Modificaciones al Pres', 'Artículo 40.- Sus', 54, 55),
                                                 ('106', 'Artículo (...).- Inclusión', 'Artículo 42.- Sus', 55, 56), ('121', 'Artículo (...).- Seguimiento', 'Artículo 48.- Sus', 58, 58), ('132', 'Artículo (...).- Manejo', 'Artículo 55.- En el', 61, 63),
                                                 ('165', 'Artículo (...).- De la depuración', 'Artículo 61.- A con', 68, 69), ('166', 'Artículo (...).- Ámbito', 'Artículo 62.- A con', 69, 71), ('176', 'Artículo (...).- Pago', 'Artículo. 63.- Ree', 71, 71),
                                                 ('180', 'Artículo (...).- Límite', 'Artículo 65.- Sus', 72, 73)):
        n.entran(tras, k, n.varios(k, empieza, termina, desde, hasta))

    # Sección II del endeudamiento, título III y título IV: entran completos
    seccion_ii = ' · '.join([*n.parte('133')['ubicacion'].split(' · ')[:3], ''])
    n.numerados(k, 'SECCIÓN II ESTADOS AGREGADOS', 'Artículo 56.- Ree', 63, 66, range(133, 137), seccion_ii)
    for num in ('137', '138', '139'):
        n.quita(num, k, 63, 'La sección que lo contenía fue sustituida por el Decreto Ejecutivo 1203.')
    n.numerados(k, 'SECCIÓN I DEL LIBRE ACCESO', 'Artículo 66.- A con', 73, 85, range(183, 212), f'{_FINANZAS} · TÍTULO III DE LA TRANSPARENCIA FISCAL · ')
    n.numerados(k, 'SECCIÓN I DE LAS DEFINICIONES', 'Artículo 67.- Ag', 85, 102, range(212, 248), f'{_FINANZAS} · TÍTULO IV DE LAS REGLAS FISCALES · ')
    n.suman('general', k, *pasaje(k, 'SEGUNDA.- Para emisiones', 'Art. 68.- Ag', 102, 102))
    n.suman('transitoria', k, *pasaje(k, 'SEGUNDA.— En desarrollo', 'DISPOSICIONES FINALES', 102, 105))


def _decreto_205(n):
    k = D205
    n.pone('48', k, '"Art. 48.- Priorización', 'Artículo 2.- Sustitúyase', desde=19, hasta=20)
    n.pone('106', k, '"Art. 106.- De la solicitud', 'Artículo 3.- Inclúyase', desde=20, hasta=20)
    n.entran('106', k, n.varios(k, 'Artículo (...).- Actualización', 'DISPOSICIONES TRANSITORIAS', 21, 21))


def _decreto_457(n):
    pagina, t = pasaje(D457, '"Actualización de dictamen de prioridad', 'DISPOSICIONES TRANSITORIAS', 14, 15)
    n.poner('106', D457, pagina, f'Artículo 106.- {t}')


def _decreto_788(n):
    k, x = D788, 'Art. innumerado después del 68 ({})'
    riesgo = {}
    for i in range(1, 60):
        try:
            riesgo[n.parte(x.format(i))['epigrafe'].split('.')[0]] = x.format(i)
        except ValueError:
            break

    def de(nombre):
        halladas = [e for t, e in riesgo.items() if t.startswith(nombre)]
        if len(halladas) != 1:
            raise ValueError(f'Decreto 788: {len(halladas)} artículos «{nombre}» en {list(riesgo)}')
        return halladas[0]

    def cuerpo(nombre, empieza, termina, desde, hasta):  # cambia el texto y conserva el título del artículo
        pagina, t = pasaje(k, empieza, termina, desde, hasta)
        n.poner(de(nombre), k, pagina, n.texto(de(nombre))[:len('Artículo (...).- ')] + n.parte(de(nombre))['epigrafe'].rstrip('.') + '.- ' + t, True)

    t = pasaje(k, 'y para el pago de obligaciones exigibles', '2. En el Título II', 67, 67)[1].rstrip('"”. ')
    n.cambiar('Art. innumerado después del 46 (1)', k, 67, 'riesgos contingentes. Este programa', f'riesgos contingentes {t}. Este programa')
    cuerpo('Lineamientos para la Política', '"Los lineamientos generales', '2.2. Sustitúyase', 68, 68)
    n.inciso_de(de('Coordinación para la gestión'), k, 1, '"En cada entidad de la administración', '3. A continuación', desde=68, hasta=68)
    n.inciso_de(de('Del levantamiento'), k, 1, '"Las unidades o responsables', '5. Sustitúyase', desde=69, hasta=69)
    cuerpo('Medición y monitoreo', '"Fase del ciclo de la gestión', '7. Sustitúyase', 70, 70)
    cuerpo('Emisión de acciones', '"Fase del ciclo en la cual se preparan', '8. Sustitúyase', 70, 72)
    cuerpo('Reporte de la materialización', '"Fase del ciclo en la cual se presenta', '9. En el primer', 72, 72)
    y = n.texto(de('Transparencia')).split('\n')
    if y[0].count('metodología') != 1:
        raise ValueError('Transparencia: «metodología» no está una sola vez en el primer inciso')
    n.lineas(de('Transparencia'), k, 72, 0, y[0].replace('metodología', 'normativa'))
    ultimo = x.format(len(riesgo))
    n.entran('68', k, n.varios(k, 'Artículo (...).- Dictamen.-', '11. En el Título II', 72, 81), ultimo)
    n.entran('68', k, n.varios(k, 'Artículo (...).- Registro', '4. Sustitúyase', 68, 69), de('Coordinación para la gestión'))

    pagina, t = pasaje(k, '"Además, dentro del presupuesto', '11.2. Sustitúyase', 81, 81)
    y = n.texto('87').split('\n')
    n.lineas('87', k, pagina, -1, f'{y[-1]} {t}')
    n.anotar('87', k, pagina, 'El Decreto Ejecutivo 788 manda agregar la última oración «a continuación del punto final del inciso cuarto», pero el artículo solo tenía tres incisos; aquí va al final del último.')
    n.inciso_de('Art. innumerado después del 91 (1)', k, 0, '"El ente rector de las finanzas públicas deberá incluir', '12. Incorpórese', cuantos=2, desde=81, hasta=82)
    y = n.texto('Art. innumerado después del 91 (1)')
    n.poner('Art. innumerado después del 91 (1)', k, 81, 'Artículo (...).- Asignación presupuestaria para contingencias fiscales.- ' + y, True)
    n.entran('91', k, n.varios(k, 'Artículo (...).- Mecanismos de pago', '13. A continuación', 82, 84), 'Art. innumerado después del 91 (2)')
    n.suman('general', k, *pasaje(k, '"QUINTA.- Las empresas', '14. A continuación', 84, 84))
    n.suman('transitoria', k, *pasaje(k, '"NOVENA.- En todos', 'Disposiciones Derogatorias', 84, 86))


def _hasta_hoy(n):
    n.inciso_de('81', D79, -1, '"En el caso de elecciones anticipadas', None, 'antes', desde=24, hasta=24)
    k = D93
    n.pone('48.1', k, '"Art. 48.1.-', 'Artículo 2.- Sus', '48', desde=21, hasta=22)
    n.pone('106', k, '"Art. 106.-', 'Artículo 3.- A con', desde=22, hasta=22)
    n.pone('106.1', k, '"Art. 106.1.-', 'Artículo 4.- A con', '106', desde=22, hasta=23)
    n.pone('108', k, '"Art. 108.-', 'DISPOSICIÓN DEROGATORIA', desde=23, hasta=23)
    n.quita('Art. innumerado después del 106 (1)', k, 23, 'Derogado por el Decreto Ejecutivo 93.')
    n.pone('89.1', D369, '"89.1.- Donaciones', 'Artículo 2.- Ag', '89', desde=6, hasta=6, cruda=True)
    n.pone('89.2', D590, '"Artículo 89.2.-', None, '89.1', desde=5, hasta=5)
    k = D113
    n.pone('52', k, '"Art. 52.-', 'B).- Posterior', desde=4, hasta=5)
    n.pone('52.1', k, '"Art. 52.1.-', 'C).- Elimínese', '52', desde=5, hasta=5)
    n.quita('57', k, 5, 'Eliminado por el Decreto Ejecutivo 113.')
    n.pone('106', k, '"Art. 106.-', 'E).- A continuación', desde=5, hasta=6)
    n.suman('general', k, *pasaje(k, '"SÉPTIMA.-', 'DISPOSICIÓN GENERAL', 6, 6))
    n.suman('general', D191, *pasaje(D191, '"OCTAVA.-', 'SEGUNDA.- En el Reglamento', 49, 49))
    ultimo = [p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Art. innumerado después del 75 ')][-1]
    n.entran('75', D287, n.varios(D287, 'Artículo (...).- Operaciones del Banco', 'DISPOSICIONES GENERALES', 32, 32), ultimo)


def rgcoplafip():
    n = _original()
    for paso in (_decreto_1218, _decreto_1417, _decreto_58, _decreto_198, _decreto_248, _decreto_501, _decreto_548, _decreto_537, _decreto_617, _decreto_1013, _decreto_1093, _decreto_1114, _decreto_1203, _decreto_205, _decreto_457, _decreto_788, _hasta_hoy):
        paso(n)
    return n
