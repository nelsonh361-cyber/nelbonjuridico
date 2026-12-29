"""Ley de Régimen Tributario Interno (codificación 2004-026, Suplemento del R.O. 463, 17/11/2004), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen, y las publicaciones con tablas, están en `fuentes/transcripcion-CLAVE-lrti.txt` (las tablas, leídas en la imagen de la página).
Dos ediciones no están en línea en el Registro Oficial (Tercer Suplemento del 242 y Suplemento del 497): se usa el ejemplar firmado que publicó la
Asamblea, conservado por web.archive.org. Las páginas que se citan de ellas son las de ese ejemplar.
Las resoluciones con que el Servicio de Rentas Internas actualiza cada año los rangos y tarifas no reforman la ley: no crean versiones.
"""
import re

import consolidar as c
from cambios_ctrib import COGEP, COIP, COMF, COPCI, DES, DL742, EFI, EMP, EQ, EQF, FOM, GENERALES, I08, INC14, INN, INTEG, L09, REA, REF, S52, SIMP, SOL, SP, TRAN, Tributaria, leida, separa, toma, _DOS, _ROTULO, _UNA, _VIEJO

NOMBRE = 'Ley de Régimen Tributario Interno'
O, FE4, BEN, F89, MAN16, HID, EPS, AMB, DISC = 'ro2004-463-S', 'ro2004-478', 'ro2005-148', 'ro2007-63-S', 'ro2008-393-S', 'ro2010-244-S', 'ro2011-444', 'ro2011-583-S', 'ro2012-796-S'
GAS, D10B, MIN, CIN, MERC, APP, JUEG, OCT, CESC, CULT, PLUS, ABR, SEP, DPLUS, AGO, E486, S58, S44, E234, D645, E475, E516, E525, E699, SOLN, E80, E151, E256 = 'ro2012-847-S', 'ro2013-15', 'ro2013-37-2S', 'ro2013-56-2S', 'ro2014-249-S', '652-S', 'ro2016-802-2S', 'ro2016-860-2S', '899-S', 'ro2016-913-6S', 'ro2016-913-7S', 'ro2017-986-S', 'ro2017-75-S', 'ro2018-206-2S', 'ro2019-19-2S', 'ro2021-486-S', 'ro2022-6-EC', 'ro2022-76-EC', 'ro2023-234-S', 'ro2023-235-2S', 'ro2024-475-2S', 'ro2024-516-S', '525-S', 'ro2024-699-5S', 'ro2025-56-6S', 'ro2025-80-4S', 'ro2025-151-9S', 'ro2026-256-3S'
L497, PLAN, S110, V58, S10, RIES, IVA, CN23, CN26 = 'ro2008-497-S', 'ro2010-306-2S', 'ro2023-160-EC', 'ro2023-283-EC', 'ro-cc-1790-18-EP', 'ro2024-488-3S', 'ro2024-700-4S', 'ro2023-261-2S', 'ro2026-236'
_V = c.CORTE
HUAQ, D1138, D1171, D1232, D427, SRI26 = 'ro2006-238', 'ro2008-368', 'ro2008-378', 'ro2008-393-2S', 'ro2010-246', 'ro2025-194-2S'
c.DOCS.update({
    HUAQ: ('2006-03-28', 'Ley 2006-34, que crea la Zona de Tratamiento Especial de Huaquillas, R.O. 238', _V + 'MmUzZWQ0MjktYTNiYS00YmI2LThjYzctMzVlMDUyMjI1OWYxLnBkZiJ9'),
    D1138: ('2008-06-26', 'Decreto Ejecutivo 1138, R.O. 368', _V + 'YjBjMWZlZmEtODI3Yy00MjYyLWFhNjctYzkzZjA4NGEwMWFhLnBkZiJ9'),
    D1171: ('2008-07-10', 'Decreto Ejecutivo 1171, R.O. 378', _V + 'OTU2ZjY4YjgtNmJmMS00MmQ3LWEyZmItNWQyYjY4ZTA3MDU3LnBkZiJ9'),
    D1232: ('2008-07-31', 'Decreto Ejecutivo 1232, Segundo Suplemento del R.O. 393', _V + 'MzE0YTgwMzgtMWQ3Yi00NTkxLWJlOTAtNjU3ZGUwZGU5ZjA1LnBkZiJ9'),
    D427: ('2010-07-29', 'Decreto Ejecutivo 427, R.O. 246', _V + 'ZjYwNWZjOTItNjUzMC00OGZjLTk3NmEtYjdmNGY0NDdmZWIyLnBkZiJ9'),
    SRI26: ('2025-12-30', 'Resoluciones del SRI para 2026, Segundo Suplemento del R.O. 194', _V + 'N2YxN2NmMjAtNGEwZC00YjQ4LWE5ZjEtNTljZTQ4M2U5YTQ3LnBkZiJ9'),
    CN23: ('2023-03-03', 'Resolución 01-2023 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 261', _V + 'YmEzYTc2N2UtNzM1NS00OWU0LWEyZDMtMmJlNGNmMzBmZjAxLnBkZiJ9'),
    CN26: ('2026-03-04', 'Resolución 02-2026 de la Corte Nacional de Justicia, R.O. 236', _V + 'MmQ3YjFmNzQtNTAwYi00YzAxLTgyNGUtMGE0NTdiM2I0MWM1LnBkZiJ9'),
    RIES: ('2024-01-30', 'Ley Orgánica para la Gestión Integral del Riesgo de Desastres, Tercer Suplemento del R.O. 488', _V + 'YjRhMDNlOWMtMzZjMy00ZTg0LTk4NDItOWMyZDdiNDZiYTUxLnBkZiJ9'),
    IVA: ('2024-12-10', 'Decreto Ejecutivo 470, Cuarto Suplemento del R.O. 700', _V + 'N2I3NjM2NjctZmU5MS00M2FmLWI4ZGMtMjNmYzcyZGZlOTFkLnBkZiJ9'),
    S10: ('2018-06-06', 'Sentencia 10-18-SIN-CC, notificada el 6 de junio de 2018, según da cuenta la Sentencia 1790-18-EP/21 de la Corte Constitucional',
          'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/e2NhcnBldGE6J3RyYW1pdGUnLCB1dWlkOicxOThjNGQzOS1iNzhhLTRmN2EtYWE5NS1iNDRiYWNkNzhkOWMucGRmJ30='),
    V58: ('2023-11-14', 'Auto de verificación 58-11-IN/23, Edición Constitucional del R.O. 283', _V + 'MWE0YjMyM2EtZDc4NC00OWJkLWFkZTAtM2ZiMWE1OTliZmFkLnBkZiJ9'),
    S110: ('2023-01-11', 'Sentencia 110-21-IN/22, Edición Constitucional del R.O. 160', _V + 'NzBlMmZlMzAtZDg5YS00Zjk0LThlNjQtYTFhM2U2ODBkZTljLnBkZiJ9'),
    PLAN: ('2010-10-22', 'Código Orgánico de Planificación y Finanzas Públicas, Segundo Suplemento del R.O. 306 (copia del Ministerio de Finanzas)', 'https://web.archive.org/web/20250729171719/https://spryn2.finanzas.gob.ec/esipren-web/archivos_html/file/C%C3%B3digo%20de%20Planificaci%C3%B3n%20y%20Finanzas%20P%C3%BAblicas.pdf'),
    O: ('2004-11-17', 'Codificación 2004-026, Suplemento del R.O. 463', _V + 'ZTYxZjI1OWMtZGM0MS00MjA0LWIzOWItMmRmYjExMWQwZTc0LnBkZiJ9'),
    FE4: ('2004-12-09', 'Fe de erratas, R.O. 478', _V + 'MzU3NGMzZjEtNDcyYS00ZjI4LWFlNDItMTlhMDhmYzhjMWFiLnBkZiJ9'),
    BEN: ('2005-11-18', 'Ley de Beneficios Tributarios para nuevas Inversiones Productivas, R.O. 148', _V + 'ZmE1ZWIxMDgtYmE3Zi00OTA4LTk5NzMtZjBjZTQ0NjI5Zjk4LnBkZiJ9'),
    F89: ('2007-04-13', 'Ley reformatoria del artículo 89 de la Ley de Régimen Tributario Interno, Suplemento del R.O. 63', _V + 'NzM3YjZhYTAtMzIyYi00MjE3LWE2MDMtZmZmZWQwY2RlNDgxLnBkZiJ9'),
    MAN16: ('2008-07-31', 'Mandato Constituyente 16, Suplemento del R.O. 393', _V + 'NTgxM2I5MDItNmZmNC00YWMyLWFmZjgtOWUxODJkNDhkZmQ4LnBkZiJ9'),
    HID: ('2010-07-27', 'Ley reformatoria a la Ley de Hidrocarburos y a la Ley de Régimen Tributario Interno, Suplemento del R.O. 244', _V + 'YTA1YjBjMGMtNDdjNC00NDM0LWJmY2YtZjI0ZjM2NDRiM2ZjLnBkZiJ9'),
    EPS: ('2011-05-10', 'Ley Orgánica de la Economía Popular y Solidaria, R.O. 444', _V + 'MGQ1ZWViY2MtNzZhZC00MTMyLWIzY2QtYzY1MWUxYTAyZTcxLnBkZiJ9'),
    AMB: ('2011-11-24', 'Ley de Fomento Ambiental y Optimización de los Ingresos del Estado, Suplemento del R.O. 583', _V + 'NzRiYmNkZGQtZDNkOS00ZDQzLWJkODYtYmEyNTZjODY4MDI2LnBkZiJ9'),
    DISC: ('2012-09-25', 'Ley Orgánica de Discapacidades, Suplemento del R.O. 796', _V + 'Y2E5NGRlNjEtYmFhNC00ZDc3LWE4MDctODU0OThkYmQ1NTk2LnBkZiJ9'),
    GAS: ('2012-12-10', 'Ley Orgánica de Redistribución de los Ingresos para el Gasto Social, Suplemento del R.O. 847', _V + 'MzQ0MjI3N2ItYTc3OS00OWZjLWIxNWUtYmZkMWMzZjc4M2MzLnBkZiJ9'),
    D10B: ('2013-06-14', 'Decreto Ejecutivo 10, R.O. 15', _V + 'NTc0YmI2NWItODhjZS00ZGQwLWI0NTctMTZmMWIyNDc3ZWE4LnBkZiJ9'),
    MIN: ('2013-07-16', 'Ley reformatoria a la Ley de Minería y a la Ley de Régimen Tributario Interno, Segundo Suplemento del R.O. 37', _V + 'MzU1MzgyMDYtYTI2Yi00ZWU0LTk4YmMtZmZjNTc5MmZiNjZlLnBkZiJ9'),
    CIN: ('2013-08-12', 'Decreto Ejecutivo 64, Segundo Suplemento del R.O. 56', _V + 'Y2U0YjI1NGEtM2NkZS00MzA3LTgzMjYtMDQxZGIwYjlhNjg3LnBkZiJ9'),
    MERC: ('2014-05-20', 'Ley de Fortalecimiento del Sector Societario y Bursátil, Suplemento del R.O. 249', _V + 'MjIyY2JkZjUtZDY3NC00MWI1LTg5OGEtMGNhNWU2M2IzYjVlLnBkZiJ9'),
    APP: ('2015-12-18', 'Ley de Asociaciones Público-Privadas, Suplemento del R.O. 652', _V + 'OTY1MDAyOWMtYzkwYi00MmJlLTgyNmItMTAxYjJmZjE1ODI5LnBkZiJ9'),
    JUEG: ('2016-07-21', 'Ley para evitar la Elusión del Impuesto a la Renta sobre Herencias, Segundo Suplemento del R.O. 802', _V + 'MDAzYWM3NDctY2M5Ni00Y2IyLWEyNDktNWE5N2M0YWQzYThkLnBkZiJ9'),
    OCT: ('2016-10-12', 'Ley de Incentivos Tributarios para Varios Sectores Productivos, Segundo Suplemento del R.O. 860', _V + 'YjcxMGI1NDQtZGM0MS00MGUyLTk2ZWEtZmZjN2ZlMzAyMjRkLnBkZiJ9'),
    CESC: ('2016-12-09', 'Código de la Economía Social de los Conocimientos, Suplemento del R.O. 899', _V + 'NmNkYWQ4ZGQtYjRlYS00MTdlLThkMzMtZmVhMGYzYjY1NmY4LnBkZiJ9'),
    CULT: ('2016-12-30', 'Ley Orgánica de Cultura, Sexto Suplemento del R.O. 913', _V + 'MzFjNzQ3NzMtNzFiZC00MDFmLTk5OWMtN2UyM2M4MjJlOWRlLnBkZiJ9'),
    PLUS: ('2016-12-30', 'Ley para Evitar la Especulación sobre el Valor de las Tierras, Séptimo Suplemento del R.O. 913', _V + 'YzE4MDkyNWMtNWIzYy00NzgyLTkwMGEtYTI0MTFhNGRhNmViLnBkZiJ9'),
    ABR: ('2017-04-18', 'Ley para la Reestructuración de las Deudas de la Banca Pública, Banca Cerrada y Gestión del Sistema Financiero Nacional, Suplemento del R.O. 986', _V + 'MzhmNDg5YmYtNmZiZi00MzAzLWExZGYtYjc4NTI4ZWYxZmViLnBkZiJ9'),
    SEP: ('2017-09-08', 'Ley para la aplicación de la consulta popular de 2017, Suplemento del R.O. 75', _V + 'MmM4YWI5MDAtZDgxOC00MDg4LWFkMDUtYTRjZjA4NjUwNWI5LnBkZiJ9'),
    DPLUS: ('2018-03-22', 'Ley derogatoria de la Ley para Evitar la Especulación sobre el Valor de las Tierras, Segundo Suplemento del R.O. 206', _V + 'NmUyOWE0MTktMDZhMy00ODYxLWIwZjUtNTc1OWVmNzhlODFhLnBkZiJ9'),
    AGO: ('2019-08-16', 'Ley derogatoria del Impuesto Ambiental a la Contaminación Vehicular, Segundo Suplemento del R.O. 19', _V + 'OTY2NTQ4OTYtYzA1MS00OWJmLTg0MmUtNGYxOWVmYWZjYzg3LnBkZiJ9'),
    E486: ('2021-07-03', 'Ley reformatoria a la Ley de Régimen Tributario Interno, Suplemento del R.O. 486', _V + 'ZWYxMDJmMmItMTA5ZS00N2I5LTliN2MtNzJjNTI1NjUwMDU0LnBkZiJ9'),
    S58: ('2022-02-25', 'Sentencia 58-11-IN/22, Edición Constitucional del R.O. 6', _V + 'OThhMTY4MzgtYTQ2Yy00ZWI2LWE4YzgtYTdiYWZjNzM1YjYyLnBkZiJ9'),
    S44: ('2022-09-09', 'Sentencia 44-16-IN/22, Edición Constitucional del R.O. 76', _V + 'N2NkZWNjNGEtM2E1My00M2EyLTk5ZDUtMDQ3MDIwOWE3ODk5LnBkZiJ9'),
    E234: ('2023-01-20', 'Ley para impulsar la Economía Violeta, Suplemento del R.O. 234', _V + 'NTkxNjkzYjktN2IwMy00ZGMxLWE3MDctZTg0MWE5ZDAxMDIwLnBkZiJ9'),
    D645: ('2023-01-23', 'Decreto Ejecutivo 645, Segundo Suplemento del R.O. 235', _V + 'MTdjMDk1YmUtNzFiOC00OGQ2LWE0NjYtNWQ5NDUyNjkzYzA0LnBkZiJ9'),
    E475: ('2024-01-11', 'Ley de Competitividad Energética, Segundo Suplemento del R.O. 475', _V + 'MmRiYzlmMTAtZTAyZi00NWY1LWIwMjQtODY5Y2U3YWI3MjNlLnBkZiJ9'),
    E516: ('2024-03-12', 'Ley para Enfrentar el Conflicto Armado Interno, la Crisis Social y Económica, Suplemento del R.O. 516', _V + 'ZDk5N2E4NzYtM2M3MS00ZDdjLWE4YmQtYWVhOTM3MDJkZWY4LnBkZiJ9'),
    E525: ('2024-03-25', 'Ley de Actividades Turísticas, Suplemento del R.O. 525', _V + 'ZmZhZmQwMjEtYTI2NS00ZWVhLTllNDgtOWM5ZjFiNjBhZDc3LnBkZiJ9'),
    E699: ('2024-12-09', 'Ley para el Alivio Financiero y el Fortalecimiento Económico de las Generaciones en el Ecuador, Quinto Suplemento del R.O. 699', _V + 'ZDYwMDc2NDUtYzFhYS00OTc2LTk5ODctOGQ1YzE4OTQ4ZjgwLnBkZiJ9'),
    SOLN: ('2025-06-10', 'Ley Orgánica de Solidaridad Nacional, Sexto Suplemento del R.O. 56', _V + 'NDgxOGVjYzUtYTVjYi00Njk5LWFiZmQtODMxMTJlM2Q2Yjk0LnBkZiJ9'),
    E80: ('2025-07-14', 'Ley de Áreas Protegidas, Cuarto Suplemento del R.O. 80', _V + 'YTA4NGIzMmUtODkxZC00NTM4LTljY2ItNzM5ODczZDUxM2ZhLnBkZiJ9'),
    E151: ('2025-10-24', 'Ley para el Fortalecimiento de las Fuerzas Armadas y Policía Nacional, Noveno Suplemento del R.O. 151', _V + 'ZDVmZTk0ZDYtNTc5OC00MjdiLWExYzEtYjcwZmY5MTczNzZjLnBkZiJ9'),
    E256: ('2026-04-01', 'Ley reformatoria a la Ley de Régimen Tributario Interno para incentivar la construcción de viviendas de interés social, Tercer Suplemento del R.O. 256', _V + 'ZTVlNTMyNGMtZGMxMS00MzFlLWE1ZGMtNDNlNzM4YThhZDk1LnBkZiJ9'),
    L497: ('2008-12-30', 'Ley reformatoria a la Ley de Régimen Tributario Interno y a la Ley para la Equidad Tributaria, Suplemento del R.O. 497 (ejemplar firmado de la Asamblea)',
           'https://web.archive.org/web/20110709045911/http://www.asambleanacional.gov.ec:80/documentos/leyes_aprobadas/aprobacion_proyecto_ley_regimen_tributario_interno.pdf'),
})
PAGINAS = {FE4: (48, 48, _VIEJO), BEN: (5, 5, _VIEJO), F89: (7, 7, _VIEJO), MAN16: (11, 11, _VIEJO), EMP: (23, 23, _VIEJO), L09: (3, 8, _VIEJO),
           HID: (8, 9, _VIEJO), PLAN: (31, 31, _VIEJO), SP: (35, 35, _VIEJO), COPCI: (43, 47, _VIEJO), EPS: (25, 25, _VIEJO), DISC: (28, 28, _DOS), GAS: (2, 4, _DOS), MIN: (10, 10, _DOS), CIN: (5, 5, _DOS), MERC: (27, 41, _DOS), COIP: (121, 144, _DOS), COMF: (83, 93, _DOS), INC14: (4, 15, _DOS), APP: (9, 11, _DOS), SOL: (7, 11, _DOS), OCT: (3, 4, _DOS),
           CESC: (107, 108, _DOS), CULT: (33, 34, _DOS), PLUS: (6, 8, _DOS), ABR: (11, 12, _DOS), SEP: (6, 7, _DOS), AGO: (4, 4, _DOS), S58: (60, 60, _UNA), S44: (50, 50, _UNA), S110: (90, 90, _UNA), V58: (7, 9, _UNA), S52: (50, 50, _UNA),
           SOLN: (33, 52, _UNA), E80: (18, 18, _UNA), E151: (12, 14, _UNA), E256: (8, 10, _UNA)}



