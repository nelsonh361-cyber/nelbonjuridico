"""Cambios que las publicaciones oficiales ordenan sobre cada norma propia, en orden de fecha.

Las frases entre comillas salen de los documentos de `fuentes/`. El suplemento 337 tiene palabras que se ven
en la página pero no están en su texto digital: COMPLETAR las repone, leídas de la imagen.
"""
import re

import consolidar as c

RG = 'Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública'


def _transcrito(clave):
    return (c.FUENTES / f'transcripcion-{clave}.txt').read_text('utf8').split('\n')


def _tramo(lineas, desde, hasta=None):
    """Líneas entre la que empieza con `desde` (sin incluirla) y la que empieza con `hasta`."""
    i = next(n for n, x in enumerate(lineas) if x.startswith(desde)) + 1
    f = next((n for n, x in enumerate(lineas[i:], i) if hasta and x.startswith(hasta)), len(lineas))
    return lineas[i:f]


def _limpio(lineas):
    return re.sub(r'\s*["”\']\s*$', '', re.sub(r'^\s*["“\']', '', c.unir(lineas))).strip()


# ---------- Decreto 461 (R.O. 337-3S) ----------

COMPLETAR = {  # artículo del decreto: [(cómo queda cortado, cómo dice la página)]
    2: [], 6: [('\nproveedor se encuentra en capacidad', '\nEl estado “Habilitado” se configura cuando el proveedor se encuentra en capacidad'), ('su Reglamento y demás$', 'su Reglamento y demás prohibiciones establecidas en el ordenamiento jurídico.')],
    7: [('por su normativa$', 'por su normativa específica.')],
    8: [('penales a que$', 'penales a que hubiere lugar.')],
    10: [('los órganos de$', 'los órganos de control.')],
    11: [('procedimiento de$', 'procedimiento de contratación pública.')],
    13: [('$', '\nEn el caso de los procedimientos especiales se aplicará su propia normativa.')],
    14: [('mejor valor por$', 'mejor valor por dinero.')],
    15: [('formulario único *;', 'formulario único de la oferta;')],
    16: [('igualdad y rac$', 'igualdad y racionalidad.')],
    20: [('adjudicación parcial o$', 'adjudicación parcial o por ítems.')],
    21: [('los instrumentos$', 'los instrumentos internacionales.')],
    24: [('nuevas tecn$', 'nuevas tecnologías.')],
    25: [('previa del en$', 'previa del ente rector en materia de salud.')],
    26: [('plazos de entrega establecido$', 'plazos de entrega establecidos.')],
    27: [('de la suscripción$', 'de la suscripción de la orden de compra.')],
    31: [('del Catálogo G$', 'del Catálogo General.')],
    33: [('registro de productos y$', 'registro de productos y creación de productos y características.')],
    35: [('^uando', 'Cuando'), ('para integrar$', 'para integrar la Comisión Técnica, con voz y voto.')],
    37: [('^ente,', 'Adicionalmente,')],
    38: [('adjudicata$', 'adjudicatario.')],
    39: [('inmediata, sin$', 'inmediata, sin que exista justificación para su demora.')],
    43: [('resolución del$', 'resolución del contrato.')],
    44: [('^responsable', 'Será responsable'), ('ámbito de sus$', 'ámbito de sus competencias.')],
    45: [('avance de obra$', 'avance de obra.')],
    47: [('pertinente para$', 'pertinente para motivar la inclusión.')],
    48: [('a las que hubier$', 'a las que hubiere lugar.')],
    50: [('Portal de Contratación P$', 'Portal de Contratación Pública.')],
    51: [('predictibilidad de sus? ?cr$', 'predictibilidad de sus criterios institucionales.')],
    53: [('procedimiento de$', 'procedimiento de supervisión.')],
    55: [('consolide los crite$', 'consolide los criterios institucionales y los precedentes de control.')],
    57: [('de las responsa$', 'de las responsabilidades administrativas, civiles o penales a que hubiere lugar.')],
}
SUSTITUYE = {1: '3', 2: '15', 3: '17', 4: '26', 5: '34', 6: '35', 7: '48', 8: '49', 10: '61', 12: '65', 13: '73', 14: '74', 15: '99', 16: '100', 17: '102', 18: '104', 20: '112', 22: '119',
             24: '126', 25: '127', 26: '128.1', 27: '128.2', 31: '178', 32: '182', 38: '343', 39: '346', 40: '349', 42: '356', 43: '358', 47: '415', 48: '416', 49: '417', 50: '426', 52: '431',
             54: '432', 55: '433', 56: '434', 57: '435', 58: '436'}


