"""Reglamento General de la LOSNCP de 2008 (Decreto 1248, R.O. 399-S, 08/08/2008), con sus tres reformas hasta que lo reemplazó el Decreto 1700.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import cambios_losncp as l
import cambios_rg2009 as r9
import consolidar as c
from cambios_losncp import cita
from nucleo import lector

NOMBRE = 'Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública (2008)'
R1248, R1331, R1516, R1596 = 'ro2008-399-S', 'ro2008-427-S', 'ro2008-498-3S', 'ro2009-544-S-1596'
c.DOCS.update({
    R1248: ('2008-08-08', 'Decreto Ejecutivo 1248, Suplemento del R.O. 399', r9.CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTdkZTFhN2ItNjhjNC00MzQwLTlhZWMtNjBkYjY0ZGVjOWQwLnBkZiJ9'),
    R1331: ('2008-09-17', 'Decreto Ejecutivo 1331, Suplemento del R.O. 427', r9.CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTQ2OWY5MzUtNTZjNy00ODgxLWJiMGMtMjUzNjRkNDhmYjU5LnBkZiJ9'),
    R1516: ('2008-12-31', 'Decreto Ejecutivo 1516, Tercer Suplemento del R.O. 498', r9.CORTE + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMmU0NTVlOWQtNDY2OS00NjE2LTkxM2QtZWFkYjVkMGI1M2YzLnBkZiJ9'),
    # El enlace del Registro Oficial a este suplemento está roto; la OMPI conserva su texto como se publicó (`fuentes/ro2009-544-S.html`).
    R1596: ('2009-03-09', 'Decreto Ejecutivo 1596, Suplemento del R.O. 544', 'https://www.wipo.int/wipolex/es/legislation/details/11438'),
})
c.RIGIO['RGLOSNCP-2008'] = ('2008-08-08', '2009-05-12', 'RGLOSNCP-2009', 'el Decreto Ejecutivo 1700')

_CABEZA = re.compile(r'\s*\n?(?:T[IÍ]TULO|CAP[IÍ]TULO|SECCI[OÓ]N) [IVX]+(?: (?:[^a-z]|www\.compraspublicas\.gov\.ec)*)?$')
# Renglones de fórmulas que la publicación separa y la lectura une.
_FORMULAS = {
    '47': [('(c2*Pei) Donde:', '(c2*Pei)\nDonde:'), ('del Oferente i Pti =', 'del Oferente i\nPti ='), ('del oferente i Pei =', 'del oferente i\nPei ='), ('del oferente i c1=', 'del oferente i\nc1='),
           ('evaluación técnica c2 =', 'evaluación técnica\nc2 ='), ('evaluación económica Los coeficientes', 'evaluación económica\nLos coeficientes'), ('≤ 0.20 La propuesta', '≤ 0.20\nLa propuesta')],
    '62': [(';\ny, se publicará', '; y, se publicará')],
    '130': [('...\npnz1/Zo', '...pnz1/Zo'), ('CI, DI, EI,...ZI =', 'C1, D1, E1,...Z1 =')],
    '145': [('IPCo) Donde:', 'IPCo)\nDonde:'), ('planilla Po=', 'planilla\nPo='), ('del anticipo IPCo=', 'del anticipo\nIPCo=')],
}


def original():
    """El reglamento de 2008: páginas 4 a 25 de la publicación."""
    paginas = [h if 4 <= n <= 25 else [] for n, h in enumerate(c.hojas(R1248), 1)]
    for h in paginas:  # "Artículo" quedó en una línea y su número en la siguiente
        for i in range(len(h) - 1, 0, -1):
            if h[i - 1].strip() == 'Artículo' and re.match(r'\d+\.-', h[i].strip()):
                h[i - 1:i + 1] = [f'Artículo {h[i].strip()}']
        h[:] = [re.sub(r'^Artículo\. (?=52\.-)', 'Artículo ', x) for x in h]  # así está impreso
    return [{**t, 'texto': c.ordenar(t['texto'])} for t in lector.trozos(paginas)]


class Reglamento(r9.Reglamento):
    def __init__(self):
        self.sigla, self.nombre, self.fecha, self.fuentes, self.partes = 'RGLOSNCP-2008', NOMBRE, '2008-08-08', [R1248], []
        for t in original():
            texto = t['texto']
            if t['num']:
                for a, b in _FORMULAS.get(t['num'], ()):
                    texto = r9._una_vez(texto, a, b)
                self._nueva(t['num'], f"Art. {t['num']}", self.limpio(texto), R1248, t['pagina'], t['ubicacion'])
            elif re.search(r'\bPRIMERA\.-', texto):
                clase = 'general' if 'generales' in t['etiqueta'] else 'transitoria'
                for x in re.split(r'\s*\n?(?=\b(?:' + '|'.join(l.ORDINALES) + r')\.(?:-| P))', re.split(r'\nArtículo Final\.-', texto)[0])[1:]:
                    if x.strip():
                        nombre = x.split('.')[0]
                        self._nueva('', f"Disposición {clase} {l.ACENTOS.get(nombre, nombre.capitalize())}", x.strip(), R1248, t['pagina'], f'Disposiciones {clase}es' if clase == 'general' else 'Disposiciones transitorias')

    @staticmethod
    def limpio(t):
        while (n := _CABEZA.sub('', t).rstrip()) != t:
            t = n
        return t


def _decreto_1331(n):
    k = R1331
    if cita(k, '"evitarán" por la palabra "procurará"')[0] != 4:
        raise ValueError('La orden sobre el artículo 3 no está en la página 4')
    n.cambiar('3', k, 4, 'se evitarán medidas restrictivas para', 'se procurará medidas para')
    n.parrafo('10', k, 0, 'Para casos especiales que tengan que ver con medicinas', 'Artículo 3.- En el artículo 18', 'despues')
    n.parrafo('18', k, -1, 'Toda certificación que deba emitir', 'Artículo 4.- En el artículo 62', 'despues')
    n.parrafo('62', k, 0, 'En el caso de que exista una calificación previa', 'Artículo 5.- En el artículo 71', 'despues', cual=0)
    n.parrafo('71', k, -1, 'En el caso de que exista una calificación previa', 'Artículo 6.- En el inciso final', 'despues', cual=1)
    n.cambiar('94', k, 4, 'prevista en el artículo 70 de este Reglamento', 'prevista en el artículo 73 de este Reglamento')
    n.entero('99', k, 'Artículo 99.- Bienes y servicios.- Los procesos', 'Artículo 8.- Al final')
    pagina, t = cita(k, 'Estos contratos tendrán el carácter de excepcional', 'Artículo 9.- El inciso final')
    n.lineas('102', k, pagina, -1, n.texto('102').split('\n')[-1] + ' ' + t.strip(' "”'))
    n.parrafo('105', k, -1, 'En los municipios en los que no se cuente', 'Artículo 10.- En el primer inciso')
    n.cambiar('124', k, 5, ', incluida la ejecución de las garantías cuando fuere del caso.', '.')
    n.cambiar('149', k, 5, ' De no hacerlo, será sancionada por el Instituto Nacional.', '')
    pagina, t = cita(k, 'En los contratos en los que se emitió informe favorable', 'Artículo Final.- El presente decreto', desde=5, hasta=5)
    for a, b in (('CONTRATOS COMPLEMENTARIOS.. En', 'CONTRATOS COMPLEMENTARIOS.- En'), ('CONTRATOS COM- PLEMENTARIOS', 'CONTRATOS COMPLEMENTARIOS')):
        t = r9._una_vez(t, a, b)
    n._nueva('', 'Disposición transitoria innumerada (contratos complementarios)', 'DISPOSICION TRANSITORIA... ' + t.strip(' "”'), k, pagina, 'Disposiciones transitorias', 'Disposición transitoria Séptima')


def _decreto_1516(n):
    k = R1516
    n.entero('85', k, 'Artículo 85.-Recepción de las ofertas', 'Artículo 2.- Sustitúyese la Disposición')
    for nombre, empieza, termina in (('Segunda', 'Hasta el 28 de febrero del 2009, las entidades', 'Artículo 3.- En la Disposición'), ('Séptima', 'El uso de las herramientas del Portal', 'Artículo 5.- Añádase')):
        pagina, t = cita(k, empieza, termina, desde=16, hasta=17)
        n.poner(f'Disposición transitoria {nombre}', k, pagina, f"{nombre.upper().replace('É', 'E')}.- {t}")
    n.cambiar('Disposición transitoria Sexta', k, 17, 'hasta el 31 de diciembre de 2008', 'hasta el 28 de febrero de 2009')
    pagina, t = cita(k, ', sin perjuicio de las que pueda emitir', 'Artículo 4.- Sustitúyese', desde=17, hasta=17)
    n.cambiar('Disposición transitoria Sexta', k, pagina, 'la máxima autoridad de la entidad contratante.', 'la máxima autoridad de la entidad contratante' + t.strip(' ”.') + '.')
    tras = 'Disposición transitoria innumerada (contratos complementarios)'
    for nombre, empieza, termina in (('Octava', 'Hasta que el Instituto Nacional de Contratación Pública lo determine', 'Artículo 6.- Añádese'), ('Novena', 'La máxima autoridad de cada entidad contratante aprobará', 'Artículo Final.-')):
        pagina, t = cita(k, empieza, termina, desde=17, hasta=17)
        n._nueva('', f'Disposición transitoria {nombre}', f'{nombre.upper()}.- {t}', k, pagina, 'Disposiciones transitorias', tras)
        tras = f'Disposición transitoria {nombre}'


def _decreto_1596(n):
    hoja = re.search(r'\[\[p2\]\]\n(.*?)\n\[\[p3\]\]', (c.FUENTES / 'transcripcion-ro2009-544-S.txt').read_text('utf8'), re.S)[1]
    if 'Disposición Transitoria Sexta, sustitúyase la frase "28 de febrero de 2009" por "30 de abril de 2009"' not in hoja:
        raise ValueError('El Decreto 1596 no dice lo esperado')
    n.cambiar('Disposición transitoria Sexta', R1596, 2, '28 de febrero de 2009', '30 de abril de 2009')


def rg2008():
    n = Reglamento()
    _decreto_1331(n)
    _decreto_1516(n)
    _decreto_1596(n)
    return n
