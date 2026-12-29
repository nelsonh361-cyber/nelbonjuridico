"""Código de la Niñez y Adolescencia (R.O. 737, 03/01/2003), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-ro2003-737.txt` (el código) y `fuentes/transcripcion-CLAVE-cna.txt` (las reformas).
Los artículos de alimentos que la ley de 2009 puso sin número después del 125 se nombran con el número que esa ley les dio: «Art. innumerado después del 125 (22)».
"""
import re

import consolidar as c
from cambios_coescop import Codigo, parrafos, pasaje
from cambios_coescop import transcrito as _transcrito

NOMBRE = 'Código de la Niñez y Adolescencia'
O, TC04, FJ, ALIM, SP, IGUAL, PENAL, COMF, GEN = 'ro2003-737', 'ro2004-478', 'ro2009-544-S', 'ro2009-643-S', 'ro2010-294-2S', 'ro2014-283-2S', 'ro2014-180-S', '332-2S', 'ro2015-506-S'
S17, DP19, S19, DP21, S22, VIOL, SEG = 'ro2017-1-EC', 'ro2019-481-S', 'ro2019-1-EC', 'ro2021-452-5S', 'ro2022-262-EC', 'ro2022-53-2S', 'ro2023-279-S'
INTEG, S25, MOVIL, CANCER, PSICO, S26, ADOP, RECLU = '68-3S', '96-EC', 'ro2025-151-7S', 'ro2026-236-7S', 'ro2026-305-3S', 'ro2026-260-EC', 'ro2026-347-8S', 'ro2026-382-7S'
_V = c.CORTE
c.DOCS.update({
    O: ('2003-01-03', 'R.O. 737', _V + 'ZWFmYTI3NDMtODAyYy00YTU4LWJiOTgtMjJiZjRkNWZkODFhLnBkZiJ9'),
    TC04: ('2004-12-09', 'Resolución 006-2004-DI del Tribunal Constitucional, R.O. 478', _V + 'MzU3NGMzZjEtNDcyYS00ZjI4LWFlNDItMTlhMDhmYzhjMWFiLnBkZiJ9'),
    FJ: ('2009-03-09', 'Suplemento del R.O. 544', 'https://www.wipo.int/wipolex/es/legislation/details/11438'),
    ALIM: ('2009-07-28', 'Ley reformatoria del título de alimentos, Suplemento del R.O. 643', _V + 'ZDQyNWI5NzgtMzZmMC00OTQ3LTk1MDYtZDdmNGUyOTk3YWRhLnBkZiJ9'),
    SP: ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', _V + 'NmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),
    PENAL: ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', _V + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    IGUAL: ('2014-07-07', 'Ley de los Consejos Nacionales para la Igualdad, Segundo Suplemento del R.O. 283', _V + 'MmIwOGUzN2ItMzQ0MC00NzYxLWI3OWYtZDQ5YTdlZjFmODgzLnBkZiJ9'),
    COMF: ('2014-09-12', 'Código Orgánico Monetario y Financiero, Segundo Suplemento del R.O. 332', _V + 'NDIwM2NhZGUtMzY2Yy00ZWIzLTgzZmQtZDI5Yzg3NGY3ZjU0LnBkZiJ9'),
    GEN: ('2015-05-22', 'Suplemento del R.O. 506', _V + 'OGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    S17: ('2017-05-31', 'Sentencia 012-17-SIN-CC, Edición Constitucional del R.O. 1', _V + 'MDk0M2UyMjYtZmY3Yy00MjJiLTk4ZWItNzFjZGE0MjYyZmFlLnBkZiJ9'),
    DP19: ('2019-05-06', 'Ley Orgánica de la Defensoría del Pueblo, Suplemento del R.O. 481', _V + 'Y2U5ZWJkMTItMGFlYS00YzM3LTkzYzctZjlkNjNjNDYwYWIwLnBkZiJ9'),
    S19: ('2019-07-29', 'Sentencia 9-17-CN/19, Edición Constitucional del R.O. 1', _V + 'ZTczZmU3OTAtNWI3My00NzVlLWI2YTEtY2M0OWEzYWYwNzYzLnBkZiJ9'),
    DP21: ('2021-05-14', 'Ley de la Defensoría Pública y Ley de Extinción de Dominio, Quinto Suplemento del R.O. 452', _V + 'NzE1OWU4NzctZDI2OS00ZDBjLWJlNTctOTk0YzRiNzU0MTAyLnBkZiJ9'),
    S22: ('2022-01-17', 'Sentencia 28-15-IN/21, Edición Constitucional del R.O. 262', _V + 'NzlkMGQ5ODUtNDNhYi00MjQ1LWFmOGYtYzRjY2M3MzNiZWMwLnBkZiJ9'),
    VIOL: ('2022-04-29', 'Ley sobre la interrupción voluntaria del embarazo en casos de violación, Segundo Suplemento del R.O. 53', _V + 'NTdiOGJkM2YtYjgzMi00YTJhLWFmZWEtZmMyNDAyMzdmYjE5LnBkZiJ9'),
    SEG: ('2023-03-29', 'Ley reformatoria a varios cuerpos legales para la seguridad integral, Suplemento del R.O. 279', _V + 'YzJkNTM5MDEtNDdiNS00ZTMzLTg3ZDctYzI2MmVhZWYwYjYyLnBkZiJ9'),
    INTEG: ('2025-06-26', 'Ley de Integridad Pública, Tercer Suplemento del R.O. 68', _V + 'YmU4NDg4OTctMzIzNy00YjBiLWI0NWItNWI3YTAxYmJmOTA5LnBkZiJ9'),
    S25: ('2025-10-03', 'Sentencia 52-25-IN/25, Edición Constitucional del R.O. 96', _V + 'Njk4MGI1YmMtMjM3MS00YmNlLThhZGUtZDEwZTllMzUxMzI0LnBkZiJ9'),
    MOVIL: ('2025-10-24', 'Ley reformatoria de la Ley de Movilidad Humana, Séptimo Suplemento del R.O. 151', _V + 'YjYxMzdmOTEtYWIxYS00NTM5LThmYzYtMDQ5MGE1ZDNjZjI2LnBkZiJ9'),
    CANCER: ('2026-03-04', 'Ley para la atención integral del cáncer, Séptimo Suplemento del R.O. 236', _V + 'ODkzOTMyNDgtOTU5Ny00MmRlLWJkYWItZGQ3ZWU5MjYzNzUwLnBkZiJ9'),
    PSICO: ('2026-06-15', 'Ley de Promoción, Prevención y Atención Psicosocial para Niñas, Niños y Adolescentes, Tercer Suplemento del R.O. 305', _V + 'NWQ3YTM4OTEtMTU0ZS00MzQ2LTlhZjQtOWE1MjJjYWIyYTZjLnBkZiJ9'),
    S26: ('2026-06-16', 'Sentencia 71-23-IN, Edición Constitucional del R.O. 260', _V + 'NTY5MWY0NDItMjEyYy00MTQzLWEwZDgtODNjYjAwMDA0ZjMxLnBkZiJ9'),
    ADOP: ('2026-08-14', 'Ley para la Agilización de la Adopción, Octavo Suplemento del R.O. 347', _V + 'NDBjNGU4MmUtMjdjMi00MjgwLTg3OWQtMTVkYjA1OGI5YjBkLnBkZiJ9'),
    RECLU: ('2026-10-02', 'Ley para la Prevención del Reclutamiento de Niñas, Niños y Adolescentes, Séptimo Suplemento del R.O. 382', _V + 'MzJlODE5YTMtYTkyNS00ZWFiLWFkODktOTFjMzQ3OWRiZWNiLnBkZiJ9'),
})
# Artículo final (página 53): ciento ochenta días después de su publicación. El penal rige a los ciento ochenta días y el de procesos, a los doce meses.
for _k, _dia in ((O, '2003-07-02'), (PENAL, '2014-08-10'), (GEN, '2016-05-22')):
    if c.RIGE.setdefault(_k, _dia) != _dia:
        raise ValueError(f'{_k}: otro programa le puso otra fecha de vigencia ({c.RIGE[_k]})')