ORDINAL = {'PRIMERA': 'Primera', 'SEGUNDA': 'Segunda', 'TERCERA': 'Tercera', 'CUARTA': 'Cuarta', 'QUINTA': 'Quinta', 'SEXTA': 'Sexta', 'SEPTIMA': 'Séptima', 'OCTAVA': 'Octava', 'NOVENA': 'Novena'}


def _sin_comillas(texto):
    """Quita la comilla que quedó abierta o suelta cuando la orden trae varios numerales, y los signos sobrantes del rótulo."""
    sale = []
    for x in texto.split('\n'):
        if x.count('"') % 2 or x.count('”') != x.count('“'):
            x = re.sub(r'(?<=[.;,\w])["”]$', '', x) if re.search(r'[.;,\w]["”]$', x) else re.sub(r'^["“](?=\w)', '', x)
        sale.append(x)
    return re.sub(r'^Art\. \(\.\.\.\)\.- [).–-]+ ?(?=\w)', 'Art. (...).- ', '\n'.join(sale))


class Renta(Tributaria):
    SUFIJO, PAGINAS = '-lrti', PAGINAS

    def _version(self, clave, texto, pagina, manual):
        v = Tributaria._version(self, clave, _sin_comillas(texto), pagina, manual)
        if clave == E486:  # el catálogo le pone un día más que el que trae impreso (viernes 2 de julio de 2021)
            v['desde'] = '2021-07-02'
        if clave == S52:
            v['fuente']['nombre'] = 'Sentencia 51-25-IN/25, Edición Constitucional del R.O. 96'
        return v

    def __init__(self):
        lista = [(n, t) for n, t in leida(O, '-lrti', PAGINAS)]
        i = next(i for i, (_, t) in enumerate(lista) if t == 'Título Primero')
        t = next(i for i, (_, x) in enumerate(lista) if x == 'DISPOSICIONES TRANSITORIAS')
        f = next(i for i, (_, x) in enumerate(lista) if x.startswith('DISPOSICION FINAL UNICA.-'))
        self._arma('LRTI', NOMBRE, O, separa(lista[i:t]))
        if [p['num'] for p in self.partes] != [str(x) for x in range(1, 123)]:
            raise ValueError('LRTI: falta o sobra algún artículo del 1 al 122')
        grupos = []
        for n, x in lista[t + 1:f]:
            if m := re.match(r'([A-Z]+)\.- ', x):
                grupos.append([ORDINAL[m[1]], n, [x]])
            else:
                grupos[-1][2].append(x)
        for nombre, n, xs in grupos:
            self._nueva('', f'Disposición transitoria {nombre}', '\n'.join(xs), O, n, 'Disposiciones transitorias')
        self._nueva('', 'Disposición final Única', lista[f][1], O, lista[f][0], 'Disposición final')

    def anotar(self, num, clave, pagina, texto):
        """Varios avisos en el mismo artículo se juntan, cada uno con su publicación; el enlace es el del último."""
        previo = self.parte(num).get('nota')
        super().anotar(num, clave, pagina, texto)
        if previo:
            nota = self.parte(num)['nota']
            if not previo.get('junta'):
                previo['texto'] = f"{previo['texto'].rstrip('.')} ({previo['nombre']}, página {previo['pagina']})."
            nota.update(texto=f"{previo['texto']}\n{texto.rstrip('.')} ({nota['nombre']}, página {pagina}).", junta=True)

    def guardar(self):
        for p in self.partes:
            p.get('nota', {}).pop('junta', None)
        return super().guardar()

    def linea(self, num, donde):
        """El inciso que empieza por `donde` (uno solo) o que está en ese orden."""
        x = self.texto(num).split('\n')
        if isinstance(donde, int):
            return x[donde]
        iguales = [y for y in x if y.startswith(donde)]
        if len(iguales) != 1:
            raise ValueError(f'LRTI {num}: {len(iguales)} incisos empiezan con «{donde}»')
        return iguales[0]

    def cola(self, num, clave, donde, empieza, termina=None, une=' ', quita=''):
        """El pasaje se agrega en el mismo inciso, después de su última palabra."""
        pagina, t = self.toma(clave, empieza, termina)
        x = self.linea(num, donde)
        if not x.endswith(quita):
            raise ValueError(f'LRTI {num}: el inciso no termina en «{quita}»')
        self.lineas(num, clave, pagina, donde, x[:len(x) - len(quita)] + une + t)

    def en(self, num, clave, orden, donde, viejo, nuevo, veces=1):
        """Unas palabras por otras, solo dentro de un inciso."""
        x = self.linea(num, donde)
        if x.count(viejo) != veces:
            raise ValueError(f'LRTI {num}: «{viejo[:60]}» aparece {x.count(viejo)} veces en ese inciso')
        self.lineas(num, clave, self.pag(clave, orden), donde, x.replace(viejo, nuevo))

    def todo_sn(self, etiqueta, clave, empieza, termina=None):
        """Un artículo innumerado se sustituye completo."""
        pagina, t = self.toma(clave, empieza, termina)
        cuerpo = _ROTULO.sub('', t, count=1)
        self.poner(etiqueta, clave, pagina, f'Art. (...).- {cuerpo}')
        self.parte(etiqueta)['epigrafe'] = c._titulo(f'Art. 1.- {cuerpo}'.split('\n')[0])

    def capitulo(self, nums, viejo, nuevo):
        """Cambia el título, capítulo o sección donde están estos artículos."""
        for num in nums:
            p = self.parte(num)
            if viejo not in p['ubicacion']:
                raise ValueError(f"LRTI {num}: su ubicación es «{p['ubicacion']}»")
            p['ubicacion'] = p['ubicacion'].replace(viejo, nuevo)


def _antes_de_2008(n):
    k = FE4
    n.cambia('2', k, 'a) En el número 2 del Art. 2', 'artículo 94', 'artículo 98')
    n.cambia('19', k, 'b) En el primer inciso del Art. 19', 'veinte y seis mil dólares (26.000 USD)', 'veinte y cuatro mil dólares (24.000 USD)')
    n.cambia('36', k, 'c) En el literal c) del Art. 36', 'dos mil seiscientos dólares (2.600 USD)', 'ochenta dólares (80 USD)')
    n.cambia('82', k, '“Cigarrillos Rubio, Tarifa: 77,25%”', 'Rubio | 77,25%', 'Rubio | 98%')
    n.cambia('82', k, '“Cigarrillos Rubio, Tarifa: 77,25%”', 'distintos a la cerveza | 26,78%', 'distintos a la cerveza | 32%')
    n.pone('82', k, '5. Servicios de telecomunicaciones', '“En caso de los cigarrillos rubios nacionales', '\ne) De conformidad', 'despues')
    n.final('72', k, '“El reintegro del impuesto al valor agregado, IVA', '\nf) En el cuarto inciso')
    n.cambia('111', k, 'f) En el cuarto inciso del Art. 111', '26,68 USD', '23,68 USD')
    n.cola('9', BEN, -1, '“con excepción de lo previsto en la Ley de Beneficios', '\nArt. 11.-', ', ', '.')
    k = F89
    n.pone('89', k, 0, '“Art. 89.- Destino del impuesto', '\nEl producto del impuesto a los consumos especiales que grava')
    n.pone('89', k, 'a) Las dos terceras', 'a) Las dos terceras partes a favor de las municipalidades', '\nDISPOSICION TRANSITORIA')


def _equidad(n):
    k = EQ
    n.pone('2', k, '1.- ', '"Los ingresos de fuente ecuatoriana obtenidos a título gratuito o a título oneroso', '\nArt. 56.-', antes='1.- ')
    n.sin_num('4', INN.format(4, ''), k, '"Art. (...).- Partes relacionadas', '\nArt. 57.-')
    n.pone('8', k, '9.- ', '"9.- Los provenientes de herencias', '\nArt. 58.-')
    n.pone('9', k, '5.- ', '"5.- Los de las instituciones de carácter privado', '\nArt. 59.-', cuantos=3)
    n.quita('9', k, 'Art. 59.- Suprímase el numeral 9 del Art. 9', '9.- ')
    n.pone('9', k, '11.- ', '"(...) Las Décima Tercera', '\nArt. 61.-', 'despues')
    orden = 'Art. 61.- En el numeral 12 del Art. 9'
    n.cambia('9', k, orden, 'fracción básica exenta del pago', 'fracción básica gravada con tarifa cero del pago', 2)
    n.pone('9', k, '12.- ', (orden, '"Se considerará persona con discapacidad'), '\nArt. 62.-', 'despues')
    n.pone('9', k, '15.- ', '"(...) Los rendimientos por depósitos a plazo fijo', '\nArt. 63.-', 'despues')
    n.pone('9', k, '16.- ', '"Estas exoneraciones no son excluyentes', '\nArt. 64.-', 'despues')
    n.pag(k, 'Art. 64.- Luego del Art. 9'), n.pag(k, 'Art. 78.- Luego del Art. 15')
    n.capitulo([str(x) for x in range(10, 16)], 'DEPURACION DE LOS INGRESOS', 'DEPURACION DE LOS INGRESOS · Sección Primera.- De las Deducciones')
    orden = 'Art. 65.- En el inciso primero del Art. 10'  # la palabra «para» está dos veces en ese inciso
    n.cambia('10', k, orden, 'En general, para determinar', 'En general, con el propósito de determinar')
    n.cambia('10', k, orden, 'gastos que se efectúen para obtener', 'gastos que se efectúen con el propósito de obtener')
    n.pone('10', k, '1.- ', '"1.- Los costos y gastos imputables al ingreso, que se encuentren', '\nArt. 67.-')
    n.pone('10', k, '2.- ', '"2.- Los intereses de deudas contraídas con motivo', '\nArt. 68.-')
    n.cola('10', k, '4.- ', ('Art. 68.- Al final del numeral 4', '"que se encuentren debidamente'), '\nArt. 69.-', ', ', ';')
    n.pone('10', k, '6.- ', '"6.- Los gastos de viaje y estadía', '\nArt. 70.-')
    orden = 'Art. 70.- En el primer inciso del numeral 9 del Art. 10'
    n.en('10', k, orden, '9.- ', 'bonificaciones legales y voluntarias', 'bonificaciones legales')
    n.pone('10', k, 'Las remuneraciones en general y los beneficios sociales', '"Si la indemnización es consecuencia de falta de pago', '\nArt. 71.-', 'despues')
    n.cambia('10', k, 'Art. 71.- En el numeral 11 del Art. 10', 'Si el deudor en una sociedad', 'Si el deudor es una sociedad')
    n.pone('10', k, 'El monto de las provisiones para cubrir', '"El monto de las provisiones requeridas', '\nArt. 72.-')
    n.pone('10', k, '13.- ', '"La totalidad de las provisiones para atender', '\nArt. 73.-', antes='13.- ')
    n.final('10', k, '"16.- Las personas naturales podrán deducirse', '\nArt. 74.-')
    pagina, t = n.toma(k, '"las personas naturales obligadas a llevar contabilidad y las sucesiones', '\n2.- En el tercer inciso')
    n.cambiar('11', k, pagina, 'Las sociedades pueden compensar', f"Las sociedades, {t.rstrip('.;')} pueden compensar")
    n.cambia('11', k, '2.- En el tercer inciso sustitúyase la frase: "No se aceptará la deducción', 'tenga lugar entre sociedades relacionadas', 'tenga lugar entre partes relacionadas')
    n.quita('13', k, 'Art. 75.- Elimínese el numeral 2 del Art. 13', '2.- ')
    n.pone('13', k, '3.- ', '"3.- Los intereses de créditos externos', '\nArt. 77.-')
    n.pone('13', k, '9.- ', '"Los pagos por concepto de arrendamiento mercantil internacional', '\nArt. 78.-', antes='9.- ')
    marcas = ['Art. (...).- Precios de Transferencia.-', 'Art. (...) Principio de plena competencia', 'Art. (...).- Criterios de comparabilidad', 'Art. (...) La metodología utilizada', 'Art. 79.- Cámbiese']
    tras, lugar = '15', n.parte('15')['ubicacion'].replace('Sección Primera.- De las Deducciones', 'Sección Segunda.- DE LOS PRECIOS DE TRANSFERENCIA')
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.sin_num(tras, INN.format(15, f', {i}'), k, a, '\n' + b, lugar)
        tras = INN.format(15, f', {i}')
    n.capitulo(['19', '20', '21'], 'CONTABILIDAD Y CORRECCION MONETARIA INTEGRAL DE LOS ESTADOS FINANCIEROS', 'CONTABILIDAD Y ESTADOS FINANCIEROS')
    n.pone('19', k, 0, '"Art. 19.- Obligación de llevar contabilidad', '\nArt. 80.-')
    n.quita('20', k, 'Art. 80.- Elimínese el segundo inciso', 1)
    n.sin_num('22', INN.format(22, ''), k, '"Art. ...- Operaciones con partes relacionadas', '\nArt. 82.-')
    n.pone('23', k, 1, '"La administración tributaria podrá determinar los ingresos', '\n2.- En el inciso tercero', 'despues')
    orden = '2.- En el inciso tercero, en el numeral 3'
    n.cambia('23', k, orden, 'satisfactoriamente justificadas; y,', 'satisfactoriamente justificadas')
    n.cambia('23', k, orden, '4.- Cuentas bancarias no registradas.', '4.- Cuentas bancarias no registradas; y,')
    n.pone('23', k, '4.- ', '"5.- Incremento injustificado de patrimonio', None, 'despues')
    orden = 'Art. 83.- En el Art. 25'
    n.cambia('25', k, orden, 'el Ministro de Economía y Finanzas', 'el Director General del Servicio de Rentas Internas')
    n.cambia('25', k, orden, 'acuerdo ministerial', 'Resolución')
    n.fuera(['27'], k, 'Art. 84.- Elimínese el Art. 27', 'Eliminado')
    n.pone('28', k, 2, '"En los contratos de construcción a precios fijos', '\nArt. 86.-')
    n.cambia('30', k, 'Art. 86.- En el Art. 30', 'Las sociedades que se dedican', 'Las sociedades y demás contribuyentes obligados a llevar contabilidad que se dedican')
    n.cambia('30', k, 'Art. 86.- En el Art. 30', 'percibidos por personas naturales,', 'percibidos por personas naturales y sucesiones indivisas no obligadas a llevar contabilidad,')
    n.cambia('33', k, 'Art. 87.- En el inciso primero del Art. 33', 'retención. Y, Las sociedades', 'retención. Las sociedades')
    n.pone('36', k, 1, '"a) Para liquidar el impuesto a la renta', '\nArt. 89.-', cuantos=10)
    orden = 'Art. 89.- En el literal b) del Art. 36'
    n.cambia('36', k, orden, 'b) Ingresos de extranjeros no residentes', 'b) Ingresos de personas naturales no residentes')
    n.cambia('36', k, orden, 'obtenidos por personas naturales extranjeras que', 'obtenidos por personas naturales que')
    n.pone('36', k, 'c) Los organizadores', '"c) Los organizadores de loterías', '\nArt. 91.-')
    n.pone('36', k, 'd) Los beneficiarios', '"d) Los beneficiarios de ingresos', '\nArt. 92.-')
    n.pone('37', k, 1, 'Las sociedades que reinviertan sus utilidades', '\nArt. 93.-')
    n.quita('39', k, 'Art. 93.- Suprímase el inciso final del Art. 39', -1)
    n.cambia('40', k, 'Art. 94.- En el primer inciso del Art. 40', 'serán presentadas anualmente, en', 'serán presentadas anualmente por los sujetos pasivos, en')
    n.nuevo('40', '40A', k, '"Art. 40A.- Información sobre patrimonio', '\nArt. 96.-')
    n.cambia('41', k, '- En el numeral 1, reemplácese la palabra "ante"', 'reglamento, ante las entidades', 'reglamento, en las entidades')
    n.quita('41', k, '3) Suprímanse los numerales 3, 4, 5, 6 y 7', '3.- ', 7)
    n.pone('41', k, '2.- ', '"2.- Las personas naturales, las sucesiones indivisas, las sociedades', '\n3) Suprímanse')
    orden = 'Art. 97.- En el Art. 42'
    n.cambia('42', k, orden, 'las siguientes personas:', 'las siguientes personas naturales:')
    n.pone('42', k, '2. ', '"2. Las personas naturales cuyos ingresos brutos', '\nArt. 98.-')
    n.cambia('43', k, 'Art. 98.- En el primer inciso del Art. 43', 'Los pagos que hagan los empleadores a', 'Los pagos que hagan los empleadores, personas naturales o sociedades, a')
    n.todo('46', k, '"Art. 46.- Crédito tributario', '\nArt. 100.-')
    n.todo('47', k, '"Art. 47.- Crédito Tributario y Devolución', '\nArt. 101.-')
    n.pone('48', k, 0, '"Si el pago o crédito en cuenta realizado no constituye', '\nArt. 102.-', 'despues')
    n.todo('49', k, '"Art. 49.- Tratamiento sobre rentas', '\nArt. 103.-')
    pagina, t = n.toma(k, '"La retención en la fuente deberá realizarse', '\n2.- Elimínese el segundo inciso')
    n.cambiar('50', k, pagina, 'Art. 50.- Obligaciones de los agentes de retención.- Los', f'Art. 50.- Obligaciones de los agentes de retención.- {t} Los')
    n.quita('50', k, '2.- Elimínese el segundo inciso', 1)
    n.cambia('50', k, '3.- En el tercer inciso, elimínense las palabras', ', depositar los valores retenidos y entregar', ' y entregar')
    n.pone('50', k, '1.- ', '"1.- De no efectuarse la retención', '\n5.- Sustitúyase el numeral 2')
    n.pone('50', k, '2.- ', '"2.- El retraso en la presentación de la declaración de retención', '"; y,\n6.- Al final')
    n.final('50', k, '"El retraso en la entrega o falta de entrega', '\nArt. 104.-')
    n.todo('51', k, '"Art. 51.- Destino del impuesto', '\nCapítulo 2')


