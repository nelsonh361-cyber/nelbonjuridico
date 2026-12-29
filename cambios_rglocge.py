"""Reglamento de la Ley Orgánica de la Contraloría General del Estado (Decreto 548, R.O. 119, 07/07/2003), con sus reformas.

El texto sale siempre de los documentos de `fuentes/`. La publicación de 2003 y los decretos 155, 586, 695 y 746 son imágenes:
su transcripción, corregida contra la página, está en `fuentes/transcripcion-….txt`.
"""
import re

import cambios_rg2022  # noqa: F401 (registra 87-3S y 186-3S)
import cambios_rg2009  # noqa: F401 (registra 516-4S)
import cambios_rgbienes as g
import consolidar as c

NOMBRE = 'Reglamento de la Ley Orgánica de la Contraloría General del Estado'
D548, D854, COIP, D695, D746 = 'ro2003-119', 'ro2008-253', 'ro2014-180-S', 'ro2023-278-6S', 'ro2023-324-3S'
D155, D586, D57, S52 = '516-4S', '186-3S', '87-3S', '96-EC'
c.DOCS.update({
    D548: ('2003-07-07', 'Decreto Ejecutivo 548, R.O. 119', c.CORTE + 'ZDUwMzQxMWMtNGQwOC00YWM2LWIzMTQtZTM3NzJhMzY3NTk5LnBkZiJ9'),
    D854: ('2008-01-16', 'Decreto Ejecutivo 854, R.O. 253', c.CORTE + 'ZGUyOGRmN2UtNzJmMC00YzA1LWFjZWQtOTYwZWM4YmZmMWQwLnBkZiJ9'),
    COIP: ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', c.CORTE + 'MjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    D695: ('2023-03-28', 'Decreto Ejecutivo 695, Sexto Suplemento del R.O. 278', c.CORTE + 'NDQ4YmM3MGItZDEyOC00MGEzLWFkNjItODhhN2NjOTNkNjFiLnBkZiJ9'),
    D746: ('2023-06-05', 'Decreto Ejecutivo 746, Tercer Suplemento del R.O. 324', c.CORTE + 'MjM5YjZlNTEtMDkxNS00NzM0LWI0MTItMmM3MTMxYjg2MjIxLnBkZiJ9'),
})
c.RIGE.setdefault(COIP, '2014-08-10')  # ciento ochenta días después de publicado (disposición final, página 144)
g.TRANSCRITAS.update({D548: D548, D695: D695, D746: D746, D155: 'rglocge-516-4S', D586: 'rglocge-186-3S'})


class Reglamento(g.Reglamento):
    ROTULO = 'Art.'


def _exige(clave, orden, pagina):
    if g.pasaje(clave, orden, None, pagina, pagina)[0] != pagina:
        raise ValueError(f'{clave}: la orden «{orden[:60]}» no está en la página {pagina}')