# ---------- piezas ----------

def transcrito(clave, empieza, termina=None):
    return _transcrito(clave, empieza, termina, sufijo='-cna')


def _una(t, viejo, nuevo, veces=1):
    if t.count(viejo) != veces:
        raise ValueError(f'«{viejo[:70]}» aparece {t.count(viejo)} veces')
    return t.replace(viejo, nuevo)


def exige(clave, frase, pagina, **k):
    """La frase de una orden debe estar en esa página de la publicación; devuelve la página."""
    junto = re.sub(r'\s+', ' ', ' '.join(t for _, t in parrafos(clave, pagina, pagina, **k)))
    if frase not in junto:
        raise ValueError(f'{clave}, página {pagina}: no está «{frase[:80]}»')
    return pagina


def inn(i):
    return f'Art. innumerado después del 125 ({i})'


class Ninez(Codigo):
    def __init__(self):
        hojas = re.split(r'\[\[p(\d+)\]\]\n', (c.FUENTES / f'transcripcion-{O}.txt').read_text('utf8'))
        todo = [(int(n), t.strip()) for n, h in zip(hojas[1::2], hojas[2::2]) for t in h.split('\n') if t.strip()]
        todo = todo[next(i for i, (_, t) in enumerate(todo) if t == 'LIBRO PRIMERO'):]
        titulos = {(n, t) for n, t in todo if re.fullmatch(r'(?i)disposiciones generales', t)}  # es nombre de título o capítulo, no una zona de disposiciones
        super().__init__('CNA', NOMBRE, O, todo, r'Artículo Final', titulos)
        pagina, t = todo[-1]
        self._nueva('', 'Artículo Final', t, O, pagina, 'Disposición final')

    def rotula(self, num, clave, hallado, tras=None, ubicacion=None):
        """El artículo completo, con cualquiera de las formas en que las reformas escriben su rótulo."""
        pagina, t = hallado
        t, veces = re.subn(r'(?i)^(?:Art[íi]culo|Art)\s*[.\-–\s]*' + re.escape(num) + r'\s*\.?\s*[-–]*\s*', f'Artículo {num}.- ', t, count=1)
        if not veces:
            raise ValueError(f'CNA {num}: el texto empieza con «{t[:60]}»')
        if tras:
            self._nueva(num, f'Art. {num}', t, clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)
        else:
            self.poner(num, clave, pagina, t)
        p = self.parte(num)
        if ubicacion:
            p['ubicacion'] = ubicacion
        m = re.match(rf'Artículo {re.escape(num)}\.- ([^.\n]{{3,190}})\.', t)
        p['epigrafe'] = m[1].strip() if m else ''

    def en(self, num, clave, pagina, i, viejo, nuevo):
        """Cambia una frase dentro de un solo inciso."""
        x = self.texto(num).split('\n')
        if isinstance(i, str):
            iguales = [n for n, y in enumerate(x) if y.startswith(i)]
            if len(iguales) != 1:
                raise ValueError(f'CNA {num}: {len(iguales)} incisos empiezan con «{i}»')
            i = iguales[0]
        self.lineas(num, clave, pagina, i, _una(x[i], viejo, nuevo))

    def en_todas(self, clave, pagina, cambios):
        """Cambio general de nombres: «en todas las disposiciones legales, donde diga…»."""
        for p in self.partes:
            viejo = p['versiones'][-1]['texto']
            nuevo = viejo
            for a, b in cambios:
                nuevo = nuevo.replace(a, b)
            if nuevo != viejo and not p['derogado']:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)

    def quita(self, nums, clave, pagina, motivo):
        for num in nums:
            self.deroga(str(num), clave, pagina, f'Artículo {num}.- {motivo}')

    def anotar(self, num, clave, pagina, texto):
        """Interpretar un artículo no es reformarlo: no mueve la fecha de la última reforma."""
        fecha, vistas = self.fecha, list(self.fuentes)
        super().anotar(num, clave, pagina, texto)
        self.fecha, self.fuentes = fecha, vistas if clave in vistas else [*vistas, clave]