def _equidad_iva_ice(n):
    k = EQ
    n.final('54', k, '"7. Las cuotas o aportes', '\nArt. 106.-')
    n.pone('55', k, '4.- ', '"4.- Semillas certificadas', '\nArt. 107.-')
    n.pone('55', k, '5.- ', '"5.- Tractores de llantas', '\nArt. 108.-')
    n.pone('55', k, '6.- ', '"6.- Medicamentos y drogas', '\nArt. 109.-', cuantos=2)
    n.cambia('55', k, 'Art. 109.- Al final del literal d)', 'objeto de nacionalización; y,', 'objeto de nacionalización;')
    n.pone('55', k, 'd) Los bienes que', '10. Los que adquieran las instituciones', '\nArt. 110.-', 'despues')
    n.cambia('55', k, 'Art. 110.- En el inciso final del Art. 55', 'previstas en el artículo 34 del Código Tributario', 'previstas en el Código Tributario')
    n.pone('56', k, '1.- ', '"1.- Los de transporte nacional terrestre', '\nArt. 112.-')
    n.pone('56', k, '2.- ', '"2.- Los de salud, incluyendo', '\n"5.- Los de educación')
    n.pone('56', k, '5.- ', '"5.- Los de educación', '\nArt. 113.-')
    n.quita('56', k, 'Art. 113.- Suprímase el numeral 15 del Art. 56', '15.- ')
    n.pone('56', k, '16.- ', '"16.- El peaje y pontazgo', '\nArt. 115.-')
    n.final('56', k, '"21. Los prestados a las instituciones', '\nArt. 116.-')
    n.cambia('57', k, 'Art. 116.- En el primer inciso del Art. 57', 'Las personas naturales y jurídicas exportadoras que hayan pagado el IVA', 'Las personas naturales y sociedades exportadoras que hayan pagado y retenido el IVA')
    n.cambia('61', k, 'Art. 117.- En el primer inciso del Art. 61', 'se suscribe el contrato', 'se celebra el contrato')
    n.cambia('63', k, '1.- Al final del numeral 2 del literal b)', 'retenciones en la fuente a proveedores; y,', 'retenciones en la fuente a proveedores;')
    n.cambia('63', k, '2.- Al final del numeral 3 del literal b)', 'señaladas en el numeral anterior.', 'señaladas en el numeral anterior; y,')
    n.pone('63', k, '3. Las empresas de seguros', '"4.- Los exportadores, sean personas', '\n4.- Cámbiese el inciso', 'despues')
    n.pone('63', k, 'Los agentes de retención del impuesto al valor', '"Los agentes de retención del Impuesto al Valor Agregado (IVA), retendrán', '"; y,\n5.- A continuación')
    n.pone('63', k, 'Los agentes de retención del Impuesto al Valor', '"Los agentes de retención del IVA estarán sujetos', '\nArt. 119.-', 'despues')
    n.cambia('66', k, 'Art. 119.- En el numeral 1 del Art. 66', 'a la prestación de servicios gravados con tarifa doce por ciento (12%), o a la exportación', 'a la prestación de servicios gravados con tarifa doce por ciento (12%), a la transferencia de bienes y prestación de servicios a las instituciones del Estado y empresas públicas que perciben ingresos exentos del impuesto a la renta, o a la exportación')
    n.pone('66', k, 'c) La proporción', '"c) La proporción del IVA', '\nArt. 121.-')
    n.pone('66', k, 'No tienen derecho', '"No tienen derecho a crédito tributario', '\nArt. 122.-', cuantos=2)
    n.final('66', k, '"En el caso de que el sujeto pasivo tenga crédito', '\nArt. 123.-')
    n.todo('67', k, '"Art. 67.- Declaración del impuesto', '\nArt. 124.-')
    n.final('69', k, '"Los valores así obtenidos se afectarán', '\nArt. 125.-')
    n.cambia('70', k, 'Art. 125.- En el segundo inciso del Art. 70', 'previstos en el artículo 154 del Código Tributario.', 'previstos en el Código Tributario, para las facilidades de pago.')
    n.cambia('71', k, 'Art. 126.- En el Art. 71', 'por los municipios, consejos provinciales, universidades', 'por universidades')
    n.todo('72', k, '"Art. 72.- IVA pagado', '\nArt. 128.-')
    n.pone('73', k, 0, '"Art. 73.- Devolución de IVA', '\nArt. 129.-')
    n.final('73', k, '"La Administración Tributaria una vez resuelta', '\nArt. 130.-')
    n.sin_num('74', INN.format(74, ''), k, '"Art. (...) La Administración Tributaria ejercerá su facultad determinadora sobre el IVA', '\nCapítulo 3')
    n.todo('75', k, '"Art. 75.- Objeto', '\nArt. 132.-')
    n.todo('76', k, '"Art. 76.- Base imponible', '\nArt. 133.-')
    n.todo('77', k, '"Estarán exentos del impuesto a los consumos especiales', '\nArt. 134.-', 'Exenciones')
    n.todo('78', k, '"Art. 78.- Hecho generador', '\nArt. 135.-')
    n.cambia('80', k, 'Art. 135.- En el Art. 80', 'bienes gravados por este impuesto.', 'bienes gravados por este impuesto; y,')
    n.final('80', k, '"3. Quienes presten servicios gravados', '\nArt. 136.-')
    n.todo('81', k, '"Art. 81.- Facturación', '\nArt. 137.-')
    n.todo('82', k, '"Art. 82.- Están gravados', '\nArt. 138.-')
    n.todo('89', k, '"Art. 89.- Destino', '\nArt. 139.-')
    n.sin_num('89', INN.format(89, ''), k, '"Art. (...) La Administración Tributaria ejercerá su facultad determinadora sobre el ICE', '\nArt. 140.-')
    n.quita('90', k, 'Art. 140.- Elimínese el segundo inciso', 1)
    marcas = [*(f'Art. 97.{i}.- ' for i in range(1, 16)), 'Capítulo 5']
    tras = '97'
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.nuevo(tras, f'97.{i}', k, a, '\n' + b, 'Título (...) RÉGIMEN IMPOSITIVO SIMPLIFICADO')
        tras = f'97.{i}'
    n.pone('100', k, 2, '"Cuando en la declaración no se determine', '\nAgréguese un inciso final')
    n.final('100', k, '"Para el cómputo de esta multa', '\nArt. 143.-')
    n.en('101', k, 'Art. 143.- En el segundo inciso', 1, 'iniciado la fiscalización', 'iniciado la determinación')
    n.final('101', k, '"En el caso de errores en las declaraciones', '\nArt. 145.-')
    n.todo('103', k, '"Art. 103.- Emisión', '\nArt. 146.-')
    n.cambia('106', k, 'Art. 146.- En el Art. 106', '10 hasta 100 salarios mínimos vitales', '30 hasta 1.500 dólares de los Estados Unidos de América')
    n.cambia('107', k, 'Art. 147.- En el Art. 107', 'de conformidad con lo previsto en los artículos 158 y siguientes del Código Tributario', 'de conformidad con lo previsto en el Código Tributario')
    n.nuevo('107', '107A', k, '"Art.107A.- Diferencias', '\nArt. 107 B.-')
    n.nuevo('107A', '107B', k, 'Art. 107 B.- Orden', '\nArt. 107 C.-')
    n.nuevo('107B', '107C', k, 'Art. 107 C.- Cruce', '\nArt. 149.-')
    n.cambia('109', k, 'Art. 149.- En el Art. 109', 'casos contemplados en el artículo 381 del Código Tributario', 'casos contemplados en el Código Tributario')
    n.fuera(['116'], k, 'Art. 150.- Elimínese el Art. 116', 'Eliminado')
    n.cambia('117', k, 'Art. 151.- En el Art. 117', 'El aguardiente obtenido de la destilación directa del jugo de caña deberá ser utilizado únicamente como materia prima para la obtención de alcoholes. ', '')
    n.fuera(['Disposición transitoria Novena'], k, 'Art. 152.- Suprímase la Disposición Transitoria Novena', 'Suprimida')
    n.cambia('Disposición final Única', k, 'Art. 153.- En la Disposición Final Única', 'Las disposiciones de esta Ley, sus', 'Las disposiciones de esta Ley, que tiene la jerarquía de Orgánica, sus')


def _2008(n):
    k = I08
    for num, donde, viejo in (('9', 'Se considerará persona con discapacidad', 'cuarenta por ciento'), ('10', 'Se considerará persona con discapacidad', 'cuarenta por ciento'), ('36', 'd) Los beneficiarios', '40%')):  # en el 36 estaba en cifras
        n.en(num, k, 'Artículo 1.- En el segundo inciso del numeral 12', donde, viejo, 'treinta por ciento')
    n.pone('10', k, 'Para que los intereses pagados por créditos externos', '“Para que sean deducibles los intereses pagados', '\nArtículo 3.-')
    n.pone('10', k, '16.- ', '“16.- Las personas naturales podrán deducir', '\nArtículo 4.-', cuantos=5)
    n.cola('9', k, '(...) Los obtenidos por los trabajadores', '“Los obtenidos por los servidores y funcionarios', '\nArtículo 5.-')
    n.pone('13', k, '1.- ', '"2.- El 60% de los intereses', '\nArtículo 6.-', 'despues')
    n.cambia('36', k, 'Artículo 6.- En las tablas tarifarias', 'Fracción Exenta', 'Fracción Excedente', 2)
    n.pone('41', k, 'e) ', '“e) Si no existiese impuesto a la renta causado', '\nb) Elimínese el literal f)')
    n.quita('41', k, 'b) Elimínese el literal f)', 'f) ')
    n.cambia('47', k, 'Artículo 8.- En el inciso primero del artículo 47', 'y/o la parte del anticipo que supere al anticipo mínimo', 'y/o el anticipo')
    orden = 'Artículo 9.- En el artículo 55'
    n.cambia('55', k, orden, '11. Energía Eléctrica; y,', '11. Energía Eléctrica;')
    n.cambia('55', k, orden, '12. Lámparas fluorescentes.', '12. Lámparas fluorescentes;')
    n.pone('55', k, '12. ', '“13.- Aviones, avionetas y helicópteros', '\nArtículo 10.-', 'despues')
    n.cambia('66', k, 'Artículo 10.- En el artículo 66', 'que no pueda ser recuperado hasta seis meses posteriores a la declaración', 'que no pueda ser recuperado hasta en la declaración del mes siguiente')
    n.todo('77', k, '“Art. 77.- Exenciones', '\nArtículo 12.-')
    x = n.texto('82').split('\n')
    n.pone('82', k, x.index('GRUPO II | TARIFA'), 'GRUPO II | TARIFA', '\nArtículo 13.-', cuantos=9)
    n.pone('82', k, 1, 'GRUPO I | TARIFA', '\nb) Sustitúyase la tabla', cuantos=9)
    n.pone('97.6', k, 'Actividades de Comercio', '\nActividades de Comercio\n', '\nActividades de Manufactura', cuantos=9)
    n.pone('97.6', k, 'Actividades de Manufactura', '\nActividades de Manufactura\n', '\nArtículo 14.-', cuantos=9)
    n.todo('117', k, '“Art. 117.- Normas técnicas', '\nTítulo II')
    pagina, t = n.toma(k, 'Artículo 18.- Se interpretan los artículos 67', '\nTítulo V')
    for num in ('10', '13'):
        n.anotar(num, k, pagina, 'Norma interpretativa: los requisitos que fijó la Ley para la Equidad Tributaria para deducir intereses de créditos externos y arrendamiento mercantil internacional se aplican a los contratos registrados o inscritos desde la vigencia de esa ley; a los anteriores se aplica el régimen de la época de su registro o suscripción.')
    k = MAN16
    n.cambia('55', k, 'Artículo 15.- En el numeral 1 del artículo 55', 'carnes en estado natural;', 'carnes en estado natural y embutidos;')
    n.cambia('55', k, 'Artículo 16.- En el numeral 2 del artículo 55', 'en polvo de producción nacional.', 'en polvo de producción nacional, quesos y yogures.')
    k = L497
    n.pone('37', k, 1, '“Las sociedades que reinviertan sus utilidades', '\nArt. 2.-')
    n.pone('41', k, 'i) ', '“El Servicio de Rentas Internas, previa solicitud', '\nArt. 3.-', antes='i) ')
    n.pone('55', k, '14.- ', '“15.- Los artículos introducidos al país', '\nArt. 4.-', 'despues')
    n.todo('77', k, '“Exenciones.- Estarán exentos', '\nArt.5.-')
    pagina, t = n.toma(k, '“NOVENA.- Desde la vigencia de esta ley', '\nTÍTULO II')
    n.poner('Disposición transitoria Novena', k, pagina, t)
    n.parte('Disposición transitoria Novena')['epigrafe'] = ''


def _2009(n):
    k = EMP
    n.pone('9', k, '2.- ', '“2.- Los obtenidos por las instituciones del Estado', '\n1.1.2.2.')
    n.cambia('41', k, '1.1.2.2. En el numeral 2 del Artículo 41', ' y las empresas públicas sujetas al pago del impuesto a la renta', '', 2)
    n.pag(k, '1.1.2.3. En el literal a) del numeral 2 del artículo 41')
    n.quita('55', k, '1.1.2.4. Elimínese el numeral 10', '10. ')
    n.quita('56', k, '1.1.2.5. Elimínese el numeral 21', '21. ')
    n.cambia('63', k, '1.1.2.6. En el numeral 1 del literal b)', 'Las entidades y organismos del sector público; las empresas públicas y las privadas consideradas como contribuyentes especiales por el Servicio de Rentas Internas', 'Las entidades y organismos del sector público y las empresas públicas; y las sociedades, sucesiones indivisas y personas naturales consideradas como contribuyentes especiales por el Servicio de Rentas Internas')
    n.cambia('66', k, '1.1.2.7. En el numeral 1 del artículo 66', ' a la transferencia de bienes y prestación de servicios a las instituciones del Estado y empresas públicas que perciben ingresos exentos del impuesto a la renta,', '')
    n.cambia('66', k, '1.1.2.8. En el primer inciso del literal c', ' más las ventas a las instituciones del Estado y empresas públicas,', '')
    n.cambia('66', k, '1.1.2.9. En el tercer inciso del literal c', ', salvo en la parte en la que sean proveedores de bienes o servicios con tarifa cero a las instituciones del Estado y empresas públicas, en las adquisiciones', ', en las adquisiciones')
    n.quita('66', k, '1.1.2.10. Elimínese el inciso final del artículo 66', -1)
    n.cambia('72', k, '1.1.2.11. En el primer inciso del artículo 72', ' que deberá acompañar las copias certificadas de las facturas en las que conste el IVA pagado', '')
    n.sin_num('73', INN.format(73, ''), k, '“Art. (...).- Reintegro del IVA a entidades', '\n1.2. CODIFICACIÓN')

    k = L09
    n.pone(INN.format(4, ''), k, 'Así mismo, la Administración', '“Así mismo, la Administración Tributaria podrá establecer', '\nArt. 2.-')
    n.pone('8', k, '5.- ', '“5.- Las utilidades y dividendos distribuidos', '\nArt. 3.-')
    n.pone('9', k, '1.- ', '“1.- Los dividendos y utilidades, calculados', '\nArt. 4.-')
    n.pone('10', k, '6.- ', '(...)Los gastos indirectos asignados', '\nArt. 5.-', 'despues')
    n.pone('10', k, 'La deducción adicional no será aplicable', '“La deducción adicional no será aplicable', '\nArt. 6.-')
    n.final('10', k, '“Sin perjuicio de las disposiciones de este artículo, no serán deducibles', '\nArt. 7.-')
    n.sin_num(INN.format(15, ', 4'), INN.format(15, ', 5'), k, '“Art. (...) Los contribuyentes que realicen operaciones con partes relacionadas quedarán', '\nArt. 8.-')
    n.pone('24', k, -1, '“Cuando el sujeto pasivo tuviere más de una actividad', '\nArt. 9.-')
    n.todo('33', k, '“Art. 33.- Contratos por espectáculos', '\nArt. 10.-')
    n.final('36', k, '“e) Los dividendos y las utilidades de sociedades', '\nArt. 11.-')
    n.pone('37', k, 'Las utilidades distribuidas en el país', '“Sobre los dividendos y utilidades de las sociedades', '\nArt. 13.-')
    n.pone('37', k, 1, '“Las sociedades que reinviertan sus utilidades', '\nArt. 12.-')
    x = n.texto('41').split('\n')
    b, cc = (next(i for i, y in enumerate(x) if y.startswith(z)) for z in ('b) ', 'c) '))
    n.pone('41', k, b, '“b) Las personas naturales y las sucesiones', '\n2.- En el literal c)', cuantos=cc - b)
    n.cola('41', k, 'c) ', '“El pago del anticipo a que se refiere', '\n3.- Sustitúyase', '. ', ';')
    n.pone('41', k, 'e) ', '“e).- Para el caso de los contribuyentes', '\n4.- Sustitúyase')
    n.pone('41', k, 'i) El Servicio de Rentas', '“i) El Servicio de Rentas Internas, en el caso', '\nArt. 14.-', cuantos=2)
    orden = 'Art. 14.- En el Art. 42'
    n.cambia('42', k, 'a) En el numeral 1, luego del punto y coma', 'sujetos a retención en la fuente; y,', 'sujetos a retención en la fuente;')
    n.cambia('42', k, 'b) Luego del numeral 2', 'según el artículo 36 de esta Ley.', 'según el artículo 36 de esta Ley; y,')
    n.pone('42', k, '2. ', '“3. Otros que establezca el Reglamento', '\nArt. 15.-', 'despues')
    n.sin_num('46', INN.format(46, ''), k, '“Art. (...).- Espectáculos Públicos', '\nArt. 16.-')
    n.cambia('47', k, 'Art. 16.- En el primer inciso del Art. 47', ' y/o el anticipo', '')
    n.todo('52', k, '“Art. 52.- Objeto', '\nArt. 18.-')
    n.pone('53', k, '1. ', '“1. Todo acto o contrato realizado', '\nArt. 19.-')
    n.pone('54', k, '5. ', '“5. Donaciones a entidades', '\nArt. 20.-')
    n.pone('55', k, '7.- ', '“7.- Papel bond, libros', '\nArt. 21.-')
    n.pone('55', k, 'c) En los casos de donaciones', '“c) En los casos de donaciones provenientes', '\nArt. 22.-')
    n.cambia('56', k, 'Art. 22.- En el numeral 1 del Art. 56', 'transporte de carga desde y hacia', 'transporte de carga nacional aéreo desde, hacia y en')
    n.quita('56', k, 'Art. 23.- Elimínese el numeral 13', '13.- ')
    n.pone('56', k, '14.- ', '“14.- Los que se exporten. Para considerar', '\nArt. 25.-', cuantos=2)
    n.pone('56', k, 'd) Que el pago efectuado', '“15.- Los paquetes de turismo', '\nArt. 26.-', 'despues')
    n.pone('56', k, '19.- ', 'Los prestados personalmente por los artesanos calificados', '\nArt. 27.-', antes='19.- ')
    n.todo('61', k, '“Art. 61.- Hecho generador', '\nArt. 28.-')
    n.pone('63', k, 'a) En calidad de agentes', '“a) En calidad de contribuyentes', '\n2.- A continuación del numeral 4', cuantos=4)
    n.pone('63', k, '4.- Los exportadores', '“5. Los Operadores de Turismo', '\nArt. 29.-', 'despues')
    n.sin_num('63', INN.format(63, ''), k, '“Art. (...) Retención de IVA Presuntivo', '\nArt. 30.-')
    pagina, t = n.toma(k, '“a la comercialización de paquetes de turismo', '”; y,\n2. En el literal c)')
    n.cambiar('66', k, pagina, 'a la prestación de servicios gravados con tarifa doce por ciento (12%), o a la exportación', f'a la prestación de servicios gravados con tarifa doce por ciento (12%), {t} o a la exportación')
    pagina, t = n.toma(k, '“más las ventas de paquetes de turismo', '\nArt. 31.-')
    n.cambiar('66', k, pagina, 'más las Exportaciones, con el total', f"más las Exportaciones, {t.rstrip('.')}, con el total")
    n.cambia('70', k, 'a) En el primer inciso, luego de la frase', 'IVA para mercaderías importadas.-', 'IVA para mercaderías y servicios importados.-')
    n.final('70', k, '“En el caso de importaciones de servicios, el IVA', '\nArt. 32.-')
    n.todo('74', k, '“El IVA pagado por personas con discapacidad', '\nArt. 33.-')
    n.todo('77', k, 'Art. 77.- Exenciones.- Estarán', '\nArt. 34.-')
    n.cambia('97.3', k, 'Art. 34.- En el Art. 97.3', 'salas de juego; y,', 'salas de juego;')
    n.cambia('97.3', k, 'Art. 34.- En el Art. 97.3', 'corretaje de bienes raíces.', 'corretaje de bienes raíces;')
    n.final('97.3', k, '“13) De comisionistas', '\nArt. 35.-')
    n.cambia('99', k, 'Art. 35.- En el Art. 99', 'artículo 20 del ', '')
    n.en('101', k, 'Art. 36.- En el último inciso del Art. 101', -1, 'tres', 'seis')
    n.cola('101', k, -1, '“y solamente sobre los rubros', '\nArt. 37.-', ' ', '.')
    n.quita('105', k, 'Art. 37.- Elimínese el segundo inciso', 1)
    n.final('106', k, '“Para la información requerida', '\nArt. 39.-')
    n.nuevo('107C', '107D', k, '“Art. 107 D.- Inconsistencias', '\nTítulo Segundo')