def _decreto461():
    """{artículo del decreto: (página, texto ya completado)}"""
    lineas = [(n, x) for n, h in enumerate(c.hojas('337-3S'), 1) for x in h]
    inicios, espera = [], 1
    for i, (_, x) in enumerate(lineas):
        if re.match(rf'Artículo {espera}\.- (?:Sustitúyase|Agréguese|Incorpórese|Modifíquese|Elimínese)', x):
            inicios.append(i)
            espera += 1
    fin = next(i for i, (_, x) in enumerate(lineas) if x.startswith('DISPOSICIONES TRANSITORIAS'))
    if len(inicios) != 58:
        raise ValueError(f'Se esperaban 58 artículos del Decreto 461 y hay {len(inicios)}')
    sale = {}
    for k, (a, b) in enumerate(zip(inicios, [*inicios[1:], fin]), 1):
        cuerpo = a + 1
        while not lineas[cuerpo - 1][1].rstrip().endswith((':', 'frase', '.')):
            cuerpo += 1
        t = c.unir([x for _, x in lineas[cuerpo:b]])
        for cortado, entero in COMPLETAR.get(k, []):
            t, veces = re.subn(cortado, entero.replace('\\', r'\\'), t.strip(), count=1)
            if not veces:
                raise ValueError(f'Decreto 461, artículo {k}: no se halló «{cortado}» en …{t[-160:]!r}')
        sale[k] = (lineas[a][0], t.strip())
    return sale


def _con_titulo(num, texto):
    """Repone "Artículo N.- ", que en esa edición aparece cortado de varias formas."""
    texto += '' if texto[-1] in '.;:”"' else '.'
    return f'Artículo {num}.- ' + re.sub(r'^(?:(?:Art[íi]culo|ículo|tículo|culo|lo)\s*)?[\d.]*\s*\.?\s*[-–]?\s*', '', texto, count=1)


def _aplicar461(n):
    k = '337-3S'
    d = _decreto461()
    for a, num in SUSTITUYE.items():
        n.poner(num, k, d[a][0], _con_titulo(num, d[a][1]))
    n.despues('60', k, d[9][0], None, d[9][1])
    n.agregar('62', '62.1', k, d[11][0], _con_titulo('62.1', d[11][1]))
    cuarto = c.unir(_tramo(d[19][1].split('\n'), 'A. Sustitúyase', 'B. Incorpórese'))
    quinto = '\n'.join(_tramo(d[19][1].split('\n'), 'B. Incorpórese'))
    n.inciso('106', k, d[19][0], 'La experiencia específica deberá estar', cuarto)
    n.despues('106', k, d[19][0], 'La experiencia específica estará', quinto)
    _agregar_varios(n, '114', ['114.1', '114.2'], k, d[21])
    _agregar_varios(n, '125', ['125.1'], k, d[23])
    _agregar_varios(n, '128.5', ['128.6', '128.7'], k, d[28])
    n.cambiar('143', k, d[29][0], 'naturaleza empresarial propia', 'naturaleza empresarial propia, o actividades específicas en sectores estratégicos definidos por el ente rector en la materia,')
    n.cambiar('144', k, d[30][0], 'objeto social vigente', 'objeto social vigente y sus actividades económicas')
    _agregar_varios(n, '185', ['185.1', '185.2'], k, d[33])
    n.despues('190', k, d[34][0], 'Artículo 190.-', d[34][1])
    n.inciso('223', k, d[35][0], 'En caso de que el proceso de selección', d[35][1])
    n.eliminar('248', k, d[36][0])
    n.despues('284', k, d[37][0], 'Las especificaciones técnicas de las raciones', d[37][1])
    n.inciso('350', k, d[41][0], '3. Para los contratos cuya cuantía', d[41][1])
    n.inciso('362', k, d[44][0], 'Será también responsable de la revisión', d[44][1])
    _agregar_varios(n, '365', ['365.1'], k, d[45])
    partes = d[46][1].split('\n')
    n.inciso('378', k, d[46][0], 'En ningún caso los pagos excederán', c.unir(_tramo(partes, 'A. Sustitúyase', 'B. Sustitúyase')))
    n.inciso('378', k, d[46][0], 'Una vez efectuada la recepción', c.unir(_tramo(partes, 'B. Sustitúyase')).rstrip('.') + '.')
    _agregar_varios(n, '426', ['426.1'], k, d[51])
    _agregar_varios(n, '431', ['431.1'], k, d[53])


