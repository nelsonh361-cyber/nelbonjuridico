"""Código Orgánico General de Procesos (Suplemento del R.O. 506, 22/05/2015), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-CLAVE-cogep.txt`.
"""
import re

import consolidar as c
from cambios_coescop import Codigo, parrafos, pasaje
from cambios_coescop import transcrito as _transcrito

NOMBRE = 'Código Orgánico General de Procesos'
O, R15, APP, IDEAS, S17 = 'ro2015-506-S', 'ro2015-539', '652-S', '899-S', 'ro2017-1-EC'
N21, COA, N50, N104, FOM = 'ro2017-21-S', '31-2S', 'ro2017-50', 'ro2017-104-S', '309-S'
L19, T20, S21, D21, F21 = 'ro2019-517-S', 'ro2020-345-S', 'ro2021-137-EC', 'ro2021-452-5S', 'ro2021-587-3S'
N22, S22, T23, N23, N24, N25 = 'ro2022-71', 'ro2022-53-EC', 'ro2023-245-3S', 'ro2023-303-S', 'ro2024-554-2S', 'ro2025-23'
INTEG, N69, N113, S52, CONTRA = '68-3S', 'ro2025-69', 'ro2025-113-2S', '96-EC', '140-4S'
S19, M24, N236, N340, A26, T26 = 'ro2017-19-EC', 'ro2024-471-S', 'ro2026-236', 'ro2026-340-6S', 'ro2026-347-8S', 'ro2026-392-9S'
_V, _N = c.CORTE, c.CORTE.replace('eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoi', 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAi')
c.DOCS.update({
    O: ('2015-05-22', 'Suplemento del R.O. 506', _V + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    S17: ('2017-05-31', 'Sentencia 012-17-SIN-CC, Edición Constitucional del R.O. 1', _V + 'MDk0M2UyMjYtZmY3Yy00MjJiLTk4ZWItNzFjZGE0MjYyZmFlLnBkZiJ9'),
    R15: ('2015-07-09', 'Resolución 07-2015 de la Corte Nacional de Justicia, R.O. 539', _V + 'OWUzYzFhMTEtZDY3Yi00NmRkLWFhNGUtMjA5NjkwNmU4ZGZlLnBkZiJ9'),
    N21: ('2017-06-23', 'Resoluciones 07-2017 y 12-2017 de la Corte Nacional de Justicia, Suplemento del R.O. 21', _V + 'ODc3N2JiYWYtMWIwMS00YWNmLWE3NzctNGRjNTUwZTZlZjQ5LnBkZiJ9'),
    N50: ('2017-08-03', 'Resolución 14-2017 de la Corte Nacional de Justicia, R.O. 50', _V + 'ZmQzYmVjMmItMGE5NC00YjMzLTgwZTQtYTkxYmRlMmY1NDJjLnBkZiJ9'),
    N104: ('2017-10-20', 'Resolución 15-2017 de la Corte Nacional de Justicia, Suplemento del R.O. 104', _V + 'Nzc3NjY1MGItYjAyNC00OTJiLTg1OGItMDMwYzk0MTk3MmZmLnBkZiJ9'),
    S19: ('2017-11-14', 'Sentencia 006-17-SCN-CC, Edición Constitucional del R.O. 19', _V + 'MzAyYTVmMTgtMGEyOC00YWFmLTgyZDQtY2FjY2FlZjhlOTk3LnBkZiJ9'),
    L19: ('2019-06-26', 'Ley reformatoria del Código Orgánico General de Procesos, Suplemento del R.O. 517', _V + 'NDgzM2ZhYzQtYzYwZS00MjEzLWFhY2ItMTUyNWMzMmM5NWFjLnBkZiJ9'),
    T20: ('2020-12-08', 'Ley reformatoria del Código Orgánico de la Función Judicial, Suplemento del R.O. 345', _N + 'ZjAwYzc1NTctY2U5MS00ODY3LTkyMmEtM2M3ZTFiOTE2ZDdiLnBkZiJ9'),
    S21: ('2021-02-23', 'Sentencia 92-15-IN/21, Edición Constitucional del R.O. 137', _N + 'NGNjYzFkZDQtOTg1Yi00NTMzLThjNTMtYTYyNTQ1MzRmZGVlLnBkZiJ9'),
    D21: ('2021-05-14', 'Ley de la Defensoría Pública y Ley de Extinción de Dominio, Quinto Suplemento del R.O. 452', _V + 'NzE1OWU4NzctZDI2OS00ZDBjLWJlNTctOTk0YzRiNzU0MTAyLnBkZiJ9'),
    F21: ('2021-11-29', 'Ley para el Desarrollo Económico y Sostenibilidad Fiscal, Tercer Suplemento del R.O. 587', _V + 'M2E4YTNiNTktNzQ0My00ZmU0LWFlMmMtOWZjNjljODI1MDhkLnBkZiJ9'),
    N22: ('2022-05-27', 'Resolución 05-2022 de la Corte Nacional de Justicia, R.O. 71', _V + 'OTY4MmU1M2QtZTEzZS00NDU0LWE1YmItMmRkM2I0MjcxOTgxLnBkZiJ9'),
    S22: ('2022-07-15', 'Sentencia 36-16-IN y acumulados/22, Edición Constitucional del R.O. 53', _V + 'NjBlOTY4NzktMzMzOS00NDI0LTllMDktYTY1ZTA0YWE4NWEzLnBkZiJ9'),
    T23: ('2023-02-07', 'Ley para la Transformación Digital y Audiovisual, Tercer Suplemento del R.O. 245', _V + 'N2U1MmIzZDctMGJhNS00YzU4LWE0NzQtMDBlMTlmY2JlMTI3LnBkZiJ9'),
    N23: ('2023-05-04', 'Resolución 05-2023 de la Corte Nacional de Justicia, Suplemento del R.O. 303', _V + 'M2JlNTM4MjctNGRkMC00ZjM2LThjNTctN2M2NjM2MGEwNDI5LnBkZiJ9'),
    M24: ('2024-01-05', 'Ley de Salud Mental, Suplemento del R.O. 471', _V + 'ZGU1NjI0MjctNTlhMy00NTNiLWEwMzUtZGNjNjNhYTA0NzU5LnBkZiJ9'),
    N24: ('2024-05-09', 'Resolución 07-2024 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 554', _V + 'OTY1OTIxNTItYWNhNy00MzgzLThkZDUtNGQ4MzkyOTVlNzRkLnBkZiJ9'),
    N25: ('2025-04-22', 'Resoluciones 05-2025 y 06-2025 de la Corte Nacional de Justicia, R.O. 23', _V + 'OTAzNzQ4YzktMzNmMi00OWQ0LTkxMzMtZTFkODNkMTM0OTAwLnBkZiJ9'),
    N69: ('2025-06-27', 'Resoluciones 09-2025 y 11-2025 de la Corte Nacional de Justicia, R.O. 69', _V + 'OWMwYzkyNTYtM2UwNS00OTE1LTliNWYtNmE1MWQyYmIxN2U4LnBkZiJ9'),
    N113: ('2025-08-29', 'Resolución 15-2025 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 113', _V + 'Mzg0MjYwMzMtN2YyMi00ODk0LWJkMTUtN2EyZjRiMGFiMzc2LnBkZiJ9'),
    N236: ('2026-03-04', 'Resolución 02-2026 de la Corte Nacional de Justicia, R.O. 236', _V + 'MmQ3YjFmNzQtNTAwYi00YzAxLTgyNGUtMGE0NTdiM2I0MWM1LnBkZiJ9'),
    N340: ('2026-08-04', 'Resolución 07-2026 de la Corte Nacional de Justicia, Sexto Suplemento del R.O. 340', _V + 'NDNkMTM3NWYtNzgxZi00ZTA3LTk3OWItMWEyMjUxZjkwYmZhLnBkZiJ9'),
    A26: ('2026-08-14', 'Ley para la Agilización de la Adopción, Octavo Suplemento del R.O. 347', _V + 'NDBjNGU4MmUtMjdjMi00MjgwLTg3OWQtMTVkYjA1OGI5YjBkLnBkZiJ9'),
    T26: ('2026-10-19', 'Ley reformatoria del Código Tributario, Noveno Suplemento del R.O. 392', _V + 'NzI2MjZkZTUtZTIzMi00MmQ3LWI4ZGYtMzM5NDlkMjk3YWRmLnBkZiJ9'),
})
if c.RIGE.setdefault(O, '2016-05-22') != '2016-05-22':
    raise ValueError(f'{O}: otro programa le puso otra fecha de vigencia ({c.RIGE[O]})')

# Disposición final Segunda (página 71): rige a los doce meses, salvo lo que ella nombra. Qué artículos son, por el nombre de su capítulo.
AL_PUBLICARSE = [*map(str, range(53, 65)), *map(str, range(245, 250)), 'Disposición reformatoria Segunda', 'Disposición reformatoria Décimo Quinta', 'Disposición reformatoria Décimo Sexta',
                 'Disposición derogatoria Cuarta', 'Disposición derogatoria Décimo Tercera', 'Disposición final Segunda']  # citación, abandono, Función Judicial, Ley Notarial y Arbitraje
A_LOS_180_DIAS = [*map(str, range(395, 414))]  # el remate: 22 de mayo de 2015 más ciento ochenta días
DIA_REMATE = '2015-11-18'


# ---------- piezas ----------

def transcrito(clave, empieza, termina=None):
    return _transcrito(clave, empieza, termina, sufijo='-cogep')


def _una(t, viejo, nuevo, veces=1):
    if t.count(viejo) != veces:
        raise ValueError(f'«{viejo[:70]}» aparece {t.count(viejo)} veces')
    return t.replace(viejo, nuevo)


def _l19(empieza, termina, desde=2, hasta=8):
    return pasaje(L19, empieza, termina, desde, hasta)


def _t23(empieza, termina):
    return pasaje(T23, empieza, termina, 29, 36, medio=None, tope=75, salto=1.6)


def dice(clave, frase, pagina, **k):
    """La frase de una orden debe estar en esa página de la publicación; devuelve la página."""
    junto = re.sub(r'\s+', ' ', ' '.join(t for _, t in parrafos(clave, pagina, pagina, **k)))
    if frase not in junto:
        raise ValueError(f'{clave}, página {pagina}: no está «{frase[:80]}»')
    return pagina


class Procesos(Codigo):
    def __init__(self):
        todo = parrafos(O, 5, 71)
        inicio = next(i for i, (_, t) in enumerate(todo) if t.startswith('LIBRO I NORMAS GENERALES'))
        sale = []
        for n, t in todo[inicio:]:
            if ' conforme a este Código 4. La o el juzgador, de manera' in t:  # página 41: el numeral 4 quedó en el mismo párrafo
                a, b = t.split(' 4. La o el juzgador, de manera')
                sale += [(n, a), (n, '4. La o el juzgador, de manera' + b)]
            else:
                sale.append((n, t))
        super().__init__('COGEP', NOMBRE, O, sale, r'Dado y suscrito')
        for dia, partes in (('2015-05-22', AL_PUBLICARSE), (DIA_REMATE, A_LOS_180_DIAS)):
            for x in partes:
                self.parte(x)['versiones'][0]['desde'] = dia

    def rotula(self, num, clave, hallado, tras=None):
        """El artículo completo, con cualquiera de las formas en que las reformas escriben su rótulo."""
        pagina, t = hallado
        t, veces = re.subn(r'^(?:Art[íi]culo|Art)\s*[.\-–\s]*' + re.escape(num) + r'\s*\.?\s*[-–]*\s*', f'Artículo {num}.- ', t, count=1)
        if not veces:
            raise ValueError(f'COGEP {num}: el texto empieza con «{t[:60]}»')
        if tras:
            self._nueva(num, f'Art. {num}', t, clave, pagina, self.parte(tras)['ubicacion'], tras)
        else:
            self.poner(num, clave, pagina, t)

    def contenido(self, num, clave, hallado):
        """La orden cambia el contenido y no repite el número ni el nombre: los conserva."""
        cabeza = re.match(rf'Artículo {re.escape(num)}\.- [^.]+\.(?:- ?| )', self.texto(num))
        self.poner(num, clave, hallado[0], cabeza[0] + hallado[1])

    def primero(self, num, clave, hallado):
        """Cambia el primer inciso, que ya trae su rótulo."""
        pagina, t = hallado
        t, veces = re.subn(r'^(?:Art[íi]culo|Art)\s*[.\-–\s]*' + re.escape(num) + r'\s*\.?\s*[-–]*\s*', f'Artículo {num}.- ', t, count=1)
        if not veces:
            raise ValueError(f'COGEP {num}: el inciso empieza con «{t[:60]}»')
        self.lineas(num, clave, pagina, 0, t)

    def en(self, num, clave, pagina, i, viejo, nuevo):
        """Cambia una frase dentro de un solo inciso."""
        x = self.texto(num).split('\n')
        if isinstance(i, str):
            iguales = [n for n, y in enumerate(x) if y.startswith(i)]
            if len(iguales) != 1:
                raise ValueError(f'COGEP {num}: {len(iguales)} incisos empiezan con «{i}»')
            i = iguales[0]
        self.lineas(num, clave, pagina, i, _una(x[i], viejo, nuevo))

    def anotar(self, num, clave, pagina, texto):
        """Interpretar un artículo no es reformarlo: no mueve la fecha de la última reforma."""
        fecha, vistas = self.fecha, list(self.fuentes)
        super().anotar(num, clave, pagina, texto)
        self.fecha, self.fuentes = fecha, vistas if clave in vistas else [*vistas, clave]


# ---------- antes de regir, y hasta 2018 ----------

def _hasta_2018(n):
    # La Ley de Asociaciones Público-Privadas cambió el artículo 329 antes de que empezara a regir: su primer texto nunca rigió.
    dice(APP, 'Primera.- Deróguense en el artículo 329 del Código Orgánico General de Procesos, la frase: “Serán ejecutables, desde que se encuentren firmes o se hallen ejecutoriados.”, y el último inciso.', 17)
    v = n.parte('329')['versiones'][0]
    primero, ultimo = v['texto'].split('\n')
    v['texto'], v['manual'] = _una(primero, ' Serán ejecutables, desde que se encuentren firmes o se hallen ejecutoriados.', ''), True
    n.anotar('329', APP, 17, f'La Ley de Asociaciones Público-Privadas derogó, antes de que este artículo empezara a regir, dos partes del texto publicado el 22 de mayo de 2015: la frase «Serán ejecutables, desde que se encuentren firmes o se hallen ejecutoriados.» y el último inciso, que decía: «{ultimo}»')

    pagina, t = pasaje(IDEAS, 'Artículo (…).- Providencias preventivas', 'DÉCIMA SEGUNDA.-', 112, 113)
    n.tras('133', 'Art. innumerado después del 133', t, IDEAS, pagina)
    n.parte('Art. innumerado después del 133')['epigrafe'] = 'Providencias preventivas en materia de propiedad intelectual'
    n.rotula('137', S17, transcrito(S17, 'Art. 137.-'))
    n.parte('137')['versiones'][-1]['fuente']['pagina'] = 75

    # El Código Orgánico Administrativo, publicado el 7 de julio de 2017, rige desde el 7 de julio de 2018.
    k = COA
    for num, nuevo, sigue in (('14', '14A', '2. Agrégase en el artículo 53'), ('370', '370A', '6. Añádase como')):
        pagina, t = pasaje(k, f'Artículo {num} A.-', sigue, 47, 48)
        n._nueva(nuevo, f'Art. {nuevo}', _una(t, f'Artículo {num} A.- ', f'Artículo {nuevo}.- '), k, pagina, n.parte(num)['ubicacion'], num)
    n.linea('53', k, -1, pasaje(k, 'Toda citación deberá ser publicada', '3. Sustitúyese', 47, 48), 'despues')
    n.linea('326', k, '4. ', pasaje(k, '4. Las especiales de:', '4. Sustitúyese', 47, 48), cuantos=7)
    n.completo('327', k, pasaje(k, 'Artículo 327.-', '5. A continuación', 47, 48))
    pagina, t = pasaje(k, 'CUARTA.- Cuando las leyes se refieran', 'SEGUNDA.- Refórmase', 47, 48)
    n.tras('Disposición general Tercera', 'Disposición general Cuarta', t, k, pagina)

    k = FOM
    pagina = dice(k, 'SEGUNDA.- Elimínese en los artículos 102 al 106 del Código Orgánico General de Procesos – COGEP las palabras “laudo arbitral”. Déjese sin efecto la Disposición Derogatoria Décima Tercera del COGEP', 32)
    for num in ('102', '103', '104', '105', '106'):
        t = n.texto(num)
        for a, b in ((', laudos arbitrales y actas', ' y actas'), (', laudo arbitral o acta', ' o acta'), (' y laudos arbitrales', ''), (', laudos y actas', ' y actas')):
            t = t.replace(a, b)
        if 'laudo' in t:
            raise ValueError(f'COGEP {num}: quedan laudos: {t[max(0, t.index("laudo") - 60):][:120]}')
        n.poner(num, k, pagina, t, True)
    n.deroga('Disposición derogatoria Décimo Tercera', k, pagina, 'Disposición derogatoria Décimo Tercera.- Sin efecto por la disposición derogatoria Segunda de la Ley para el Fomento Productivo.')


# ---------- la ley reformatoria de 2019 ----------

def _de_2019(n):
    k = L19  # rige desde su publicación (disposición final)
    n.linea('9', k, -1, _l19('En materia contractual, cuando existan', 'Artículo 2.-'), 'despues')
    n.linea('10', k, -1, _l19('Cuando se trate de demandas en contra', 'Artículo 3.-'))
    n.en('16', k, dice(k, 'Agregase en el primer párrafo del artículo 16, después de la palabra “preliminar”, la frase: “o hasta en la primera fase de la audiencia única,”', 2), 0, 'hasta en la audiencia preliminar,', 'hasta en la audiencia preliminar o hasta en la primera fase de la audiencia única,')
    n.primero('19', k, _l19('Art. 19.-', 'Artículo 5.-'))
    n.rotula('27', k, _l19('Art. 27.-', 'Artículo 6.-'))
    n.rotula('28', k, _l19('Art. 28.-', 'Artículo 7.-'))
    n.rotula('36', k, _l19('Art. 36.-', 'Artículo 8.-'))
    n.rotula('42', k, _l19('Art. 42.-', 'Artículo 9.-'))
    n.rotula('43', k, _l19('Art. 43.-', 'Artículo 10.-'))
    pagina, t = _l19('en su domicilio, residencia, lugar de trabajo', 'Artículo 11.-')
    n.en('55', k, pagina, 0, 'en su domicilio o residencia a cualquier persona de la familia.', t.rstrip('.') + '.')
    n.linea('56', k, 4, _l19('Para el caso anterior se adjuntará', 'Artículo 12.-'))
    n.en('58', k, dice(k, 'Eliminase en el artículo 58, luego de la palabra “desconocidos”, la frase: “cuya residencia sea imposible determinar.”', 3), 0, 'desconocidos cuya residencia sea imposible determinar se citará', 'desconocidos se citará')
    n.rotula('60', k, _l19('Art. 60.-', 'Artículo 14.-'))
    n.linea('64', k, '4. ', _l19('4. Interrumpir la prescripción.', 'Artículo 15.-'))
    n.rotula('68.1', k, _l19('Artículo 68.1.-', 'Artículo 16.-'), '68')
    pagina, t = _l19('Si comparece la parte actora sin su defensor', 'Artículo 17.-')
    n.en('87', k, pagina, '1. ', 'su inasistencia se entenderá como abandono.', 'su inasistencia se entenderá como abandono. ' + t)
    # La orden dice «el número 2», pero el texto que trae es el número 7 y habla de lo mismo que el 7: es ese el que se cambia (página 3).
    n.linea('122', k, '7. ', _l19('7. La recepción de declaraciones testimoniales', 'Artículo 18.-'))
    n.rotula('137', k, _l19('Art. 137.-', 'Artículo 19.-'))
    n.rotula('146', k, _l19('Artículo 146.-', 'Artículo 20.-'))
    # El artículo 21 de la ley manda agregar «o única…» en el primer párrafo del 148, y el texto del artículo 20 ya trae esa frase: no se repite.
    n.rotula('148', k, _l19('Art. 148.-', 'Artículo 21.-'))
    n.linea('151', k, 2, _l19('Deberá además deducir todas las excepciones', 'Artículo 23.-'))
    n.linea('153', k, '2. ', _dos_del_153())
    n.linea('153', k, '3. ', _l19('3. Falta de legitimación en la causa o incompleta', 'Artículo 24.-'))
    pagina = dice(k, 'Agregase en los artículos 156, 159 párrafo cuarto, 174 párrafo primero y 188, después de la palabra “juicio”, la frase:', 5)
    for num, i in (('156', 0), ('159', 3), ('174', 0), ('188', 0)):
        n.en(num, k, pagina, i, 'en la audiencia de juicio', 'en la audiencia de juicio o en la segunda fase de la audiencia única')
    n.linea('156', k, 0, _l19('En ningún caso se archivarán la contestación', 'Artículo 26.-'), 'despues')
    pagina = dice(k, 'la palabra “podrá” por “deberá” y agregase a continuación de la frase: “otro efecto”, el siguiente texto: “La falta de contestación se tendrá como negativa de los fundamentos de la demanda.”', 5)
    n.en('157', k, pagina, 0, 'podrá', 'deberá')
    n.en('157', k, pagina, 0, 'le atribuya otro efecto.', 'le atribuya otro efecto. La falta de contestación se tendrá como negativa de los fundamentos de la demanda.')
    pagina = dice(k, 'Agregase en el segundo párrafo del artículo 160, 163 número 1 y 177 número 4, después de la palabra “preliminar”, la frase: “o en la segunda fase de la audiencia única.”', 5)
    for num, i in (('160', 1), ('163', '1. '), ('177', '4. ')):
        n.en(num, k, pagina, i, 'audiencia preliminar', 'audiencia preliminar o en la segunda fase de la audiencia única')
    n.linea('169', k, 2, _l19('La o el juzgador ordenará a las partes que pongan', 'Artículo 29.-'))
    n.linea('169', k, -1, _l19('En los procesos contencioso tributario y contencioso administrativo, cuando el administrado', 'Artículo 30.-'), 'despues')
    pagina = dice(k, 'Agregase en los artículos 166, 181, 196 párrafo primero, 198, 202 párrafo segundo, 222 párrafo primero, 223 párrafo segundo, después de la palabra “juicio”, la frase: “o única.”', 5)
    for num, i in (('166', 0), ('181', 0), ('196', 0), ('198', 0), ('202', 1), ('222', 0), ('223', 1)):
        n.en(num, k, pagina, i, 'audiencia de juicio', 'audiencia de juicio o única')
    n.linea('204', k, 1, _l19('La prueba documental de gran volumen, duración', 'Artículo 32.-'))
    n.en('234', k, dice(k, 'Agregase en el número 1 del artículo 234, después de la frase “se realiza en”, la frase: “la audiencia única.”', 5), '1. ', 'se realiza en audiencia preliminar', 'se realiza en la audiencia única, audiencia preliminar')
    pagina, t = _l19('La demanda deberá ser devuelta aún sin estar', 'Artículo 34.-')
    n.poner('236', k, pagina, n.texto('236') + ' ' + t, True)
    n.rotula('245', k, _l19('Artículo 245. Procedencia', 'Artículo 35.-'))
    n.rotula('247', k, _l19('Art. 247.-', 'Artículo 36.-'))
    n.linea('248', k, 0, _l19('El abandono no podrá ser declarado', 'Artículo 37.-'), 'despues')
    n.rotula('249', k, _l19('Artículo.- 249.', 'Artículo 38.-'))
    n.rotula('256', k, _l19('Artículo. 256.-', 'Artículo 39.-'))
    n.rotula('257', k, _l19('Artículo. 257.-', 'Artículo 40.-'))
    n.primero('258', k, _l19('Artículo. 258.-', 'Artículo 41.-'))
    n.linea('263', k, -1, _l19('La adhesión será sustanciada', 'Artículo 42.-'), 'despues')
    n.en('266', k, dice(k, 'la frase “dentro del término de diez días”, por el siguiente texto: “dentro del término de treinta días”', 6), -1, 'dentro del término de diez días', 'dentro del término de treinta días')
    n.rotula('270', k, _l19('Art. 270.-', 'Artículo 44.-'))
    pagina, t = _l19('Cuando se case la sentencia por el caso previsto', 'Artículo 45.-')
    n.lineas('273', k, pagina, '3. ', next(x for x in n.texto('273').split('\n') if x.startswith('3. ')) + ' ' + t)
    n.linea('283', k, -1, _l19('Si se admite el recurso de hecho, deberá', 'Artículo 46.-'), 'despues')
    n.linea('294', k, '3. ', _l19('3. La o el juzgador ofrecerá la palabra', 'Artículo 47.-'))
    n.linea('304', k, '1. ', _l19('1. La máxima autoridad, el representante legal', 'Artículo 48.-'))
    n.linea('306', k, '5. ', _l19('5. En las acciones contencioso tributarias', 'Artículo 49.-'))
    n.linea('308', k, 0, _l19('En ningún caso se archivará la demanda una vez', 'Artículo 50.-'), 'despues')
    n.rotula('317', k, _l19('Art. 317.-', 'Artículo 51.-'))
    pagina, t = _l19('Cuando el acto administrativo produzca daños irremediables', 'Artículo 52.-')
    n.lineas('330', k, pagina, 0, _una(t, 'ser objeto.”', 'ser objeto.'), 'despues')
    n.linea('332', k, '6. ', _l19('6. Las controversias relativas a facturas', 'Artículo 53.-'))
    n.linea('332', k, '8. ', _l19('8. Las controversias originadas', 'Artículo 54.-'))
    n.linea('332', k, -1, _l19('10. La partición no voluntaria', 'Artículo 55.-'), 'despues')
    n.linea('333', k, '3. ', _l19('3. Para contestar la demanda y la reconvención', 'Artículo 56.-'))
    pagina, t = _l19('La segunda fase se desarrollará en el siguiente orden', 'Artículo 57.-')
    for num, i in (('333', '4. '), ('354', 1), ('359', 0)):
        n.en(num, k, pagina, i, 'de prueba y alegatos.', 'de prueba y alegatos. ' + t)
    n.linea('333', k, 5, _l19('En materia de niñez y adolescencia y de despido intempestivo', 'Artículo 58.-'))
    dice(k, 'Artículo 58.- Elimínese el párrafo tercero del número 4 del artículo 333.', 7)
    n.lineas('333', k, 7, 'En las controversias originadas en el despido intempestivo', '')
    n.linea('334', k, '3. ', _l19('3. Divorcio o terminación de unión de hecho', 'Artículo 60.-'))
    n.lineas('334', k, dice(k, 'Artículo 60.- Eliminase el número 5 del artículo 334.', 7), '5. ', '')
    n.rotula('340', k, _l19('Art. 340.-', 'Artículo 62.-'))
    pagina = dice(k, 'Agregase como párrafo quinto del artículo 351, el siguiente texto: “El demandado contestará la demanda en el término de quince días”.', 7)
    n.lineas('351', k, pagina, 3, 'El demandado contestará la demanda en el término de quince días.', 'despues')
    pagina, t = _l19('Salvo que existan intereses compensatorios', 'Artículo 64.-')
    n.poner('360', k, pagina, n.texto('360') + ' ' + t, True)
    n.rotula('363', k, _l19('Art. 363.-', 'Artículo 65.-'))
    n.linea('400', k, 0, _l19('A partir del tercer señalamiento', 'Artículo 66.-'), 'despues')
    dice(k, 'Artículo 66.- Sustitúyase en el artículo 403 el epígrafe: “Posturas iguales” por la frase: “Posturas que se conceptúen iguales”', 8)
    n.en('403', k, 8, 0, 'Artículo 403.- Posturas iguales.', 'Artículo 403.- Posturas que se conceptúen iguales.')
    tras = 'Disposición transitoria Segunda'
    for nombre, sigue in (('Primera', 'SEGUNDA: En el caso'), ('Segunda', 'TERCERA: En el caso'), ('Tercera', 'DISPOSICIONES REFORMATORIAS')):
        pagina, t = _l19({'Primera': 'PRIMERA: Los procesos', 'Segunda': 'SEGUNDA: En el caso', 'Tercera': 'TERCERA: En el caso'}[nombre], sigue)
        etiqueta = f'Disposición transitoria {nombre} de la ley reformatoria de 2019'
        n.tras(tras, etiqueta, t, k, pagina, 'Disposiciones transitorias de la ley reformatoria de 2019')
        tras = etiqueta


def _dos_del_153():
    """El numeral 2 nuevo del artículo 153 y el 3 van entre comillas separadas."""
    pagina, t = _l19('2. La incapacidad o falta de personería', 'Artículo 24.-')
    return pagina, t.split('\n')[0].rstrip('”')


# ---------- 2020 a 2024 ----------

def _hasta_2024(n):
    n.rotula('53', T20, transcrito(T20, 'Art. 53.-', 'Art. 53.1.-'))
    n.rotula('53.1', T20, transcrito(T20, 'Art. 53.1.-', 'Art. 55.-'), '53')
    n.rotula('55', T20, transcrito(T20, 'Art. 55.-'))
    n.linea('324', S21, -1, pasaje(S21, 'La o el juzgador calificará la demanda y dispondrá', '3. Disponer', 94, 94, medio=None, tope=75, salto=1.6))
    n.rotula('36', D21, transcrito(D21, 'Art. 36.-', 'CUARTA.-'))
    pagina, _ = transcrito(D21, 'CUARTA.-')
    n.en('1', D21, pagina, 0, 'excepto la constitucional, electoral y penal', 'excepto la constitucional, electoral, de extinción de dominio y penal')

    k = F21
    pagina, t = transcrito(k, '11. Del domicilio especial', 'En el último inciso')
    n.lineas('10', k, pagina, '10. ', t, 'despues')
    n.en('10', k, pagina, -1, 'se practicará en el lugar donde tenga su sede principal', 'se practicará en la dependencia más cercana a la sede del Tribunal')
    n.linea('76', k, -1, transcrito(k, 'En materia tributaria, procede', 'Podrá suspenderse'), 'despues')
    n.linea('317', k, -1, transcrito(k, 'Podrá suspenderse la sustanciación', 'Artículo 109'), 'despues')
    # La frase que manda cambiar ya no estaba: la había quitado la sentencia de febrero de 2021. Queda la redacción que manda la ley, que dice lo mismo.
    n.en('324', k, pagina, -1, 'los efectos del acto impugnado no se suspenderán y se continuará con la tramitación de la causa.', 'los efectos del acto impugnado no se suspenderán y continuará la tramitación de la causa.')

    k = T23
    n.contenido('4', k, _t23('La sustanciación de los procesos en todas', 'Artículo 71.-'))
    pagina, t = _t23('Una vez citada la recusación se suspenderá', 'Artículo 72.-')
    segundo, cuarto = t.split('\n')
    n.lineas('25', k, pagina, 1, segundo)
    n.lineas('25', k, pagina, 3, cuarto)
    n.contenido('53', k, _t23('La citación es el acto por el cual', 'Artículo 73.-'))
    n.rotula('55.1', k, _t23('Artículo 55.1-', 'Artículo 74.-'), '55')
    pagina, t = _t23('Citación por boletas y por boletas electrónicas.-', 'Artículo 75.-')
    n.poner('55', k, pagina, f'Artículo 55.- {t}')
    n.contenido('115', k, _t23('Es el medio informático en el cual', 'Artículo 76.-'))
    n.rotula('193', k, _t23('Art. 193.-', 'Artículo 77.-'))
    n.rotula('194', k, _t23('Art. 194.-', 'Artículo 78.-'))
    n.rotula('196', k, _t23('Art. 196.-', 'Artículo 79.-'))
    n.rotula('347', k, _t23('Art. 347.-', 'Artículo 80.-'))
    n.linea('363', k, '10.', _t23('10. La hipoteca, abierta o cerrada.', 'Artículo 81.-'))
    n.linea('373', k, '7. ', _t23('8. Excepción de existencia de convenio arbitral', 'Artículo 82.-'), 'despues')
    n.rotula('405', k, _t23('Art. 405.-', 'TÍTULO VIII'))
    n.linea('55', M24, 2, transcrito(M24, 'A quien no se les pueda encontrar'))


# ---------- 2025 y 2026 ----------

def _desde_2025(n):
    k = INTEG
    col = {'medio': None, 'tope': 75, 'salto': 2.5}
    tocados = ('96', '146', '326', '327', '332')
    antes = {num: n.texto(num) for num in tocados}

    def ordenes(k, primera, segunda, tribunal):
        """Las dos leyes traen las mismas cinco órdenes: (página, texto) de lo que cambia."""
        n.en('96', k, primera, 'También se descontarán', 'el plusvalor', 'la plusvalía')
        n.lineas('146', k, segunda[0], 'En caso de expropiación urgente', segunda[1])
        n.lineas('326', k, tribunal[0], 'e) ', tribunal[1])
        n.en('327', k, tribunal[0], 0, 'pago por consignación', 'pago por consignación y la prevista en el literal e) del numeral 4 del artículo 326 de este Código')

    dice(k, 'En el tercer inciso del numeral 2 del artículo 96, sustitúyase la frase “el plusvalor” por “la plusvalía”.', 138, **col)
    ordenes(k, 138, pasaje(k, 'En caso de expropiación la o el juzgador', '3. Sustitúyase el literal e)', 138, 139, **col), pasaje(k, 'e) Expropiaciones u ocupaciones forzosas', '4. Sustitúyase', 138, 139, **col))
    n.linea('332', k, '9. ', pasaje(k, '9. Las controversias previstas', 'Séptima.-', 138, 139, **col))
    # La Corte anuló toda la Ley de Integridad por la forma, desde esta publicación: vuelve el texto anterior.
    for num in tocados:
        n.poner(num, S52, 179, antes[num], True)
    k = CONTRA  # la ley reformatoria de contratación pública las repite el 7 de octubre de 2025
    col['salto'] = 2

    def nuevo(orden, sigue):
        """Aquí la orden y el texto nuevo van en el mismo párrafo: vale lo que está entre comillas."""
        pagina, t = pasaje(k, orden, sigue, 106, 106, **col)
        return pagina, re.fullmatch(r'[^“]*siguiente: “(.+?)”?\.?', t)[1]
    ordenes(k, 106, nuevo('2. Sustitúyase el inciso sexto del artículo 146', '3. Sustitúyase'), pasaje(k, 'e) Expropiaciones u ocupaciones temporales', '4. Sustitúyase', 106, 106, **col))
    n.linea('332', k, '9. ', nuevo('5. En el artículo 332', 'TERCERA.-'))

    n.linea('95', A26, -1, transcrito(A26, 'En los procesos judiciales relacionados'), 'despues')
    k = T26
    pagina, _ = transcrito(k, 'Uno. -')
    n.en('319', k, pagina, 0, 'acciones directas', 'otras acciones')
    n.lineas('320', k, pagina, '8. ', '')
    n.en('321', k, pagina, 0, 'Artículo 321.- Acciones directas. Se pueden presentar acciones directas', 'Artículo 321.- Otras acciones. Se pueden presentar otras acciones')
    n.en('322', k, pagina, '1. ', 'Las excepciones a la coactiva, con excepción de la prevista en el número 10 del Artículo 316.', 'Las excepciones a la coactiva.')
    n.linea('306', k, '5. ', transcrito(k, 'En el caso de la acción prevista en el artículo 320'), 'despues')


# ---------- resoluciones de la Corte Nacional y sentencias que no cambian palabras ----------

def _avisos(n):
    obliga = 'La Corte Nacional de Justicia fijó como precedente obligatorio que '
    n.anotar('245', R15, 45, 'La Corte Nacional de Justicia resolvió en 2015 que las reglas del abandono de este Código se aplican desde el 22 de mayo de 2015, y solo a las providencias y actuaciones posteriores a ese día. Las solicitudes anteriores siguen con la norma que regía cuando se presentaron.')
    n.anotar('273', N21, 15, 'La Corte Nacional de Justicia resolvió que el tribunal de casación no juzga los hechos ni valora la prueba, salvo en los casos de los numerales 2, 3 y 4 de este artículo: allí, una vez casada la sentencia, dicta la que la reemplaza y sí considera los hechos y la prueba.')
    n.anotar('153', N21, 44, 'La Corte Nacional de Justicia resolvió que las excepciones previas se deciden en la audiencia preliminar o en la primera fase de la audiencia única. Si es subsanable, se da el término del artículo 295 y, si no se corrige, la demanda se tiene por no presentada; si es la incompetencia, el proceso pasa al juez competente; si no es subsanable, se resuelve por auto cuando es solo procesal y por sentencia cuando toca el fondo (prescripción, caducidad, cosa juzgada, transacción o convenio arbitral o de mediación).')
    texto = 'La Corte Nacional de Justicia resolvió que, si el juez de lo contencioso administrativo debe aplicar una norma de la Comunidad Andina, al terminar la audiencia preliminar pide la interpretación prejudicial al Tribunal andino y el proceso se suspende; el término para la audiencia de juicio corre desde el día siguiente al que recibe la respuesta, que debe seguir en su sentencia.'
    n.anotar('294', N50, 42, texto)
    n.anotar('297', N50, 42, texto)
    n.anotar('256', N104, 16, 'La Corte Nacional de Justicia resolvió en 2017, con el texto que regía entonces, que la apelación se interpone de palabra en la audiencia y se fundamenta desde que se notifica la decisión escrita; y que, por excepción, puede presentarse por escrito, ya fundamentada, en diez días: si la parte faltó por caso fortuito o fuerza mayor, o si el escrito resuelve algo que no se dijo en la audiencia. En 2024 (Segundo Suplemento del R.O. 554) resolvió, además, que en la ejecución de decisiones sobre alimentos no caben los recursos de apelación ni de hecho.')
    n.anotar('405', N22, 44, 'La Corte Nacional de Justicia resolvió que, si se pide la retasa de los bienes embargados, el juez ordena un nuevo peritaje y nombra a un perito distinto.')
    solo = 'La Corte Constitucional fijó cómo se aplican las reglas de excusa y recusación a la acción de protección, al acceso a la información pública y al hábeas data, y solo a esos procesos, con el texto que regía en 2017. '
    n.anotar('23', S19, 46, solo + 'En ellos, el juez presenta su excusa en el término de dos días.')
    n.anotar('25', S19, 46, solo + 'En ellos, la citación de la recusación se hace en el término de veinticuatro horas desde que se presenta la demanda, y en otras veinticuatro horas se nombra a quien reemplaza al juez recusado.')
    n.anotar('28', S19, 47, solo + 'En ellos, la audiencia se realiza en el término de dos días y, si se suspende la competencia, el proceso se devuelve en el término de veinticuatro horas.')
    n.anotar('138', S17, 75, 'La Corte Constitucional declaró que este artículo es constitucional siempre que se interprete así: «Que la jueza o juez que conozca la causa dispondrá la cesación de la prohibición de salida del país y de la privación de libertad, como medidas de apremio personal, únicamente respecto de los obligados directos a satisfacer el derecho a alimentos, por cuanto son los únicos a los que se puede imponer las medidas de apremio personal.»')
    n.anotar('27', S22, 65, 'La Corte Constitucional declaró inconstitucional la frase del texto de 2015 que mandaba archivar la recusación si no se consignaba la caución. En las recusaciones presentadas antes de la reforma de 2019 que sigan pendientes de calificar, no se exige esa caución. Además, la Sentencia 006-17-SCN-CC (Edición Constitucional del R.O. 19, 14/11/2017, página 47) ya había exceptuado de la caución a las garantías jurisdiccionales de primera y segunda instancia.')
    n.anotar('306', N23, 33, obliga + 'los actos administrativos que nacen de la ejecución de un contrato público se impugnan con la acción especial de contratación pública, dentro del plazo de cinco años del numeral 3 de este artículo.')
    for num in ('88', '137', '278', '279', '413'):
        n.anotar(num, N24, 80, 'La Corte Nacional de Justicia resolvió que, al ejecutar decisiones judiciales o acuerdos sobre alimentos de niños, adolescentes o personas con discapacidad, no caben los recursos de apelación ni de hecho contra los autos que fijan lo adeudado ni contra los que ejecutan apremios personales o reales.')
    n.anotar('268', N25, 23, 'La Corte Nacional de Justicia resolvió que, en materia contencioso administrativa, el primer caso de este artículo se refiere solo a vicios del proceso judicial. Si se casa por él, la sentencia o el auto del tribunal distrital queda como inexistente y ese tribunal debe volver a resolver.')
    n.anotar('55', N25, 29, 'La Corte Nacional de Justicia resolvió que el «lugar de habitación» es donde la persona vive, mora o reside habitualmente. En edificios y conjuntos, el juez ordena que guardias y administradores dejen entrar al citador; si se niegan, puede pedir la ayuda de la fuerza pública y sancionarlos.')
    legalidad = obliga + 'los tribunales de lo contencioso administrativo, al controlar la legalidad, revisan más que los puntos de derecho que plantean las partes: también todo lo que se relaciona directamente con la controversia.'
    n.anotar('300', N69, 57, legalidad)
    n.anotar('313', N69, 57, legalidad)
    n.anotar('309', N69, 42, obliga + 'los tribunales de lo contencioso administrativo pueden revisar y analizar los documentos del expediente administrativo para controlar la legalidad de lo que hizo la administración.')
    parte = obliga + 'en materia laboral, la declaración de parte del trabajador que demanda no basta por sí sola: debe estar respaldada por datos externos y objetivos.'
    n.anotar('164', N113, 10, parte + ' Y en junio de 2025 (R.O. 69) fijó que los tribunales de lo contencioso administrativo pueden revisar los documentos del expediente administrativo.')
    for num in ('161', '186', '187'):
        n.anotar(num, N113, 10, parte)
    n.anotar('311', N236, 34, obliga + 'cuando la administración tributaria halla en las cuentas bancarias valores que, según ella, debieron declararse, es ella quien debe probar en juicio que son ingresos o incremento patrimonial y que pagan impuesto a la renta.')
    n.anotar('144', N340, 7, obliga + 'en materia laboral la cuantía de la demanda es una estimación: el juez debe ordenar que se paguen los derechos reconocidos en la sentencia aunque superen la cuantía reclamada.')


def cogep():
    n = Procesos()
    _hasta_2018(n)
    _de_2019(n)
    _hasta_2024(n)
    _desde_2025(n)
    _avisos(n)
    n.fuentes = list(dict.fromkeys(n.fuentes))
    return n