def _2010(n):
    k = SP  # cambio general de nombres; en esta ley solo coinciden estos
    n.en_toda(k, n.pag(k, 'CUARTA.- En todas las disposiciones legales que diga'), [(r'\bLey Orgánica de Servicio Civil y Carrera Administrativa y de Unificación y Homologación de las Remuneraciones del Sector Público\b', 'Ley Orgánica de Servicio Público'), (r'\bConstitución Política de la República\b', 'Constitución de la República'), (r'\bMinisterio de Economía y Finanzas\b', 'Ministerio de Finanzas')])
    x = n.linea('39', 1)
    n.pag(PLAN, 'DÉCIMA TERCERA.- Inclúyase a continuación del segundo inciso del artículo 39')
    n.lineas('39', PLAN, 31, 1, x.rstrip('.') + n.toma(PLAN, '; a excepción de los rendimientos financieros')[1].replace('”.', '.'))
    k = COPCI
    pagina, t = n.toma(k, '15.- Los ingresos que obtengan los fideicomisos mercantiles', '\n2. Sustitúyase el párrafo innumerado')
    n.lineas('9', k, pagina, '15.- ', t)
    n.pone('9', k, '(...) Los rendimientos por depósitos', '“15.1.- Los rendimientos por depósitos', '\n3. Después del número 16)')
    diecisiete, dieciocho = n.toma(k, '“17. Los intereses pagados por trabajadores')[1], n.toma(k, '“18. La Compensación Económica')[1]
    n.lineas('9', k, n.pag(k, '3. Después del número 16)'), '16.- ', f'{diecisiete}\n{dieciocho}', 'despues')
    n.nuevo('9', '9.1', k, '“Art. 9.1.- Exoneración de pago', '\n2.3.-')
    n.final('10', k, '“17) Para el cálculo del impuesto a la renta', '\n2. En el número 7)')
    n.pone('10', k, '7.- ', '“La depreciación y amortización que correspondan a la adquisición', '\n3. En el segundo inciso', 'despues')
    n.en('10', k, '3. En el segundo inciso del numero 9', 'Las remuneraciones en general', 'seguro social obligatorio, a la fecha', 'seguro social obligatorio cuando corresponda, a la fecha')
    n.cola('10', k, 'Las deducciones que correspondan a remuneraciones y beneficios sociales sobre los que se aporte al Instituto Ecuatoriano de Seguridad Social, por incremento', '“Cuando se trate de nuevas inversiones en zonas económicamente deprimidas', '\n5. Al final del numeral 9')
    n.pone('10', k, 'La deducción adicional no será aplicable', '“Será también deducible la compensación económica', '\n2.4.-', 'despues')
    n.quita('13', k, '1. Elimínase el número 2', '2.- ')
    n.pone('13', k, '3.- ', '“3.- Los pagos de intereses de créditos externos', '\n2.5.-')
    n.cambia('36', k, '1. En el literal “b”, después de la frase', 'la tarifa única del veinte y cinco por ciento (25%)', 'la tarifa única prevista para sociedades')
    n.cambia('36', k, '2. En el literal “c”, después de la frase', 'pagar la tarifa única del 25%', 'pagar la tarifa única prevista para sociedades')
    n.cambia('36', k, '3. En el literal “e”, después de la frase', 'en ningún caso será mayor al 25%', 'en ningún caso será mayor a la tarifa de Impuesto a la Renta prevista para sociedades')
    n.todo('37', k, '“Art. 37.- Tarifa del impuesto', '\n2.7.-')
    n.sin_num('37', INN.format(37, ''), k, '“Artículo (…).- Los sujetos pasivos que sean administradores', '\n2.8.-')
    n.cambia('39', k, '1. En el primer inciso, después de la frase “pagarán', 'la tarifa única del 25%', 'la tarifa única prevista para sociedades', 2)
    n.pag(k, '2. En el segundo inciso, después de la frase “pagarán')
    n.nuevo('39', '39.1', k, '“Art. 39.1.- La sociedad cuyo capital', '\n2.10.-')
    n.pone('41', k, 'Las sociedades recién constituidas', '“Las sociedades recién constituidas, las inversiones nuevas', '\n2. En el número 2 del artículo 41')
    letras = [n.toma(k, a, b)[1] for a, b in (('“j) Para comercializadoras', '\n“k)'), ('“k) Los contribuyentes', '\n“l)'), ('“l) Los contribuyentes', '\nm) Para efecto'), ('m) Para efecto del cálculo', '\n2.11.-'))]
    n.lineas('41', k, n.pag(k, '“j) Para comercializadoras'), -1, '\n'.join(letras), 'despues')
    n.nuevo('42', '42.1', k, '“Art. 42.1.- Liquidación', '\n2.12.-')
    n.pone('55', k, 'd) Los bienes que', '“e) Los administradores y operadores', '\n2.13.-', 'despues')
    n.final('57', k, '“Asimismo, los contribuyentes que tengan', '\n2.14.-')
    n.en_toda(k, n.pag(k, '2.14.- En toda disposición'), [(r'\bvalor (?:FOB|CIF)\b', 'valor en aduana')])
    n.cambia(INN.format(4, ''), k, '2.15.- En el penúltimo inciso', ' pudiendo basarse para ello en la información de la Organización para la Cooperación y el Desarrollo Económicos - OCDE y el Grupo de Acción Financiera Internacional-GAFI', '')
    n.en_toda(k, n.pag(k, 'TERCERA.- En toda disposición legal y reglamentaria donde diga: “Corporación Aduanera Ecuatoriana”'), [(r'\bpor la Corporación Aduanera Ecuatoriana\b', 'por el Servicio Nacional de Aduana del Ecuador')])


def _hidrocarburos(n):  # julio de 2010: antes que el Servicio Público y la Producción
    k = HID
    n.cambia('37', k, 'Art. 25.- Elimínese del inciso cuarto', ' salvo que por la modalidad contractual estén sujetas a las tarifas superiores previstas en el Título Cuarto de esta Ley', '')
    n.pone('10', k, '(...)Los gastos indirectos', '"En contratos de exploración, explotación y transporte', '\nArt. 27.-', 'despues')
    pagina, t = n.toma(k, '“Art. 90.- Los contratistas', '\nArt. 28.-')
    n.poner('90', k, pagina, t)
    n.fuera(['91', '92', '93', '94', '95'], k, 'Art. 28.- Elimínese los artículos 91', 'Eliminado')


def _2011(n):
    k = EPS
    n.pone('9', k, '18. ', '“19.- Los ingresos percibidos por las organizaciones', '\nSEGUNDA.-', 'despues')
    pagina, t = n.toma(k, '“Las provisiones serán deducibles hasta por el monto que la Junta Bancaria, para el Sector', '\n2. ')
    n.cambiar('10', k, pagina, 'Las provisiones serán deducibles hasta por el monto que la Junta Bancaria establezca.', t)
    n.pone('10', k, 'Si la Junta Bancaria estableciera', '“Si la Junta Bancaria o la Junta de Regulación', '\nTERCERA.-')

    k = AMB
    n.final('10', k, '“18.- Son deducibles los gastos relacionados', '\nArtículo 2.-')
    n.todo('27', k, '“Artículo 27.- Impuesto a la renta único', '\nArtículo 3.-')
    pagina, t = n.toma(k, '“o eléctricos, cuya base imponible', '\nArtículo 4.-')
    n.lineas('55', k, pagina, '14.- ', f'14.- Vehículos híbridos {t}')
    n.pone('66', k, 'No tienen derecho a crédito', '“No tendrán derecho a crédito tributario por el IVA', '\nArtículo 5.-', 'despues')
    n.sin_num('66', INN.format(66, ''), k, '“Art. (…).- Los contribuyentes que tengan como giro', '\nArtículo 6.-')
    n.fuera(['71'], k, 'Artículo 6.- Elimínese el artículo 71', 'Eliminado')
    n.todo('73', k, '“Art. 73.- Compensación presupuestaria', '\nArtículo 8.-')
    n.todo_sn(INN.format(73, ''), k, '“Art. (...).- Asignación presupuestaria', '\nArtículo 9.-')
    n.sin_num('75', INN.format(75, ''), k, '“Art. (….).Formas de Imposición', '\nArtículo 10.-')
    n.pone('76', k, 'Para las bebidas alcohólicas de elaboración nacional', '“De manera específica, la base imponible', '\nArtículo 11.-')
    n.cambia('77', k, 'Artículo 11.- Elimínese del artículo 77', ' los vehículos híbridos;', '')
    n.final('77', k, '“También están exentos de este impuesto', '\nArtículo 12.-')
    n.cambia('82', k, '1. En los títulos de las tablas', '| TARIFA', '| TARIFA AD VALOREM', 4)
    orden = '2. Del “Grupo I”, elimínense'
    n.cambia('82', k, orden, 'Cigarrillos, productos del tabaco', 'Productos del tabaco')
    n.quita('82', k, orden, 'Cerveza | 30%')
    n.quita('82', k, orden, 'Alcohol y productos alcohólicos distintos')
    n.quita('82', k, '3. Elimínese el inciso que se encuentra luego de la tabla', 'En caso de los cigarrillos rubios')
    n.cambia('82', k, '4. Antes del número 2 del “Grupo II”', '\n2. Aviones', '\n3. Aviones')
    n.pone('82', k, '3. Aviones', '2. Vehículos motorizados híbridos o eléctricos', '\n5. A continuación de la tabla', 'antes')
    n.final('82', k, 'GRUPO V | TARIFA ESPECÍFICA', '\nArtículo 13.-')
    lista = [(p, t) for p, t in leida(k, '-lrti', PAGINAS)]
    i, f = (next(i for i, (_, t) in enumerate(lista) if t.startswith(z)) for z in ('“Título (…)', 'Artículo 14.- Agréguese'))
    capitulo, grupos = '', []
    for j in range(i + 2, f):
        p, t = lista[j]
        if t.startswith('CAPÍTULO '):
            capitulo = f'{t} {lista[j + 1][1]}'
        elif re.match(r'(?i)Art\.\s?-?\s?xx', t):
            grupos.append((capitulo, p, [t]))
        elif not lista[j - 1][1].startswith('CAPÍTULO '):
            grupos[-1][2].append(t)
    tras = INN.format(89, '')
    for i, (capitulo, p, xs) in enumerate(grupos, 2):
        etiqueta = INN.format(89, f', {i}')
        cuerpo = _ROTULO.sub('', '\n'.join(xs).strip('”'), count=1)
        n._nueva('', etiqueta, f'Art. (...).- {cuerpo}', k, p, f'Título (…) IMPUESTOS AMBIENTALES · {capitulo}', tras)
        n.parte(etiqueta)['epigrafe'] = c._titulo(f'Art. 1.- {cuerpo}'.split('\n')[0])
        tras = etiqueta
    n.final('97.3', k, '“16. De naturaleza agropecuaria', '\nArtículo 15.-')
    n.todo('118', k, '“Art.- 118.- Prohibición', '\nArtículo 16.-')
    tras = 'Disposición transitoria Novena'
    for nombre, a, b in (('Primera', '“DISPOSICIONES TRANSITORIAS\nPRIMERA.- La tarifa específica de ICE', '\nSEGUNDA.- Los vehículos'), ('Segunda', 'SEGUNDA.- Los vehículos de transporte terrestre', '\nTERCERA.- El gobierno central'), ('Tercera', 'TERCERA.- El gobierno central implementará', '\nArtículo 17.-')):
        pagina, t = n.toma(k, a, b)
        etiqueta = f'Disposición transitoria {nombre} (agregada en 2011)'
        n._nueva('', etiqueta, t.replace('DISPOSICIONES TRANSITORIAS\n', ''), k, pagina, 'Disposiciones transitorias (agregadas en 2011)', tras)
        tras = etiqueta


def _2013(n):
    k = DISC
    n.cambia('9', k, '15. En el número 12 del Artículo 9', 'un monto equivalente al triple de la fracción básica gravada con tarifa cero del pago de impuesto', 'un monto equivalente al doble de la fracción básica gravada con tarifa cero del pago del impuesto')
    n.quita('10', k, '16. Derógase el sexto inciso del número 9', 'Se considerará persona con discapacidad')
    k = GAS
    n.cambia('37', k, 'a) En el segundo inciso del artículo 37', 'instituciones financieras privadas, cooperativas de ahorro y crédito y similares,', 'las organizaciones del sector financiero popular y solidario sujetas al control de la Superintendencia de Economía Popular y Solidaria y las asociaciones mutualistas de ahorro y crédito para la vivienda,')
    n.pone('41', k, 'm) ', '“n) Las instituciones financieras privadas', '\nc) Reemplácese', 'despues')
    n.pone('41', k, 'Las instituciones sujetas al control', '“Las organizaciones del sector financiero popular y solidario sujetas al control de la Superintendencia de Economía Popular y Solidaria y las asociaciones mutualistas de ahorro y crédito para la vivienda, no considerarán', '\nd) Del número 12')
    n.cambia('56', k, 'd) Del número 12 del artículo 56', '12.- Los financieros y bursátiles', '12.- Los bursátiles')
    n.cambia('106', k, 'e) En el artículo 106', '30 hasta 1.500 dólares de los Estados Unidos de América', '1 a 6 remuneraciones básicas unificadas del trabajador en general')
    n.cola('106', k, -1, '“y será entregada directamente', '\nArtículo 2.-', ' ', '.')
    n.quita('33', k, 'PRIMERA: Deróguese el inciso tercero del artículo 33', 2)
    n.pone('55', MIN, '15.- ', '“16.- El oro cuando sea adquirido', '\nArt. 33.-', 'despues')
    n.pone('76', CIN, '2. En caso de que el precio ex fábrica', '“Para establecer la aplicación de la tarifa ad valorem', '\nDISPOSICI', 'despues')