def _agregar_varios(n, tras, nums, clave, dato):
    """Artículos nuevos que vienen seguidos en una misma orden. Los títulos de sección pasan a `ubicacion`."""
    pagina, texto = dato
    cortes = [0] + [texto.index(f'Artículo {x}.-') for x in nums[1:]] + [len(texto)]
    for x, a, b in zip(nums, cortes, cortes[1:]):
        t, donde = texto[a:b].strip(), None
        if f'Artículo {x}.-' in t:
            previo, t = t.split(f'Artículo {x}.-', 1)
            t = c.ordenar(f'Artículo {x}.-{t}')
            t += '' if t[-1] == '.' else '.'
        else:
            t = _con_titulo(x, t)
        n.agregar(tras, x, clave, pagina, t, donde)
        tras = x


# ---------- las normas ----------

def rglosncp():
    n = c.Norma('RGLOSNCP', RG, '153-9S')
    n.partes = [p for p in n.partes if p['versiones'][0]['texto'] != 'DISPOSICIONES GENERALES']
    final = n.parte('Disposición final')['versiones'][0]
    final['texto'] = final['texto'].split('\nDaniel Noboa')[0]

    _tablas(n)

    k = '155-7S'  # fe de erratas
    n.cambiar('43', k, 5, 'al amparo del artículo 3 del Reglamento', 'al amparo del artículo 5 del Reglamento')
    n.cambiar('65', k, 5, 'mejor costo por dinero', 'mejor valor por dinero')
    n.cambiar('88', k, 6, 'un profesional a fin al objeto', 'un profesional afín al objeto')
    n.cambiar('95', k, 6, 'previstos en el artículo 11 del', 'previstos en el artículo 17 del')
    n.cambiar('106', k, 6, '140.000.000', '14.000.000', 2)
    n.cambiar('111', k, 6, 'conforme al artículo 102 de la Ley', 'conforme al artículo 115 de la Ley')
    n.cambiar('269', k, 7, 'recibidas. La proforma tendrá los efectos de la oferta. Se procurará', 'recibidas. Se procurará')
    n.cambiar('269', k, 7, 'las aclaraciones necesarias que solicita la entidad en el término de máximo de dos (2) días', 'las aclaraciones necesarias en el término máximo de dos (2) días')
    n.cambiar('281', k, 8, 'setenta por ciento (50%)', 'cincuenta por ciento (50%)')
    n.cambiar('332', k, 8, '3. El SERCOP efectuará', 'El SERCOP efectuará')
    n.cambiar('332', k, 8, '\n4. De forma directa en las plataformas', '\n3. De forma directa en las plataformas')
    n.cambiar('332', k, 8, '\n5. En caso de que la entidad', '\n4. En caso de que la entidad')
    n.cambiar('373', k, 10, 'último inciso del artículo 81 de la Ley', 'último inciso del artículo 93 de la Ley')
    n.cambiar('375', k, 10, 'artículos 476 y 477', 'artículos 376 y 377')
    n.cambiar('416', k, 11, 'Inclusión inmediata Si el', 'Inclusión inmediata: Si el')
    n.cambiar('416', k, 11, 'previstos en el artículo 19 de la Ley', 'previstos en el artículo 20 de la Ley')
    n.cambiar('Disposiciones generales', k, 11, 'en el marco de la Ley Orgánica de Integridad Pública. Corresponde', 'en el marco de la Ley. Corresponde')
    n.cambiar('Disposiciones transitorias', k, 12, 'vigentes al momento de su convocatoria', 'vigentes al momento de su inicio')

    n.despues('125', '185-S', 26, 'El convenio marco, en estos casos', 'El presente procedimiento podrá ser convocado las veces que resulten necesarias, siempre que se justifique de forma técnica y debidamente fundamentada la necesidad de la '
              'contratación por parte del ente rector de salud, hasta la suscripción del convenio marco de una subasta inversa corporativa exitosa y la incorporación del medicamento en el repertorio virtual.')

    k, t = '206-3S', _transcrito('206-3S')
    n.despues('119', k, 40, '4. Adquisición a través de organismos', '5. Adquisición por abastecimiento centralizado.\n6. Adquisición de bienes estratégicos en salud con apoyo tecnológico.')
    n.cambiar('126', k, 40, 'Adquisición a través de organismos o convenios internacionales.-', 'Adquisición a través de organismos, convenios internacionales y/o Estados.-')
    n.despues('126', k, 40, None, _limpio(_tramo(t, '"Art. 126.', 'Agréguese a continuación del artículo 128')))
    tras = '128'
    for x, sigue in [('128.1', 'Art. 128.2'), ('128.2', 'Art. 128.3'), ('128.3', 'Parágrafo Quinto'), ('128.4', 'Art. 128.5'), ('128.5', 'DISPOSICI')]:
        i = next(m for m, y in enumerate(t) if re.match(rf'"?Art\. {re.escape(x)}\.-', y))
        f = next((m for m, y in enumerate(t[i + 1:], i + 1) if y.startswith(sigue)), len(t))
        texto = re.sub(r'^"?Art\.', 'Artículo', _limpio(t[i:f]))
        n.agregar(tras, x, k, {'128.1': 40, '128.2': 41, '128.3': 42, '128.4': 42, '128.5': 43}[x], texto,
                  'Parágrafo Quinto. Adquisición de bienes estratégicos en salud con apoyo tecnológico' if x in ('128.4', '128.5') else 'Parágrafo Cuarto. Adquisición por abastecimiento centralizado', True)
        tras = x

    n.despues('129', '215-2S', 3, 'c) Blindaje de vehículos', 'd) La adquisición de pasajes en cualquier medio de transporte, destinados a la movilización de los servidores, agentes u operadores encargados de la protección, transporte y seguridad '
              'de las principales autoridades del país;\ne) La contratación de los servicios de transporte terrestre, aéreo, marítimo o fluvial, requeridos para la ejecución de operaciones de seguridad, inteligencia, control, protección o respuesta '
              'inmediata; y,\nf) La adquisición de combustibles, lubricantes y derivados, necesarios para la operatividad de vehículos, aeronaves, embarcaciones y demás medios logísticos utilizados en operaciones de seguridad.')

    _decreto356(n)
    _aplicar461(n)
    return n


