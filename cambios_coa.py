"""Código Orgánico Administrativo (Segundo Suplemento del R.O. 31, 07/07/2017), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`. Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-CLAVE-coa.txt`.
"""
import re

import consolidar as c
from cambios_coescop import CORTE, Codigo, parrafos, pasaje
from cambios_coescop import transcrito as _transcrito

NOMBRE = 'Código Orgánico Administrativo'
O = '31-2S'  # rige desde el 7 de julio de 2018 (consolidar.RIGE)
S19, D21, B22, H23, P24, S25, F25, S26 = 'ro2019-111-S', 'ro2021-587-3S', 'ro2022-623-S', 'ro2023-268-4S', 'ro2024-699-5S', 'ro2025-512-EC', 'ro2025-142-6S', 'ro2026-149-EC'
c.DOCS.update({
    S19: ('2019-12-31', 'Ley de Simplificación y Progresividad Tributaria, Suplemento del R.O. 111', CORTE + 'icm8iLCJ1dWlkIjoiM2I1YWQ3ZTAtNWVjMC00OWViLTkxZWYtNWU2NTdkZGZiNWI1LnBkZiJ9'),
    D21: ('2021-11-29', 'Ley para el Desarrollo Económico y Sostenibilidad Fiscal, Tercer Suplemento del R.O. 587', CORTE + 'icm8iLCJ1dWlkIjoiM2E4YTNiNTktNzQ0My00ZmU0LWFlMmMtOWZjNjljODI1MDhkLnBkZiJ9'),
    B22: ('2022-01-21', 'Ley reformatoria del Código de la Economía Social de los Conocimientos, Suplemento del R.O. 623', CORTE + 'icm8iLCJ1dWlkIjoiYWI4MThlMDgtNzYwMC00Y2E0LTliZWQtZmFlNDJlZTM0NWVmLnBkZiJ9'),
    H23: ('2023-03-14', 'Ley reformatoria de la Ley de Movilidad Humana, Cuarto Suplemento del R.O. 268', CORTE + 'icm8iLCJ1dWlkIjoiN2JmMDVhZDYtYjEyMS00ZjYxLTg2NzktY2ViMGRlOWYxNTRhLnBkZiJ9'),
    P24: ('2024-12-09', 'Ley para el Alivio Financiero, Quinto Suplemento del R.O. 699', CORTE + 'icm8iLCJ1dWlkIjoiZDYwMDc2NDUtYzFhYS00OTc2LTk5ODctOGQ1YzE4OTQ4ZjgwLnBkZiJ9'),
    S25: ('2025-02-25', 'Sentencia 29-21-IN/24, Edición Constitucional del R.O. 512', CORTE + 'icm8iLCJ1dWlkIjoiMDhlNTc0MWYtZGQxNi00NzkzLWFhM2EtMTliZmUxZjZiNDI4LnBkZiJ9'),
    F25: ('2025-10-13', 'Ley reformatoria del Código Monetario y Financiero, Sexto Suplemento del R.O. 142', CORTE + 'icm8iLCJ1dWlkIjoiZjU4MDExMGMtZjJmNC00ZTQzLWEyM2QtMTA5OGExNjkwOWZlLnBkZiJ9'),
    S26: ('2026-01-13', 'Sentencia 40-21-IN/25, Edición Constitucional del R.O. 149', CORTE + 'icm8iLCJ1dWlkIjoiZWUzY2EwY2UtYjM2Ny00Mzk2LTg4MDktOTQ0ZmZkMTNlNWM3LnBkZiJ9'),
})


def transcrito(*a):
    return _transcrito(*a, sufijo='-coa')


def coa():
    n = Codigo('COA', NOMBRE, O, parrafos(O, 3, 50), r'Dad[oa] y suscrit[oa]', {(49, 'DISPOSICIONES GENERALES')})
    # 2019 a 2024
    n.completo('275', S19, pasaje(S19, 'Art. 275.-', 'Artículo 51.- Sustitúyase', 22, 24))
    n.completo('281', S19, pasaje(S19, 'Art. 281.-', 'Sección 7ma', 22, 24))
    pagina, t = transcrito(D21, '…con excepción de lo previsto')
    n.cambiar('Disposición general Tercera', D21, pagina, ', ' + t.strip('…'), '.')
    pagina, t = transcrito(B22, 'SEXTA.-')
    n.tras('Disposición general Quinta', 'Disposición general Sexta', t, B22, pagina)
    n.linea('207', '245-2S', 0, _con_titulo(n, '207', pasaje('245-2S', 'Los reclamos o pedidos dirigidos', 'DISPOSICIONES DEROGATORIAS', 31, 32, medio=None, tope=75, salto=1.6)))
    pagina, t = pasaje(H23, 'salvo los procedimientos regulados', 'DISPOSICIÓN DEROGATORIA', 19, 20, medio=None, tope=75, salto=1.6)
    inciso = n.texto('137').split('\n')[1]
    if inciso.count('procedimiento administrativo') != 1:
        raise ValueError('COA 137: la frase no aparece una sola vez en el segundo inciso')
    n.lineas('137', H23, pagina, 1, inciso.replace('procedimiento administrativo', 'procedimiento administrativo ' + t.rstrip('.')))
    n.linea('251', '496-2S', -1, transcrito('496-2S', 'De existir bienes'), 'despues')
    n.completo('277', '525-S', transcrito('525-S', 'Art. 277.-', 'Artículo 33.'))
    n.completo('296', '525-S', transcrito('525-S', 'Art. 296.-', 'Artículo 34.'))
    n.completo('302', '525-S', transcrito('525-S', 'Art. 302.-', 'CAPÍTULO XI'))
    pagina, t = pasaje(P24, 'Séptima.- El Banco del Instituto', 'SEGUNDA.- En el Código', 20, 22, medio=None, tope=75, salto=2.1)
    n.tras('Disposición general Sexta', 'Disposición general Séptima', t, P24, pagina)
    # Artículo 45: la Ley de Integridad Pública agregó un inciso que la Corte anuló con toda la ley
    antes = n.texto('45')
    n.linea('45', '68-3S', -1, pasaje('68-3S', 'En caso de que el origen de la creación', 'Novena.- En la Ley', 140, 140, medio=None, tope=75, salto=2.5), 'despues')
    n.poner('45', '96-EC', 179, antes, True)
    n.anotar('45', S25, 13, 'La Corte Constitucional condicionó el último inciso de este artículo: la frase «cualquiera sea su origen» es constitucional siempre que, si la entidad fue creada por la Constitución o por una ley, el Presidente solo modifique su organización interna; no puede suprimirla.')
    # 2025 y 2026
    n.linea('274', F25, -1, transcrito(F25, 'Las facilidades de pago no podrán', 'Dos.-'))
    n.linea('275', F25, -1, transcrito(F25, 'Se requerirá garante', 'Tres.-'), 'despues')
    n.completo('276', F25, transcrito(F25, 'Artículo 276.-', 'Cuatro.-'))
    n.linea('278', F25, -1, transcrito(F25, 'Al concederse facilidades', 'TERCERA.-'))
    n.linea('281', S26, 'La o el coactivado puede hacer que cesen', pasaje(S26, 'La o el coactivado puede hacer que cesen', '4. Notifíquese', 32, 32, medio=None, tope=75, salto=1.6))
    return n


def _con_titulo(n, num, hallado):
    """El inciso primero sustituido conserva el número y el nombre del artículo."""
    cabeza = re.match(rf'Artículo {num}\.- [^.]+\. ', n.texto(num))
    return hallado[0], cabeza[0] + hallado[1]