def _2014(n):
    k = MERC
    n.pone('9', k, '15.1.- ', '“15.1.- Los rendimientos por depósitos', '\nSECCIÓN VIII', cuantos=DEL_15_1(n))
    n.en_toda(k, n.pag(k, 'DÉCIMA NOVENA.- Sustitución de denominaciones'), [(r'\bSuperintendencia de Compañías\b(?! y Valores|, Valores)', 'Superintendencia de Compañías y Valores')])
    k = COIP
    n.en_toda(k, n.pag(k, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico'), [(r'\bCódigo de Procedimiento Penal\b', 'Código Orgánico Integral Penal'), (r'\bCódigo Penal\b', 'Código Orgánico Integral Penal')])
    n.en('10', k, '1. En el inciso cuarto del numeral 11', 'No se reconoce el carácter', ' caso contrario se considerará defraudación.', '')
    n.pone('50', k, '3.- ', '“3. La falta de entrega del comprobante de retención', '\n3. Elimínese el último inciso del artículo 63')
    n.quita('63', k, '3. Elimínese el último inciso del artículo 63', -1)
    n.quita('64', k, '4. Elimínese el segundo inciso del artículo 64', 1)
    n.fuera(['109'], k, 'VIGÉSIMO PRIMERA: Deróguese el artículo 109')

    k = COMF
    n.en_toda(k, n.pag(k, '1. Sustituir “Superintendencia de Bancos y Seguros” y “Superintendente'), [(r'\bSuperintendencia de Bancos y Seguros\b', 'Superintendencia de Bancos'), (r'\bSuperintendencia de Compañías y Valores\b', 'Superintendencia de Compañías, Valores y Seguros')])
    n.en('10', k, '1. En el numeral 3 del artículo 10 luego de la frase', '3.- ', 'crédito tributario', 'crédito tributario, ni las sanciones establecidas por ley')
    n.pone('10', k, 'Será también deducible la compensación', '“Para el caso de los administradores de las entidades', '\n3. En el numeral 11', 'despues')
    pagina, t = n.toma(k, '“Las provisiones serán deducibles hasta por el monto que la Junta de Política', '”;\n4. En el artículo 41')
    x = n.linea('10', 'El monto de las provisiones requeridas')
    n.lineas('10', k, pagina, 'El monto de las provisiones requeridas', x[:x.index('Las provisiones serán deducibles hasta')] + t)
    n.quita('10', k, '3. En el numeral 11 del artículo 10', 'Si la Junta Bancaria o la Junta')
    n.pone('41', k, 13, '“Las sociedades, las sucesiones indivisas obligadas a llevar contabilidad y las personas naturales obligadas a llevar contabilidad que obtengan ingresos de actividades agropecuarias o de desarrollo', '”; y,\nb) Sustitúyase')
    n.pone('41', k, 'j) ', '"Las sociedades, así como las sucesiones', '\n5. En el artículo 55', antes='j) ')
    n.pone('55', k, '16.- ', '“El oro adquirido por el Banco Central', '\n6. Sustitúyase', antes='16.- ')
    n.pone('44', k, 1, '“Cuando se trate de intereses de cualquier tipo', '\nVigésima primera')


def DEL_15_1(n):
    """Cuántos incisos ocupa el numeral 15.1 del artículo 9."""
    x = n.texto('9').split('\n')
    i = next(i for i, y in enumerate(x) if y.startswith('15.1.- '))
    return next(j for j in range(i + 1, len(x)) if re.match(r'16\.- ', x[j])) - i


def _incentivos(n):
    k, n.dia = INC14, '2014-12-30'  # disposición final: desde el día siguiente al de su publicación
    tras = '4'
    for num, a, b in (('4.1', '“Art 4.1.- Residencia', '\nArt. 4.2.-'), ('4.2', 'Art. 4.2.- Residencia', '\nArt. 4.3.-'), ('4.3', 'Art. 4.3.- Residencia', '\nArtículo 5.-')):
        n.nuevo(tras, num, k, a, b)
        tras = num
    n.pone('8', k, '3.- ', '“3.1. Las utilidades que perciban', '\n2. Reemplácese', 'despues')
    n.pone('8', k, '10.- ', '“10. Cualquier otro ingreso', '\nArticulo 6.-')
    n.cola('9', k, '1.- ', '“Esta exención no aplica si el beneficiario', '\n2. Elimínese')
    n.en('9', k, '2. Elimínese en el numeral 14', '14.- ', 'inmuebles, acciones o participaciones.', 'inmuebles.')
    n.pone('9', k, '15.- ', '“15.- Los ingresos que obtengan los fideicomisos', '\n4. En el primer inciso')
    orden = '4. En el primer inciso del numeral 15.1'
    n.en('9', k, orden, '15.1.- ', ' y sociedades, excepto a instituciones del sistema financiero;', ';')
    n.en('9', k, orden, '15.1.- ', 'obtenidos por personas naturales o sociedades por', 'obtenidos por personas naturales por')
    n.en('9', k, '5. En el segundo inciso del numeral 15.1', 'De igual forma, los beneficios', 'personas naturales y sociedades,', 'personas naturales,')
    n.cola('9', k, 'Esta exoneración no será aplicable en el caso en el que', '“ni cuando los depositantes', '\n7. Agréguese', ', ', '.')
    n.pone('9', k, '20.- ', '“21. Las transferencias económicas directas', '\nArtículo 7.-', 'despues')
    n.nuevo('9.1', '9.2', k, '“Art. 9.2.- En el caso', '\nArtículo 8.-')
    orden = '1.- Agréguese al inicio del segundo inciso del numeral 2'
    pagina, t = n.toma(k, '“Serán deducibles los costos o gastos derivados', ' y sustitúyase la frase “las cuotas')
    x = n.linea('10', 'No serán deducibles las cuotas')
    n.lineas('10', k, pagina, 'No serán deducibles las cuotas', t.strip('”') + ' ' + x)
    n.cambia('10', k, orden, 'las cuotas o cánones', 'los costos o gastos')
    n.cambia('10', k, orden, 'el precio de la opción de compra no sea igual', 'el precio de la opción de compra sea mayor o igual')
    n.pone('10', k, '8.- ', '“Cuando un contribuyente haya procedido', '\n3.- En el numeral 9', 'antes')
    n.cola('10', k, 'Las remuneraciones en general', '“, y de conformidad con la ley', '\nb.- Incorpórese', '', ';')
    n.pone('10', k, 'Las deducciones que correspondan a remuneraciones y beneficios sociales sobre los que se aporte al Instituto Ecuatoriano de Seguridad Social, por pagos a discapacitados', '“Las deducciones que correspondan a remuneraciones', '\n4.- Sustitúyase', 'despues')
    n.pone('10', k, 'La eliminación definitiva', '“La eliminación definitiva', '\n5.- Sustitúyase', cuantos=6)
    n.cambia('10', k, '5.- Sustitúyase en el numeral 17', 'durante el plazo de 5 años, las Medianas empresas,', 'durante el plazo de 5 años, las micro, pequeñas y medianas empresas')
    n.pone('10', k, '2) Canon de arrendamiento', '“2) Costos o gastos derivados', '\n7.- Agréguese')
    n.final('10', k, '“19. Los costos y gastos por promoción', '\nArtículo 9.-')
    n.sin_num('10', INN.format(10, ''), k, '“Art. (...).- Impuestos diferidos', '\nArtículo 10.-')
    n.pone('11', k, 2, '“No se aceptará la deducción de pérdidas', '\nArtículo 11.-')
    n.todo('12', k, '“Art. 12.- Amortización', '\nArtículo 12.-')
    n.pone('13', k, '6.- ', '“6.- Los pagos por primas de cesión', '\n2. Sustitúyase en el numeral 9')
    n.cambia('13', k, '2. Sustitúyase en el numeral 9', 'las cuotas o cánones', 'los costos o gastos', 2)
    n.final('19', k, '“Para efectos tributarios, las asociaciones', '\nArtículo 14.-')
    n.sin_num('26', INN.format(26, ''), k, '“Art. (…) Forma de determinar la utilidad', '\nArtículo 15.-')
    n.todo('27', k, '“Art. 27.- Impuesto', '\nArtículo 16.-')
    n.todo('28', k, '“Art. 28.- Ingresos', '\nArtículo 17.-')
    n.todo('32', k, '“Art. 32.- Seguros', '\nArtículo 18.-')
    n.pone('37', k, 0, '“Los ingresos gravables obtenidos por sociedades', '\n2.- Cámbiese', antes='Art. 37.- Tarifa del impuesto a la renta para sociedades.- ')
    pagina, t = n.toma(k, '“En el caso de las organizaciones del sector financiero popular y solidario sujetas al control de la Superintendencia de Economía Popular y Solidaria, de las que hubieran', '\n3. Sustitúyase el penúltimo')
    x = n.linea('37', 'Las sociedades que reinviertan')
    n.lineas('37', k, pagina, 'Las sociedades que reinviertan', x[:x.index('En el caso de las organizaciones del sector financiero')] + t)
    n.pone('37', k, 'Cuando una sociedad otorgue', '“Cuando una sociedad otorgue a sus socios', '\n4. Sustitúyase el último')
    n.pone('37', k, -1, '“A todos los efectos previstos en las normas', '\nArtículo 19.-')
    n.todo('39', k, '“Art. 39.- Ingresos de no residentes', '\nArtículo 20.-')
    n.sin_num('39.1', INN.format('39.1', ''), k, '“Art. (...) Distribución de dividendos', '\nArtículo 21.-')
    n.sin_num('40A', INN.format('40A', ''), k, '“Art. (...) Obligación de informar y declarar', '\nArtículo 22.-')
    n.cambia('41', k, '1.- En el último inciso del literal b) elimínese', 'recién constituidas, las inversiones nuevas reconocidas', 'recién constituidas, reconocidas')
    n.pone('41', k, 'Las sociedades recién constituidas', '“Para efecto del cálculo del anticipo del impuesto a la renta, los contribuyentes', '\n3.- Sustitúyase el literal m)', 'despues')
    n.pone('41', k, 'm) ', '“m) Para efecto del cálculo', '\nArtículo 23.-')
    n.sin_num('48', INN.format(48, ''), k, '“Art. (…) Cuando el beneficiario efectivo', '\nArtículo 24.-')
    n.pone('55', k, '16.- ', '“17. Cocinas de uso doméstico', '\nArtículo 25.-', 'despues')
    n.sin_num('74', INN.format(74, ', 2'), k, '“Art. (...).- IVA pagado por personas adultas mayores', '\nArtículo 26.-')
    n.en('76', k, 'Artículo 26.- Agréguese en el segundo inciso', 'Para establecer la aplicación', 'del precio ex fábrica', 'del precio ex fábrica y ex aduana')
    n.pone('76', k, 'Se entenderá como precio', '“Cuando la estructura de negocio', '\n2. Sustitúyase el cuarto inciso', 'despues')
    n.pone('76', k, 'El precio ex-aduana', '“El precio ex aduana considerará', '\n3. Elimínese')
    n.quita('76', k, '3. Elimínese el último inciso', -1)
    pagina, t = n.toma(k, '“. Cocinas, cocinetas, calefones')
    n.cambiar('82', k, pagina, 'como insumos automotrices |', f'como insumos automotrices{t.strip("“").rstrip(".")}. |')
    n.cambia('82', k, '2.- Sustitúyase la tarifa especifica', '0,08 USD por unidad', '0,1310 USD por unidad')
    n.todo('116', k, '“Art. 116.- Facúltese', '\nCAPÍTULO III')
    n.dia = None


def _2015(n):
    k = APP
    n.pone('9', k, '15.1.- ', '“15.1.- Los rendimientos y beneficios', '\n2. Luego del último numeral', cuantos=DEL_15_1(n))
    n.pone('9', k, '22. ', '23) Las rentas originadas', '\n3. Luego del artículo 9.2', 'despues')
    n.nuevo('9.2', '9.3', k, 'Art. 9.3.- Exoneración', '\n4. En el numeral 2')
    n.cambia('10', k, '4. En el numeral 2 del artículo 10', 'las tasas autorizadas por el Directorio del Banco Central del Ecuador', 'la tasa que sea definida mediante Resolución por la Junta de Política y Regulación Monetaria y Financiera')
    n.pone('13', k, '3.- ', '“3.- Los pagos originados en financiamiento externo', '\n6. Añádase')
    n.cola('39', k, 4, '“Dicha sociedad no será sustituto', '\n8. Añádase')
    n.cola('39', k, 3, '“Para el caso de transacciones realizadas en bolsas', '\n7. Añádase')
    n.pone('39', k, 4, '“Cuando se enajenan derechos representativos', '\n9. Sustitúyase', 'despues')
    n.pone('55', k, '16.- ', '“16. El oro adquirido', '\n10. Agréguese')
    n.sin_num(INN.format(63, ''), INN.format(63, ', 2'), k, '“Art. (…).- Retención de IVA en proyectos', '\n11. Sustitúyase')
    n.pone('72', k, -1, '“El reintegro del impuesto al valor agregado IVA', '\n12. En el segundo')
    n.pone('76', k, 'Para establecer la aplicación', '“Para las personas naturales y sociedades que en virtud', '\n13. En la disposición', 'despues')
    n.cambia('Disposición transitoria Segunda (agregada en 2011)', k, '13. En la disposición transitoria segunda', 'los años cuarto y quinto', 'los años cuarto, quinto, sexto y séptimo')
    n.final('39', k, '“No se entenderá producida enajenación', '\nTercera')


def _2016(n):
    k, n.dia = EQF, '2016-04-30'  # disposición final: desde el día siguiente al de su publicación
    tras, marcas = '72', ['“Art. (…).- Devolución del impuesto al valor agregado por uso', 'Art. (... ).-Beneficiarios', 'Art. ( ...).- Compensación', '2. Sustitúyase el numeral 12']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.sin_num(tras, INN.format(72, f', {i}'), k, a, '\n' + b)
        tras = INN.format(72, f', {i}')
    n.pone('9', k, '12.- ', '“12.- Están exentos los ingresos', '\n3. Agréguese', cuantos=2)
    n.pone('9.2', k, 0, '“La exoneración de impuesto a la renta prevista', '\n4. Agréguese', 'despues')
    n.pone('10', k, '20. ', '“21. Los contribuyentes cuya actividad', '\n5. En la letra d)', 'despues')
    n.cambia('36', k, '5. En la letra d) del artículo 36', 'de al menos el treinta por ciento según la calificación que realiza el CONADIS', 'en el porcentaje y proporcionalidad que se señala en la respectiva ley')
    n.cambia('41', k, '6. En la letra a) del numeral 2', 'a) Las personas naturales y sucesiones indivisas no obligadas a llevar contabilidad,', 'a) Las personas naturales y sucesiones indivisas no obligadas a llevar contabilidad, las sociedades consideradas microempresas y')
    n.pone('41', k, 'c) ', '“Las personas naturales obligadas a llevar contabilidad calcularán', '\n8. Agregar', 'antes')
    n.pone('48', k, 2, '“El Servicio de Rentas Internas establecerá mediante resolución montos máximos', '\n9. Sustitúyase', 'despues')
    n.todo('74', k, '“Art. 74.- El IVA pagado', '\n10. Sustitúyase')
    n.pone(INN.format(74, ', 2'), k, 1, ('10. Sustitúyase el segundo inciso', '“La base imponible máxima de consumo mensual'), '\n11. Agréguese')
    n.sin_num('75', INN.format(75, ', 2'), k, '“Art. (…).- No sujeción', '\n12. Sustitúyase')
    x = n.texto('76').split('\n')
    i = next(i for i, y in enumerate(x) if y.startswith('2. Bebidas alcohólicas'))
    n.pone('76', k, i, '“2. Bebidas alcohólicas, incluida la cerveza', '\n13. Agréguese', cuantos=len(x) - i)
    n.pone('77', k, 0, '“Se encuentran exentos los productos lácteos', '\n14. En el GRUPO', 'despues')
    n.quita('82', k, '14. En el GRUPO 1 del artículo 82', 'Bebidas gaseosas')
    n.pone('82', k, 'GRUPO III', 'GRUPO III | TARIFA AD VALOREM', '\n16. Sustitúyase', cuantos=3)
    x = n.texto('82').split('\n')
    i = x.index('GRUPO V | TARIFA ESPECÍFICA | TARIFA AD VALOREM')
    n.pone('82', k, i, 'GRUPO V | TARIFA ESPECÍFICA', '\n17. Sustitúyase', cuantos=3)
    n.pone('82', k, 'La tarifa específica de cigarrillos', '“Dentro de las bebidas no alcohólicas', '\n18. En el quinto', cuantos=2)
    orden, inn = '18. En el quinto artículo innumerado', INN.format(89, ', 6')
    n.lineas(inn, k, n.pag(k, orden), '6. ', re.sub(r';$', '; y,', n.linea(inn, '6. ')))
    n.cambia(inn, k, orden, 'eléctricos; y,', 'eléctricos')
    n.quita(inn, k, orden, '8. ')
    n.pone(INN.format(89, ', 19'), k, 1, '“Para la liquidación del impuesto a pagar', '\n20. Agréguese')
    pagina = n.pag(k, '“Capítulo IV COMERCIALIZACIÓN DE MINERALES')
    n.sin_num('97', INN.format(97, ''), k, 'Art. (... ).-Retención en la comercialización', '\n21. Agréguese', re.sub(r'Capítulo III.*', 'Capítulo IV COMERCIALIZACIÓN DE MINERALES', n.parte('97')['ubicacion']))
    n.final('97.3', k, '“Extracción y/o comercialización', '\n22. En el tercer')
    n.cambia('103', k, '22. En el tercer inciso del artículo 103', 'tarjetas de crédito y débito y cheques.', 'tarjetas de crédito y débito, cheques o cualquier otro medio de pago electrónico.')
    n.dia = None

    k = SOL
    n.pone('101', k, 'Las declaraciones e informaciones', 'Las declaraciones e informaciones de los contribuyentes', '\nTERCERA.-')
    n.todo('102', k, 'Art. 102.- Responsabilidad de los auditores externos, promotores', '\nCUARTA')
    k = JUEG
    x = n.texto('36').split('\n')
    a, b = (next(i for i, y in enumerate(x) if y.startswith(z)) for z in ('d) ', 'e) '))
    n.pone('36', k, a, 'd) Están gravados con este impuesto', '\n2.- En el artículo 51', cuantos=b - a)
    n.final('51', k, 'Los valores recaudados por concepto de impuesto a la renta sobre herencias', '\n3.- Agregar')
    n.sin_num('36', INN.format(36, ''), k, 'Artículo. … .- Ingresos gravados y deducciones', '\nArtículo 2.-')
    k = OCT
    n.pone('10', k, '12.- ', '“Los empleadores tendrán una deducción', '\n2. Sustitúyase', 'despues')
    n.pone('27', k, -1, '“Otros subsectores del sector', '\n3. Sustitúyase')
    n.pone('41', k, 'a) ', '“a) Las personas naturales y sucesiones', '\n4. Sustitúyase')
    n.pone('41', k, 'El Servicio de Rentas Internas podrá disponer la devolución', '“El Servicio de Rentas Internas podrá disponer', '\n5. Agréguese')
    n.pone('41', k, 'n) ', '“o) Las operadoras de transporte', '\n6. Sustitúyase', 'despues')
    n.pone('76', k, 4, '“El precio ex aduana es aquel', '\nArtículo 2.-')
    k = CESC
    n.pone('9', k, '20.- ', '“21) Los ingresos obtenidos', '\n1.2.-', 'despues')
    n.cambia('10', k, '1.2.- Sustituir del artículo 10', 'se deducirán los gastos que se efectúen', 'se deducirán los gastos e inversiones que se efectúen')
    n.pone('10', k, '19. ', '“19) Se deducirán el cien por ciento', '\n1.4.-', 'antes')
    n.nuevo('37', '37.1', k, '“Artículo 37.1.- Reducción', '\n1.5.-')
    n.pone('41', k, 'o) ', 'p) Exoneración del pago', '\n1.6.-', 'despues')
    pagina, t = n.toma(k, '9.4.- Exoneración del impuesto', '\nSEGUNDA.-')
    n._nueva('9.4', 'Art. 9.4', f'Art. {t}', k, pagina, n.parte('9.3')['ubicacion'], '9.3')
    k = CULT
    n.pone('56', k, '8.- ', '“8.- Los servicios artísticos', '\n2. En el Artículo 10')
    n.en('10', k, '2. En el Artículo 10 numeral 16', 'Los gastos personales que se pueden', 'salud, y', 'salud, arte y cultura, y')
    n.pone('10', k, '21. ', '“22. Los gastos por organización', '\n4. Agréguese', 'despues')
    n.final('10', k, '“23. Los aportes privados', '\nSEGUNDA.')
    k = PLUS
    n.cambia('29', k, 'SEGUNDA. En el último inciso del artículo 29', 'impuesto a la utilidad en la compraventa de predios urbanos', 'impuesto a la utilidad en la compraventa de predios urbanos o del impuesto sobre el valor especulativo del suelo en la transferencia de bienes inmuebles')
    n.pone('41', k, 'a) ', '“a) Las personas naturales y sucesiones', '\nDISPOSICIÓN FINAL', cuantos=2)


def _2017(n):
    k = ABR
    n.nuevo('9.4', '9.5', k, '“Art. 9.5. Exoneración', '\n2. Sustitúyase el artículo 116')
    n.todo('116', k, '“Sin perjuicio de lo dispuesto en el artículo 87', '\nCuarta.-')
    n.sin_num('4.3', INN.format('4.3', ''), SEP, '“Art. (...) Paraísos fiscales', '\nSEXTA')
    # La ley de plusvalía se derogó en marzo de 2018 (Segundo Suplemento 206): eso no quitó las palabras que había puesto aquí en los artículos 29 y 41.

    k = REA
    n.final('9.5', k, '"Las entidades del sector financiero popular y solidario de los segmentos', '\n2. A continuación')
    n.nuevo('9.5', '9.6', k, '"Artículo 9.6.- Exoneración', '\n3. En el artículo 10')
    n.pone('10', k, '13.- ', '"13.- Los pagos efectuados', '\nb) Sustitúyanse')
    n.pone('10', k, '16.- ', '"16.- Las personas naturales podrán deducir', '\nc) A continuación del numeral 23', cuantos=2)
    n.pone('10', k, '23. ', '"24. Los sujetos pasivos', '\n4. Sustitúyase', 'despues')
    n.todo('19', k, '"Artículo 19.- Obligación', '\n5. Al final')
    n.final('23', k, '"Las normas de la determinación presuntiva', '\n6. Elimínese')
    n.quita('27', k, '6. Elimínese el último inciso del artículo 27', -1)
    n.en('37', k, 'a) en el primer inciso, sustitúyase', 0, 'tarifa del 22% sobre', 'tarifa del 25% sobre')
    x = n.linea('37', 0)
    n.lineas('37', k, 16, 0, x.replace('tarifa impositiva será del 25%', 'tarifa impositiva será la correspondiente a sociedades más tres (3) puntos porcentuales').replace('la tarifa de 25%', 'la tarifa correspondiente a sociedades más tres (3) puntos porcentuales'))
    n.en('37', k, 'c) En el segundo inciso, sustitúyase', 1, 'tarifa del 25%', 'tarifa correspondiente a sociedades más tres (3) puntos porcentuales')
    n.pone('37', k, 2, ('d) Sustitúyase el inciso tercero', '"En caso de que una sociedad informe'), '\n8. En el artículo 37.1')
    n.cambia('37.1', k, '8. En el artículo 37.1 sustitúyase', 'Esto aplica únicamente sobre el monto reinvertido, en las condiciones que lo establezca el reglamento a este Código.', 'Esto aplica únicamente para sociedades productoras de bienes sobre el monto reinvertido, en las condiciones que lo establezca el reglamento a esta ley.')
    n.sin_num(INN.format(37, ''), INN.format(37, ', 2'), k, '"Artículo (...).- Rebaja de la tarifa', '\n10. En el artículo 38')
    n.cambia('38', k, '10. En el artículo 38 elimínese', 'a la renta del 25% causado por las sociedades según el artículo anterior,', 'a la renta causado por las sociedades')
    pagina, t = n.toma(k, '", las personas naturales y sucesiones indivisas, que estando', '\nb) En el primer')
    n.cambiar('41', k, pagina, 'a) Las personas naturales y sucesiones indivisas no obligadas a llevar contabilidad,', f'a) Las personas naturales y sucesiones indivisas no obligadas a llevar contabilidad{t.rstrip(".")},')
    n.cambia('41', k, 'b) En el primer inciso del literal b) del numeral 2, a continuación', 'b) Las personas naturales y las sucesiones indivisas obligadas a llevar contabilidad y las sociedades:', 'b) Las personas naturales y las sucesiones indivisas obligadas a llevar contabilidad, con excepción de las personas naturales y sucesiones indivisas, que estando obligadas a llevar contabilidad conforme lo señalado en el artículo 19 de esta Ley, no realicen actividades empresariales, y las sociedades:')
    n.pone('41', k, 'c) ', '"Las sociedades, las sucesiones indivisas obligadas a llevar', '\nd) Sustitúyase', 'antes')
    x = n.texto('41').split('\n')
    a, b = (next(i for i, y in enumerate(x) if y.startswith(z)) for z in ('i) El Servicio', 'j) '))
    n.pone('41', k, a, '"i) El Servicio de Rentas', '; y,\ne) Sustitúyase', cuantos=b - a)
    n.pone('41', k, 'm) ', '"m) Para el efecto', '\n12. Al final')
    n.cola(INN.format(48, ''), k, 0, ('12. Al final del primer inciso', '"En caso de que una sociedad'), '\n13. Sustitúyase')
    n.pone('56', k, '4.- ', '"4.- Los servicios públicos', '\n14. En el literal')
    n.cambia('66', k, '14. En el literal c) del numeral 2', 'con tarifa cero por ciento de IVA a exportadores, con el total', 'con tarifa cero por ciento de IVA a exportadores, más las ventas de los bienes señalados en el numeral 17 del artículo 55 de esta Ley, de producción nacional, con el total')
    n.quita(INN.format(72, ', 1'), k, '15. En el primer artículo innumerado', 'b) ', 2)
    n.pone('76', k, 0, '"Artículo 76.- Base', '\nb) En el primer')
    n.en('76', k, 'b) En el primer inciso del literal b) del numeral 2, sustitúyase', 'b) ', 'sobre el correspondiente precio ex fábrica o ex aduana', 'sobre el excedente que resulte del precio exfábrica o exaduana, menos el valor antes referido por litro de bebida alcohólica o su proporcional en presentación distinta al litro')
    n.pone('77', k, 0, '"Artículo 77.- Exenciones', '\n18. En el artículo 82')
    n.cambia('82', k, 'a) En la tabla del Grupo V', '\nBebidas alcohólicas, incluida la cerveza artesanal', '\nAlcohol, bebidas alcohólicas, incluida la cerveza artesanal')
    n.pone('82', k, 'Bebidas no alcohólicas y gaseosas con contenido', '"En el caso de bebidas alcohólicas producidas', '\n19. Sustitúyase', 'despues')
    n.todo('83', k, '"Artículo 83.- Declaración', '\n20. Agréguese')
    n.sin_num('98', INN.format(98, ', 1'), k, 'Artículo (...).- La definición de exportador', '\nb) Artículo')
    n.sin_num(INN.format(98, ', 1'), INN.format(98, ', 2'), k, 'Artículo (...).- Para efectos tributarios, la clasificación', '\n21. En el último')
    n.cola('101', k, -1, '", así como las actas de determinación', '\n22. En el artículo 103', '', '.')
    n.en('103', k, 'a) En el inciso tercero', 2, 'cinco mil dólares de los Estados Unidos de América USD $ 5.000,00', 'mil dólares de los Estados Unidos de América (USD $ 1.000,00)')
    n.en('103', k, 'b) En el inciso cuarto', 3, 'cinco mil dólares de los Estados Unidos de América', 'mil dólares de los Estados Unidos de América (USD $ 1.000,00)')
    n.sin_num('105', INN.format(105, ''), k, '"Artículo (...).- Sanción por', '\n24. A continuación')
    n.sin_num('120', INN.format(120, ''), k, '"Artículo (...)- Regímenes', None)


def _hasta(n, num, desde, *siguientes):
    """Cuántos incisos hay desde el que empieza por `desde` hasta el primero que empieza por alguno de `siguientes` (o hasta el final)."""
    x = n.texto(num).split('\n')
    i = next(i for i, y in enumerate(x) if y.startswith(desde))
    return next((j for j in range(i + 1, len(x)) if siguientes and x[j].startswith(siguientes)), len(x)) - i


def _2018(n):
    k = FOM
    n.pone('9', k, '1.- ', '1. Los dividendos y utilidades, calculados', '\nb. En el inciso primero', cuantos=2)
    n.en('9', k, 'b. En el inciso primero del numeral 24', '24) ', 'una fracción básica gravada con tarifa cero del pago del impuesto a la renta.', 'dos fracciones básicas gravadas con tarifa cero del pago del impuesto a la renta de personas naturales.')
    n.pone('9', k, '24) ', '“25. La utilidad proveniente', '\nd. Eliminar', 'despues')
    n.quita('9', k, 'd. Eliminar el último inciso', -1)
    for letra, a, b in (('a', 'a. Sector agrícola;', '\nd. Petroquímica y'), ('d', 'd. Petroquímica y oleoquímica;', '\nf. Turismo, cine'), ('f', 'f. Turismo, cinematografía', '\nj. Exportación'), ('j', 'j. Exportación de servicios', '\n3. Incorpórese')):
        n.pone('9.1', k, f'{letra}. ', a, b)
    n.nuevo('9.6', '9.7', k, '“Art. 9.7.- Los sujetos', '\n4. En el artículo 10')
    orden = 'i. En los numerales 1 y 2, sustitúyase'
    n.en('10', k, orden, '1. Capacitación técnica', 'supere el 1%', 'supere el 5%')
    n.en('10', k, orden, '2. Gastos en la mejora', 'superen el 1%', 'superen el 5%')
    n.cola('10', k, '3. Gastos de viaje, estadía', '“Para los exportadores habituales y el sector', '\nb. Al final')
    n.pone('10', k, '19. ', '“Los costos y gastos por publicidad o patrocinio deportivo', '\n5. Sustitúyase', 'despues')
    n.pone('13', k, '1.- ', '“Los pagos por concepto de importaciones de bienes', '\n6. En el artículo 37', antes='1.- ')
    n.pone('37', k, 0, 'Art. 37. Tarifa del impuesto a la renta', '\n7. A continuación', cuantos=2)
    n.lineas('37', k, 12, 0, n.linea('37', 0).replace('Art. 37. Tarifa', 'Art. 37.- Tarifa'))
    n.sin_num('37', INN.format(37, ', 3'), k, 'Art. (...) Impuesto a la renta único', '\n8. Sustitúyase')
    n.todo('37.1', k, '“Art.37.1.- Reducción', '\n9. Sustitúyase')
    n.todo_sn(INN.format(37, ''), k, '“Artículo (…).- Los sujetos pasivos que sean', '\n10. En el artículo 39')
    n.pone('39', k, 1, '“El impuesto contemplado en el inciso anterior', '\nb. En el cuarto', cuantos=2)
    orden = 'b. En el cuarto inciso sustitúyase la frase'
    n.en('39', k, orden, 'Estarán sujetas al pago', 'la tarifa general prevista para sociedades sobre el ingreso gravable', 'las tarifas contenidas en la correspondiente tabla progresiva prevista en esta Ley para el efecto')
    n.en('39', k, orden, 'Estarán sujetas al pago', 'las ganancias obtenidas', 'las utilidades obtenidas')
    n.en('39', k, 'c. En el último inciso agréguese', -1, 'ocurra por efectos de procesos de ', 'ocurra por efectos de procesos de una reestructuración societaria, ')
    n.todo_sn(INN.format('39.1', ''), k, '“Art. (...) Distribución de dividendos', '\n12. En el numeral 2')
    n.pone('41', k, 'a) ', '“a) Las personas naturales y sucesiones', '\nb. A continuación', cuantos=2)
    n.quita('41', k, 'c. Elimínese el inciso décimo', 'Las personas naturales obligadas a llevar contabilidad calcularán')
    n.pone('41', k, '- El cero punto cuatro por ciento (0.4%) del total de ingresos', '“Del valor resultante se restarán', '\nc. Elimínese', 'despues')
    x = n.linea('41', 'c) ')
    n.lineas('41', k, n.pag(k, 'd. En el literal c) elimínese'), 'c) ', x[:x.index('El pago del anticipo a que se refiere')].strip().rstrip('.') + ';')
    n.en('41', k, 'e. En el literal e) a continuación', 'e).- ', 'en el literal a) de este artículo', 'en los literales a) o b) de este artículo')
    n.quita('41', k, 'f. En el literal e) elimínese', 'Los contribuyentes definidos en el literal b)', 3)
    n.en('41', k, 'g. En el primer inciso del literal i)', 'i) El Servicio', ' en el caso establecido en el literal a) del numeral 2 de este artículo,', '')
    n.quita('41', k, 'h. En el literal i) elimínense', 'El Servicio de Rentas Internas podrá disponer la devolución', 4)
    n.en('55', k, 'a. En el numeral 4, a sustituir', '4.- ', 'la materia prima e insumos, importados o adquiridos en el mercado interno, para producirlas,', 'materia prima e insumos para el sector agropecuario, acuícola y pesquero, importados o adquiridos en el mercado interno,')
    orden = 'b. En el numeral 5, inclúyase después'
    n.en('55', k, orden, '5.- ', 'Tractores de llantas de hasta 200 hp', 'Tractores de llantas de hasta 200 hp, sus partes y repuestos,')
    n.en('55', k, orden, '5.- ', 'y demás elementos de uso agrícola, partes y piezas', 'y demás elementos y maquinaria de uso agropecuario, acuícola y pesca, partes y piezas')
    n.pone('55', k, '12. ', '“12.- Lámparas LED')
    n.lineas('55', k, 14, '12.- ', '12.- Lámparas LED.')
    n.pone('55', k, '14.- ', '“14. Vehículos eléctricos', '\ne. A continuación')
    n.pone('55', k, '17. ', '“18. Las baterías', '\n14. En el artículo 56', 'despues')
    n.cambia('56', k, 'a. En el numeral 2, elimínese', 'Los de salud, incluyendo los de medicina prepagada y los servicios', 'Los de salud, y los servicios')
    n.pone('56', k, '22.- ', '“22. Los seguros de desgravamen', '\nc. A continuación')
    n.final('56', k, '“24. Los servicios de construcción', '\n15. A continuación')
    n.final('66', k, '“El uso del crédito tributario por el Impuesto', '\n16. En el inciso')
    n.en('69', k, '16. En el inciso cuarto del artículo 69', 3, 'por retenciones que le hayan sido practicadas', 'por retenciones que le hayan sido practicadas hasta dentro de cinco años contados desde la fecha de pago')
    n.pone('72', k, 0, '“El mismo beneficio aplica', '\n18. Elimínese', 'despues')
    n.fuera([INN.format(72, f', {i}') for i in (1, 2, 3)], k, '18. Elimínese los artículos innumerados', 'Eliminado')
    n.sin_num('72', INN.format(72, ', 4'), k, '“Art. (…).- Las sociedades que desarrollen proyectos', '\n20. Al final')
    n.final(INN.format(73, ''), k, '“Las asignaciones previstas', '\n21. A continuación')
    n.sin_num(INN.format(74, ', 2'), INN.format(74, ', 3'), k, '“Art. (...) Devolución del IVA pagado en actividades', '\n22. Al final')
    n.cola('77', k, 0, '“También están exentos los vehículos motorizados', '\n23. En el artículo 82')
    n.pone('82', k, 'Vehículos híbridos o eléctricos cuyo precio de venta al público sea superior a USD 70.000', '“Respecto de los vehículos eléctricos', '\nb) En la tabla', 'despues')
    n.pone('82', k, 'Alcohol, bebidas alcohólicas', '\nAlcohol y Bebidas alcohólicas |', '\nc) Sustituir', cuantos=2)
    n.pone('82', k, 'En el caso de bebidas alcohólicas producidas', '“En el caso de bebidas alcohólicas producidas', '\n24. En el quinto')
    n.pone(INN.format(89, ', 6'), k, '3. ', '“3. Los vehículos de transporte escolar', '\n25. Sustitúyase')
    n.pone('97.7', k, 0, '“Art. 97.7.- Crédito Tributario', '\n26. Sustitúyase')
    n.todo('97.8', k, '“Art. 97.8.- Anticipo', '\n27. Elimínese')
    n.quita('97.9', k, '27. Elimínese el tercer inciso', 2)

    k = AGO
    n.fuera([INN.format(89, f', {i}') for i in range(2, 13)], k, 'Artículo 1.- Deróguese el Capítulo I')
    n.fuera(['Disposición transitoria Segunda (agregada en 2011)'], k, 'Artículo 2.- Deróguese la Disposición', 'Derogada')
    n.final('Disposición transitoria Tercera (agregada en 2011)', k, '“Para iniciar un trámite de chatarrización', '\nArtículo 4.-')


def _2020(n):
    k = SIMP
    n.pone('8', k, '8.- ', '“8.1. Las provisiones efectuadas', '\nArtículo 9.-', 'despues')
    n.pone('9', k, '1. ', '“1.- Los dividendos y utilidades, calculados', '\n2. Al final de numeral 15.1', cuantos=_hasta(n, '9', '1. ', '2.- '))
    n.pone('9', k, 'Esta exoneración no será aplicable en caso', '“Los pagos parciales de los rendimientos', '\n3. A continuación', 'despues')
    n.pone('9', k, '25. ', '“26. Aquellos derivados', '\nArtículo 10.-', 'despues')
    n.pone('9.1', k, 'ñ. ', '“o) Servicios de infraestructura', '\nArtículo 11.-', 'despues')
    pagina, t = n.toma(k, '“Esta exoneración se aplicará de manera proporcional al activo total', '\nArtículo 12.-')
    x = n.linea('9.5', 1)
    n.lineas('9.5', k, pagina, 1, x[:x.index('Sin perjuicio de lo señalado, el Comité')] + t)
    n.cambia('9.7', k, 'Artículo 12.- En el artículo 9.7', ' y su anticipo', '')
    # El Registro Oficial imprimió la orden del numeral 2 sin su encabezado: «“l.- Los intereses de deudas…». El texto es el del numeral 2.
    pagina, t = n.toma(k, '“l.- Los intereses de deudas contraídas', '\n2. Al final del numeral 4')
    n.lineas('10', k, pagina, '2.- ', re.sub(r'^l\.- ', '2.- ', t), cuantos=_hasta(n, '10', '2.- ', '3.- '))
    n.cola('10', k, '4.- ', '“Se deducirán con el cincuenta por ciento', '\n3. Sustitúyase', '. ', ';')
    pagina, t = n.toma(k, '“con ingresos netos inferiores a cien mil', '\nb. A continuación')
    n.en('10', k, 'a. En el primer inciso, a continuación de la frase “Las personas naturales”', '16.- ', '16.- Las personas naturales podrán', f'16.- Las personas naturales {t.rstrip(".")} podrán')
    n.pone('10', k, 'Los costos de educación superior', '“Las personas naturales que tengan ingresos netos mayores', '\n5. En el numeral 19', 'despues')
    x = n.toma(k, '5. En el numeral 19, relacionado con gastos', '\n6. En el numeral 22')
    n.lineas('10', k, x[0], 'Los costos y gastos por publicidad o patrocinio', re.split(r'por(?: el)?(?: siguiente)?(?: texto)?:?\s*“', x[1])[-1].rstrip('”'))
    n.en('10', k, '6. En el numeral 22, inclúyase', '22. ', 'eventos artísticos y culturales', 'eventos artísticos y culturales hasta un ciento cincuenta por ciento (150%) en total')
    n.pone('10', k, '24. ', '“25. Los recursos y/o donaciones', '\nArtículo 14.-', 'despues')
    n.dia = '2021-01-01'  # disposición transitoria Décima Tercera: rige a partir del ejercicio fiscal 2021
    n.pone('10', k, '13.- ', '“13. Las provisiones para atender', '\n4. En el numeral 16')
    n.dia = None
    n.todo('27', k, '“Art. 27.- Impuesto a la Renta Único', '\nArtículo 15.-')
    n.nuevo('27', '27.1', k, '“Art. 27.1.- Ingresos', '\nArtículo 16.-')
    n.quita('36', k, 'Artículo 16.- En el artículo 36', 'e) ')
    n.fuera(['38'], k, 'Artículo 17.- Elimínese el artículo 38', 'Eliminado')
    n.cambia('39.1', k, 'Artículo 18.- En el primer inciso del artículo 39.1', ' y su anticipo', '')
    viejo = INN.format('39.1', '')
    n.todo_sn(viejo, k, '“Art. 39.2.- Distribución', '\nArtículo 20.-')
    p = n.parte(viejo)
    p['num'], p['etiqueta'] = '39.2', 'Art. 39.2'  # el innumerado pasa a ser el artículo 39.2
    p['versiones'][-1]['texto'] = p['versiones'][-1]['texto'].replace('Art. (...).- ', 'Art. 39.2.- ', 1)
    n.todo('41', k, '“Art. 41.- Pago', '\nArtículo 21.-')
    x = n.linea('42.1', 2)
    pagina, t = n.toma(k, '“Así mismo, para efectos de aplicación del anticipo', '\nArtículo 22.-')
    n.lineas('42.1', k, pagina, 2, re.sub(r'\s*As[ií] ?mismo, para efectos de aplicación del anticipo.*$', '', x))
    n.pone('45', k, 0, '“Art. 45.- Otras', '\nArtículo 23.-')
    n.cambia(INN.format(46, ''), k, 'Artículo 23.- En el inciso primero', 'como anticipo adicional del impuesto a la renta', 'como anticipo del impuesto a la renta, adicional al anticipo voluntario')
    n.en('55', k, '1. En el numeral 4, a continuación de la palabra', '4.- ', 'bulbos, plantas,', 'bulbos, plantas, flores, follajes y ramas cortadas, en estado fresco, tinturadas y preservadas,')
    orden = '2. En el numeral 5, sustitúyase el texto “200 hp”'
    n.en('55', k, orden, '5.- ', '200 hp', '300 hp')
    n.en('55', k, orden, '5.- ', 'cultivo del arroz', 'cultivo del arroz u otro cultivo agrícola o actividad agropecuaria')
    n.pone('55', k, '7.- ', '“6.1 Glucómetros', '\n4. En el numeral 7', 'antes')
    n.en('55', k, '4. En el numeral 7, a continuación', '7.- ', 'Papel bond,', 'Papel bond, papel periódico,')
    n.pone('55', k, '17. ', '“18. embarcaciones', '\nArtículo 25.-', 'despues')
    pagina, t = n.toma(k, '“También se encuentran gravados con este impuesto los servicios digitales', '\n2. Sustitúyase')
    n.lineas('56', k, pagina, 0, n.linea('56', 0) + ' ' + t)
    n.pone('56', k, '19.- ', '“19.- Los prestados personalmente', '\n3. Después del numeral 25')
    n.pone('56', k, '25. ', '“26.- El suministro de dominios', '\nArtículo 26.-', 'despues')
    n.pone('61', k, '6. ', '“7. En la importación de servicios digitales', '\nArtículo 27.-', 'despues')
    x = n.texto('63').split('\n')
    n.pone('63', k, x.index('b) En calidad de agentes de retención:'), '“3. Los no residentes en el Ecuador', '\n2. En el literal b)', 'antes')
    n.pone('63', k, '1. Las entidades y organismos', '“1. Los contribuyentes calificados', '\nb. Elimínense')
    n.quita('63', k, 'b. Elimínense los numerales 4 y 5', '4.- ', 2)
    n.cambia('63', k, 'c. Al final del numeral 6', 'generado en tales servicios; y,', 'generado en tales servicios;')
    n.cambia('63', k, 'd. Al final de numeral 7', 'en la comercialización de combustibles.', 'en la comercialización de combustibles; y,')
    n.pone('63', k, '7. ', '“8. Las empresas emisoras de tarjetas', '\nArtículo 28.-', 'despues')
    n.todo('66', k, '“Art. 66.- Crédito', '\nArtículo 29.-')
    n.en('70', k, '1. En el tercer inciso a continuación', 2, 'En el caso de importaciones de servicios,', 'En el caso de importaciones de servicios, excepto en el caso de servicios digitales cuando exista un intermediario en el proceso de pago,')
    n.final('70', k, '“Cuando el prestador del servicio digital', '\nArtículo 30.-')
    n.todo('76', k, '“Art. 76.- Base', '\nArtículo 31.-')
    n.todo('77', k, '“Art. 77.- Exenciones', '\nArtículo 32.-')
    n.cambia('78', k, '1. Antes de la palabra “transferencia”', 'será la transferencia', 'será la primera transferencia')
    n.cambia('78', k, '2. Reemplácese el texto “la prestación”', 'la prestación', 'el prestador')
    n.cola('78', k, 0, '“En el caso del ICE para las fundas', '\nArtículo 33.-')
    n.todo('80', k, '“Art. 80.- Sujetos', '\nArtículo 34.-')
    n.en('81', k, 'Artículo 34.- En el primer inciso', 0, 'Los productores nacionales de bienes gravados por el ICE, y quienes presten servicios gravados', 'Los sujetos pasivos que actúen como agentes de percepción')
    n.pone('82', k, 1, 'GRUPO I | TARIFA AD VALOREM', '\n2. A continuación', cuantos=_hasta(n, '82', 'GRUPO I |', 'GRUPO II |'))
    n.pone('82', k, '3. Aviones', '“Respecto de los vehículos motorizados', '\n3. Reemplácense', 'despues')
    n.pone('82', k, 'GRUPO III |', 'GRUPO III |', '\n4. Sustitúyase', cuantos=_hasta(n, '82', 'GRUPO III |', 'GRUPO V |'))
    n.pone('82', k, 'GRUPO V |', '“En el caso de bebidas alcohólicas elaboradas', '\nArtículo 36.-', cuantos=_hasta(n, '82', 'GRUPO V |'))
    n.todo('88', k, '“Artículo 88.- Sanciones', '\nArtículo 37.-')
    n.todo('97.8', k, '“Art. 97.8.- Retenciones', '\nArtículo 38.-')
    tras, capitulo, titulo = '97.15', 'Capítulo I Normas Generales', 'Título Cuarto-A RÉGIMEN IMPOSITIVO PARA MICROEMPRESAS'
    n.pag(k, '“Título Cuarto-A RÉGIMEN IMPOSITIVO')
    marcas = [*(f'Art. 97.{i}.- ' for i in range(16, 27)), 'Artículo 39.-']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 16):
        pagina, t = n.toma(k, a, '\n' + b)
        capitulo = {22: 'Capítulo II Del impuesto a la renta', 25: 'Capítulo III De los impuestos al valor agregado (IVA) y a los consumos especiales (ICE)'}.get(i, capitulo)
        n._nueva(f'97.{i}', f'Art. 97.{i}', re.sub(r'\nCapítulo II+\b[\s\S]*$', '', t).strip('”'), k, pagina, f'{titulo} · {capitulo}', tras)
        tras = f'97.{i}'
    n.todo('116', k, '“Art. 116.- Tasa', '\nArtículo 40.-')
    tras = '122'
    marcas = ['“Disposición General (…).- Los productores de cerveza', 'Disposición General (…).- El Servicio de Rentas Internas podrá implementar', 'Disposición General (…).- Para efectos tributarios', 'Disposición General (…).- Las tarifas', 'Disposición General (…).- El Servicio de Rentas Internas publicará', 'Sección 2da.']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        pagina, t = n.toma(k, a, '\n' + b)
        etiqueta = f'Disposición general innumerada, {i}'
        n._nueva('', etiqueta, t, k, pagina, GENERALES, tras)
        tras = etiqueta


def _2021(n):
    k = E486
    n.final('62', k, '“Excepcionalmente cuando', '\nArtículo 2.-')
    n.final('63', k, '“Cuando el agente de retención sean', '\nArtículo 3.-')
    pagina, t = n.toma(k, '“CUARTA.- Asignación', '\nDISPOSICIONES DEROGATORIAS')
    n._nueva('', 'Disposición transitoria Cuarta (agregada en 2021)', t, k, pagina, 'Disposición transitoria (agregada en 2021)', 'Disposición transitoria Tercera (agregada en 2011)')
    n.fuera([INN.format(73, '')], k, 'Artículo 4.- Deróguese el artículo innumerado')

    k = DES
    n.todo('4.1', k, '"Art. 4.1. Residencia', '\nArtículo 31 En')
    n.pone('9', k, '14.- ', '"14.- Los generados', '\n2. Sustitúyase el numeral 15.1')
    n.pone('9', k, '15.1.- ', '"15.1.- Los rendimientos', '\n3. Elimínese el numeral 21', cuantos=DEL_15_1(n))
    n.quita('9', k, '3. Elimínese el numeral 21 (sic)', '21) ')
    n.quita('9', k, '4. Elimínese el numeral 22.', '22. ')
    n.pone('9', k, '24) ', '"24. Las utilidades', '\nArtículo 32 ')
    for i in range(1, 8):
        n.fuera([f'9.{i}'], k, f'Artículo {31 + i} Elimínese el artículo 9.{i}.', 'Eliminado')
    n.pone('10', k, 'Este gasto adicional', '"Este gasto adicional', '\n3. En el numeral 9')
    n.pone('10', k, 'La depreciación y amortización que correspondan', '"También se aplicará la deducción adicional prevista en este párrafo', '\n2. Sustitúyase el tercer', 'despues')
    orden = '3. En el numeral 9 elimínese el cuarto y sexto'
    comun = 'Las deducciones que correspondan a remuneraciones y beneficios sociales sobre los que se aporte al Instituto Ecuatoriano de Seguridad Social, por '
    n.quita('10', k, orden, comun + 'incremento neto')
    n.quita('10', k, orden, comun + 'pagos a adultos mayores')
    n.quita('10', k, '4. Elimínese el numeral 13.', '13. ', _hasta(n, '10', '13. ', '14.- '))
    n.quita('10', k, '5. Elimínese el numeral 16.', '16.- ', _hasta(n, '10', '16.- ', 'Sin perjuicio de las disposiciones'))
    n.quita('10', k, '6. Elimínese el numeral 17.', '17) ', _hasta(n, '10', '17) ', '18.- '))
    n.pone('10', k, 'Se podrá deducir el 100% adicional', '"Se deducirá el ciento cincuenta', '\n8. Elimínese')
    n.quita('10', k, '8. Elimínese el numeral 19 agregado', '19) ')
    n.quita('10', k, '9. Elimínese el segundo numeral 20', '20) ')
    n.quita('10', k, '10. Elimínese el numeral 21.', '21. ')
    n.pone('10', k, '22. ', '"Los gastos por organización', '\n12. Sustitúyase', antes='22. ')
    n.pone('10', k, '23. ', '"Los gastos por aportes', '\n13. A continuación', antes='23. ')
    n.pone('10', k, '25. ', '"26.- Se podrá deducir', '\nArtículo 40 ', 'despues')
    n.sin_num(INN.format(10, ''), INN.format(10, ', 2'), k, '"Art. (...).- Las personas naturales gozarán', '\nArtículo 41 ')
    n.pone('13', k, 0, '"Art. 13.- Pagos', '\nArtículo 42 ')
    n.todo('29', k, '"Art. 29.- Ingresos', '\nArtículo 43 ')
    n.pone('36', k, 'Impuesto a la Renta 2008', 'Fracción básica | Exceso hasta | Impuesto sobre fracción', '\n2. Sustitúyase el inciso 10', cuantos=_hasta(n, '36', 'Impuesto a la Renta 2008', 'Los rangos de la tabla'))
    n.pone('36', k, 'En el caso de que los beneficiarios de herencias', '"Se exonera del pago', '\nArtículo 44 ')
    orden = 'Artículo 44 Elimínese los siguientes incisos'
    n.quita('37', k, orden, 'Para establecer la base imponible de sociedades consideradas microempresas')
    n.quita('37', k, orden, 'Las sociedades exportadoras habituales')
    n.todo_sn(INN.format(37, ', 3'), k, '"Art. (...).- Impuesto a la renta único', '\nArtículo 46 ')
    n.nuevo('37.1', '37.2', k, '"Art. 37.2- Reducción', '\nArt. 37.3-')
    n.nuevo('37.2', '37.3', k, 'Art. 37.3- Reducción', '\nArtículo 47 ')
    n.fuera([INN.format(37, '')], k, 'Artículo 47 Elimínese el artículo innumerado', 'Eliminado')
    n.quita('39', k, 'Artículo 48 Elimínese al final del artículo 39', 'No se entenderá producida')
    n.fuera(['39.1'], k, 'Artículo 49 Elimínese el artículo 39.1', 'Eliminado')
    n.fuera([INN.format(46, '')], k, 'Artículo 50 Elimínese el artículo innumerado', 'Eliminado')
    n.quita('48', k, 'Artículo 51 Elimínese el segundo, tercer', 1, 3)
    n.todo('49', k, '"Art. 49.- Crédito', '\nArtículo 53 ')
    n.pone('54', k, '3. ', '"3.- Transferencias', '\nArtículo 54 ')
    n.pone('55', k, '6.1 ', '"6.1.- Glucómetros', '\n2. Sustitúyase el numeral 7')
    n.pone('55', k, '7.- ', '"7.- Papel bond', '\n3. Elimínese el literal e)')
    n.quita('55', k, '3. Elimínese el literal e) del numeral 9', 'e) ')
    n.quita('55', k, '4. Elimínese el numeral 12.', '12.- ')
    n.quita('55', k, '5. Elimínese el numeral 17.', '17. ')
    n.pone('55', k, '20. ', '"21.- Toallas', '\nArtículo 55 ', 'despues')
    n.pone('56', k, '23.- ', '"23.- Los prestados por cámaras', '\n2. Al final del numeral 25')
    n.cola('56', k, '25. ', '" y agropecuarias', '\n3. Elimínese', ' ', '.')
    n.quita('56', k, '3. Elimínese el numeral 26.', '26.- ')
    n.pone('56', k, '27.- ', '"28.- Los servicios prestados', '\nArtículo 56 ', 'despues')
    n.pone('57', k, 1, '"Este derecho puede trasladarse', '\nArtículo 57 ')
    n.cambia('59', k, 'Artículo 57 Al final del artículo 59', ' y en los demás documentos pertinentes.', '.')
    # La orden sustituye el «segundo» innumerado, que era el de las asociaciones público-privadas, aunque el texto trate de los combustibles como el primero.
    n.todo_sn(INN.format(63, ', 2'), k, '"Art. (...).- Retención de IVA en las ventas', '\nArtículo 59 ')
    n.pone('76', k, '7. Servicios de televisión', '"7. Servicios de televisión', '\n2. Elimínese los numerales')
    n.quita('76', k, '2. Elimínese los numerales 8 y 9', '8. Servicios de telefonía', 2)
    n.pone('76', k, '14. Armas de fuego', '"14. Armas de fuego', '\nArtículo 60 ')
    n.pone('77', k, '4. ', '"4. Los vehículos motorizados eléctricos e híbridos', '; y,\n2. Agréguese')
    n.final('77', k, '"14. Jugos con contenido', '\nArtículo 61 ')
    orden = '1. En la tabla del Grupo I, elimínese la fila'
    n.quita('82', k, orden, 'Videojuegos')
    n.cambia('82', k, orden, 'Focos incandescentes. Calefones y sistemas de calentamiento de agua, de uso doméstico, que funcionen total o parcialmente mediante la combustión de gas. |', 'Focos incandescentes. |')
    n.quita('82', k, '2. Elimínese el número 2 de la tabla del Grupo II', '2. Vehículos motorizados híbridos', _hasta(n, '82', '2. Vehículos motorizados híbridos', '3. Aviones'))
    n.pone('82', k, 'GRUPO III |', 'GRUPO III |', '\n4. Sustitúyase', cuantos=_hasta(n, '82', 'GRUPO III |', 'GRUPO IV |'))
    n.pone('82', k, 'GRUPO IV |', 'GRUPO IV |', '\nArtículo 62 ', cuantos=_hasta(n, '82', 'GRUPO IV |', 'En el caso de bebidas'))
    n.sin_num('82', INN.format(82, ''), k, '"Art. (...).- El Presidente', '\nArtículo 63 ')
    pagina, t = n.toma(k, '"Art. 90.- Los contratistas', '\nArtículo 64 ')
    n.poner('90', k, pagina, t)
    n.fuera([f'97.{i}' for i in range(10, 16)], k, 'Artículo 64 Deróguese el Título innumerado')
    n.fuera([f'97.{i}' for i in range(16, 27)], k, 'Artículo 65 Deróguese el Título Cuatro A')
    lugar = n.parte(INN.format(97, ''))['ubicacion'].replace('Capítulo IV COMERCIALIZACIÓN DE MINERALES', 'CAPÍTULO V RÉGIMEN SIMPLIFICADO PARA EMPRENDEDORES Y NEGOCIOS POPULARES - RIMPE')
    marcas = [*(f'Art 97.{i}.- ' for i in range(1, 10)), 'TÍTULO II. REFORMAS']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):  # ocupan los números del régimen que se deroga
        n.todo(f'97.{i}', k, a, '\n' + b)
        n.parte(f'97.{i}')['ubicacion'] = lugar


