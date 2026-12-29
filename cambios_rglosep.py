"""Reglamento General a la Ley Orgánica del Servicio Público (Decreto 710, Suplemento del R.O. 418, 01/04/2011), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-CLAVE-LOSEP.txt`.

Hasta dónde llega la lista de reformas: el Decreto 267 (R.O. 559, Segundo Suplemento, 16/05/2024, página 53) dice que la última modificación anterior era la del 26 de mayo de 2021.
Falta el texto del Decreto 106 (Suplemento del R.O. 91, 30/09/2013): esa edición no está en el archivo del Registro Oficial. El Decreto 1197 reemplazó en 2016 lo que aquel había puesto.
"""
import re

import cambios_losep as l
import consolidar as c
from cambios_losep import CORTE, pasaje

NOMBRE = 'Reglamento General a la Ley Orgánica del Servicio Público'
R11 = 'ro2011-418-S'
MIOS = {  # otra norma puede registrar la misma publicación con su propio nombre: aquí se muestra el de esta reforma
    'ro2011-418-S': ('2011-04-01', 'Decreto Ejecutivo 710, Suplemento del R.O. 418', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZmY3MzU3M2EtZGQ3NS00OTgzLWJlMWUtNTkyYmQwOGY1NWFiLnBkZiJ9'),
    'ro2011-441': ('2011-05-05', 'Decreto Ejecutivo 737, R.O. 441', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWRhOTgxN2MtY2E3MS00NGU2LTk2YzgtMzU2MThlNzdlODY5LnBkZiJ9'),
    'ro2011-489-S': ('2011-07-12', 'Decreto Ejecutivo 813, Suplemento del R.O. 489', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTQ1YThlOTEtNjQ0Zi00NWYwLWJkMTEtNWYxNzBhZTczOTY5LnBkZiJ9'),
    'ro2012-774': ('2012-08-24', 'Decreto Ejecutivo 1266, R.O. 774', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZmFkYjFhZDctNjY5Yy00N2E3LTlhMmEtNDdlODBjMDA0NTBjLnBkZiJ9'),
    'ro2013-900': ('2013-02-26', 'Decreto Ejecutivo 1305 (Suplemento del R.O. 807, 10/10/2012), según el R.O. 900', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzJhMmMzN2ItZTlmZi00NTAxLWJhMzYtNTg0NDU1ZDczMTZjLnBkZiJ9'),
    'ro2013-79-3S': ('2013-09-12', 'Decreto Ejecutivo 99, Tercer Suplemento del R.O. 79', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOGQ3ZjQyYzEtYTBmMi00MGYzLTllZmMtNmMwMmI1Yzc4NTIxLnBkZiJ9'),
    'ro2013-83-S': ('2013-09-18', 'Decreto Ejecutivo 95, Suplemento del R.O. 83', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjEzNjI0OWYtMzYwYi00NDA1LWI3YWItMWRkODJlNjk5NDhjLnBkZiJ9'),
    'ro2013-147-3S': ('2013-12-19', 'Decreto Ejecutivo 174, Tercer Suplemento del R.O. 147', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTRjMDljN2UtZDQwNy00YWIzLTkzZjYtYzJjMzI3MzJmMzhlLnBkZiJ9'),
    'ro2014-343-S': ('2014-09-29', 'Decreto Ejecutivo 449, Suplemento del R.O. 343', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDk2NmY1MDgtZmNkYi00NDlmLThhMmQtYjExOThkZTU2MTFkLnBkZiJ9'),
    'ro2014-367-2S': ('2014-11-04', 'Decreto Ejecutivo 470, Segundo Suplemento del R.O. 367', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjRkOGVhZTItZGQ1ZS00OTUxLTkwNzMtZjQxMmM3ZjRjNGY0LnBkZiJ9'),
    'ro2015-605-S': ('2015-10-12', 'Sentencia 258-15-SEP-CC, Suplemento del R.O. 605', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYThmNzVlODQtYTBkNy00YmFiLTlmYzUtNmViYzY5ZDI2ZTI3LnBkZiJ9'),
    'ro2016-666-S': ('2016-01-11', 'Decreto Ejecutivo 860, Suplemento del R.O. 666', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTg5YzNkMjMtODllNy00MTEyLTkwYmItYTQ0MzMwNjQ1NjQzLnBkZiJ9'),
    'ro2016-676-2S': ('2016-01-25', 'Decreto Ejecutivo 870, Segundo Suplemento del R.O. 676', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjdkZjEyYTAtYmUwOC00ZjhmLWE4NWMtZjU0NWJjYWRkODFhLnBkZiJ9'),
    'ro2016-788': ('2016-07-01', 'Decreto Ejecutivo 1046, R.O. 788', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjYxZTNhNjctOGRkMS00MDcxLWEzOGQtYjZjYzAxYWI3MjZhLnBkZiJ9'),
    'ro2016-866-3S': ('2016-10-20', 'Sentencia 309-16-SEP-CC, Tercer Suplemento del R.O. 866', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTNlNGU1NDgtMGEzMy00MDJhLWIwZTctNGE4MTJhM2UzYTIwLnBkZiJ9'),
    'ro2016-874': ('2016-11-01', 'Decreto Ejecutivo 1197, R.O. 874', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTQxYWMwNzgtZTg3ZS00N2RmLTg0ZWUtYTIxYjJjNGE2MDJkLnBkZiJ9'),
    'ro2017-2-EC-abr': ('2017-04-06', 'Sentencia 048-17-SEP-CC, Edición Constitucional del R.O. 2', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTI2ZDFlOGQtMGQzZS00NjI4LThmNDctYWVkZDRjYWU1ZTU0LnBkZiJ9'),
    'ro2017-16-2S': ('2017-06-16', 'Decreto Ejecutivo 5, Segundo Suplemento del R.O. 16', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGJkNzExOGMtMDIxNS00ZDIwLWE4NjItODNmMTNiOTEzNTU3LnBkZiJ9'),
    'ro2017-36-2S': ('2017-07-14', 'Decreto Ejecutivo 59, Segundo Suplemento del R.O. 36', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzE5ZDQyZDYtZjQyMi00NDJmLTgyYjQtYTk1ZGI4ODgzNWFhLnBkZiJ9'),
    'ro2017-109-2S': ('2017-10-27', 'Decreto Ejecutivo 190, Segundo Suplemento del R.O. 109', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiM2U5ZGFkZDktMTJkZS00NGEwLTk1ODEtODYzNzNkY2JlNzIzLnBkZiJ9'),
    'ro2018-158-S': ('2018-01-11', 'Decreto Ejecutivo 248, Suplemento del R.O. 158', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjdiYmNiNWUtMDkxZC00NGE0LTlhYTUtMTcxZmQyNDk1MTQxLnBkZiJ9'),
    'ro2018-337-S': ('2018-09-28', 'Decreto Ejecutivo 501, Suplemento del R.O. 337', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODgzNTRlN2EtYjk2YS00MzBiLWE5ZDEtYWUzOTJlOWYxN2Y3LnBkZiJ9'),
    'ro2019-31-S': ('2019-09-03', 'Decreto Ejecutivo 858, Suplemento del R.O. 31', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzgyYTU5YjktYTcwMi00ZDQ2LWJjNGMtZjc2MmRjMjdlODUzLnBkZiJ9'),
    'ro2020-207-S': ('2020-05-20', 'Decreto Ejecutivo 1053, Suplemento del R.O. 207', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMGZhZGRiY2UtY2EzMS00ZGIyLWFkZTMtZDAzZGU5N2FjMGMyLnBkZiJ9'),
    'ro2020-225-S': ('2020-06-16', 'Decreto Ejecutivo 1066, Suplemento del R.O. 225', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiZGU5M2ViMzEtYzg1Ny00ZjhmLTk1OGEtMzRmMjU3ODc2NmE2LnBkZiJ9'),
    'ro2020-97-EC': ('2020-11-20', 'Sentencia 26-18-IN/20, Edición Constitucional del R.O. 97', CORTE + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiNjUyMTFiM2EtYzBmZC00ZWU5LWI2MjItZTcwMjk0MmJkZGRhLnBkZiJ9'),
    'ro2021-459-6S': ('2021-05-26', 'Decreto Ejecutivo 1333, Sexto Suplemento del R.O. 459', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGUwOTA2N2YtOTAwNy00OTNjLThiOTYtNjc1MjkxOTQ5OTI1LnBkZiJ9'),
    'ro2024-559-2S': ('2024-05-16', 'Decreto Ejecutivo 267, Segundo Suplemento del R.O. 559', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDhmY2IzMWItZDRhZC00ZDhjLWE2OTItYjhjMzg5ZDU5MjIwLnBkZiJ9'),
    'ro2024-583-2S': ('2024-06-20', 'Resolución 010-2024 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 583', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzhiYjhjYTItZDc1NC00NGQ1LWFkNzctYWNjYTdiYmI3ZDFlLnBkZiJ9'),
    'ro2025-26-3S': ('2025-04-25', 'Decreto Ejecutivo 613, Tercer Suplemento del R.O. 26', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzdiZWFmY2YtNjY4MS00ZWZjLTgxNTEtYzE1NzRjZGU4YWNiLnBkZiJ9'),
    'ro2025-63-4S': ('2025-06-19', 'Decreto Ejecutivo 36, Cuarto Suplemento del R.O. 63', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzFlNGRiMjEtZmU0Ny00MGY5LWI0MDUtMmU1OTgwYzAyNzMxLnBkZiJ9'),
    '422-3S': ('2015-01-22', 'Decreto Ejecutivo 542, Tercer Suplemento del R.O. 422', CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDk4MzdjZDEtMzM4MS00Zjc2LWIyNzItNDQwNWY5NWVmZWU2LnBkZiJ9'),
    '87-3S': ('2025-07-23', 'Decreto Ejecutivo 57, Tercer Suplemento del R.O. 87', c.CORTE + 'NzI2NmFjNjctOWI5Mi00ODM1LWJhYTItNjBjNTBhNmMwN2M5LnBkZiJ9'),
}
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})


def original():
    pares = l.parrafos(R11, 16, 64)
    i = next(n for n, (_, t) in enumerate(pares) if t.startswith('EL REGLAMENTO GENERAL A LA LEY ORGÁNICA DEL SERVICIO PÚBLICO')) + 1
    partes = l.repartir(pares[i:], r'Dad[ao] en ')
    # Las siglas del glosario vienen una por renglón. «ad-hoc» (artículo 93, página 31) está partido al final de la línea.
    return [(e, n, u, p, re.sub(r' (?=(?:FF\. AA|IESS|PEA|UATH)\.- )', '\n', t) if e == 'Disposición general Segunda' else t.replace('Secretario adhoc', 'Secretario ad-hoc')) for e, n, u, p, t in partes]


class Reglamento(l.Norma):
    SIGLA, NOMBRE, ORIGEN, MIOS = 'RGLOSEP', NOMBRE, R11, MIOS
    # Decretos que rigieron desde el día en que se firmaron, según su disposición final. El 1305 rigió desde su propia publicación.
    DESDE = {'ro2013-900': '2012-10-10', 'ro2013-83-S': '2013-08-21', 'ro2013-79-3S': '2013-09-02', 'ro2017-16-2S': '2017-05-24', 'ro2019-31-S': '2019-08-19', 'ro2020-225-S': '2020-05-21'}

    @staticmethod
    def leer():
        return original()

    def sin_titulo(self, num, clave, empieza, termina, **k):
        """El decreto publica el artículo sin título: el texto queda así y el título de 2011 solo se conserva en la ficha del artículo."""
        pagina, t = pasaje(clave, empieza, termina, **k)
        titulo = self.parte(num)['epigrafe']
        self.poner(num, clave, pagina, self.numerado(num, t))
        self.parte(num)['epigrafe'] = titulo


# ---------- 2011 a 2016 ----------

# Decreto 813, artículo 18: (cantón como consta en el reglamento, cómo queda, día, mes)
_FERIADOS = [('Santiago', 'Santiago', 1, 'enero'), ('San Miguel', 'San Miguel de Bolívar', 10, 'enero'), ('el Tambo', 'El Tambo', 24, 'enero'), ('Paute', 'Paute', 26, 'febrero'),
             ('Yantzaza (Yanzatza)', 'Yantzaza (Yanzatza)', 26, 'febrero'), ('San Lorenzo', 'San Lorenzo', 22, 'marzo'), ('Girón', 'Girón', 26, 'marzo'), ('Camilo Ponce Enríquez', 'Camilo Ponce Enríquez', 28, 'marzo'),
             ('Chordeleg', 'Chordeleg', 15, 'abril'), ('Azogues', 'Azogues', 16, 'abril'), ('Sigsig', 'Sigsig', 16, 'abril'), ('Santa Ana', 'Santa Ana', 17, 'abril'), ('Riobamba', 'Riobamba', 21, 'abril'),
             ('Colimes', 'Colimes', 29, 'abril'), ('Pichincha', 'Pichincha', 13, 'mayo'), ('Vinces', 'Vinces', 14, 'junio'), ('Palora', 'Palora', 22, 'junio'), ('Baba', 'Baba', 23, 'junio'), ('Guaranda', 'Guaranda', 23, 'junio'),
             ('Cañar', 'Cañar', 25, 'junio'), ('Otavalo', 'Otavalo', 25, 'junio'), ('el Carmen', 'El Carmen', 3, 'julio'), ('San Pedro de Pelileo', 'San Pedro de Pelileo', 22, 'julio'), ('Cayambe', 'Cayambe', 23, 'julio'),
             ('Arajuno', 'Arajuno', 25, 'julio'), ('Santiago de Píllaro', 'Santiago de Píllaro', 29, 'julio'), ('Biblián', 'Biblián', 1, 'agosto'), ('Guamote', 'Guamote', 1, 'agosto'), ('Colta', 'Colta', 2, 'agosto'),
             ('Playas', 'General Villamil Playas', 15, 'agosto'), ('La Troncal', 'La Troncal', 25, 'agosto'), ('Zapotillo', 'Zapotillo', 27, 'agosto'), ('Ibarra', 'Ibarra', 28, 'septiembre'),
             ('Gonzanamá', 'Gonzanamá', 30, 'septiembre'), ('Paján', 'Paján', 7, 'noviembre'), ('San Vicente', 'San Vicente', 16, 'noviembre')]


def _feriados(n, k):
    """Cambia las fechas de los cantones y pone cada una en su mes, en orden de día."""
    decreto = ' '.join(t for _, t in l.parrafos(k, 3, 4))
    etiqueta = 'Disposición general Cuarta'
    lineas = n.texto(etiqueta).split('\n')
    i = next(a for a, y in enumerate(lineas) if 'ENERO:' in y)
    previo, lista = lineas[i].split('ENERO:', 1)
    trozos = re.split(r'\s*\b([A-Z]{4,}):', 'ENERO:' + lista)[1:]
    meses = {m: [x.strip(' .') for x in t.split(';') if x.strip(' .')] for m, t in zip(trozos[::2], trozos[1::2])}
    if len(meses) != 12:
        raise ValueError(f'RGLOSEP: {len(meses)} meses en los feriados cantonales')
    for viejo, nuevo, dia, mes in _FERIADOS:
        entrada = re.search(rf'Cantón {re.escape(nuevo)} {dia} (?:de )?{mes}(?: \(Provincia de [^)]+\))?', decreto)
        if not entrada:
            raise ValueError(f'Decreto 813: no consta el cantón {nuevo} {dia} de {mes}')
        halladas = [(m, x) for m, t in meses.items() for x in t if re.match(rf'Cantón {re.escape(viejo)} \d', x, re.I)]
        if len(halladas) != 1:
            raise ValueError(f'RGLOSEP: el cantón {viejo} aparece {len(halladas)} veces')
        meses[halladas[0][0]].remove(halladas[0][1])
        meses[mes.upper()].append(entrada[0])
    for t in meses.values():
        t.sort(key=lambda x: int(re.search(r'(\d+) (?:de )?[a-z]+(?: \(Prov.*)?$', x)[1]))
    lineas[i] = previo + ' '.join(f"{m}: {'; '.join(t)};" for m, t in meses.items()).rstrip(';') + '.'
    n.poner(etiqueta, k, 3, '\n'.join(lineas), True)


def _decreto_813(n):
    k = 'ro2011-489-S'
    n.entero('9', k, 'Artículo 9.- Excepciones al pluriempleo', 'Artículo 2.- En el artículo 11')
    n.parrafo('11', k, '1. ', '1. Para el cálculo de los valores a devolver', '2. En el numeral 3')
    n.lineas('11', k, 2, '1. ', re.sub(r'[”";,\s]*(?:y,)?\s*$', '', next(x for x in n.texto('11').split('\n') if x.startswith('1. '))))
    n.cambiar('11', k, 2, 'en el artículo 8 de este', 'en el artículo 7 de este')
    pagina, t = pasaje(k, 'Artículo 33.- Licencia por enfermedad', 'Artículo 4.- Sustitúyase')
    n.lineas('33', k, pagina, 0, t)
    n.parrafo('41', k, 'd.-', 'd.- Que se cuente con el presupuesto necesario', '“f.- Que la formación')
    n.parrafo('41', k, 'f.-', 'f.- Que la formación a adquirirse sea beneficiosa', 'Artículo 5.- A continuación')
    n.parrafo('59', k, 1, 'En caso de que los estudios contemplen un régimen', 'Artículo 6.- Sustitúyase', 'despues')
    pagina, t = pasaje(k, 'El lapso en el cual se otorgue dicho permiso puede ser fraccionado', 'Artículo 7.- En el primer inciso')
    primero = n.texto('61').split('\n')[0]
    n.lineas('61', k, pagina, 0, primero[:primero.index('El lapso en el cual')] + t.rstrip('”, '))
    n.cambiar('63', k, 2, 'segundo de afinidad', 'segundo de afinidad ' + pasaje(k, 'su cónyuge o conviviente en unión de hecho legalmente reconocida', 'Artículo 8.- A continuación')[1].rstrip('”. '))
    pagina, t = pasaje(k, 'Cesación de funciones por compra de renuncias con indemnización.-', 'Artículo 9.- En las letras')
    n.sin_num('108', l.INN.format(108, ''), k, pagina, 'Art. (...).- ' + t)
    x = n.texto('112').split('\n')
    for letra in ('b.-', 'd.-'):
        viejo = next(y for y in x if y.startswith(letra))
        if viejo.count(' central e institucional') != 1:
            raise ValueError(f'RGLOSEP 112 {letra}')
        n.lineas('112', k, 3, letra, viejo.replace(' central e institucional', ''))
    viejo = next(y for y in n.texto('118').split('\n') if y.startswith('e) '))
    fin = pasaje(k, 'Este procedimiento será opcional para los gobiernos autónomos', 'Artículo 11.- Añádase')[1].rstrip('”. ')
    n.lineas('118', k, 3, 'e) ', viejo.replace(' en la administración pública central e institucional', '').rstrip(';. ') + '. ' + fin + ';')
    n.lineas('148', k, 3, 1, n.texto('148').split('\n')[1] + ' ' + pasaje(k, 'Tratándose de personas que hayan recibido indemnización', 'Artículo 12.- Al final')[1].rstrip('”. ') + '.')
    n.cambiar('151', k, 3, 'en la administración pública central e institucional.', 'en la administración pública. ' + pasaje(k, 'Se exceptúan del procedimiento establecido en el presente artículo', 'Artículo 13.- En el segundo')[1].rstrip('”. ') + '.')
    n.cambiar('173', k, 3, 'El manual de descripción, valoración y clasificación de puestos, será el resultado de describir, valorar y clasificar los puestos y contendrá', 'El manual contendrá')
    n.cambiar('238', k, 3, ' para la administración pública central e institucional,', ',')
    n.parrafo('285', k, 1, 'En caso de que la servidora o servidor hubiesen recibido indemnización', 'Artículo 16.- Sustitúyase', 'despues')
    n.entero('287', k, 'Artículo 287.- De la indemnización por supresión', 'Artículo 17.- Sustitúyase')
    n.entero('288', k, 'Artículo 288.- De la compensación por jubilación', 'Artículo 18.- En la Disposición')
    _feriados(n, k)
    n.cambiar('Disposición derogatoria', k, 4, 'en lo que no se opongan', 'en lo que se opongan')


def _hasta_2016(n):
    n.parrafo('185', 'ro2011-441', 0, 'En el caso de la administraci', 'DISPOSICIONES TRANSITORIAS', 'despues', desde=4)
    n.cambiar('185', 'ro2011-441', 4, 'administraci6n', 'administración')  # letra mal digitalizada
    _decreto_813(n)
    n.entero('62', 'ro2012-774', 'Artículo 62.- Permiso para representación', None, desde=3, hasta=3)
    texto = n.texto('62')
    n.poner('62', 'ro2012-774', 3, texto[:re.search(r'24 horas mensuales\.', texto).end()])
    n.lineas('274', 'ro2013-900', 12, 1, '')
    n.anotar('274', 'ro2013-900', 12, 'El Decreto Ejecutivo 1305 (Suplemento del R.O. 807, 10 de octubre de 2012) suprimió el segundo inciso de este artículo. Esa edición no está en el archivo del Registro Oficial: '
             'la supresión consta en los considerandos del Acuerdo MRL-2013-0024 (R.O. 900, 26 de febrero de 2013). La fecha desde la que rige se tomó de la publicación del decreto, sin haber podido leerlo.')
    n.cambiar('288', 'ro2013-79-3S', 2, 'el 50% en bonos del Estado y el 50% restante en efectivo, si no existiere disponibilidad presupuestaria suficiente, caso contrario se pagará el 100% en efectivo.',
              pasaje('ro2013-79-3S', 'en bonos del Estado, si no existiere disponibilidad presupuestaria suficiente, caso contrario se pagará en efectivo.', 'Artículo 2.-')[1].rstrip('”. ') + '.')
    k = 'ro2013-83-S'
    n.cambiar('239', k, 2, 'por una sola vez cada año,', 'por una sola vez cada dos años,')
    n.parrafo('239', k, 1, 'Las y los servidores públicos devolverán al momento de la entrega', 'c. Incorpórese', 'despues')
    n.parrafo('239', k, -1, 'En las normas internas que regulan a las Fuerzas Armadas', 'De la ejecución', 'despues')
    k = 'ro2013-147-3S'
    segundo = n.texto('143').split('\n')[1]
    n.lineas('143', k, 4, 1, segundo.rstrip('.') + ', ' + pasaje(k, 'en cuyo caso no será necesaria la suscripción', 'Artículo 2.- En el inciso sexto')[1].rstrip('”. ') + '.')
    n.cambiar('143', k, 4, 'nivel jerárquico superior,', 'nivel jerárquico superior o de la escala nacional de remuneraciones mensuales unificadas de los servidores públicos,')
    k = 'ro2014-343-S'
    n.parrafo('18', k, 'e.-', 'f) Para ocupar un puesto vacante cuyo titular', 'Artículo 2.- Agréguese', 'despues')
    pagina, t = pasaje(k, 'Candidatos elegibles.- Se denomina', 'Artículo 3.- Sustitúyase')
    n.sin_num('180', l.INN.format(180, ''), k, pagina, 'Art. (...).- ' + t)
    for num, empieza, termina in (('181', 'Convocatoria.- Cuando no existieren', 'Artículo 4.- Sustitúyase'), ('187', 'Declaratoria de ganador del concurso.- Una vez', 'Disposiciones Generales')):
        pagina, t = pasaje(k, empieza, termina)
        n.lineas(num, k, pagina, 0, f'Artículo {num}.- {t}')
    n.entero('183', k, 'Art. 183.- Concurso de méritos y oposición', 'Artículo 5.- Sustitúyase')
    n.lineas('185', 'ro2014-367-2S', 3, 1, '')
    k = '422-3S'
    n.cambiar('35', k, 4, ', y será validado en el IESS en el término de 15 días.', '.')
    n.entero('60', k, 'Artículo 60.- Permiso para atención médica', 'Disposición Final', desde=4)
    n.anotar('146', 'ro2016-866-3S', 14, 'La Corte Constitucional condicionó este artículo: el contrato de servicios ocasionales de una persona con discapacidad (Sentencia 258-15-SEP-CC, 12 de octubre de 2015) o de una mujer embarazada o en período de lactancia '
             '(Sentencia 309-16-SEP-CC, 20 de octubre de 2016) no puede terminar por la causal f), sino solo por las demás.')
    k = 'ro2016-666-S'
    n.cambiar('197', k, 6, 'un comité interinstitucional integrado por las siguientes instituciones: la Secretaría Nacional de Planificación y Desarrollo, el Ministerio de Relaciones Laborales y el Instituto de Altos Estudios Nacionales, quienes establecerán',
              pasaje(k, 'el Comité Interinstitucional del Sistema Nacional de Cualificaciones y Capacitación Profesional, que establecerá', '2. En el primer inciso')[1].rstrip('”. '))
    n.cambiar('205', k, 6, 'calificadas por el Ministerio de Relaciones Laborales', 'calificadas por la Secretaría Técnica del Sistema Nacional de Cualificaciones y Capacitación Profesional (SETEC)')
    n.cambiar('205', k, 6, 'El Ministerio de Relaciones Laborales mantendrá', 'La SETEC mantendrá')
    n.cambiar('205', k, 6, 'remitir al Ministerio de Relaciones Laborales', 'remitir a la SETEC')
    n.cambiar('214', k, 6, 'el Comité de Formación y Capacitación', 'la Secretaría Técnica del Sistema Nacional de Cualificaciones y Capacitación Profesional')
    n.cambiar('214', k, 6, 'dicho Comité', 'dicha Secretaría Técnica')
    pagina, t = pasaje('ro2016-676-2S', 'QUINTA: De la entrega de regalos', 'El presente Decreto Ejecutivo', desde=8)
    n.poner('Disposición general Quinta', 'ro2016-676-2S', pagina, t)
    n.parrafo('53', 'ro2016-788', 0, 'En el caso de comisiones de servicio con remuneración para la realización', 'Disposición final', 'despues', desde=5)
    k = 'ro2016-874'
    n.sin_titulo('49', k, 'Las comisiones de servicios con remuneración fuera del país', '2.- En el artículo 112')
    # El Decreto 106 había puesto a la Secretaría Nacional de la Administración Pública en el título, en la letra h) y al final: el 1197 quitó lo primero y reemplazó lo último.
    n.parrafo('112', k, -1, 'El Ministerio de Trabajo, es el ente rector en materia de elaboración y aprobación', '3.- En el artículo 116', 'despues')
    n.parrafo('116', k, 0, 'El Ministerio de Trabajo emitirá las normas técnicas de desarrollo organizacional', '4.- En el artículo 118', 'despues')
    n.parrafo('118', k, 'b) ', 'b) Preparar y ejecutar proyectos de estructura', 'b.- Suprímase la letra c)')
    n.lineas('118', k, 4, 'c) ', '')
    n.sin_titulo('136', k, 'Los proyectos de reforma institucional o posicional', '6.- En el artículo 137')
    n.parrafo('137', k, 0, 'Para el efecto, aplicaran la norma', '7.- Sustitúyase', 'despues')
    n.sin_titulo('151', k, 'La autoridad nominadora, sobre la base de las políticas y normas emitidas', '8.- Sustitúyase')
    n.sin_titulo('282', k, 'El Ministerio de Trabajo actuará en calidad', 'Artículo 2.- En el Decreto')
    for num in ('112', '136', '151', '282'):
        n.anotar(num, k, 5, 'El Decreto Ejecutivo 106 (Suplemento del R.O. 91, 30 de septiembre de 2013) cambió este artículo para dar atribuciones a la Secretaría Nacional de la Administración Pública. '
                 'Ese texto no se incluye porque la edición no está en el archivo del Registro Oficial. Desde el 1 de noviembre de 2016 rige lo que ordenó el Decreto Ejecutivo 1197.')


# ---------- 2017 a 2025 ----------

def _hasta_2025(n):
    n.entero('143', 'ro2017-2-EC-abr', 'Art. 143.- De los contratos de servicios ocasionales', None, desde=44)
    n.cambiar('282', 'ro2017-16-2S', 6, 'la Secretaría Nacional de la Administración Pública', 'el Secretario General de la Presidencia')
    k = 'ro2017-36-2S'
    n.parrafo('289', k, 2, 'Cuando las y los servidores, se acogieren a dichos planes', 'b.- Suprímanse')
    n.lineas('289', k, 2, 'a.-', '')
    n.lineas('289', k, 2, 'b.-', '')
    k = 'ro2017-109-2S'
    pagina, t = pasaje(k, 'Artículo 105.- En los casos de cesación', 'El presente Decreto Ejecutivo entrará', desde=6)
    n.poner('105', k, pagina, t)
    for k, desde, termina in (('ro2018-158-S', 6, 'DISPOSICIÓN'), ('ro2018-337-S', 3, 'DISPOSICIONES TRANSITORIAS')):
        pagina, t = pasaje(k, 'El Ministerio de Trabajo, es el ente rector en materia de elaboración', None, desde=desde, hasta=desde)
        n.lineas('112', k, pagina, -1, re.match(r'.*?(?=[”"])', t.split('\n')[0] + '”')[0].rstrip('. ') + '.')
    k = 'ro2019-31-S'
    n.cambiar('3', k, 6, 'En el caso de renovación de contratos', 'En el caso de prórroga de contratos')
    n.cambiar('5', k, 6, 'lo determina el inciso cuarto del artículo 58', 'lo determina el artículo 58')
    n.parrafo('143', k, 1, 'El plazo máximo de duración del contrato de servicios ocasionales', 'En el mismo artículo, en el cuarto inciso', desde=6)
    n.cambiar('143', k, 6, 'En caso de proceder a la renovación', 'En caso de proceder a la prórroga')
    n.cambiar('143', k, 6, 'el eSIPREN', pasaje(k, 'sistema informática determinado para el efecto', 'Disposición Derogatoria', desde=6)[1].rstrip('”. '))
    n.parrafo('25', 'ro2020-207-S', 'En la jornada especial', 'c) Por excepción y con la aprobación', 'El presente Decreto Ejecutivo', 'despues')
    k = 'ro2020-225-S'
    n.entero('116', k, 'Artículo 116.- De la estructuración', 'b) Sustitúyase')
    n.sin_titulo('282', k, 'Artículo 282.- El Ministerio de Trabajo actuará', 'DISPOSICIONES DEROGATORIAS')
    k = 'ro2020-97-EC'
    inn = l.INN.format(108, '')
    if pasaje(k, 'la inconstitucionalidad de las frases “obligatorias” y “Las servidoras', 'por lo tanto', desde=40)[0] != 40:
        raise ValueError('26-18-IN: la decisión no está en la página 40')
    n.cambiar(inn, k, 40, 'planes de compras de renuncias obligatorias con indemnización', 'planes de compras de renuncias con indemnización')
    n.cambiar(inn, k, 40, '\nLas servidoras y servidores públicos deberán cumplir obligatoriamente estos procesos aplicados por la administración.', '')
    n.anotar(inn, 'ro2024-583-2S', 37, 'Precedente obligatorio de la Corte Nacional de Justicia: si se anula la cesación por compra de renuncia obligatoria, el servidor vuelve a su puesto y cobra lo que dejó de percibir, y se le descuenta la indemnización que recibió.')
    n.entero('7', 'ro2021-459-6S', 'Art. 7.- Inhabilidad especial por mora', 'DISPOSICIÓN FINAL')
    n.suma('238', '238.1', 'ro2024-559-2S', 'Art. 238.1.- Alimentación Policía Nacional', 'DISPOSICIÓN TRANSITORIA')
    k = 'ro2025-26-3S'
    n.parrafo('18', k, 'a.-', 'En el caso de concederse comisión de servicios', 'B).- Agréguese', 'despues')
    n.parrafo('270', k, -1, 'Los asesores únicamente podrán subrogar', 'Artículo 2.- Elimínese', 'despues')
    n.entero('235', 'ro2025-63-4S', 'Art. 235.- De los seguros pagados', 'REFORMA AL REGLAMENTO SUSTITUTIVO')


# ---------- Decreto 57 (23/07/2025), anulado el 03/10/2025 ----------

def _ordenes():
    """{número de la orden: [(página, párrafo)]} del Título III del Decreto 57."""
    pares = [(p, re.sub(r'[\x00-\x1f\s]+', ' ', t).strip()) for p, t in l.parrafos('87-3S', 204, 228)]  # el PDF trae caracteres de control sueltos
    pares = pares[:next(i for i, (_, t) in enumerate(pares) if t.startswith('TÍTULO IV'))]
    ordenes, espera = {}, 1
    for pagina, t in pares:
        m = re.match(r'\W*(\d+)\)\s*(?=[A-ZÁÉÍÓÚ])', t)
        if m and int(m[1]) == espera:
            ordenes[espera] = []
            espera += 1
        if espera > 1:
            ordenes[espera - 1].append((pagina, t))
    if len(ordenes) != 52:
        raise ValueError(f'Decreto 57: {len(ordenes)} órdenes sobre el Reglamento de la LOSEP')
    return ordenes


def _decreto_57(n):
    k, o = '87-3S', _ordenes()
    antes = {p['num'] or p['etiqueta']: len(p['versiones']) for p in n.partes}

    def nuevo(i, desde=None, hasta=None):
        """(página, texto) de una orden, o de la parte que va entre dos subnumerales."""
        x = o[i][1:]
        if desde:
            a = next(j for j, (_, t) in enumerate(x) if re.match(rf'\W*{re.escape(desde)}\)', t)) + 1
            b = next((j for j, (_, t) in enumerate(x) if hasta and re.match(rf'\W*{re.escape(hasta)}\)', t)), len(x))
            x = x[a:b]
        t = '\n'.join(re.sub(r'^[^\w“"(]+(?=[\w“"(])', '', y).strip() for _, y in x)
        return x[0][0], re.sub(r'\s*[”"]\s*[.;]*\s*$', '', re.sub(r'^\s*["“]', '', t)).strip()

    def orden(i, dice):
        if dice not in o[i][0][1]:
            raise ValueError(f'Decreto 57, orden {i}: no dice «{dice}» sino «{o[i][0][1][:90]}»')

    for i, num in {3: '10', 4: '14', 11: '46', 15: '90', 17: '91', 18: '92', 19: '93', 20: '94', 21: '95', 22: '96', 23: '97', 31: '142', 32: '143', 34: '155', 37: '160', 38: '161', 39: '165', 40: '173', 41: '215', 42: '218',
                   44: '220', 46: '222', 49: '285', 51: '289'}.items():
        orden(i, f'Sustitúyase el artículo {num} por')
        pagina, t = nuevo(i)
        n.poner(num, k, pagina, n.numerado(num, t))
    for i, tras, num in ((7, '20', '20.1'), (8, '23', '23.1'), (10, '26', '26.1'), (16, '90', '90.1'), (48, '227', '227.1')):
        orden(i, f'artículo {tras}')
        pagina, t = nuevo(i)
        n._nueva(num, f'Art. {num}', n.numerado(num, t), k, pagina, n.parte(tras)['ubicacion'], tras)
    for i, num in {5: '15', 24: '98', 29: '129', 50: '287'}.items():
        orden(i, f'Elimínese el artículo {num}.')
        n.deroga(num, k, o[i][0][0], f'Artículo {num}.- Eliminado por el Decreto Ejecutivo 57 (R.O. 87, Tercer Suplemento, 23 de julio de 2025).')
    orden(52, 'Elimínese la Disposición Transitoria Séptima')
    n.deroga('Disposición transitoria Séptima', k, 228, 'Disposición transitoria Séptima.- Eliminada por el Decreto Ejecutivo 57 (R.O. 87, Tercer Suplemento, 23 de julio de 2025).')

    pagina, t = nuevo(1, '1.1', '1.2')
    n.lineas('3', k, pagina, '4.-', t)
    pagina, t = nuevo(1, '1.2')
    n.lineas('3', k, pagina, '4. ', t, 'despues')
    n.cambiar('4', k, 204, 'Ley de Extranjería', 'Ley Orgánica de Movilidad Humana', n.texto('4').split('\n')[0].count('Ley de Extranjería'))
    pagina, t = nuevo(2, '2.2')
    n.lineas('4', k, pagina, 'b.-', t, cuantos=4)
    pagina, t = nuevo(6)
    n.lineas('18', k, pagina, 'c.-', t)
    pagina, t = nuevo(9)
    n.lineas('25', k, pagina, -1, t, 'despues')
    pagina, t = nuevo(12)
    n.lineas('51', k, pagina, 0, t)
    n.lineas('55', k, 209, 1, '')
    n.cambiar('76', k, 209, 'regular o insuficiente', 'regular')
    pagina, t = nuevo(25)
    n.lineas('105', k, pagina, -1, t, 'despues')
    for letra, a, b in (('b.-', '26.1', '26.2'), ('e.-', '26.2', '26.3'), ('i.-', '26.3', '26.4')):
        pagina, t = nuevo(26, a, b)
        n.lineas('112', k, pagina, letra, t)
    ele = next(x for x in n.texto('112').split('\n') if x.startswith('l.-'))
    n.lineas('112', k, 214, 'l.-', re.sub(r'\s*y,$', '', ele))
    pagina, t = nuevo(26, '26.5')
    n.lineas('112', k, pagina, 'm.-', t, 'despues')
    pagina, t = nuevo(27)
    n.lineas('113', k, pagina, 'a) ', t)
    pagina, t = nuevo(28)
    n.lineas('122', k, pagina, 0, t, 'despues')
    pagina, t = nuevo(30)
    n.lineas('141', k, pagina, 1, t)
    pagina, t = nuevo(33)
    n.lineas('144', k, pagina, 0, t, cuantos=2)
    n.cambiar('156', k, 220, 'y/o económicas de las instituciones', nuevo(35)[1])
    pagina, t = nuevo(36, '36.1', '36.2')
    n.lineas('157', k, pagina, 'a) ', t)
    n.lineas('157', k, 221, 'b) ', '')
    n.lineas('157', k, 221, 'c) ', '')
    n.cambiar('157', k, 221, 'la Disposición General Primera de la LOSEP', nuevo(36, '36.3', '36.4')[1].rstrip('.'))
    pagina, t = nuevo(36, '36.4')
    n.lineas('157', k, pagina, 'f) ', t.rstrip('.') + '.')
    pagina, t = nuevo(43)
    n.lineas('219', k, pagina, 'd) ', t)
    pagina, t = nuevo(45)
    n.lineas('221', k, pagina, 'La evaluación la efectuará', t)
    n.cambiar('227', k, 226, 'calificación anual', 'calificación ' + nuevo(47)[1])

    # La Corte anuló por conexidad todo el Reglamento a la Ley de Integridad: ese día vuelve el texto anterior.
    for p in n.partes:
        clave = p['num'] or p['etiqueta']
        if p['versiones'][-1]['fuente']['ro'] != k:
            continue
        if clave not in antes:
            n.deroga(clave, '96-EC', 180, f'Artículo {clave}.- Sin efecto: la Corte Constitucional declaró inconstitucional el reglamento que lo agregó.')
        else:
            n.poner(clave, '96-EC', 180, p['versiones'][antes[clave] - 1]['texto'], True)
            p['derogado'] = False


def rglosep():
    n = Reglamento()
    _hasta_2016(n)
    _hasta_2025(n)
    _decreto_57(n)
    return n