# ---------- 2004 a 2010 ----------

def _procurador(t):
    """Disposición reformatoria 12, número 5: «procurador» pasa a ser «fiscal»."""
    for a, b in (('Procuradores', 'Fiscales'), ('Procurador', 'Fiscal'), ('procuradores', 'fiscales'), ('procurador', 'fiscal')):
        t = t.replace(a, b)
    return t


_LEY09 = '(Ley Reformatoria de 2009)'


def _hasta_2010(n):
    pagina = exige(TC04, 'Declarar la inconstitucionalidad de la frase “más los gastos de diligencia del apremio y el allanamiento, en su caso”, prevista en la última parte del inciso final del artículo 141 del Código de la Niñez y Adolescencia.', 17)
    n.en('141', TC04, pagina, -1, 'lo adeudado más los gastos de diligencia del apremio y el allanamiento, en su caso.', 'lo adeudado.')
    k = FJ
    n.en('253', k, 68, '7. ', 'los defensores de oficio', 'las defensoras públicas o los defensores públicos')
    n.rotula('260', k, transcrito(k, 'Art. 260.-', '3. Elimínese'))
    n.lineas('336', k, 69, 'Los Procuradores de Adolescentes Infractores serán nombrados', '')
    for num in (315, 316, 317, 327, 328, 329, 335, 336, 337, 341, 342, 343, 344, 345, 348, 349, 350, 351, 352, 353, 354, 355, 356, 359):
        n.poner(str(num), k, 69, _procurador(n.texto(str(num))), True)
    n.quita([339], k, 69, 'Derogado por el Código Orgánico de la Función Judicial, publicado el 9 de marzo de 2009.')

    k = ALIM  # el título de alimentos entero
    _col = {'tope': 70}
    libro = n.parte('126')['ubicacion'].split(' · ')[0]
    uno, dos = (f'{libro} · TITULO V DEL DERECHO A ALIMENTOS · {x}' for x in ('CAPITULO I Derecho de alimentos', 'CAPITULO II Del Procedimiento para la fijación y cobro de pensiones alimenticias y de supervivencia'))
    exige(k, 'Reemplácese el Título V Del Libro Segundo: “Del Derecho a Alimentos” del Código de la Niñez y Adolescencia por el siguiente:', 4, **_col)
    n.quita(range(126, 148), k, 11, 'Derogado por la Ley Reformatoria al Título V, Libro II, publicada el 28 de julio de 2009, que puso en su lugar los artículos innumerados que siguen al 125.')
    tras = '125'
    for i in range(1, 46):
        sigue = {33: 'CAPITULO II', 45: 'DISPOSICIONES GENERALES'}.get(i, f'Art. Innumerado {i + 1}.')
        pagina, t = pasaje(k, f'Art. Innumerado {i}.', sigue, 4, 11, **_col)
        t = re.sub(r'^Art\. Innumerado (\d+)\.-\s*', r'Art. Innumerado \1.- ', t)
        n.tras(tras, inn(i), t, k, pagina, uno if i < 34 else dos)
        n.parte(inn(i))['epigrafe'] = re.match(r'Art\. Innumerado \d+\.- ([^.]+)\.', t)[1]
        tras = inn(i)
    final = n.partes[-1]['etiqueta']
    n.partes.append(n.partes.pop(n.partes.index(n.parte('Artículo Final'))))
    tras = 'Disposición transitoria Décimo Quinta'
    ordinales = ('Primera', 'Segunda', 'Tercera', 'Cuarta', 'Quinta', 'Sexta', 'Séptima', 'Octava')
    leidas = ('PRIMERA', 'SEGUNDA', 'TERCERA', 'CUARTA', 'QUINTA', 'SEXTA', 'SEPTIMA', 'OCTAVA')
    todo = parrafos(k, 10, 11, **_col)
    a, b, z = (next(i for i, (_, t) in enumerate(todo) if t == x) for x in ('DISPOSICIONES GENERALES', 'DISPOSICIONES TRANSITORIAS', 'DISPOSICION FINAL'))
    for clase, tramo, cuantas in (('general', todo[a + 1:b], 2), ('transitoria', todo[b + 1:z], 8)):
        grupos = []
        for pagina, t in tramo:
            if len(grupos) < cuantas and re.match(rf'{leidas[len(grupos)]}\s*(?:\.-|:)', t):
                grupos.append([pagina, t])
            else:
                grupos[-1][1] += '\n' + t
        if len(grupos) != cuantas:
            raise ValueError(f'{k}: {len(grupos)} disposiciones de clase {clase}')
        for nombre, (pagina, t) in zip(ordinales, grupos):
            etiqueta = f'Disposición {clase} {nombre} {_LEY09}'
            n.tras(tras, etiqueta, t, k, pagina, f'Disposiciones {"generales" if clase == "general" else "transitorias"} de la Ley Reformatoria de 2009')
            tras = etiqueta
    assert final == 'Artículo Final'

    pagina = exige(SP, 'CUARTA.- En todas las disposiciones legales que diga:', 35)
    n.en_todas(SP, pagina, (('Constitución Política de la República', 'Constitución de la República'), ('Ministerio de Economía y Finanzas', 'Ministerio de Finanzas')))