def _2022(n):
    # El tomo del R.O. que trae la Sentencia 10-18-SIN-CC no se puede bajar; la 1790-18-EP/21 (párrs. 25 y 29) dice qué texto perdió vigencia y cuándo.
    n.cambiar('Disposición final Única', S10, 8, ', que tiene la jerarquía de Orgánica,', ',')
    n.quita('102', S44, 'Declarar la inconstitucionalidad por la forma del segundo inciso', 1)
    pagina = n.pag(S110, 'de la reforma al artículo 36 literal d)')  # párr. 327: «queda vigente el texto previo»
    previo = next(x for v in reversed(n.parte('36')['versiones']) for x in v['texto'].split('\n') if x.startswith('En el caso de que los beneficiarios de herencias'))
    n.lineas('36', S110, pagina, 'Se exonera del pago del Impuesto a la Herencia', previo)


def _2023(n):
    k = E234
    n.pone('10', k, 'Para el caso de los administradores de las entidades', '“9.1. Las deducciones', '\nSección II', 'despues')
    k = D645  # el innumerado que sigue al 82 permite al Presidente bajar estas tarifas
    for fila in ('Tabaco de los consumibles', 'Armas de fuego, armas', '3. Aviones', 'Fundas plásticas.'):
        n.pone('82', k, fila, fila)
    k = DL742
    n.todo_sn(INN.format(10, ', 2'), k, '"Artículo (...).- Las personas naturales', '\nArtículo 4 ')
    n.pone('36', k, 'Fracción básica | Exceso hasta | Impuesto sobre fracción', 'Fracción básica | Exceso hasta', '\nb. Añádase', cuantos=_hasta(n, '36', 'Fracción básica | Exceso hasta | Impuesto sobre fracción', 'Los rangos de la tabla'))
    n.quita('56', k, 'Artículo 6 En el artículo 56, elimínese', '11.- ')
    n.cambia('97.1', k, 'Artículo 7 En el artículo 97.1', ' La sujeción al RIMPE no excluye la aplicación del régimen ordinario, respecto de las actividades no comprendidas en el mismo.', '')
    n.fuera(['97.2'], k, 'Artículo 8 Elimínese el artículo 97.2', 'Eliminado')
    n.todo('97.3', k, '"Artículo 97.3.-', '\nArtículo 10 ')
    n.todo('97.4', k, '"Artículo 97.4.-', '\nArtículo 11 ')
    n.quita('97.5', k, 'Artículo 11 En el artículo 97.5', 'Todos los contribuyentes que inicien')
    n.todo('97.6', k, '"Artículo 97.6.-', '\nArtículo 13 ')
    n.todo('97.7', k, '"Artículo 97.7.-', '\nArtículo 14 ')
    n.todo('97.8', k, '"Artículo 97.8.-', '\nArtículo 15 ')
    n.todo('97.9', k, '"Artículo 97.9.-', '\nArtículo 16 ')
    n.todo('97.10', k, '"Artículo 97.10.-', '\nTÍTULO II.')
    n.parte('97.10')['ubicacion'] = n.parte('97.9')['ubicacion']