def _tablas(n):
    """Vuelve a escribir en filas las tablas que el PDF entrega como una sola línea."""
    n.retocar('91', r'Montos \(USD\) Término mínimo exigido .*? en adelante 6 días ', """Montos (USD) | Término mínimo exigido
Superior a 10.000 hasta 100.000 | 2 días
Superior a 100.000 hasta 500.000 | 4 días
Superior a 500.000 en adelante | 6 días
""")
    cabeza = 'Fracción básica | Exceso hasta | Patrimonio exigido sobre la fracción básica | Patrimonio exigido sobre el excedente de la fracción básica'
    comunes = """500.000,01 | 1'000.000,00 incluido | 15.000,00 | 10% sobre el exceso de la fracción básica
1'000.000,01 | 5'000.000,00 incluido | 75.000,00 | 12,5% sobre el exceso de la fracción básica
5'000.000,01 | 10'000.000,00 incluido | 625.000,00 | 15% sobre el exceso de la fracción básica
10'000.000,01 | En adelante | 1.500.000,00 | 17,5% sobre el exceso de la fracción básica"""
    n.retocar('93', r'(?<=vaya a realizarse:)\s*BIENES Y/O SERVICIOS.*17,5% sobre el exceso de la fracción básica ', f"""
Bienes y/o servicios
{cabeza}
0 | 500.000,00 incluido | - | 5% sobre el exceso de 250.000 incluido
{comunes}
Obras
{cabeza}
0,00 | 200.000,00 incluido | NO APLICA | 5% sobre el exceso de la fracción básica
200.000,01 | 500.000,00 incluido | 3.000,00 | 5% sobre el exceso de la fracción básica
{comunes}
""")
    n.retocar('96', r'Montos \(USD\) Término mínimo exigido .*$', """Montos (USD) | Término mínimo exigido
Superior a 10.000 hasta 100.000 | No menor a 2 días
Superior a 100.000 hasta 500.000 | No menor a 4 días
Superior 500.000 a 1.000.000 | No menor a 6 días
1´000.000 en adelante | No menor a 10 días""")
    n.retocar('106', r'Montos USD \(a partir\) Hasta USD .*?140\.000\.000 En adelante No mayor a 70% No mayor a 40% No mayor a 30% ', """Montos USD (a partir) | Hasta USD | Monto de experiencia general mínima requerida en relación al presupuesto referencial | Monto de experiencia específica mínima requerida en relación al presupuesto referencial | Monto mínimo requerido por cada contrato en relación al monto determinado en la experiencia mínima general o específica, según corresponda
10.000 | 250.000 | No mayor a 20% | No mayor a 10% | No mayor a 10%
250.000 | 500.000 | No mayor a 30% | No mayor a 15% | No mayor a 15%
500.000 | 1.000.000 | No mayor a 40% | No mayor a 20% | No mayor a 20%
1.000.000 | 7.000.000 | No mayor a 50% | No mayor a 25% | No mayor a 25%
7.000.000 | 140.000.000 | No mayor a 60% | No mayor a 30% | No mayor a 30%
140.000.000 | En adelante | No mayor a 70% | No mayor a 40% | No mayor a 30%
""")
    n.retocar('170', r'0\.80 <<= c1 <<= 0\.90\s*0\.10 <<= c2 <<= 0\.20 ', '0.80 ≤ c1 ≤ 0.90\n0.10 ≤ c2 ≤ 0.20\n')