def rglocge():
    n = Reglamento('RGLOCGE', NOMBRE, D548)
    for x in g.articulos(D548, 3, 14):
        if x['num']:
            cuerpo, *_ = re.split(r'\n(?=Disposición Transitoria Primera)', x['texto'])
            n._nueva(x['num'], f"Art. {x['num']}", cuerpo, D548, x['pagina'], x['ubicacion'])
    for etiqueta, empieza, termina in (('Disposición transitoria Primera', 'Disposición Transitoria Primera.-', 'Disposición Transitoria Segunda.-'), ('Disposición transitoria Segunda', 'Disposición Transitoria Segunda.-', 'Art. Final.-'),
                                       ('Artículo final', 'Art. Final.-', None)):
        pagina, t = g.pasaje(D548, empieza, termina, 14, 14)
        n._nueva('', etiqueta, t, D548, pagina, 'Disposiciones transitorias' if 'trans' in etiqueta else 'Artículo final')

    # Decreto 854: "Ministerio de Economía y Finanzas" pasa a "Ministerio de Finanzas" en toda norma hasta el nivel de decreto
    _exige(D854, 'Art. 2.- En todo cuerpo normativo hasta con un nivel jerárquico de decreto ejecutivo, sustitúyase la frase', 7)
    for num, veces in (('29', 1), ('31', 3), ('53', 1)):
        n.cambiar(num, D854, 7, 'Ministerio de Economía y Finanzas', 'Ministerio de Finanzas', veces)

    # Código Orgánico Integral Penal, reformatoria Primera
    _exige(COIP, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico nacional en lo que diga', 121)
    n.cambiar('67', COIP, 121, 'del Código Penal', 'del Código Orgánico Integral Penal')
    n.anotar('67', COIP, 121, 'El Código Orgánico Integral Penal mandó cambiar el nombre «Código Penal» por el suyo en todas las normas, sin ajustar los números: el artículo 234 que aquí se cita es del Código Penal anterior.')

    # Decreto 155: capítulo IX
    n.pone('69', D155, 'Art. 69.- Informe de Pertinencia', None, '68', 'CAPÍTULO IX INFORME DE PERTINENCIA EN LA CONTRATACIÓN PÚBLICA', desde=7, hasta=7)

    # Decreto 586, artículo 36
    n.inciso_de('53', D586, 'a. ', 'De conformidad con el numeral 2', '2. En el literal e.', 'despues', desde=24, hasta=24)
    n.cambiar('53', D586, 24, 'los tribunales y juzgados de la República;', 'los tribunales y juzgados de la República ' + g.pasaje(D586, 'y en las actas de mediación', None, 24, 24)[1])

    # Decreto 695
    n.pone('4', D695, 'Art. 4.- Personas jurídicas', '"Art. 5.- Controles', desde=51, hasta=52)
    n.pone('5', D695, 'Art. 5.- Controles específicos', 'Artículo 2.- En el artículo 6', desde=51, hasta=52)
    n.inciso('6', D695, 52, '1. Entidades', '')
    n.inciso('6', D695, 52, '3. Compañías', '')
    n.inciso_de('6', D695, '6. ', '6. Otras entidades privadas', '3. Sustitúyase el numeral 7', desde=52, hasta=52)
    n.inciso_de('6', D695, '7. ', '7. Otras entidades privadas', 'DISPOSICIÓN FINAL', desde=52, hasta=52)

    # Decreto 746
    n.pone('4', D746, 'Art. 4.- Personas jurídicas', 'Artículo 2.- Sustitúyase', desde=17, hasta=19)
    n.pone('5', D746, 'Art. 5.- Controles específicos', 'Artículo 3.- Sustitúyase', desde=17, hasta=19)
    n.pone('6', D746, 'Art. 6.- Clasificación', 'Artículo 4.- De conformidad', desde=17, hasta=19)
    n.parte('6')['epigrafe'] = 'Clasificación de las entidades privadas que administran recursos públicos'
    for num in ('3', '37', '40'):
        n.anotar(num, D746, 19, 'El artículo 4 del Decreto 746 mandó eliminar de este reglamento «toda referencia a la determinación de porcentajes de recursos públicos con fines de control», sin decir qué palabras quitar. Aquí se deja el texto como se publicó: el porcentaje que menciona ya no limita el control.')

    # Decreto 57, reglamento de la Ley de Integridad Pública (artículo 4 y derogatoria Segunda)
    n.pone('52', D57, 'Artículo 52.- Financiamiento', '2) A continuación del artículo 52', desde=228, hasta=228)
    n.pone('52.1', D57, 'Artículo 52.1.- Del incremento', '“Artículo 52.2.-', '52', desde=229, hasta=229)
    n.pone('52.2', D57, 'Artículo 52.2.- Del mecanismo', '3) Sustitúyase el literal c)', '52.1', desde=229, hasta=229)
    n.inciso_de('53', D57, 'c. ', 'c. Asesoramiento previo', '4) A continuación del artículo 53', desde=229, hasta=229)
    n.pone('53.1', D57, 'Artículo 53.1.- Del asesoramiento', '5) Sustitúyase el artículo 55', '53', desde=229, hasta=230)
    n.pone('55', D57, 'Artículo 55.- Determinación', 'Artículo 5.- En el Reglamento General', desde=230, hasta=231)
    _exige(D57, 'SEGUNDA.- Deróguese el Capítulo IX, incluido el artículo 69, del Reglamento de la Ley Orgánica', 246)
    n.deroga('69', D57, 246, 'Art. 69.- Derogado por el Decreto Ejecutivo 57.')

    # Sentencia 52-25-IN/25: el Decreto 57 también es inconstitucional (página 180) y vuelve el texto anterior
    _exige(S52, 'a. El Reglamento General a la Ley Orgánica de Integridad Pública', 180)
    for num in ('52.1', '52.2', '53.1'):
        n.deroga(num, S52, 180, f'Art. {num}.- Sin efecto: la Corte Constitucional declaró inconstitucional el decreto que lo agregó.')
    for num in ('52', '53', '55', '69'):
        p = n.parte(num)
        n.poner(num, S52, 180, p['versiones'][-2]['texto'], True)
        p['derogado'] = False
    return n