def _eficiencia(n):
    k = EFI
    n.sin_num('4.1', INN.format('4.1', ''), k, '"Artículo. (...) Residencia fiscal temporal', '\nArtículo 4.-')
    n.pone('9', k, 'Esta exoneración no será aplicable en caso', '"Para fines de aplicación', '\nArtículo 5.-', 'despues')
    marcas = ['"Artículo. (...).- Los sujetos pasivos que sean', '"Artículo. (...).- Exoneración', '"Artículo (...).- Las nuevas inversiones', 'Artículo 6.- En el artículo 10']
    tras = '9'
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        etiqueta = INN.format(9, f', {i}' if i > 1 else '')
        n.sin_num(tras, etiqueta, k, a, '\n' + b)
        tras = etiqueta
    n.pone('10', k, 'La deducción adicional prevista en este numeral no será acumulable', '"9.2.- El contribuyente', '\n"9.3.-', 'despues')
    n.pone('10', k, 'Para acceder a este beneficio, el empleador', '"9.3.- El contribuyente', '\n2. Sustitúyase el numeral 18', 'despues')
    n.pone('10', k, '18.- ', '"18.- Son deducibles', '\n3. Sustitúyase el numeral 19', cuantos=_hasta(n, '10', '18.- ', '19. '))
    n.pone('10', k, '19. ', '"19.- Los costos', '\nArtículo 7.-', cuantos=_hasta(n, '10', '19. ', '20. '))
    n.pone(INN.format(10, ', 2'), k, 'c) ', '"c) Para las personas', '\nArtículo 8.-')
    n.pone('13', k, '9.- ', '"10.- Los pagos que efectúen', '\nArtículo 9.-', 'despues', _hasta(n, '13', '9.- '))
    n.fuera([INN.format(15, ', 5')], k, 'Artículo 9.- Elimínese el artículo innumerado', 'Eliminado')
    n.sin_num('37', INN.format(37, ', 4'), k, '"Artículo. (...) Estabilidad Tributaria', '\nArtículo 16.-')
    n.todo('37.1', k, '"Artículo 37.1.- Reducción', '\nArtículo 17.-')
    n.final('45', k, '"Las sociedades consideradas como Grandes', '\nArtículo 18.-')
    lugar = re.sub(r'Cap[íi]tulo [^·]*$', 'Capítulo XII DE LA COMPAÑÍA FORÁNEA CONTROLADA', n.parte('51')['ubicacion'])
    marcas = ['Artículo 51.1.-', 'Artículo 51.2.-', 'Artículo 51.3.-', 'Artículo 51.4.-', 'Artículo 51.5.-', 'Artículo 51.6.-', 'Artículo 51.7.-', 'Artículo 19.- Agréguese']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.nuevo(f'51.{i - 1}' if i > 1 else '51', f'51.{i}', k, a, '\n' + b, lugar)
    n.pone('55', k, 'd) ', '"e) Los sujetos pasivos calificados', '\nArtículo 20.-', 'despues')
    n.pone('56', k, '28.- ', '"En los casos en que el servicio de alojamiento', '\nArtículo 21.-', 'despues')
    n.quita('57', k, 'SEGUNDA.- Se deroga el último inciso', -1)
    n.sin_num('72', INN.format(72, ', 5'), k, '"Artículo (...).- Devolución del IVA pagado', '\n"Artículo. (...) IVA pagado')
    n.sin_num(INN.format(72, ', 5'), INN.format(72, ', 6'), k, '"Artículo. (...) IVA pagado en servicios', '\nArtículo 22.-')
    n.sin_num(INN.format(97, ''), INN.format(97, ', 2'), k, '"Artículo (...).- Retención en la producción', '\nArtículo 23.-')
    n.pone('97.6', k, '15.000,01 | 20.000,00', 'EMPRENDEDORES HASTA VEINTE MIL', '\nArtículo 24.-', 'despues')
    n.pone('97.10', k, 2, '"El valor de dichas retenciones', '\nArtículo 25.-')
    n.pone('103', k, 2, '"Sobre operaciones de más de quinientos', '\nArtículo 26.-', cuantos=2)
    n.sin_num('103', INN.format(103, ''), k, '"Artículo. (...).- Sanción por no entrega', '\nArtículo 27.-')
    n.todo_sn(INN.format(105, ''), k, '"Artículo. (...).- Sanción por ocultamiento', '\nArtículo 28.-')
    n.todo('106', k, '"Artículo. 106.- Sanciones', '\nTITULO II')