def _decreto356(n):
    k, t = '260-3S', _transcrito('260-3S')
    n.cambiar('3', k, 6, 'del cuarto grado', 'hasta el cuarto grado')
    n.inciso('8', k, 7, 'Artículo 8.-', _limpio(_tramo(t, 'Artículo 2.-', '3.- Sustitúyase')).rstrip('.') + '.')
    n.inciso('9', k, 7, '2. Las contrataciones realizadas', _limpio(_tramo(t, '3.- Sustitúyase', 'Artículo 4.-')).replace('Artículo\n', '').replace('Artículo "', '').lstrip('"'))
    n.poner('149', k, 7, _limpio(_tramo(t, 'Artículo 4.-', 'Artículo 5.-')), True)
    n.inciso('150', k, 8, '2. La resolución de la entidad', _limpio(_tramo(t, 'Artículo 5.-', 'Artículo 6.-')))
    n.inciso('151', k, 8, '2. La convocatoria deberá adjuntar', _limpio(_tramo(t, 'Artículo 6.-', 'Artículo 7.-')))
    n.poner('152', k, 9, _limpio(_tramo(t, 'Artículo 7.-', 'Artículo 8.-')), True)
    n.poner('154', k, 9, _limpio(_tramo(t, 'Artículo 8.-', 'Artículo 9.-')), True)
    n.cambiar('426', k, 9, 'Al momento de iniciar', 'Al momento de iniciar la supervisión')
    n.inciso('426', k, 9, '6. Se analizará la medida', '')
    n.cambiar('432', k, 10, 'En su primera notificación, el SERCOP', 'El SERCOP')
    n.cambiar('432', k, 10, 'perderá su competencia en razón del tiempo, y, ', '')
    informe = _limpio(_tramo(t, 'c) Sustitúyase el décimo primer inciso', 'Artículo 12.-')).replace('siguiente:\n', '')
    n.inciso('432', k, 10, 'La máxima autoridad del SERCOP iniciará', informe)
    n.cambiar('433', k, 10, 'perderá su competencia en razón del tiempo, y ', '', 3)
    n.inciso('433', k, 10, 'La máxima autoridad del SERCOP iniciará', informe, 3)
    tabla = 'Nivel de infracción | Rango de referencia | Tiempo de sanción | Sanción en caso de reincidencia'
    n.agregar('436', '437', k, 10, '\n'.join([
        'Artículo 437.- Gradación de sanciones a proveedores.- Para la imposición de las sanciones previstas en el artículo 120 de la Ley Orgánica del Sistema Nacional de Contratación Pública, se aplicarán los siguientes criterios:',
        '1. Para las infracciones tipificadas en los literales a) y c) del artículo 119 de la Ley Orgánica del Sistema Nacional de Contratación Pública se impondrán las sanciones que se detallan a continuación, de acuerdo al presupuesto referencial del '
        'procedimiento de contratación en el que se haya cometido la infracción:',
        'a) Para las infracciones cometidas dentro de procedimientos de Subasta Inversa Electrónica, se tomarán como referencia los siguientes montos de presupuesto referencial:', tabla,
        'Leve | Menor o igual a $49.854 | 60 días plazo | 181 días plazo', 'Grave | Entre $49.854.01 y $119.624 | 120 días plazo | 270 días plazo', 'Muy Grave | Mayor o igual a $119.624.01 | 180 días plazo | 360 días plazo',
        'b) Para las infracciones cometidas dentro de los procedimientos de régimen común y especial, se tomarán como referencia los siguientes montos del presupuesto referencial:', tabla,
        'Leve | Menor o igual a $72.732 | 60 días plazo | 181 días plazo', 'Grave | Entre $72.732.01 y $279.472 | 120 días plazo | 270 días plazo', 'Muy Grave | Mayor o igual a $279.472.01 | 180 días plazo | 360 días plazo',
        '2. Para la infracción tipificada en el literal b) del artículo 119 de la Ley Orgánica del Sistema Nacional de Contratación Pública se impondrán las sanciones que se detallan a continuación de acuerdo a los tipos de mal uso del Portal de Contratación '
        'Pública establecidos en el artículo 25 del Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública:',
        'Nivel de infracción | Tipos de mal uso del Portal de Contratación Pública conforme el art. 25 RGLOSNCP | Tiempo de sanción | Sanción en caso de reincidencia',
        'Leve | Publicación de información y/o mensajes no relacionados | 60 días plazo | 181 días plazo', 'Grave | Suplantación de Identidad; Uso de Información Privilegiada | 120 días plazo | 270 días plazo',
        'Muy Grave | Acceso no Autorizado; Manipulación de Datos; Interferencia en el Funcionamiento | 180 días plazo | 360 días plazo',
        '3. La infracción tipificada en el literal d) del artículo 119 de la Ley Orgánica del Sistema Nacional de Contratación Pública se considera muy grave y será sancionada con la suspensión en el Registro Único de Proveedores (RUP) por el plazo de ciento '
        'ochenta (180) días. El SERCOP determinará la nulidad de la certificación obtenida de forma irregular como medida administrativa independiente a la sanción.']), 'Sección Tercera. Gradación de las sanciones', True)