# ---------- 2014 a 2016 ----------

_RECTOR = 'Ministerio encargado de los asuntos de inclusión económica y social'


def _igualdad(n):
    k = IGUAL
    exige(k, 'sustitúyase la frase “Consejo Nacional de la Niñez y Adolescencia” por “Ministerio encargado de los asuntos de inclusión económica y social”, en su calidad de rector', 6)
    viejo = re.compile(r'Consejo Nacional de (?:la )?Niñez y (?:la )?Adolescencia')
    n.lineas('170', k, 6, 0, 'Artículo 170.- De los Comités de Asignación Familiar.- ' + pasaje(k, 'Quinta.- Sustitúyase el primer inciso', 'Sexta.-', 5, 7)[1].split('por el siguiente: ')[1].strip('“”". ') + '.')
    for num, i in (('47', 'b) '), (inn(9), None), (inn(15), None), (inn(43), None), ('170', -1), ('183', None), ('188', None), ('195', 0), ('388', None)):  # el 300 y el 203 los deroga la misma ley
        x = n.texto(num).split('\n')
        filas = range(len(x)) if i is None else [next(j for j, y in enumerate(x) if y.startswith(i)) if isinstance(i, str) else i % len(x)]
        veces = 0
        for j in filas:
            x[j], v = viejo.subn(_RECTOR, x[j])
            veces += v
        if not veces:
            raise ValueError(f'CNA {num}: no nombra al Consejo Nacional')
        n.poner(num, k, 6, '\n'.join(x), True)
    pagina, t = pasaje(k, 'Segunda.- En el artículo 48', 'Por la misma razón', 5, 7)
    n.lineas('48', k, pagina, -1, re.split(r'por el siguiente:\s*["“]', t)[1].rstrip('”" '))
    for num, i in (('82', 2), ('87', -1), ('93', 3)):
        n.en(num, k, 6, i, 'Consejo Nacional de la Niñez y Adolescencia', 'Ministerio encargado de las Relaciones Laborales')
    n.anotar('95', k, exige(k, 'Cuarta.- El Ministerio encargado de las Relaciones Laborales asumirá la competencia del artículo 95, numeral 4 del Código de la Niñez y Adolescencia.', 6),
             'La Ley Orgánica de los Consejos Nacionales para la Igualdad dispuso que «El Ministerio encargado de las Relaciones Laborales asumirá la competencia del artículo 95, numeral 4 del Código de la Niñez y Adolescencia».')
    n.rotula('212', k, pasaje(k, 'Art. 212.- Registro', 'Octava.-', 5, 7))
    pagina = exige(k, 'Tercera.- Deróguese el artículo 194, artículo 195, los literales b), c), d), e), f), l), m), n), o), p), q), r), s), t), u), artículos 196, 197, 198, 199, 200, 201, 202, 203, 204, 298, 299, 300, 301, 302, 303, 304', 7)
    x = n.texto('195').split('\n')
    n.poner('195', k, 6, '\n'.join(y for y in x if not re.match(r'[b-fl-u]\) ', y)), True)
    n.quita([194, *range(196, 205), *range(298, 305)], k, pagina, 'Derogado por la Ley Orgánica de los Consejos Nacionales para la Igualdad, publicada el 7 de julio de 2014.')


def _p(empieza, termina):
    return pasaje(PENAL, empieza, termina, 129, 143, tope=70)


