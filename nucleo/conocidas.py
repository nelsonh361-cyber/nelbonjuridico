"""Leyes que el programa reconoce por su nombre oficial.

Cada una: sigla, nombre, otros nombres cortos y patrón sobre texto normalizado
(minúsculas, sin tildes, espacios simples). Los reglamentos van antes que sus leyes
para que "Reglamento a la Ley X" no se confunda con "Ley X".
"""
import re

_SNCP = r'ley organica (?:del )?sistema nacional (?:de )?contratacion publica'
_REG = r'reglamento (?:general )?(?:sustitutivo )?(?:de aplicacion )?(?:(?:de|a|al|para (?:la )?aplicacion(?: de)?|del) )?(?:la )?'

LEYES = [
    ('RGLOSNCP', 'Reglamento General de la Ley Orgánica del Sistema Nacional de Contratación Pública', ['RLOSNCP'], _REG + _SNCP),
    ('RGLOCGE', 'Reglamento de la Ley Orgánica de la Contraloría General del Estado', [], _REG + r'ley organica de la contraloria general(?: del estado)?'),
    ('RALRTI', 'Reglamento para la Aplicación de la Ley de Régimen Tributario Interno', ['RLRTI'], _REG + r'ley (?:organica )?de regimen tributario interno'),
    ('RGCOPLAFIP', 'Reglamento General del Código Orgánico de Planificación y Finanzas Públicas', ['RGCOPYFP', 'RCOPLAFIP'], _REG + r'codigo organico de planificacion y finanzas publicas'),
    ('RGLOSEP', 'Reglamento General a la Ley Orgánica del Servicio Público', ['RLOSEP'], _REG + r'ley organica del? servicio publico(?! de)'),
    ('RGBIENES', 'Reglamento General Sustitutivo para la Administración, Utilización, Manejo y Control de los Bienes e Inventarios del Sector Público', ['BIENES'],
     r'reglamento (?:general )?(?:sustitutivo )?(?:para la |de )?administracion,?(?: utilizacion, manejo)? y control de (?:los )?bienes(?: e inventarios)? del sector publico'),
    ('CARRERA PN', 'Reglamento de Carrera Profesional de la Policía Nacional', ['CARRERA'], r'reglamento de carrera profesional (?:de la policia nacional|para las? (?:y los )?servidor\w+)'),
    ('LOSNCP', 'Ley Orgánica del Sistema Nacional de Contratación Pública', [], _SNCP),
    ('LOCGE', 'Ley Orgánica de la Contraloría General del Estado', [], r'ley organica de la contraloria general del estado'),
    ('LRTI', 'Ley de Régimen Tributario Interno', ['LORTI'], r'ley (?:organica )?de regimen tributario interno'),
    ('COPLAFIP', 'Código Orgánico de Planificación y Finanzas Públicas', ['COPYFP', 'COPFP'], r'codigo organico de planificacion y finanzas publicas'),
    ('LOSEP', 'Ley Orgánica del Servicio Público', [], r'ley organica del? servicio publico(?! de)'),
    ('COESCOP', 'Código Orgánico de las Entidades de Seguridad Ciudadana y Orden Público', [], r'codigo organico de (?:las )?entidades de seguridad ciudadana y orden publico'),
    ('COOTAD', 'Código Orgánico de Organización Territorial, Autonomía y Descentralización', [], r'codigo organico de organizacion territorial,? (?:autonomia y descentralizacion|cootad\b)'),
    ('LOTTTSV', 'Ley Orgánica de Transporte Terrestre, Tránsito y Seguridad Vial', ['LOTTSV', 'TRANSITO'], r'(?<!reglamento a la )(?<!reglamento general a la )ley organica de(?:l)? transporte terrestre,? transito y seguridad vial'),
    ('COIP', 'Código Orgánico Integral Penal', [], r'codigo organico integral penal'),
    ('COGEP', 'Código Orgánico General de Procesos', [], r'codigo organico general de procesos'),
    ('COA', 'Código Orgánico Administrativo', [], r'codigo organico administrativo'),
    ('CNA', 'Código de la Niñez y Adolescencia', [], r'codigo (?:organico )?de la ninez y (?:la )?adolescencia'),
    ('CT', 'Código del Trabajo', ['TRABAJO'], r'codigo (?:del|de) trabajo'),
    ('CTRIB', 'Código Tributario', ['CTRIBUTARIO'], r'codigo (?:organico )?tributario'),
    ('CC', 'Código Civil', ['CIVIL'], r'codigo civil'),
    ('ERJAFE', 'Estatuto del Régimen Jurídico y Administrativo de la Función Ejecutiva', [], r'estatuto (?:del? )?regimen juridico (?:y )?administrativo (?:de la )?funcion ejecutiva'),
    ('NCI', 'Normas de Control Interno para las Entidades del Sector Público', [], r'normas de control interno(?! de la| del banco)|normas de control del sector publico y juridicas de derecho privado'),
    ('CRE', 'Constitución de la República del Ecuador', ['CONSTITUCION'], r'constitucion (?:politica )?de la republica(?: del ecuador)?'),
    ('DE 308', 'Decreto Ejecutivo 308, Reglamento de Regulación de Precios de Derivados de Hidrocarburos', ['DE308', 'D308'], r'reglamento (?:codificado |sustitutivo |general )?(?:para la |de )?(?:regulacion )?de (?:los )?precios de (?:los )?derivados de (?:los )?hidrocarburos|decreto ejecutivo (?:no\.?|nro\.?|n[o°º]\.?)? ?308\b'),
    ('SERCOP-2026-0006', 'Resolución R.E-SERCOP-2026-0006, régimen de transición del Reglamento General de la LOSNCP', [], r'r\.? ?e\.? ?-? ?sercop ?- ?2026 ?- ?0*6\b'),
    ('SERCOP-2026-0001', 'Resolución R.E-SERCOP-2026-0001, metodología para la potestad sancionadora del SERCOP', [], r'r\.? ?e\.? ?-? ?sercop ?- ?2026 ?- ?0*1\b'),
]
PATRON = {s: re.compile(p) for s, _, _, p in LEYES}
NOMBRE = {s: n for s, n, _, _ in LEYES}
ALIAS = {a.replace(' ', ''): s for s, _, otros, _ in LEYES for a in [s, *otros]}


def menciones(texto):
    """[(inicio, fin, sigla)] en texto ya normalizado, sin cruces: gana el nombre más largo."""
    halladas = sorted(((m.start(), -m.end(), i, s) for i, (s, p) in enumerate(PATRON.items()) for m in p.finditer(texto)))
    res, fin = [], 0
    for ini, menos_fin, _, sigla in halladas:
        if ini >= fin:
            fin = -menos_fin
            res.append((ini, fin, sigla))
    return res