c.DOCS.update({
    'ro2023-257-S': ('2023-02-27', 'Acuerdo 004-CG-2023, Suplemento del R.O. 257', c.CORTE + 'MjRkNTM5MjUtZjIyMy00Y2FiLTk2YjgtODllNTdlNjlmYWRkLnBkZiJ9'),
    'ro2023-284-4S': ('2023-04-05', 'Fe de erratas, Cuarto Suplemento del R.O. 284', c.CORTE + 'MTc0Y2Q3MWMtZTc1My00ODY2LThhNjMtNjczNmVmYTY4NjI2LnBkZiJ9'),
})


def _custodia(n):
    """406-07: el Registro Oficial cortó el último párrafo y lo completó con una fe de erratas. El PDF de la Contraloría ya trae el texto completo."""
    completa = n.texto('406-07')
    hojas = c.hojas('ro2023-257-S')
    lineas = [x for x in [*hojas[43], *hojas[44]] if x.strip() not in ('g', ',', 'g,')]  # restos del renglón que se cortó
    publicada = c.unir(_tramo_desde(lineas, '406-07 Custodia', '406-08 Uso'))
    corregido = c.unir(_tramo_desde(c.hojas('ro2023-284-4S')[158], 'Los directivos mantendrán', '406-08 Uso'))
    cortado = publicada.split('\n')[-1]
    if not corregido.endswith(cortado) or c._plano(publicada[:-len(cortado)] + corregido) != c._plano(completa):
        raise ValueError('NCI 406-07: la fe de erratas no completa el texto publicado')
    n.parte('406-07')['versiones'] = [n._version('ro2023-257-S', publicada, 44, False)]
    n.fuentes.append('ro2023-257-S')
    n.poner('406-07', 'ro2023-284-4S', 159, completa)