def _penal(n):
    """Código Orgánico Integral Penal, disposición reformatoria décimo cuarta: rige desde el 10 de agosto de 2014."""
    k = PENAL
    n.en_todas(k, exige(k, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico nacional en lo que diga:', 121),
               (('Código Penal', 'Código Orgánico Integral Penal'), ('Código de Procedimiento Penal', 'Código Orgánico Integral Penal')))
    n.en('259', k, 129, 0, 'los Juzgados de Niñez y Adolescencia.', 'los Juzgados de Niñez y Adolescencia y los Juzgados de Adolescentes Infractores.')
    n.rotula('262', k, _p('Artículo 262.-', '3. A continuación'))
    n.rotula('305-a', k, _p('Art. 305-a.-', '4. En los artículos'), '305')
    for num in ('306', '308', '327'):
        n.cambiar(num, k, 129, 'por la ley penal' if num != '306' else 'en la ley penal', ('por' if num != '306' else 'en') + ' el Código Orgánico Integral Penal')
    n.lineas('308', k, 129, 1, _p('5. Sustitúyase el inciso segundo del artículo 308', '6. En')[1].split('siguiente: “')[1].rstrip('”'))
    n.cambiar('315', k, 129, 'abogados', 'defensores públicos o privados')
    linea = next(y for y in n.texto('317').split('\n') if y.startswith('Los funcionarios judiciales'))
    n.lineas('317', k, 129, 'Los funcionarios judiciales', linea + ' ' + _p('7. En el artículo 317', '8. Sus')[1].split('lo siguiente: “')[1].rstrip('”'))
    n.lineas('317', k, 129, -1, _p('8. Sustitúyase el último inciso del artículo 317', '9. En')[1].split('siguiente: “')[1].rstrip('”'))
    n.cambiar('323', k, 129, ' inculpado', '')
    n.cambiar('326', k, 130, 'Director', 'Coordinador', 2)
    n.cambiar('329', k, 130, 'preliminar o a la ', '')
    n.lineas('330', k, 130, 'a) ', _p('a) De los adolescentes que no cumplen', '13. En el')[1], cuantos=2)
    n.cambiar('332', k, 130, ' inculpado', '')
    n.cambiar('332', k, 130, 'de los artículos 2246, 2247 y 2248 del Código Civil', 'del Código Civil referentes a la fianza')
    n.quita([333, 338, 341, 353, 355, 358], k, 130, 'Eliminado por el Código Orgánico Integral Penal, que rige desde el 10 de agosto de 2014.')
    n.rotula('334', k, _p('Art. 334.-', '16. A continuación'))
    n.rotula('334-a', k, _p('Art. 334-a.-', 'Art. 334-b.'), '334')
    n.rotula('334-b', k, _p('Art. 334-b.', '17. En el'), '334-a')
    n.cambiar('335', k, 130, 'enjuiciado', 'procesado')
    n.cambiar('335', k, 130, 'El ofendido', 'La víctima')
    n.rotula('336', k, _p('Art. 336.-', '19. Sus'))
    n.rotula('337', k, _p('Art. 337.', '20. Sus'))
    n.rotula('340', k, _p('Art. 340.-', '21. En la'))
    n.rotula('342', k, _p('Art. 342.-', '23. A continuación'))
    n.rotula('342-a', k, _p('Art. 342-a.-', 'Art. 342-b.'), '342')
    n.rotula('342-b', k, _p('Art. 342-b.', '24. Sus'), '342-a')
    n.rotula('343', k, _p('Art. 343.-', '25. Sus'))
    n.rotula('344', k, _p('Art. 344.-', '26. Sus'))
    n.lineas('345', k, 131, 0, re.sub(r'^Art\. 345\.- ', 'Artículo 345.- ', _p('Art. 345.-', '27. En el')[1]))
    n.cambiar('345', k, 131, 'Juez de Niñez y Adolescencia', 'Juez')
    n.cambiar('346', k, 131, 'Juez de la Niñez y Adolescencia', 'Juez')
    n.rotula('347', k, _p('Art. 347.-', '30. En el'))
    n.lineas('348', k, 131, 1, _p('El acuerdo conciliatorio alcanzado en audiencia', '31. A continuación')[1], cuantos=2)
    for num, tras, sigue in (('348-a', '348', 'Art. 348-b.'), ('348-b', '348-a', 'Art. 348-c.'), ('348-c', '348-b', 'Art. 348-d.'), ('348-d', '348-c', '32. Sus')):
        n.rotula(num, k, _p(f'Art. {num}.', sigue), tras)
    n.rotula('349', k, _p('Art.- 349.-', '33. A continuación'))
    n.rotula('349-a', k, _p('Art. 349-a.-', '34. En el'), '349')
    n.cambiar('350', k, 132, 'Juez de la Niñez y Adolescencia', 'Juez')
    n.rotula('351', k, _p('Art. 351.-', '36. Sus'))
    n.rotula('352', k, _p('Art. 352.-', '37. En la'))
    n.rotula('354', k, _p('Art. 354.-', '39. Sus'))
    n.rotula('356', k, _p('Art. 356.-', '40. Sus'))
    cuarta = [('359', '360'), ('360', '361'), ('361', '362'), ('362', '363'), ('363', '363-a'), ('363-a', '363-b'), ('363-b', '363-c'), ('363-c', '363-d'), ('363-d', '363-e'), ('363-e', None)]
    for i, (num, sigue) in enumerate(cuarta):
        n.rotula(num, k, _p(f'Art. {num}.-', f'Art. {sigue}.-' if sigue else '41. Sus'), cuarta[i - 1][0] if '-' in num else None)
    n.rotula('366', k, _p('Art. 366. Recursos', '42. Elimínese'))
    cambia = {'Sección Primera': 'Investigación previa e Instrucción', 'Sección Tercera': 'Audiencia de evaluación y preparatoria de juicio', 'Sección Cuarta': 'La Audiencia de Juicio'}
    for p in n.partes:  # números 21, 37 y 40: otros nombres para tres secciones del Capítulo II
        a = p['ubicacion'].split(' · ')
        if a[0].startswith('LIBRO CUARTO') and a[-1].startswith('Sección ') and ' '.join(a[-1].split()[:2]) in cambia:
            cabeza = ' '.join(a[-1].split()[:2])
            p['ubicacion'] = ' · '.join([*a[:-1], f'{cabeza} {cambia[cabeza]}'])
    _libro_quinto(n)
    exige(k, '6. “Ofendido” por “víctima” y en la que diga “ofendidos”, por “víctimas”', 121)  # al final: antes van las órdenes propias de este Código
    n.en_todas(k, 121, (('ofendidos', 'víctimas'), ('ofendido', 'víctima')))


def _libro_quinto(n):
    """Números 42 a 44: sale el Título V, entra el Libro Quinto (370 a 423) y los artículos 387, 388 y 389 pasan a ser 424, 425 y 426."""
    k = PENAL
    exige(k, '42. Elimínese el Título V del Libro Cuarto y su contenido.', 135, tope=70)
    exige(k, 'pasan a numerarse como artículos 424, 425 y 426 respectivamente.', 143, tope=70)
    viejos = {num: n.texto(num) for num in ('387', '388', '389')}
    n.quita([369], k, 135, 'Eliminado, con todo el Título V del Libro Cuarto, por el Código Orgánico Integral Penal, que rige desde el 10 de agosto de 2014.')
    lineas = parrafos(k, 135, 143, tope=70)
    lineas = lineas[next(i for i, (_, t) in enumerate(lineas) if t.startswith('“LIBRO QUINTO')):next(i for i, (_, t) in enumerate(lineas) if t.startswith('44. En el Código'))]
    arbol, grupos = {}, []
    for pagina, t in lineas:
        t = t.lstrip('“')
        m = re.match(r'(?:Art\.|Artículo) (\d{3})\.-', t)
        if m:
            grupos.append([m[1], pagina, t, ' · '.join(arbol[x] for x in ('LIBRO', 'TÍTULO', 'CAPÍTULO') if x in arbol)])
        elif re.match(r'(?:LIBRO|TÍTULO|CAPÍTULO) [IVXQ]', t) and t.isupper():
            t = t.replace('PRIVA- TIVAS', 'PRIVATIVAS')
            for x in re.split(r' (?=(?:LIBRO|TÍTULO|CAPÍTULO) [IVX]+ )', t):
                nivel = x.split()[0]
                for y in ('LIBRO', 'TÍTULO', 'CAPÍTULO')[('LIBRO', 'TÍTULO', 'CAPÍTULO').index(nivel):]:
                    arbol.pop(y, None)
                arbol[nivel] = x
        else:
            grupos[-1][2] += '\n' + t
    if [g[0] for g in grupos] != [str(x) for x in range(370, 424)]:
        raise ValueError(f'{k}: el Libro Quinto no va seguido: {[g[0] for g in grupos]}')
    grupos[-1][2] = grupos[-1][2].rstrip('”')
    for num, pagina, t, donde in grupos:
        nuevo = int(num) > 389
        n.rotula(num, k, (pagina, t), str(int(num) - 1) if nuevo else None, donde)
    quinto = f"{grupos[0][3].split(' · ')[0]} · TITULO V LA PREVENCION DE LA INFRACCION PENAL DE ADOLESCENTES"
    for viejo, num in (('387', '424'), ('388', '425'), ('389', '426')):
        n.rotula(num, k, (143, _una(viejos[viejo], f'Art. {viejo}.-', f'Art. {num}.-')), str(int(num) - 1), quinto)
        n.parte(num)['nota'] = {'texto': f'Hasta el 9 de agosto de 2014 este artículo llevaba el número {viejo}. El Código Orgánico Integral Penal le puso el {num}.',
                                'desde': c.RIGE[k], 'nombre': c.DOCS[k][1], 'url': c.DOCS[k][2], 'pagina': 143}


def _procesos(n):
    exige(COMF, '1. Sustituir “Superintendencia de Bancos y Seguros” y', 83)
    n.en_todas(COMF, 83, (('Superintendencia de Bancos y Seguros', 'Superintendencia de Bancos'),))
    k = GEN  # rige desde el 22 de mayo de 2016
    n.rotula('257', k, pasaje(k, 'Art. 257.-', '2. Sustitúyase en el artículo 267', 64, 65))
    n.cambiar('267', k, 65, 'procedimiento sumarísimo', 'procedimiento sumario')
    n.en('284', k, 65, 1, 'A la demanda', 'A la demanda, que deberá cumplir los requisitos previstos en el Código Orgánico General de Procesos,')
    n.cambiar('287', k, 65, 'artículo 277', 'Código Orgánico General de Procesos')
    orden = pasaje(k, 'DÉCIMO OCTAVA.- Añádase en el inciso final del artículo 6 de la Ley Reformatoria', None, 70, 70)[1].split('\n')[0]
    frase = re.search(r'la frase “(y que podrá ser presentado[^”]+)”', orden)[1]
    n.en(inn(6), k, 70, -1, 'publicitará el Consejo de la Judicatura', f'publicitará el Consejo de la Judicatura {frase}')
    exige(k, 'SEXTA.- Deróguese la sección segunda del Capítulo IV Procedimientos Judiciales y los artículos 292 y 293 del Código Orgánico de la Niñez y la Adolescencia', 71)
    exige(k, 'Deróguense, así mismo, los artículos 22, 23, 27, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42 y 45 de la Ley Reformatoria', 71)
    segunda = [p['num'] for p in n.partes if ' · Sección Segunda' in p['ubicacion'] and '· Capítulo IV ' in p['ubicacion'] and p['ubicacion'].startswith('LIBRO TERCERO')]
    if segunda != [str(x) for x in range(271, 284)]:
        raise ValueError(f'CNA: la sección segunda tiene los artículos {segunda}')
    por = 'Derogado por el Código Orgánico General de Procesos, que rige desde el 22 de mayo de 2016.'
    n.quita([*segunda, 292, 293], k, 71, por)
    for i in (22, 23, 27, *range(33, 43), 45):
        n.deroga(inn(i), k, 71, f'Art. Innumerado {i}.- {por}')
    n.en_todas(k, exige(k, '1. “Código de Procedimiento Civil”; “Ley de la Jurisdicción Contencioso Administrativa” y “Ley de Casación”, por “Código Orgánico General de Procesos”.', 62),
               (('Código de Procedimiento Civil', 'Código Orgánico General de Procesos'), ('Ley de Casación', 'Código Orgánico General de Procesos')))


# ---------- 2017 a 2023 ----------

def _hasta_2023(n):
    pagina, t = transcrito(S17, 'Art. 24.-', 'Declarar la constitucionalidad')
    n.poner(inn(24), S17, pagina, _una(t, 'Art. 24.-', 'Art. Innumerado 24.-'))
    n.anotar(inn(25), S17, 75, 'La Corte Constitucional declaró que este artículo es constitucional solo con esta interpretación: «La prohibición de salida del país, como medida de apremio personal se dispondrá únicamente respecto de los obligados principales a satisfacer el derecho a alimentos.»')

    k = DP19
    exige(k, 'SEGUNDA.- Refórmanse los artículos 36, 115, numeral 3), 178 y 236 del Código de la Niñez y Adolescencia, la entidad de gestión, de “Defensoría del Pueblo” por “Defensoría Pública”', 10)
    for num in ('36', '115', '178', '236'):
        n.cambiar(num, k, 10, 'Defensoría del Pueblo', 'Defensoría Pública')
    n.anotar('357', S19, 110, 'La Corte Constitucional declaró que este artículo es constitucional siempre que se interprete así: «El juez o jueza de adolescentes infractores que haya tramitado las etapas de instrucción, evaluación, preparatoria de juicio y convoque a audiencia de juzgamiento, '
             'no podrá sustanciar la fase de juicio ni dictar sentencia. El auto de llamamiento a juicio deberá ser enviado a otro juez especializado en adolescentes infractores para que señale día y hora para audiencia, sustancie el juicio y dicte sentencia.»')

    k = DP21
    n.en('36', k, 21, 2, 'Defensoría Pública de la jurisdicción correspondiente', 'El Ministerio rector de inclusión económica y social')  # al pie de la letra: queda «de la El Ministerio»
    n.lineas('115', k, 21, '3. ', '')
    n.en('115', k, 21, '4. ', '4. ', '3. ')
    n.en('115', k, 21, '5. ', '5. ', '4. ')
    n.cambiar('178', k, 22, 'en el caso del numeral 4 del artículo anterior, y por la Defensoría Pública.', 'en el caso del numeral 3 del artículo 115.')

    k = S22  # inconstitucionalidad por el fondo de dos frases del artículo 106
    exige(k, '(i) “la patria potestad de los que no han cumplido doce años se confiará a la madre” y (ii) “se preferirá a la madre, siempre que no afecte el interés superior del hijo o la hija”', 90, medio=None)
    n.cambiar('106', k, 90, 'la patria potestad de los que no han cumplido doce años se confiará a la madre', '(…)')
    n.cambiar('106', k, 90, 'se preferirá a la madre, siempre que no afecte el interés superior del hijo o la hija', '(…)')
    n.anotar('106', k, 90, 'La Corte Constitucional declaró inconstitucionales, por el fondo, dos frases de este artículo que ya no rigen. En la regla 2: «la patria potestad de los que no han cumplido doce años se confiará a la madre». En la regla 4: «se preferirá a la madre, siempre que no afecte el interés superior del hijo o la hija».')

    k = VIOL
    n.linea('27', k, '10. ', transcrito(k, '11. Acceso universal', 'OCTAVA.-'), 'despues')
    n.linea('30', k, '13. ', transcrito(k, '14. Garantizar el acceso'), 'despues')

    def q(empieza, termina):
        return pasaje(SEG, empieza, termina, 85, 87, medio=None, tope=75, salto=1.8)
    k = SEG
    n.rotula('322', k, q('Art. 322.-', 'Artículo 128.-'))
    n.rotula('371', k, q('Art. 371.-', 'Artículo 129.-'))
    n.rotula('377', k, q('Art. 377.-', 'Artículo 130.-'))
    n.rotula('396', k, q('Art. 396.-', 'Artículo 131.-'))
    n.rotula('397', k, q('Art. 397.-', 'Artículo 132.-'))
    n.quita([421], k, 87, 'Derogado por la Ley Orgánica Reformatoria a Varios Cuerpos Legales para el Fortalecimiento de las Capacidades Institucionales y la Seguridad Integral, publicada el 29 de marzo de 2023.')


# ---------- 2025 y 2026 ----------

def _integridad(n):
    """Ley de Integridad Pública (26/06/2025), anulada por la Corte Constitucional el 03/10/2025: en niñez, con efecto retroactivo."""
    k, col = INTEG, {'medio': None, 'tope': 75, 'salto': 2.5}
    antes = {}
    for num, dice, sigue in (('331', '331', '2. Sustitúyase el artículo 334-A'), ('334-a', '334-A', '3. Sustitúyase el artículo 342'), ('342', '342', '4. Sustitúyase el artículo 343'), ('343', '343', '5. Sustitúyase el artículo 347'),
                             ('347', '347', '6. Sustitúyase el artículo 371'), ('371', '371', '7. Sustitúyase el artículo 385'), ('385', '385', '8. Sustitúyase el artículo 388'), ('388', '388', 'Cuarta.- Refórmese')):
        antes[num] = n.texto(num)
        pagina, t = pasaje(k, f'Art. {dice}.-', sigue, 125, 133, **col)
        n.rotula(num, k, (pagina, re.sub(r'(?<=[;:,]) - (?=[A-ZÁÉÍÓÚ])', '\n- ', t)))
    exige(S25, '(ii) niñez y adolescencia (reformas al CONA), para revertir prolongaciones o restricciones más gravosas y restituir de inmediato el estándar previo conforme al interés superior', 179, medio=None)
    for num, t in antes.items():
        n.rotula(num, S25, (179, t))
        n.anotar(num, S25, 179, 'La Ley de Integridad Pública cambió este artículo en junio de 2025. La Corte Constitucional anuló esa ley por la forma y, en niñez y adolescencia, con efecto retroactivo «para revertir prolongaciones o restricciones más gravosas y restituir de inmediato el estándar previo conforme al interés superior».')


def _desde_2025(n):
    _integridad(n)
    n.rotula('109', MOVIL, transcrito(MOVIL, 'Art. 109.-'))
    pagina, t = pasaje(CANCER, 'Se prohíben los experimentos', None, 45, 45, medio=None, tope=75, salto=2.2)
    n.linea('20', CANCER, 1, (pagina, t))

    k = PSICO
    n.linea('8', k, -1, transcrito(k, 'Será responsabilidad', 'Artículo 2.'), 'despues')
    n.linea('28', k, '7. ', transcrito(k, '8. Coordinar', 'Artículo 3.'), 'despues')
    n.linea('37', k, '5. ', transcrito(k, '6. Garantice', 'Artículo 4.'), 'despues')
    n.linea('38', k, 'i) ', transcrito(k, 'j) Garantizar', 'CAPÍTULO II'), 'despues')

    k = S26  # sentencia aditiva
    pagina, t = pasaje(k, 'CNA, Art. 110.-', '3. Declarar', 84, 84, medio=None, tope=75)
    n.rotula('110', k, (pagina, t.removeprefix('CNA, ')))

    _adopcion(n)
    _reclutamiento(n)


def _adopcion(n):
    k = ADOP
    n.rotula('113', k, transcrito(k, 'Art. 113.', 'Artículo 4.'))
    n.rotula('153', k, transcrito(k, 'Art. 153.', 'Artículo 5.'))
    n.linea('156', k, -1, transcrito(k, 'El mismo juez tendrá', 'Artículo 6.'), 'despues')
    n.rotula('158', k, transcrito(k, 'Art. 158. ', 'Artículo 7.'))
    for num, tras, sigue in (('158.1', '158', 'Art. 158.2.'), ('158.2', '158.1', 'Art. 158.3.'), ('158.3', '158.2', 'Art. 158.4.'), ('158.4', '158.3', 'Art. 158.5.'), ('158.5', '158.4', 'Artículo 8.')):
        n.rotula(num, k, transcrito(k, f'Art. {num}.', sigue), tras)
    n.linea('159', k, '9. ', transcrito(k, '9. No registrar', 'Artículo 9.'))
    n.linea('161', k, '1. ', transcrito(k, '1. Del adolescente', 'Artículo 10.'))
    n.rotula('162', k, transcrito(k, 'Art. 162.', 'Artículo 11.'))
    for num, tras, sigue in (('168.1', '168', 'Art. 168.2.'), ('168.2', '168.1', 'Art. 168.3.'), ('168.3', '168.2', 'Art. 168.4.'), ('168.4', '168.3', 'Artículo 12.')):
        n.rotula(num, k, transcrito(k, f'Art. {num}.', sigue), tras)
    n.linea('174', k, -1, transcrito(k, 'Esta etapa durará', 'Artículo 13.'), 'despues')
    n.rotula('176', k, transcrito(k, 'Art. 176.', 'Artículo 14.'))
    n.rotula('179', k, transcrito(k, 'Art. 179.', 'Artículo 15.'))
    n.rotula('218.1', k, transcrito(k, 'Art. 218.1.', 'Artículo 16.'), '218')
    n.linea('252', k, '2. ', transcrito(k, '3. Los funcionarios públicos', 'Artículo 17.'), 'despues')
    n.rotula('269', k, transcrito(k, 'Art. 269. ', 'Artículo 18.'))
    n.rotula('269.1', k, transcrito(k, 'Art. 269.1.', 'Artículo 19.'), '269')
    n.rotula('270', k, transcrito(k, 'Art. 270.', 'Artículo 20.'))
    n.quita([289], k, 28, 'Eliminado por la Ley Orgánica para la Agilización de la Adopción, publicada el 14 de agosto de 2026.')


def _reclutamiento(n):
    k = RECLU
    n.linea('30', k, '14. ', transcrito(k, '15. Prestar atención', 'Artículo 5.'), 'despues')
    for num, tras, sigue in (('30.1', '30', 'Artículo 6.'), ('47.1', '47', 'Artículo 7.'), ('47.2', '47.1', 'Artículo 8.'), ('67.1', '67', 'Artículo 11.'), ('74.1', '74', 'Artículo 74.2.'), ('74.2', '74.1', 'Artículo 12.'), ('192.1', '192', 'Artículo 14.')):
        n.rotula(num, k, transcrito(k, f'Artículo {num}.', sigue), tras)
    n.rotula('50', k, transcrito(k, 'Artículo 50.', 'Artículo 9.'))
    n.rotula('57', k, transcrito(k, 'Artículo 57.', 'Artículo 10.'))
    x = n.texto('192').split('\n')
    desde = next(i for i, y in enumerate(x) if y.startswith('1. '))
    hasta = next(i for i, y in enumerate(x) if y.startswith('2. '))
    n.linea('192', k, desde, transcrito(k, '1. Organismos de rectoría', 'Artículo 13.'), cuantos=hasta - desde)
    n.en('193', k, 25, '3. ', 'adolescentes embarazadas', 'adolescentes embarazadas ' + transcrito(k, 'y niñas, niños y adolescentes víctimas', 'Artículo 15.')[1].rstrip('.'))
    n.linea('193', k, -1, transcrito(k, 'El diseño de estas políticas', 'Artículo 16.'), 'despues')
    n.linea('206', k, 'h) ', transcrito(k, 'h) Registrar', 'Artículo 17.'))
    n.linea('211', k, 'k) ', transcrito(k, 'k) Poner en conocimiento', 'Artículo 18.'))
    n.linea('217', k, '6. ', transcrito(k, '7. La adopción de medidas', 'Artículo 19.'), 'despues')
    n.linea('317', k, -1, transcrito(k, 'La garantía de reserva', 'Artículo 20.'), 'despues')
    n.linea('391', k, -1, transcrito(k, 'Todas las instituciones', 'Artículo 21.'), 'despues')
    n.rotula('396', k, transcrito(k, 'Art. 396.', 'Artículo 22.'))
    n.rotula('424', k, transcrito(k, 'Art. 424.', 'Artículo 23.'))
    n.rotula('425', k, transcrito(k, 'Art. 425.', 'CAPÍTULO III'))


def cna():
    n = Ninez()
    _hasta_2010(n)
    _igualdad(n)
    _penal(n)
    _procesos(n)
    _hasta_2023(n)
    _desde_2025(n)
    return n
