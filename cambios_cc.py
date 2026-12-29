"""Código Civil (codificación, Suplemento del R.O. 46, 24/06/2005), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import cambios_ct as t
import consolidar as c

CORTE = t.CORTE
R05 = 'ro2005-46-S'
MIOS = {
    R05: ('2005-06-24', 'Codificación del Código Civil, Suplemento del R.O. 46', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzMwNzA4MTgtYTg5NC00OTA3LWFmNGItZTI3NDZlNmQxODJlLnBkZiJ9'),
    'ro2005-79': ('2005-08-10', 'Fe de erratas de la codificación, Registro Oficial 79', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDVlMTU4NDEtZDkyZC00NDM4LTlhZTctNzlkYWZlN2NjOWZlLnBkZiJ9'),
    'ro2005-169': ('2005-12-20', 'Segunda fe de erratas de la codificación, Registro Oficial 169', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTY2NWRkMzQtNTY5MC00MWQ5LThkMzAtMzAzZmFkNmFiY2IyLnBkZiJ9'),
    # El Registro Oficial en línea entrega el número ordinario en lugar de estos dos suplementos: el enlace lleva a otra publicación oficial que da cuenta de la decisión.
    'ro2006-274-S': ('2006-05-19', 'Resolución 0002-06-DI del Tribunal Constitucional, Suplemento del R.O. 274 (según el índice oficial de mayo de 2006)', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTVkZDE4ZTgtNjUyMi00ODUxLWFmYzMtYTAzNmVjNjNlMTFjLnBkZiJ9'),
    'ro2010-285-S': ('2010-09-23', 'Sentencia 025-10-SCN-CC, Suplemento del R.O. 285 (según el Suplemento del R.O. 673 de 2012)', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzJiYzM3NzAtYWRiNy00NjcyLWIzNWQtZWM0MTI1ZWZmMWVkLnBkZiJ9'),
    'ro2010-294-2S': ('2010-10-06', 'Ley Orgánica del Servicio Público, Segundo Suplemento del R.O. 294', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmQ3ZmQxNzktZDUxYS00ZmRiLWJmNDYtODc3MzllNTg3OGEwLnBkZiJ9'),
    'ro2011-452-2S': ('2011-05-19', 'Sentencia 0001-11-SIN-CC, Segundo Suplemento del R.O. 452', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjQ5ZDdkYTItYzQ2OC00NmRjLTkyM2QtM2RhMzE4MDY5MjNmLnBkZiJ9'),
    'ro2012-732-2S': ('2012-06-26', 'Ley de regulación de los créditos para vivienda y vehículos, Segundo Suplemento del R.O. 732', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjA4NGQxYWEtNzNlYS00NTQ1LTk0NjMtZjgzYjlkZGQxNjc4LnBkZiJ9'),
    'ro2012-796-S': ('2012-09-25', 'Ley Orgánica de Discapacidades, Suplemento del R.O. 796', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2E5NGRlNjEtYmFhNC00ZDc3LWE4MDctODU0OThkYmQ1NTk2LnBkZiJ9'),
    'ro2012-797-2S': ('2012-09-26', 'Ley para la Defensa de los Derechos Laborales, Segundo Suplemento del R.O. 797', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTEzMjRiNDYtOTBjNy00NjBlLTg5OTItOTIxMGVmOGI1MzI3LnBkZiJ9'),
    'ro2012-843-2S': ('2012-12-03', 'Ley derogatoria de los Burós de Información Crediticia, Segundo Suplemento del R.O. 843', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWM0MTIyMWUtZDI1OC00NDJiLWJkNzAtNDI5OGM4MDNhMjdiLnBkZiJ9'),
    'ro2014-180-S': ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    'ro2015-526-2S': ('2015-06-19', 'Ley Reformatoria al Código Civil, Segundo Suplemento del R.O. 526', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDE4NTIwNDMtZTg4OS00NmM1LWI3MDUtYmE2ODgzMmNiZDUyLnBkZiJ9'),
    'ro2015-506-S': ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    'ro2017-983-S': ('2017-04-12', 'Código Orgánico del Ambiente, Suplemento del R.O. 983', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODk0Yjc3Y2YtZTIyMy00M2IwLTg3ODAtYTAyNWQ2YzM2NDBlLnBkZiJ9'),
    'ro2019-96-EC': ('2019-07-08', 'Sentencia 10-18-CN/19, Edición Constitucional del R.O. 96', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDY3MjQyMzEtN2Y2OC00ODNmLWI1Y2UtMzJjYzQ2MmM5NzMwLnBkZiJ9'),
    'ro2021-452-5S': ('2021-05-14', 'Ley Orgánica de Extinción de Dominio, Quinto Suplemento del R.O. 452', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzE1OWU4NzctZDI2OS00ZDBjLWJlNTctOTk0YzRiNzU0MTAyLnBkZiJ9'),
    'ro2021-561-5S': ('2021-10-19', 'Ley reformatoria en materia de regulación marítima, Quinto Suplemento del R.O. 561', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjVlNzdhNGItMmQ2NS00MWEyLTk5NTgtZmFhNjNmMjU3NzBhLnBkZiJ9'),
    'ro2022-15-EC': ('2022-03-14', 'Sentencia 56-09-IN/22, Edición Constitucional del R.O. 15', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjE3ODBiMDgtNWM1Mi00MGJhLTlhYjgtYzcwNDg1MzY1MjljLnBkZiJ9'),
    'ro2024-471-S': ('2024-01-05', 'Ley Orgánica de Salud Mental, Suplemento del R.O. 471', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGU1NjI0MjctNTlhMy00NTNiLWEwMzUtZGNjNjNhYTA0NzU5LnBkZiJ9'),
    '496-2S': ('2024-02-09', 'Ley para el Ahorro y la Monetización, Segundo Suplemento del R.O. 496', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTU0ZDJlY2MtYzkzNi00NDkxLTk0OTMtM2UzMzA2MTNhZTlhLnBkZiJ9'),
    'ro2024-517-S': ('2024-03-13', 'Ley reformatoria de la Ley de Gestión de Identidad y Datos Civiles, Suplemento del R.O. 517', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiN2ZhNDgwZDgtOTU0NS00NzY5LWE1NWMtM2Q3NWMyZmE1ZTQwLnBkZiJ9'),
    'ro2024-588-3S': ('2024-06-27', 'Ley de reparación a familiares de víctimas de femicidio, Tercer Suplemento del R.O. 588', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjk3NGIxZDMtODkzMS00MTU3LThmYmMtOGQ0MGNiNTA0MDcxLnBkZiJ9'),
    'ro2025-529-EC': ('2025-03-13', 'Sentencia 10-24-IN/25, Edición Constitucional del R.O. 529', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWNlMTZhMjQtYzRiOS00ZWU1LTlkM2UtODUzZjM4NmFmZGY2LnBkZiJ9'),
    'ro2025-61-2S': ('2025-06-17', 'Resolución 07-2025 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 61', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzU4Mzg2MTItZTZhYy00ZTY0LWI1OGQtNzBjZGRkYWVkN2NhLnBkZiJ9'),
}
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})
c.RIGE.setdefault('ro2017-983-S', '2018-04-12')  # doce meses después de publicarse


def original():
    pares = t.parrafos(R05, 2, 163)
    donde = {x: next(i for i, (_, y) in enumerate(pares) if y.startswith(x)) for x in ('TITULO PRELIMINAR', 'DISPOSICION TRANSITORIA.-', 'DISPOSICION FINAL.-', 'En adelante cítese')}
    sale = [(*x[:4], '\n'.join(x[4])) for x in t.repartir(pares[donde['TITULO PRELIMINAR']:donde['DISPOSICION TRANSITORIA.-']])]
    if [x[1] for x in sale] != [str(i) for i in range(1, 2425)]:
        raise ValueError('La codificación de 2005 debe tener los artículos 1 a 2424')
    for etiqueta, a, b in (('Disposición transitoria', 'DISPOSICION TRANSITORIA.-', 'DISPOSICION FINAL.-'), ('Disposición final', 'DISPOSICION FINAL.-', 'En adelante cítese')):
        sale.append((etiqueta, '', etiqueta, pares[donde[a]][0], '\n'.join(y for _, y in pares[donde[a]:donde[b]])))
    return sale


class Codigo(t.Codigo):
    SIGLA, NOMBRE, ORIGEN, MIOS, TABLAS = 'CC', 'Código Civil', R05, MIOS, {}

    @staticmethod
    def leer():
        return original()

    def __init__(self):
        super().__init__()
        for p in self.partes:  # los artículos de este código no llevan título
            p['epigrafe'] = ''

    def poner(self, num, clave, pagina, texto, manual=False):
        super().poner(num, clave, pagina, texto, manual)
        self.parte(num)['epigrafe'] = ''


pasaje = t.pasaje


# ---------- 2005 a 2014 ----------

def _hasta_2014(n):
    k = 'ro2005-79'
    pasaje(k, '1.- En el artículo 1059, sustitúyase la palabra: “tres”, por “cinco”.')
    n.cambiar('1059', k, 39, 'tres', 'cinco')
    n.cambiar('99', 'ro2005-169', 39, 'ordinales 1°, 4°, 7° y 8° del', 'ordinales 1°, 3°, 6° y 7° del')
    n.quita('260', 'ro2006-274-S', 29, 'Sin efecto: declarado inconstitucional por la {}. El texto de la resolución no se incluye: el Registro Oficial en línea no entrega ese suplemento.')
    n.quita('257', 'ro2010-285-S', 16, 'Sin efecto: declarado inconstitucional por la {}. El texto de la sentencia no se incluye: el Registro Oficial en línea no entrega ese suplemento.')
    n.en_toda('ro2010-294-2S', 35, [(r'Constitución Política de la República', 'Constitución de la República')])
    n.cambiar('23', 'ro2011-452-2S', 8, 'que está o ha estado casada', 'que está casada')
    k = 'ro2012-732-2S'
    n.parrafo('2327', k, -1, 'Esta disposición no se aplicará en los casos de excepción', 'SEGUNDA.- En el artículo 2367', 'despues')
    n.cambiar('2367', k, 3, 'designados en el Art. 1634.', 'designados en el Art. 1634 ' + pasaje(k, 'y los demás casos previstos en la ley.', 'DISPOSICIONES', desde=3)[1].split('”')[0])

    k, senas = 'ro2012-796-S', 'que no pueda darse a entender de manera verbal, por escrito o por lengua de señas'
    n.lineas('103', k, 27, '2o.- ', '2o.- Las personas sordas, que no puedan darse a entender de manera verbal, por escrito o por lengua de señas;')
    pagina, y = pasaje(k, 'Art. 126.- El vínculo matrimonial', '4. Sustitúyase al final')
    n.poner('126', k, pagina, n.numerado('126', y.split('”')[0]))
    n.cambiar('256', k, 28, 'y si éste fuere demente o sordomudo, no será necesario su consentimiento.', pasaje(k, 'y si éste fuere persona con discapacidad intelectual', '5. Reemplácese')[1].split('”')[0])
    n.cambiar('490', k, 28, 'del sordomudo que', f'de la persona sorda que no pueda darse a entender de manera verbal, por escrito o por lengua de señas, que')
    n.cambiar('491', k, 28, 'al sordomudo.', f'a la persona sorda {senas}.')
    n.cambiar('492', k, 28, 'del sordomudo,', f'de la persona sorda {senas},')
    n.cambiar('493', k, 28, 'el sordomudo se haya hecho', 'la persona sorda se haya hecho')
    n.cambiar('493', k, 28, 'y de ser entendido por escrito', 'y de darse a entender de manera verbal, por escrito o por lengua de señas')
    x = n.texto('1012').split('\n')
    n.lineas('1012', k, 28, 0, x[0].replace('demente o sordomudo,', f'demente o persona sorda {senas},'))
    n.lineas('1050', k, 28, '5o.- ', '5o.- Las personas sordas que no puedan darse a entender de manera verbal, por escrito o por lengua de señas;', cuantos=2)
    n.cambiar('1463', k, 28, 'los sordomudos que no pueden darse a entender por escrito.', f'la persona sorda {senas}.')
    n.cambiar('2409', k, 28, 'dementes, sordomudos y', 'dementes, persona sorda que no puedan darse a entender de manera verbal, por escrito o por lengua de señas, y')

    k = 'ro2012-797-2S'
    n.suma_inn('36', t.INN.format(36, ''), k, 'Art. … .- Constituye abuso del derecho', 'DISPOSICIÓN GENERAL')
    n.parte(t.INN.format(36, ''))['epigrafe'] = ''
    n.parrafo('1611', 'ro2012-843-2S', 0, 'El Directorio del Banco Central del Ecuador podrá determinar', 'DISPOSICIONES DEROGATORIAS', 'despues')
    n.en_toda('ro2014-180-S', 121, [(r'\bCódigo Penal\b', 'Código Orgánico Integral Penal')])
    pasaje('332-2S', 'Segunda.- En el Código Civil, sustitúyase en el artículo 1611', 'Tercera.-', desde=83, hasta=83)
    n.cambiar('1611', '332-2S', 83, 'El Directorio del Banco Central del Ecuador', 'El organismo regulador de los sistemas monetario y financiero')


# ---------- 2015 y 2016 ----------

ENTEROS_526 = ('74', '83', '95', '96', '98', '99', '103', '110', '112', '114', '116', '124', '128', '129', '180', '190', '222', '223', '230', '233', '245', '246', '248', '249', '250', '255', '258', '269',
               '304', '332', '464', '560', '561', '839', '841', '853', '1312', '1700')
DEROGA_526 = ('82', '84', '85', '86', '87', '88', '89', '90', '109', '111', '125', '135', '149', '154', '234', '235', '236', '237', '238', '239', '240', '241', '251', '253', '254', '256', '257', '260', '261', '262', '263', '264',
              '462', '473', '497', '543')
SUPRIME_526 = {'108': 'del ministerio público o ', '122': ' e intervendrá en ellas, como parte, el ministerio público', '146': ', oído el ministerio público,', '379': ' y al ministerio público', '380': ' y el ministerio público',
               '405': ' y el ministerio público', '424': 'con audiencia del ministerio público, ', '441': ', o el ministerio público', '447': ', oído el ministerio público', '459': ', oyendo al ministerio público',
               '533': ' y demás personas que ejercen el ministerio público', '552': ', o que contraviene a la disposición del Art. 90', '842': ', con conocimiento de causa y audiencia del ministerio público', '1094': 'al ministerio público y '}


def _ley_de_2015(n):
    """Ley Reformatoria al Código Civil: rige desde su publicación, el 19 de junio de 2015."""
    k = 'ro2015-526-2S'
    n.lineas('67', k, 3, '4a.- ', '')
    for num in ENTEROS_526:
        pagina, y = pasaje(k, f'“Art {num}.-' if num == '74' else f'“Art. {num}.-', None, desde=3)
        y = re.split(r'\n(?:Art\. ?\d+\.? ?-?|Artículo \d+\.-) ?(?:-|Sustit|Elim|Agr|En el|Supr)|\nDISPOSICI', y)[0].strip()
        n.poner(num, k, pagina, n.numerado(num, re.sub(r'^“', '', re.sub(r'\s*”\.?$', '', y))))
    n.lineas('102', k, 3, '3a.- ', pasaje(k, '3. La expresión libre y espontánea', 'Art. 9.-')[1].rstrip('”'))
    for num, y in SUPRIME_526.items():
        n.cambiar(num, k, {'108': 4, '122': 4, '146': 4, '552': 7, '842': 7, '1094': 7}.get(num, 6), y, '')
    n.parrafo('139', k, 0, 'No se podrá pactar que la sociedad conyugal', 'Art. 20.- Elimínese', 'despues')
    donde = n.parte('233')['ubicacion']
    for tras, num, a, b in (('233', '233A', 'Art. 233 A.- ', 'Art. 28.- Agréguese'), ('242', '242A', 'Art. 242 A.- ', '“Art. 242 B'), ('242A', '242B', 'Art. 242 B.- ', 'Art. 29.-Sustitúyase')):
        pagina, y = pasaje(k, a, b)
        y = re.sub(r'\s*”?\.?$', '', y) + '.'
        n._nueva(num, f'Art. {num[:-1]} {num[-1]}', f'Artículo {num[:-1]} {num[-1]}.- ' + y[len(a):], k, pagina, donde if num[0:3] == '233' else n.parte('242')['ubicacion'], tras)
        n.parte(num)['epigrafe'] = ''
    pagina, y = pasaje(k, '“Art. 1619.- Si el acreedor', '“Art. 1699.-')
    n.poner('1619', k, pagina, n.numerado('1619', y.strip('“”')))
    pagina, y = pasaje(k, '“Art. 1699.- La nulidad absoluta', 'Art. 58.- Sustitúyase')
    n.poner('1699', k, pagina, n.numerado('1699', y.strip('“”')))
    pagina, y = pasaje(k, 'Deróguense los artículos 82, 84', 'DISPOSICIÓN FINAL')
    if tuple(re.findall(r'\d+', y.replace('el numeral 2 del Art. 310, ', '').replace(' del Código Civil', ''))) != DEROGA_526:
        raise ValueError('La lista de artículos derogados en 2015 no es la publicada')
    for num in DEROGA_526:
        n.quita(num, k, pagina, 'Derogado por la {}.')
    n.lineas('310', k, pagina, '2o.- ', '')


def _citacion(n):
    """Las normas de ese Código sobre citación rigen desde que se publicó (disposición final segunda, p. 71)."""
    k, r = 'ro2015-506-S', {'desde': 65, 'hasta': 66}
    n.parrafo('67', k, '2a.- ', '2. Entre estas pruebas será de rigor', '2. Sustitúyase el artículo 107', **r)
    n.entero('119', k, 'Art. 119.- ', '7. En el artículo', **r)
    n.desde('67', '2015-05-22')
    n.desde('119', '2015-05-22')


def _cogep(n):
    """El resto del Código Orgánico General de Procesos rige desde el 22 de mayo de 2016."""
    k, r = 'ro2015-506-S', {'desde': 65, 'hasta': 66}
    for num, b in (('107', '3. Sustitúyase'), ('108', '4. Sustitúyase'), ('117', '5. Sustitúyase'), ('118', '6. Sustitúyase'), ('146', '9. Sustitúyanse'), ('853', '18. Sustitúyase'), ('1844', 'SEXTA.- Refórmense')):
        n.entero(num, k, f'Art. {num}.- ', b, **r)
    n.parrafo('145', k, -1, 'Esta autorización se solicitará en procedimiento voluntario', '8. Sustitúyase', 'despues', **r)
    n.parrafo('181', k, 1, 'En caso de que el cónyuge cuyo consentimiento fuere necesario', '10. Sustitúyanse', cuantos=2, **r)
    n.parrafo('226', k, 'a) ', 'a) Por mutuo consentimiento expresado por instrumento público', '11. Sustitúyase', cuantos=2, **r)
    n.parrafo('309', k, 1, 'La emancipación será autorizada por la o el notario', '12. Añádase', **r)
    n.parrafo('835', k, 0, 'El patrimonio familiar se constituirá mediante escritura pública', '13. Sustitúyase', 'despues', **r)
    n.parrafo('842', k, 2, 'Puede la jueza o el juez nombrar administrador', '14. Sustitúyase', **r)
    n.anotar('842', k, 65, 'La ley manda sustituir el «tercer inciso» por un texto que casi repite el último: por eso el artículo tiene dos incisos sobre el nombramiento del administrador y ya no el que hablaba del usufructo.')
    n.parte('842')['nota']['desde'] = '2016-05-22'
    n.cambiar('845', k, 66, 'Para obtener la licencia judicial', 'Para obtener la autorización judicial para constituir el patrimonio familiar')
    n.cambiar('847', k, 66, 'no concederá la licencia judicial', 'no concederá la autorización judicial')
    n.cambiar('851', k, 66, 'autorizada por el juez,', 'autorizada por el juez o el notario o notaria,')
    n.cambiar('1245', k, 66, 'por el ministerio del juez, con las formalidades legales', 'en procedimiento voluntario, según las disposiciones del Código Orgánico General de Procesos')
    pagina, y = pasaje(k, 'Art. 1263.- Si dentro de quince días', '20. En el artículo 1267', **r)
    n.lineas('1263', k, pagina, 0, n.numerado('1263', y))
    n.cambiar('1267', k, 66, 'por el juez, a petición', 'por la jueza o el juez en procedimiento voluntario a petición')
    n.parrafo('1631', k, 0, 'Los requisitos, forma y efectos de la cesión de bienes', '22. Sustitúyase', 'despues', **r)
    n.parrafo('1715', k, 1, 'Para la determinación de los medios de prueba', '23. Sustitúyase', **r)
    pasaje(k, 'SÉPTIMA.- Deróguense los artículos 121, 1050, 1617, 1618 y 1716 del Código Civil', desde=70)
    for num in ('121', '1050', '1617', '1618', '1716'):
        n.quita(num, k, 71)
    n.en_toda(k, 62, [(r'\bCódigo de Procedimiento Civil\b', 'Código Orgánico General de Procesos'), (r'\bjuicio verbal sumario\b', 'procedimiento sumario')])


# ---------- 2018 a 2025 ----------

# «Según corresponda», dicen la ley de 2024 y la sentencia de 2025: {artículo: [(como decía, con {} donde va el nombre nuevo, si es plural)]}.
DEMENTE = {'192': [('menores, dementes u', 'menores, {} u', 1)], '478': [('del demente', 'de la {}', 0)], '479': [('niño demente', 'niño {}', 0)], '480': [('pupilo demente', 'pupilo {}', 0)], '481': [('del demente', 'de la {}', 0)],
           '482': [('del supuesto demente', 'de la supuesta {}', 0)], '484': [('del demente', 'de la {}', 0)], '485': [('al demente', 'a la {}', 0), ('del demente', 'de la {}', 0)], '486': [('del demente', 'de la {}', 0), ('entonces demente', 'entonces {}', 0)],
           '487': [('El demente', 'La {}', 0)], '489': [('El demente', 'La {}', 0)], '496': [('del demente', 'de la {}', 0)], '518': [('Los dementes', 'Las {}', 1)], '738': [('Los dementes', 'Las {}', 1)],
           '1012': [('impúber, demente', 'impúber, {}', 0), ('el demente', 'la {}', 0)], '1463': [('los dementes', 'las {}', 1)], '2219': [('los dementes', 'las {}', 1)], '2409': [('menores, dementes', 'menores, {}', 1)]}
SOLO_DEMENCIA = ('266', '483', '530', '1010', '1043', '1231', '1602')


def _demente(n):
    k, ec = 'ro2024-471-S', 'ro2025-529-EC'
    nombrados = set(re.findall(r'\d+', pasaje(k, '192, 266, 478', 'los términos')[1]))
    if nombrados != {*DEMENTE, *SOLO_DEMENCIA}:
        raise ValueError('Los artículos que nombra la ley de 2024 no son los previstos')
    for num, cambios in DEMENTE.items():
        for viejo, nuevo, plural in cambios:
            n.cambiar(num, k, 69, viejo, nuevo.format(('persona con trastorno mental', 'personas con trastornos mentales')[plural]))
    n.poner('1010', 'ro2024-588-3S', 24, re.sub(r'(?m)^1o\.- .*$', lambda _: pasaje('ro2024-588-3S', '1. El que ha cometido un delito de homicidio', 'SEXTA')[1], n.texto('1010')), True)
    for num, cambios in DEMENTE.items():
        for _, nuevo, plural in cambios:
            n.cambiar(num, ec, 73, nuevo.format(('persona con trastorno mental', 'personas con trastornos mentales')[plural]), nuevo.format(('persona con demencia', 'personas con demencia')[plural]))
    for num in (*SOLO_DEMENCIA, '478', '481', '482'):
        n.anotar(num, ec, 73, 'La Sentencia 10-24-IN/25 declara inconstitucional en este artículo la expresión «demencia», además de «demente», pero solo ordena con qué reemplazar «demente». Por eso la palabra «demencia» se conserva aquí como fue publicada.')


def _hasta_2025(n):
    k = 'ro2017-983-S'
    n.parrafo('585', k, -1, 'Para efectos de lo previsto en este Código, las especies animales', 'SEXTA.- Sustitúyase', 'despues', desde=64)
    pagina, y = pasaje(k, 'Se reputan inmuebles, aunque por su naturaleza', 'SÉPTIMA.- Sustitúyase', desde=64)
    n.lineas('588', k, pagina, 0, 'Artículo 588.- ' + y)
    pagina, y = pasaje(k, 'Los productos de los inmuebles, y las cosas accesorias', 'OCTAVA.- Sustitúyase', desde=64)
    n.lineas('589', k, pagina, 0, 'Artículo 589.- ' + y)
    n.entero('81', 'ro2019-96-EC', 'Art. 81.- Matrimonio es un contrato', '[LOGIDC]')
    n.cambiar('603', 'ro2021-452-5S', 56, 'la tradición, la sucesión por causa', 'la tradición, la sucesión, por sentencia ejecutoriada de extinción de dominio por causa')
    k = 'ro2021-561-5S'
    for num, b in (('606', 'Artículo 2.-'), ('609', 'Artículo 3.-'), ('610', 'Artículo 4.-'), ('613', 'DISPOSICIÓN FINAL')):
        n.entero(num, k, f'Art. {num}.- ', b)
    k = 'ro2022-15-EC'
    n.entero('567', k, 'Art. 567.- Las ordenanzas', 'Art. 577.-', desde=43)
    n.entero('577', k, 'Art. 577.- Las corporaciones', '3. Declarar', desde=43)
    _demente(n)
    n.entero('603', '496-2S', 'Art. 603.- Los modos de adquirir')
    n.entero('21', 'ro2024-517-S', 'Artículo 21.- Llámese infante', 'DISPOSICIONES TRANSITORIAS', desde=40)
    corte = 'Precedente obligatorio de la Corte Nacional de Justicia (Resolución 07-2025): '
    n.anotar('933', 'ro2025-61-2S', 20, corte + 'para reivindicar un inmueble no hace falta determinar con exactitud sus linderos y superficie; en la prescripción extraordinaria adquisitiva de dominio, en cambio, sí se exigen con precisión.')
    n.anotar('2398', 'ro2025-61-2S', 20, corte + 'en la prescripción extraordinaria adquisitiva de dominio se exige precisión en la ubicación, la cabida y los linderos del inmueble; solo se toleran diferencias mínimas, que valora el juez.')


def cc():
    n = Codigo()
    _hasta_2014(n)
    _citacion(n)
    _ley_de_2015(n)
    _cogep(n)
    _hasta_2025(n)
    return n