def nci():
    n = c.Norma('NCI', 'Normas de Control Interno para las Entidades, Organismos del Sector Público y Personas Jurídicas de Derecho Privado que dispongan de Recursos Públicos', 'cge-004-CG-2023')
    _custodia(n)
    lineas = [x for h in c.hojas('74')[43:46] for x in h]
    n.poner('401-05', '74', 45, c.unir(_tramo_desde(lineas, '401-05 Documentación', '403-02 Constancia')))
    n.poner('403-02', '74', 46, c.unir(_tramo_desde(lineas, '403-02 Constancia', 'DISPOSICIÓN GENERAL')))
    lineas = [x for h in c.hojas('160-S')[70:73] for x in h]
    ultimo = n.texto('403-03').split('\n')[-1]
    n.inciso('403-03', '160-S', 72, ultimo[:60], _limpio(_tramo(lineas, 'último por el siguiente texto', 'DISPOSICIÓN GENERAL')))
    return n


def _tramo_desde(lineas, desde, hasta):
    i = next(m for m, x in enumerate(lineas) if x.startswith(desde))
    return lineas[i:next(m for m, x in enumerate(lineas[i:], i) if x.startswith(hasta))]


def sercop6():
    n = c.Norma('SERCOP-2026-0006', 'Resolución R.E-SERCOP-2026-0006, régimen de transición del Reglamento General de la LOSNCP', 'sercop-2026-0006')
    n.anotar('10', '417-5S', 8, 'El término de sesenta (60) días del numeral 7, segundo inciso, se amplió en treinta (30) días término, contados desde la suscripción y publicación de la Resolución R.E-SERCOP-2026-0007 '
             '(25/11/2026) en el portal del SERCOP. Esa resolución también fija el modelo, el canal de entrega y los efectos de no presentar la declaración juramentada de integridad.')
    return n


def sercop1():
    # Quedan fuera las páginas de firmas, portada e índice (1, 15 a 17 y 41) y la Resolución 0002, que empieza en la 42.
    return c.Norma('SERCOP-2026-0001', 'Resolución R.E-SERCOP-2026-0001, metodología para la potestad sancionadora del SERCOP', '209-3S', {*range(2, 15), *range(18, 41)})


from cambios_carrera import carrera  # noqa: E402
from cambios_cc import cc  # noqa: E402
from cambios_cna import cna  # noqa: E402
from cambios_coa import coa  # noqa: E402
from cambios_coescop import coescop  # noqa: E402
from cambios_cogep import cogep  # noqa: E402
from cambios_cootad import cootad  # noqa: E402
from cambios_coip import coip  # noqa: E402
from cambios_coplafip import coplafip  # noqa: E402
from cambios_cre import cre  # noqa: E402
from cambios_ct import ct  # noqa: E402
from cambios_ctrib import ctrib  # noqa: E402
from cambios_de308 import de308  # noqa: E402
from cambios_erjafe import erjafe  # noqa: E402
from cambios_locge import locge  # noqa: E402
from cambios_losncp import losncp  # noqa: E402 (usa las piezas de consolidar)
from cambios_losep import losep  # noqa: E402
from cambios_lotttsv import lotttsv  # noqa: E402
from cambios_lrti import lrti  # noqa: E402
from cambios_ralrti import ralrti  # noqa: E402
from cambios_rgbienes import rgbienes  # noqa: E402
from cambios_rgcoplafip import rgcoplafip  # noqa: E402
from cambios_rglocge import rglocge  # noqa: E402
from cambios_rglosep import rglosep  # noqa: E402
from cambios_rg2008 import rg2008  # noqa: E402
from cambios_rg2009 import rg2009  # noqa: E402
from cambios_rg2022 import rg2022  # noqa: E402

TODAS = [rglosncp, nci, sercop6, sercop1, losncp, rg2008, rg2009, rg2022, cre, locge, coplafip, coescop, carrera, coa, de308, rgbienes, rglocge, rgcoplafip, losep, rglosep, cogep, cna, ct, cc, lotttsv, cootad, ctrib, lrti, coip, erjafe, ralrti]