def _2024(n):
    k = E475
    n.pone('10', k, 'La depreciación y amortización que correspondan', '“La depreciación y amortización', '\nb. A continuación')
    n.pone('10', k, '26.- ', '“27.- Se podrá deducir', '\n2. Sustitúyase', 'despues')
    n.pone(INN.format(10, ', 2'), k, -3, '“Los gastos personales referidos', '\n3. En el artículo 55')
    n.pone('55', k, '14. ', '“14. Vehículos eléctricos', '\nb. Sustitúyase')
    n.pone('55', k, '19. ', '“19. Equipos y accesorios', '\n4. En el numeral 4')
    n.cola('77', k, '4. ', ('4. En el numeral 4 del artículo 77', 'Se entenderá por vehículos eléctricos'), '\n5. Sustitúyase')
    n.pone('97.3', k, -1, '“Por ingresos brutos', '\nSEGUNDA')
    pagina, t = n.toma(RIES, '“restauración, reparación así como')
    n.lineas('10', RIES, pagina, '26.- ', _una(n.linea('10', '26.- '), 'restauración y reparación ambiental debidamente calificados por la Autoridad Ambiental Nacional o a quien ésta designe,', t.rstrip('.') + ','))
    k = E516
    n.sin_num('55', INN.format(55, ''), k, '“Art. - (...).- La tarifa', '\n2. Sustitúyase')
    n.todo('65', k, '“Art. 65.- La tarifa', '\nSEGUNDA')
    # La Ley dice 13 % y deja al Presidente subirla hasta el 15 %; los decretos no cambian su texto.
    n.anotar('65', IVA, 38, 'El Presidente de la República fijó la tarifa general del IVA en el 15 % desde el 1 de abril de 2024 (Decreto Ejecutivo 198, Suplemento del R.O. 520 del 18 de marzo de 2024) y la mantuvo para el año 2025 (Decreto Ejecutivo 470).')
    k = E525
    n.pone('9', k, 'Esta exoneración no será aplicable en caso', '“Esta exoneración no será', '\nArtículo 12.')
    n.nuevo('39.2', '39.3', k, '“Art. 39.3.-', '\nArtículo 13.')
    n.sin_num('65', INN.format(65, ''), k, '“Art. (...). – Previo dictamen', '\nArtículo 14.')
    n.sin_num('66', INN.format(66, ', 2'), k, '“Art. (...). - Respecto del IVA', '\n“Art. (...). - Las personas')
    n.sin_num(INN.format(66, ', 2'), INN.format(66, ', 3'), k, '“Art. (...). - Las personas naturales', '\nArtículo 15.')
    frase = 'realizados en establecimientos autorizados por la administración tributaria y conforme a los requisitos que se establezcan en el reglamento a esta ley'
    for num, orden in (('74', 'Artículo 15. En el primer inciso del artículo 74'), (INN.format(74, ', 2'), 'Artículo 16. En el primer inciso del artículo innumerado')):
        n.en(num, k, orden, 0, 'uso o consumo personal', 'uso o consumo personal ' + frase)
    n.todo_sn(INN.format(97, ''), k, '“Art. (...).- Retención en la producción', '\nCAPÍTULO III')
    n.fuera([INN.format(97, ', 2')], k, 'Artículo 17. En el capítulo IV', 'Sustituido, junto con el anterior,')
    n.parte(INN.format(97, ', 2'))['epigrafe'] = 'Sustituido'


def _una(texto, viejo, nuevo):
    if texto.count(viejo) != 1:
        raise ValueError(f'«{viejo[:60]}» aparece {texto.count(viejo)} veces')
    return texto.replace(viejo, nuevo)


def _pronosticos(n):
    """El impuesto a los pronósticos deportivos iba a regir desde el 1 de enero de 2024; el artículo 31 de la Ley de Eficiencia Económica (página 40) lo pasó al 1 de julio de 2024."""
    n.dia = '2024-07-01'
    k = DL742
    lugar = re.sub(r'Cap[íi]tulo [^·]*$', 'Capítulo VII-A IMPUESTO A LA RENTA ÚNICO A LOS OPERADORES DE PRONÓSTICOS DEPORTIVOS', n.parte('35')['ubicacion'])
    marcas = [*(f'Artículo 35.{i}.-' for i in range(1, 9)), 'Artículo 5 En el artículo 36']
    for i, (a, b) in enumerate(zip(marcas, marcas[1:]), 1):
        n.nuevo(f'35.{i - 1}' if i > 1 else '35', f'35.{i}', k, a, '\n' + b, lugar)
    n.pone('36', k, 'c) Los organizadores de loterías', '"En el caso de operadoras de pronóstico', '\nArtículo 6 ', 'despues')
    k = EFI
    n.quita('35.4', k, 'Artículo 10.- Elimínese el segundo inciso', 1)
    n.todo('35.5', k, '"Artículo. 35.5.-', '\nArtículo 12.-')
    n.fuera(['35.6'], k, 'Artículo 12.- Elimínese el artículo 35.6', 'Eliminado')
    n.todo('35.8', k, '"Art. 35.8.- Declaración', '\nArtículo 14.-')
    n.nuevo('35.8', '35.9', k, '"Artículo. 35.9.-', '\nArtículo 15.-', lugar)
    for num in ('35.4', '35.5', '35.6', '35.8'):  # lo que se cambió en diciembre de 2023 nunca llegó a regir
        del n.parte(num)['versiones'][0]
    n.dia = None


def _2025(n):
    k = E699
    n.pone('9', k, '14.- ', ('SEXTA.- Efectúese la siguiente reforma', '14.- Los generados'), '\nSÉPTIMA')
    _sin_fomento(n)
    k = SOLN
    n.sin_num(INN.format(10, ', 2'), INN.format(10, ', 3'), k, '“Art. (…).- Los contribuyentes que realicen donaciones', '\nSEGUNDA.- Refórmese')
    letra_j = n.linea('10', 'j. ')
    n.quita('10', k, 'Deróguese el literal j) del numeral 19', 'j. ')
    n.cambia(INN.format(65, ''), E80, 'SEGUNDA.- En el primer inciso del artículo innumerado', ', sin superar en cada año 12 días en total', '')
    k = TRAN
    n.cambia('9', k, 'a) En el inciso segundo del numeral 15', ' -en los mismos porcentajes establecidos para el caso de distribución de dividendos y utilidades, conforme lo dispuesto en el Reglamento para la aplicación de esta Ley-', '')
    n.dia = '2025-09-01'  # Disposición Final Primera, página 60: desde el primer día del mes siguiente
    n.todo('39.2', k, '“Artículo 39.2.-', '\nc) Agréguese')
    n.nuevo('39.2', '39.2.1', k, '“Artículo 39.2.1.-', '\nQuinta.-')
    n.dia = None
    k = S52  # la Ley de Solidaridad Nacional cae entera, con efecto retroactivo
    n.deroga(INN.format(10, ', 3'), k, 50, 'Art. (...).- Sin vigencia: la Sentencia 51-25-IN/25 declaró inconstitucional, por la forma y con efecto retroactivo a la fecha de su publicación, toda la Ley Orgánica de Solidaridad Nacional, que había agregado este artículo.')
    n.lineas('10', k, 50, 'i. Entidades sin fines de lucro', letra_j, 'despues')
    k = E151
    n.todo_sn(INN.format(10, ', 3'), k, '"Art. (...).- Los contribuyentes que realicen donaciones', '\nDISPOSICIONES GENERALES')
    n.quita('10', k, 'Deróguese el literal “j.” del numeral 19', 'j. ')


def _sin_fomento(n):
    """Fin de la Ley de Fomento Ambiental: inconstitucional por la Sentencia 58-11-IN/22 (6-EC, página 60), con plazo hasta el 31/12/2023, que el auto 58-11-IN/23 (283-EC, página 7)
    amplió al 31/12/2024. El 19/12/2024 la Corte negó otra ampliación (auto 58-11-IN/24, publicado en su página). Solo caen las normas que el anexo del auto de 2023 (páginas 9 y 10)
    da por vigentes, es decir, que ninguna ley posterior sustituyó."""
    n.dia, k = '2025-01-01', V58
    motivo = 'Art. (...).- Sin vigencia desde el 1 de enero de 2025: lo había agregado la Ley de Fomento Ambiental y Optimización de los Ingresos del Estado, que la Sentencia 58-11-IN/22 declaró inconstitucional. La Corte Constitucional mantuvo sus efectos hasta el 31 de diciembre de 2023 y luego, con el auto 58-11-IN/23, hasta el 31 de diciembre de 2024. La edición de la ley que publicó el SRI en abril de 2026 todavía lo incluye con una nota: antes de aplicarlo o de descartarlo, confirme con el SRI.'
    for etiqueta in (INN.format(75, ''), *(INN.format(89, f', {i}') for i in range(13, 23))):
        n.deroga(etiqueta, k, 9, motivo)
    n.deroga('Disposición transitoria Primera (agregada en 2011)', k, 9, motivo.replace('Art. (...)', 'PRIMERA'))
    previo = next(v['texto'] for v in reversed(n.parte('118')['versiones']) if v['fuente']['ro'] != AMB)
    n.poner('118', k, 9, previo)
    n.dia = None


def _2026(n):
    k = E256
    n.sin_num(INN.format(10, ', 3'), INN.format(10, ', 4'), k, '“Art. (...). - Rebaja del impuesto', '\nArtículo 4.-')
    pagina, t = n.toma(k, '“DÉCIMA. - La rebaja', '\nDISPOSICIONES GENERALES')
    n._nueva('', 'Disposición transitoria Décima', t, k, pagina, n.parte('Disposición transitoria Novena')['ubicacion'], 'Disposición transitoria Novena')
    k = REF
    n.cola('55', k, '11.', '“lo que será desarrollado', '\nDos. -', ' ', ';')
    n.todo_sn(INN.format(105, ''), k, '“Art. (...). - Sanción por falta', '\nDISPOSICIÓN FINAL')


def _avisos(n):
    """Lo que aclara la ley sin cambiar sus palabras."""
    n.anotar(INN.format('4.1', ''), EFI, 12, 'En el Registro Oficial una cifra de «USD 2.500» está borrosa; así la leen también las ediciones que publicó el SRI en 2025 y 2026.')
    n.anotar('8', CN26, 34, 'Precedente obligatorio de la Corte Nacional: si la Administración Tributaria halla valores en las cuentas bancarias que a su criterio debían declararse, debe probar en juicio que son ingresos o incremento patrimonial (numerales 1 y 10 de este artículo) y que están gravados.')
    n.anotar('11', E525, 31, 'Excepción temporal: los inscritos en el Registro de Turismo que sean micro y pequeñas empresas o personas naturales pueden amortizar las pérdidas de 2022 y 2023 en uno o varios períodos, dentro de los cinco ejercicios siguientes (Disposición Transitoria Tercera de esa Ley).')
    n.anotar('17', E525, 33, 'Norma interpretativa del primer inciso: a los miembros de las Fuerzas Armadas y de la Policía Nacional se les deduce la totalidad de los aportes que fijan las leyes de su seguridad social.')
    n.anotar('56', DES, 118, 'Norma interpretativa del numeral 12: los servicios bursátiles comprenden los de las bolsas y casas de valores y los de administración de fondos de inversión y fondos colectivos que prestan las administradoras de fondos autorizadas.')
    n.anotar('76', CN23, 8, 'Precedente obligatorio de la Corte Nacional: la base imponible del ICE de los bienes importados es la que fija este artículo; no cabe ponderar precios de comercialización de un tercero.')
    n.anotar(INN.format(63, ', 2'), DES, 54, 'La orden sustituye el «segundo artículo innumerado» después del 63, que era el de la retención en asociaciones público-privadas; por el tema, también se ha entendido que reemplazó al primero, el del IVA presuntivo.')
    duda = 'Este texto viene de la Ley de Fomento Ambiental, declarada inconstitucional (Sentencia 58-11-IN/22) y con efectos solo hasta el 31 de diciembre de 2024. El anexo del auto 58-11-IN/23 lo da por {}, pero no se halló la publicación que lo cambie: su vigencia desde 2025 es dudosa.'
    n.anotar(INN.format(66, ''), V58, 9, duda.format('sustituido'))
    n.anotar('73', V58, 9, duda.format('derogado'))

    # --- tarifas y listas que otras publicaciones fijan por facultad de la ley ---
    n.anotar('41', D10B, 3, 'Antecedente: entre el 14 de junio de 2013 y el 31 de diciembre de 2019, mientras este artículo tuvo la letra n) con el anticipo del 3 % para el sector financiero, el Decreto Ejecutivo 10 lo redujo al 2 % para bancos grandes y medianos, sociedades financieras grandes y medianas y emisoras de tarjetas, y al 1 % para bancos y sociedades financieras pequeños.')
    n.anotar('55', HUAQ, 4, 'Antecedente: la Ley 2006-34 dio tarifa cero de IVA a las importaciones de la Zona de Tratamiento Especial de Huaquillas, sin cambiar las palabras de este artículo. El Tribunal Constitucional la declaró inconstitucional en su totalidad (Resolución 0003-06-TC, Suplemento del R.O. 288 del 9 de junio de 2006, que no está en el archivo oficial en línea).')
    n.anotar('55', D1138, 7, 'Antecedente: primera lista de otros bienes agropecuarios con tarifa cero, por los numerales 4 y 5. La derogó el Decreto Ejecutivo 1232.')
    n.anotar('55', D1171, 6, 'Antecedente: segunda lista de bienes agropecuarios con tarifa cero. También la derogó el Decreto Ejecutivo 1232.')
    n.anotar('55', D427, 4, 'Cambió el Anexo 2 del Decreto Ejecutivo 1232: quitó el ítem 517 (polietileno y polipropileno) y puso los ítems 538, 539 y 540.')
    n.anotar('55', D1232, 6, 'Además de lo que nombran los numerales 4 y 5, tienen tarifa cero de IVA los bienes agropecuarios de los anexos 1 y 2 de este decreto; revise sus reformas.')
    aviso = '{} que se leen en este artículo son los que fijó la ley; el SRI los actualiza cada año por resolución y hay que usar los actualizados. '.format
    tramos = lambda filas: '; '.join(f'de {a} a {b}, {f"{base} más el " if base else ""}{p} % del exceso' if b else f'desde {a}, {base} más el {p} % del exceso' for a, b, base, p in filas)
    n.anotar('36', SRI26, 13, aviso('Los valores de las tablas') + 'Los de 2026 están en la Resolución NAC-DGERCGC25-00000043, en dólares. Personas naturales y sucesiones indivisas (página 13): hasta 12.208, 0 %; ' + tramos(PERSONAS_2026)
             + '. Herencias, legados y donaciones (página 14): hasta 78.527, 0 %; ' + tramos(HERENCIAS_2026) + '.')
    n.anotar('76', SRI26, 10, aviso('Los 4,33 dólares por litro') + 'Para 2026, el valor de 4,33 dólares por litro del precio de venta del fabricante y ex aduana de las bebidas alcohólicas, incluida la cerveza, es de 4,72 dólares (Resolución NAC-DGERCGC25-00000042, páginas 10 y 11).')
    n.anotar('82', SRI26, 4, aviso('Los valores de las tarifas específicas') + 'Tarifas específicas de 2026 (Resolución NAC-DGERCGC25-00000040): cigarrillos, 0,16 dólares por unidad; alcohol y bebidas alcohólicas, 10,41 por litro de alcohol puro; cerveza artesanal, 1,56 por litro de alcohol puro; cerveza industrial, 13,62 por litro de alcohol puro; bebidas no alcohólicas y gaseosas con más de 25 gramos de azúcar por litro, excepto energizantes, 0,18 por cada 100 gramos de azúcar añadida; fundas plásticas, 0,08 por funda.')


# Resolución NAC-DGERCGC25-00000043, leída a la vista: (fracción básica, exceso hasta, impuesto de la fracción básica, % del excedente)
PERSONAS_2026 = [('12.208', '15.549', '', 5), ('15.549', '20.188', '167', 10), ('20.188', '26.700', '631', 12), ('26.700', '35.136', '1.412', 15), ('35.136', '46.575', '2.678', 20),
                 ('46.575', '62.005', '4.965', 25), ('62.005', '82.679', '8.823', 30), ('82.679', '109.956', '15.025', 35), ('109.956', '', '24.572', 37)]
HERENCIAS_2026 = [('78.527', '157.053', '', 5), ('157.053', '314.108', '3.926', 10), ('314.108', '471.193', '19.632', 15), ('471.193', '628.268', '43.195', 20),
                  ('628.268', '785.321', '74.609', 25), ('785.321', '942.353', '113.873', 30), ('942.353', '', '160.982', 35)]


ETAPAS = (_antes_de_2008, _equidad, _equidad_iva_ice, _2008, _2009, _hidrocarburos, _2010, _2011, _2013, _2014, _incentivos, _2015, _2016, _2017, _2018, _2020, _2021, _2022, _2023,
          _eficiencia, _2024, _pronosticos, _2025, _2026, _avisos)


def lrti():
    n = Renta()
    for etapa in ETAPAS:
        etapa(n)
    return n
