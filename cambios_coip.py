"""Código Orgánico Integral Penal (Suplemento del R.O. 180, 10/02/2014), con todas sus versiones por fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
"""
import re

import consolidar as c
from cambios_coescop import Codigo, _entre, parrafos

NOMBRE = 'Código Orgánico Integral Penal'
CORTE = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/eyJjYXJwZXRhIjo'
O = 'ro2014-180-S'
COGEP, CN146, L15, DROGAS, MUJER, ESTADIOS = 'ro2015-506-S', 'ro2014-246-S', 'ro2015-598-3S', 'ro2015-615-S', 'ro2018-175-S', 'ro2019-478-S'
DEFENSOR, L19, CN653, MOVIL, DOMINIO, S34 = 'ro2019-481-S', 'ro2019-107-S', 'ro2020-355-4S', 'ro2021-386-3S', 'ro2021-452-5S', 'ro2021-194-EC'
TRANS21, COMERCIO, DIGITAL, S8, S11, S53 = 'ro2021-512-5S', 'ro2021-525-5S', 'ro2021-526-4S', 'ro2021-222-EC', 'ro2022-261-EC', 'ro2022-267-EC'
S13, S77, FUERZA, JUVEN, CN541, S17 = 'ro2022-268-EC', 'ro2022-20-EC', 'ro2022-131-3S', 'ro2023-222-S', 'ro2023-261-2S', 'ro2023-191-EC'
L23, CN69, S61, S67, S6719, FEMI = 'ro2023-279-S', 'ro2023-359-4S', 'ro2024-319-EC', 'ro2024-341-EC', 'ro2024-374-EC', 'ro2024-588-3S'
CONS24, LAVADO, CN44, CJ474, CN317, S106 = 'ro2024-599-S', 'ro2024-610-4S', 'ro2024-646-S', 'ro2024-672', 'ro2024-689-2S', 'ro2024-467-EC'
S511, S94, S49, TRANS25, SOLID, CN13 = 'ro2025-511-EC', 'ro2025-8-EC', 'ro2025-15-EC', 'ro2025-38-5S', 'ro2025-56-6S', 'ro2025-85-4S'
S129, MOVIL25, PENIT, S28, UNIF, EXTRAD = 'ro2025-78-EC', 'ro2025-151-7S', 'ro2026-275-4S', 'ro2026-257-EC', 'ro2026-316-5S', 'ro2026-343-5S'
S47, TRANS26, S33, TRATA, MAFIAS, CONSULTA = 'ro2026-300-EC', 'ro2026-380-7S', 'ro2026-314-EC', 'ro2026-405-6S', 'ro2026-407-8S', 'ro2018-181-S'
CORRUP, AHORRO, INTEG, S52, COMF = '392-2S', '496-2S', '68-3S', '96-EC', '332-2S'
TIERRAS, UAFE, S7, S005, S14, S5 = 'ro2016-711-S', 'ro2016-802-2S', 'ro2019-21-EC', 'ro2017-7-EC', 'ro2019-90-EC', 'ro2019-6-EC'
S12, S1419, CN14, SALUD, DL700, CIBER = 'ro2019-26-EC', 'ro2020-95-EC', 'ro2021-604-3S', 'ro2024-471-S', 'ro2024-700-5S', 'ro2026-290-5S'
RECLU = 'ro2026-382-7S'
REACTIVA, S025 = '150-2S', 'ro2017-2-EC'
CN4, S2220, S3822, S5021 = 'ro2022-44-2S', 'ro2025-518-EC', 'ro2025-127-EC', 'ro2022-141-EC'
MIOS = {
    S5021: ('2022-12-15', 'Sentencia 50-21-CN/22, Edición Constitucional del R.O. 141', CORTE + 'icm8iLCJ1dWlkIjoiMTMyYmE3OTAtYmM1NS00Yzg5LWJhYTItNzE4YjNhYzlhMWU5LnBkZiJ9'),
    CN4: ('2022-04-18', 'Resolución 04-2022 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 44', CORTE + 'icm8iLCJ1dWlkIjoiNDVmMWM0MjUtZDc2Mi00MzQzLWJiNDEtNzJkODljZmViNzYyLnBkZiJ9'),
    S2220: ('2025-02-28', 'Sentencia 22-20-CN/24, Edición Constitucional del R.O. 518', CORTE + 'icm8iLCJ1dWlkIjoiMWE2Y2JlNmEtYTY4Zi00ZDRmLWIxZjQtNTg5YWYyNTFlYjQ1LnBkZiJ9'),
    S3822: ('2025-12-02', 'Sentencia 38-22-CN/25, Edición Constitucional del R.O. 127', CORTE + 'icm8iLCJ1dWlkIjoiODQzOWQzZDUtNjAzYy00OWVhLThlZGMtOTY0Y2Q5YzNiNmZhLnBkZiJ9'),
    O: ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', CORTE + 'icm8iLCJ1dWlkIjoiMjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    COGEP: ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', CORTE + 'icm8iLCJ1dWlkIjoiOGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    CN146: ('2014-05-15', 'Resolución 01-2014 de la Corte Nacional de Justicia, Suplemento del R.O. 246', CORTE + 'icm8iLCJ1dWlkIjoiZTQ4M2NhMDMtYzUyNi00YWI0LWFmZjUtYTEwMzUzZGZjZTNkLnBkZiJ9'),
    L15: ('2015-09-30', 'Ley reformatoria del COIP, Tercer Suplemento del R.O. 598', CORTE + 'icm8iLCJ1dWlkIjoiYjRhYmVjNzQtZDJkNS00YzZiLTgzNDQtZDVjZDI4M2YzZDgxLnBkZiJ9'),
    DROGAS: ('2015-10-26', 'Ley de Prevención Integral de las Drogas, Suplemento del R.O. 615', CORTE + 'icm8iLCJ1dWlkIjoiMmRiZTlmNjUtMDdlMC00MDI5LWE5YjctOWJiMzgyZTc0YTVkLnBkZiJ9'),
    MUJER: ('2018-02-05', 'Ley para Prevenir y Erradicar la Violencia contra las Mujeres, Suplemento del R.O. 175', CORTE + 'icm8iLCJ1dWlkIjoiNWY4OGU1NWYtZGY1YS00NTcyLTgxNzUtNzIzYTVlNmJhZWUyLnBkZiJ9'),
    ESTADIOS: ('2019-04-30', 'Ley para la Prevención de la Violencia en el Deporte, Suplemento del R.O. 478', CORTE + 'icm8iLCJ1dWlkIjoiOTcxMmIwODktOGRmYi00MWQ5LTkxMjMtMGJlYzFjZDUzYjVlLnBkZiJ9'),
    DEFENSOR: ('2019-05-06', 'Ley Orgánica de la Defensoría del Pueblo, Suplemento del R.O. 481', CORTE + 'icm8iLCJ1dWlkIjoiY2U5ZWJkMTItMGFlYS00YzM3LTkzYzctZjlkNjNjNDYwYWIwLnBkZiJ9'),
    L19: ('2019-12-24', 'Ley reformatoria del COIP, Suplemento del R.O. 107', CORTE + 'icm8iLCJ1dWlkIjoiYTIwNDJjMmUtYTAwYy00NGI2LTkyYzAtOWU5MTY3ZDlkMGUxLnBkZiJ9'),
    CN653: ('2020-12-22', 'Resolución 14-2020 de la Corte Nacional de Justicia, Cuarto Suplemento del R.O. 355', CORTE + 'gInJvIiwgInV1aWQiOiAiYTVmZjA1YzUtNDQ0MC00YTBhLWJhYWUtNzA5ZmE1NDdlMDk4LnBkZiJ9'),
    MOVIL: ('2021-02-05', 'Ley reformatoria de la Ley de Movilidad Humana, Tercer Suplemento del R.O. 386', CORTE + 'icm8iLCJ1dWlkIjoiNjM1NzI4N2QtZmMzYi00MDdmLThmM2YtYzQ5ZmViNTEyMDY1LnBkZiJ9'),
    DOMINIO: ('2021-05-14', 'Ley de Extinción de Dominio, Quinto Suplemento del R.O. 452', CORTE + 'icm8iLCJ1dWlkIjoiNzE1OWU4NzctZDI2OS00ZDBjLWJlNTctOTk0YzRiNzU0MTAyLnBkZiJ9'),
    S34: ('2021-06-29', 'Sentencia 34-19-IN/21, Edición Constitucional del R.O. 194', CORTE + 'icm8iLCJ1dWlkIjoiZDlkYWI4NGUtZTU2Yi00MGMzLWI4ZGEtOTUzMWE2YmUyZGI2LnBkZiJ9'),
    TRANS21: ('2021-08-10', 'Ley reformatoria de la Ley de Transporte Terrestre, Quinto Suplemento del R.O. 512', CORTE + 'icm8iLCJ1dWlkIjoiMjAzM2FiNjMtNTIzNC00NGY4LThjNDEtZTAzYzZjMzRlMzhjLnBkZiJ9'),
    COMERCIO: ('2021-08-27', 'Ley contra el Comercio Ilícito, Quinto Suplemento del R.O. 525', CORTE + 'icm8iLCJ1dWlkIjoiM2FmMzRiYWQtZjQ1Ny00ODA1LThhZmMtZTA4N2Y3NzQ1YWIyLnBkZiJ9'),
    DIGITAL: ('2021-08-30', 'Ley reformatoria del COIP sobre violencia sexual digital y delitos informáticos, Cuarto Suplemento del R.O. 526', CORTE + 'icm8iLCJ1dWlkIjoiZDI4Zjk1N2ItYmE1Yy00Zjg0LTkyMjUtN2M3MmVlYTkzMGEzLnBkZiJ9'),
    S8: ('2021-10-13', 'Sentencia 8-20-CN/21, Edición Constitucional del R.O. 222', CORTE + 'icm8iLCJ1dWlkIjoiMjFmMTcxNzUtMDdmNS00MmM0LWI4MjYtZjNjMmVhNjQ0Mjk3LnBkZiJ9'),
    S11: ('2022-01-14', 'Sentencia 11-20-CN/21, Edición Constitucional del R.O. 261', CORTE + 'icm8iLCJ1dWlkIjoiZjgxY2UzN2EtYjAwYS00M2U4LWE5OWUtYWMzYmFiNjcyY2FmLnBkZiJ9'),
    S53: ('2022-01-25', 'Sentencia 53-20-IN/21, Edición Constitucional del R.O. 267', CORTE + 'icm8iLCJ1dWlkIjoiYzg2MzViNWItZGQyZC00YjhmLTg4ZmMtZTU1NjM1Yzk0OWI1LnBkZiJ9'),
    S13: ('2022-01-28', 'Sentencia 13-18-CN/21, Edición Constitucional del R.O. 268', CORTE + 'icm8iLCJ1dWlkIjoiMTY3ZGM4YmItMjFkMC00YTg3LWE3NWYtMzIxZDRmOTU5Y2U1LnBkZiJ9'),
    S77: ('2022-03-16', 'Sentencia 77-16-IN/22, Edición Constitucional del R.O. 20', CORTE + 'icm8iLCJ1dWlkIjoiNjRhOTE3YmMtM2Y5Yy00NWVhLTk1OGItNWQ0ZDZhMjI0OTQzLnBkZiJ9'),
    FUERZA: ('2022-08-22', 'Ley que regula el uso legítimo de la fuerza, Tercer Suplemento del R.O. 131', CORTE + 'icm8iLCJ1dWlkIjoiNDAxZmZkZGMtNThlMS00N2ZhLWJiYzUtYjk5ZDY3NTBkM2FjLnBkZiJ9'),
    JUVEN: ('2023-01-04', 'Ley de la Economía Familiar Campesina, Suplemento del R.O. 222', CORTE + 'icm8iLCJ1dWlkIjoiMDNmOTYyNTItYjQwOS00NWE3LTg3MzMtMGFmMzI2YTFkZjFhLnBkZiJ9'),
    CN541: ('2023-03-03', 'Resolución 02-2023 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 261', CORTE + 'icm8iLCJ1dWlkIjoiYmEzYTc2N2UtNzM1NS00OWU0LWEyZDMtMmJlNGNmMzBmZjAxLnBkZiJ9'),
    S17: ('2023-03-08', 'Sentencia 17-21-CN/23, Edición Constitucional del R.O. 191', CORTE + 'icm8iLCJ1dWlkIjoiZjRmYmE4NmYtOGUwYi00MDE2LWJlZGQtMWRkNDAxZjIyNDQyLnBkZiJ9'),
    L23: ('2023-03-29', 'Ley reformatoria a varios cuerpos legales para la seguridad integral, Suplemento del R.O. 279', CORTE + 'icm8iLCJ1dWlkIjoiYzJkNTM5MDEtNDdiNS00ZTMzLTg3ZDctYzI2MmVhZWYwYjYyLnBkZiJ9'),
    CN69: ('2023-07-24', 'Resolución 08-2023 de la Corte Nacional de Justicia, Cuarto Suplemento del R.O. 359', CORTE + 'icm8iLCJ1dWlkIjoiYzAyMDJhMGUtMjE1ZS00OWNhLTkzYzktYjVmNmIyNmI3YTZmLnBkZiJ9'),
    S61: ('2024-02-26', 'Sentencia 61-18-IN/23, Edición Constitucional del R.O. 319', CORTE + 'icm8iLCJ1dWlkIjoiOTM1NTI2MGYtYWQxOS00N2JiLWFhYTEtNzk0ZmM0ODkzM2RkLnBkZiJ9'),
    S67: ('2024-04-04', 'Sentencia 67-23-IN/24, Edición Constitucional del R.O. 341', CORTE + 'icm8iLCJ1dWlkIjoiNDljZGJjMjctZmMxOS00MTQyLWFlZTktMTU3NWYxODNlOWU5LnBkZiJ9'),
    S6719: ('2024-06-10', 'Sentencia 67-19-IN/24, Edición Constitucional del R.O. 374', CORTE + 'icm8iLCJ1dWlkIjoiNGM5ZWY2ODQtZDNiMy00YTUxLTg0M2ItYjdjNWE1ZTU0ZjRmLnBkZiJ9'),
    FEMI: ('2024-06-27', 'Ley de reparación a familiares de víctimas de femicidio, Tercer Suplemento del R.O. 588', CORTE + 'icm8iLCJ1dWlkIjoiNjk3NGIxZDMtODkzMS00MTU3LThmYmMtOGQ0MGNiNTA0MDcxLnBkZiJ9'),
    CONS24: ('2024-07-12', 'Ley para la aplicación de la consulta popular de 2024, Suplemento del R.O. 599', CORTE + 'icm8iLCJ1dWlkIjoiZjg0ZWU0YmYtODE3ZS00ODliLTkwNGItMTg0YmMzMGU2Yjc0LnBkZiJ9'),
    LAVADO: ('2024-07-29', 'Ley contra el Lavado de Activos, Cuarto Suplemento del R.O. 610', CORTE + 'icm8iLCJ1dWlkIjoiYTU3YjIwNmUtOGIyZS00ODg4LWI5N2YtYzAxZGU4NTBkZTljLnBkZiJ9'),
    CN44: ('2024-09-18', 'Resolución 15-2024 de la Corte Nacional de Justicia, Suplemento del R.O. 646', CORTE + 'icm8iLCJ1dWlkIjoiYjZhYTMyNmQtM2ZjNi00MDdmLTk2OWYtNzM5MjJmOGEzMTNiLnBkZiJ9'),
    CJ474: ('2024-10-25', 'Resolución 191-2024 del Consejo de la Judicatura, R.O. 672', CORTE + 'icm8iLCJ1dWlkIjoiMjBiZTdiN2EtNzQ2NS00NDU0LTgwMDQtNzZjNzJjODE3ZjMxLnBkZiJ9'),
    CN317: ('2024-11-22', 'Resolución 20-2024 de la Corte Nacional de Justicia, Segundo Suplemento del R.O. 689', CORTE + 'icm8iLCJ1dWlkIjoiNjIwNjM4MWItYmY5Yy00MjA4LWEzYzUtMDFmZGRlZmEwYmIxLnBkZiJ9'),
    S106: ('2024-12-31', 'Sentencia 106-20-IN/24, Edición Constitucional del R.O. 467', CORTE + 'icm8iLCJ1dWlkIjoiYTVjNDNjNTEtZWQ1MC00NmIzLWJkMGItYWY1YTBhZDIyMzc1LnBkZiJ9'),
    S511: ('2025-02-21', 'Sentencia 18-11-IN/25, Edición Constitucional del R.O. 511', CORTE + 'icm8iLCJ1dWlkIjoiNTNiNGU1MzYtNWUzZS00NjM4LTg0OWEtOWUxNzZhM2ZhZGQwLnBkZiJ9'),
    S94: ('2025-03-27', 'Sentencia 94-24-IN/25, Edición Constitucional del R.O. 8', CORTE + 'icm8iLCJ1dWlkIjoiZGM0YzMyMTAtYWVlMS00MTcxLTgzNjUtNTA3MzhjNTQyOGM3LnBkZiJ9'),
    S49: ('2025-04-02', 'Sentencia 49-21-CN/25, Edición Constitucional del R.O. 15', CORTE + 'icm8iLCJ1dWlkIjoiMjQ4M2JhM2QtNDZjZi00NGM2LTlhMTUtNTkyZGMzYzg5MjZiLnBkZiJ9'),
    TRANS25: ('2025-05-14', 'Ley reformatoria de la Ley de Transporte Terrestre, Quinto Suplemento del R.O. 38', CORTE + 'icm8iLCJ1dWlkIjoiNjIzMmRkZjMtYjkxOC00MTgwLTk1M2UtMTZlZGU0OWQ1MmQxLnBkZiJ9'),
    SOLID: ('2025-06-10', 'Ley de Solidaridad Nacional, Sexto Suplemento del R.O. 56', CORTE + 'icm8iLCJ1dWlkIjoiNDgxOGVjYzUtYTVjYi00Njk5LWFiZmQtODMxMTJlM2Q2Yjk0LnBkZiJ9'),
    CN13: ('2025-07-21', 'Resolución 13-2025 de la Corte Nacional de Justicia, Cuarto Suplemento del R.O. 85', CORTE + 'icm8iLCJ1dWlkIjoiYmIzNmUyMmYtYjIzNS00NGFkLTg0YmItNjgyZTUzOTRlNzFlLnBkZiJ9'),
    S129: ('2025-09-19', 'Sentencia 129-21-IN/25, Edición Constitucional del R.O. 78', CORTE + 'icm8iLCJ1dWlkIjoiZmYyODNkZmQtMWNhNS00YWFlLWE1ZTktMjAyNzRkMWJhY2M5LnBkZiJ9'),
    MOVIL25: ('2025-10-24', 'Ley reformatoria de la Ley de Movilidad Humana, Séptimo Suplemento del R.O. 151', CORTE + 'icm8iLCJ1dWlkIjoiYjYxMzdmOTEtYWIxYS00NTM5LThmYzYtMDQ5MGE1ZDNjZjI2LnBkZiJ9'),
    PENIT: ('2026-04-29', 'Ley para el Fortalecimiento del Sistema Penitenciario, Cuarto Suplemento del R.O. 275', CORTE + 'icm8iLCJ1dWlkIjoiNmIyNjhjMGYtYjgxYy00MGY3LThjMmEtZTM1Mzg1NzIzMmEyLnBkZiJ9'),
    S28: ('2026-06-15', 'Sentencia 28-23-IN/26, Edición Constitucional del R.O. 257', CORTE + 'icm8iLCJ1dWlkIjoiOGM0NTM5OGMtNDExYi00NWVjLWFlZWItNGZjZTFmMWU2NzllLnBkZiJ9'),
    UNIF: ('2026-07-01', 'Ley sobre el uso delictivo de uniformes e insignias, Quinto Suplemento del R.O. 316', CORTE + 'icm8iLCJ1dWlkIjoiYTNmNWFiODAtODA2ZC00NGRkLWIzMzUtNGI1OGMxODkyYjgzLnBkZiJ9'),
    EXTRAD: ('2026-08-07', 'Ley Orgánica de Extradición, Quinto Suplemento del R.O. 343', CORTE + 'icm8iLCJ1dWlkIjoiOTMwZGJhZmMtYTk2Yi00ZGNiLWFkZjctZGZlMjM3NWJlZWVjLnBkZiJ9'),
    S47: ('2026-09-02', 'Sentencia 47-21-CN/26, Edición Constitucional del R.O. 300', CORTE + 'icm8iLCJ1dWlkIjoiYjYyNmI2ODUtYmMxZC00MmM2LTlhZTktZTA1ZDM0OTE5NWU3LnBkZiJ9'),
    TRANS26: ('2026-09-30', 'Ley reformatoria de la Ley de Transporte Terrestre, Séptimo Suplemento del R.O. 380', CORTE + 'icm8iLCJ1dWlkIjoiNzExODE4Y2QtMmFlNy00NWE0LWIyZDMtNWU4ZTUwYjlhNTMxLnBkZiJ9'),
    S33: ('2026-10-02', 'Sentencia 33-23-IN/26, Edición Constitucional del R.O. 314', CORTE + 'icm8iLCJ1dWlkIjoiY2I0NmE0YjUtZWYzNS00ZWFkLTkwYTUtYTVlOWY5MjdkYjJiLnBkZiJ9'),
    TRATA: ('2026-11-09', 'Ley reformatoria de la Ley contra la Trata de Personas, Sexto Suplemento del R.O. 405', CORTE + 'icm8iLCJ1dWlkIjoiMWJjMzM4ZDAtOGNlZC00NmUxLWI1ZmYtNzEyYmE4ZTExNzFmLnBkZiJ9'),
    MAFIAS: ('2026-11-11', 'Ley Antimafias, Octavo Suplemento del R.O. 407', CORTE + 'icm8iLCJ1dWlkIjoiNDhmODk3ZDktMTRhNC00YTM1LWEyN2EtZGMxOWI2ZjU1Y2UyLnBkZiJ9'),
    TIERRAS: ('2016-03-14', 'Ley de Tierras Rurales y Territorios Ancestrales, Suplemento del R.O. 711', CORTE + 'icm8iLCJ1dWlkIjoiYzNkY2VjMmYtYTg1Ni00ZDU1LThjYzItMDdmNTFiOWM0YjRlLnBkZiJ9'),
    UAFE: ('2016-07-21', 'Ley de Prevención del Lavado de Activos, Segundo Suplemento del R.O. 802', CORTE + 'icm8iLCJ1dWlkIjoiMDAzYWM3NDctY2M5Ni00Y2IyLWEyNDktNWE5N2M0YWQzYThkLnBkZiJ9'),
    S7: ('2019-11-13', 'Sentencia 7-16-CN/19, Edición Constitucional del R.O. 21', CORTE + 'icm8iLCJ1dWlkIjoiMWMxMGMxZjAtMzc3ZC00MjUwLTk3ZDUtZjUxODY3YmVmZjZiLnBkZiJ9'),
    S025: ('2017-06-05', 'Sentencia 025-17-SEP-CC, Edición Constitucional del R.O. 2', CORTE + 'icm8iLCJ1dWlkIjoiYjE0YzViYjUtNWUyOS00YWViLTliM2UtNmRlYTM4ZmM0M2I1LnBkZiJ9'),
    S005: ('2017-07-04', 'Sentencia 005-17-SCN-CC, Edición Constitucional del R.O. 7', CORTE + 'icm8iLCJ1dWlkIjoiNGU4OGFhNWEtZGZhMy00NjcxLTljYzktNjlhOGQ4Yjk0ODVjLnBkZiJ9'),
    S14: ('2019-06-03', 'Sentencia 14-15-CN/19, Edición Constitucional del R.O. 90', CORTE + 'icm8iLCJ1dWlkIjoiMTliYmRjOTctNTlhNy00NGJkLWEyYWUtNTUxODQ2MThmNWU5LnBkZiJ9'),
    S5: ('2019-08-15', 'Sentencia 5-13-IN/19, Edición Constitucional del R.O. 6', CORTE + 'icm8iLCJ1dWlkIjoiOWRjNjM1NTUtMTZiOS00M2M0LWFlZDQtODE4MzdmYjRmNzBiLnBkZiJ9'),
    S12: ('2019-12-04', 'Sentencia 12-19-CN/19, Edición Constitucional del R.O. 26', CORTE + 'icm8iLCJ1dWlkIjoiMjk4ZGJmYjUtY2JlOC00YjI2LThiOGMtNzRmM2JiMmFmYzNhLnBkZiJ9'),
    S1419: ('2020-11-18', 'Sentencia 14-19-CN/20, Edición Constitucional del R.O. 95', CORTE + 'gInJvIiwgInV1aWQiOiAiMjM2NjRhYTQtODUwYS00YTEzLTg5ZDctMjg0ZGRiZTE5NTAzLnBkZiJ9'),
    CN14: ('2021-12-23', 'Resolución 14-2021 de la Corte Nacional de Justicia, Tercer Suplemento del R.O. 604', CORTE + 'icm8iLCJ1dWlkIjoiZTYyNTlmNzItYmUzOC00Zjc3LTkzOTktNmE5ZDk4YmUyNjVhLnBkZiJ9'),
    SALUD: ('2024-01-05', 'Ley Orgánica de Salud Mental, Suplemento del R.O. 471', CORTE + 'icm8iLCJ1dWlkIjoiZGU1NjI0MjctNTlhMy00NTNiLWEwMzUtZGNjNjNhYTA0NzU5LnBkZiJ9'),
    DL700: ('2024-12-10', 'Decreto Ley para la Mejora Recaudatoria a través del Combate al Lavado de Activos, Quinto Suplemento del R.O. 700', CORTE + 'icm8iLCJ1dWlkIjoiMDBmOWM3MWEtZTgwNS00MzU1LTg1NzAtYzBiMmRkMDY1ZGRmLnBkZiJ9'),
    CIBER: ('2026-05-22', 'Ley para el Fortalecimiento de la Ciberseguridad, Quinto Suplemento del R.O. 290', CORTE + 'icm8iLCJ1dWlkIjoiYTU2YzBiOTQtNzU3ZC00YzQ3LTk2NTItMTJiNjFkZGZiMDQzLnBkZiJ9'),
    RECLU: ('2026-10-02', 'Ley para la Prevención del Reclutamiento de Niñas, Niños y Adolescentes, Séptimo Suplemento del R.O. 382', CORTE + 'icm8iLCJ1dWlkIjoiMzJlODE5YTMtYTkyNS00ZWFiLWFkODktOTFjMzQ3OWRiZWNiLnBkZiJ9'),
    CONSULTA: ('2018-02-15', 'Referéndum del 4 de febrero de 2018, Suplemento del R.O. 181 (resultados: Suplemento del R.O. 180)', CORTE + 'icm8iLCJ1dWlkIjoiYTdmNjhjY2UtMmZmYy00OTExLWFlZDktMmEyYzZhZGZiMzA3LnBkZiJ9'),
}
MIOS[S52] = (c.DOCS[S52][0], 'Sentencias 51-25-IN/25 y 52-25-IN/25, Edición Constitucional del R.O. 96', c.DOCS[S52][2])
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})  # varias normas comparten publicaciones: cada una conserva sus nombres
# Publicaciones que empezaron a regir después, según su disposición final.
for _k, _v in ((O, '2014-08-10'), (COGEP, '2016-05-22'), (CONSULTA, '2018-02-14'), (L19, '2020-06-21'), (CORRUP, '2021-08-16'), (LAVADO, '2025-07-29')):
    if c.RIGE.setdefault(_k, _v) != _v:
        raise ValueError(f'{_k}: otro programa le puso otra fecha de vigencia ({c.RIGE[_k]})')


# ---------- leer ----------

_LEIDOS = {}
_UNA = dict(medio=None, tope=84, salto=1.8)  # desde 2020 las publicaciones con letra digital son de una sola columna
_ABIERTAS = ('ro2026-290-5S', 'ro2024-610-4S', 'ro2025-56-6S', '68-3S', 'ro2026-275-4S', 'ro2026-405-6S')  # con los renglones más separados


def leidos(clave, desde, hasta):
    llave = (clave, desde, hasta)
    if llave not in _LEIDOS:
        dos = clave == O or re.match(r'ro201[4-9]', clave) or clave == '332-2S'
        _LEIDOS[llave] = parrafos(clave, desde, hasta, **({} if dos else {**_UNA, 'salto': 2.2} if clave in _ABIERTAS else _UNA))
    return _LEIDOS[llave]


def pasaje(clave, empieza, termina, desde, hasta=None):
    """(página, texto) de una publicación con letra digital."""
    return _entre(clave, leidos(clave, desde, hasta or desde), empieza.lstrip('“'), termina and termina.lstrip('“'))


def transcrito(clave, rotulo):
    """(página, texto) de una publicación escaneada, leída a la vista en `fuentes/transcripcion-coip-CLAVE.txt`: el pasaje bajo el renglón [rótulo]."""
    llave = ('coip', clave)
    if llave not in _LEIDOS:
        _LEIDOS[llave], actual, pagina = {}, None, 0
        for x in (c.FUENTES / f'transcripcion-coip-{clave}.txt').read_text('utf8').split('\n'):
            if m := re.fullmatch(r'\[\[p(\d+)\]\]', x.strip()):
                pagina = int(m[1])
            elif m := re.fullmatch(r'\[([^\[\]]+)\]', x.strip()):
                if m[1] in _LEIDOS[llave]:
                    raise ValueError(f'{clave}: el rótulo [{m[1]}] está repetido')
                actual = _LEIDOS[llave][m[1]] = []
            elif x.strip():
                actual.append((pagina, x.strip()))
    lista = _LEIDOS[llave][rotulo]
    return lista[0][0], '\n'.join(t for _, t in lista)


def transcritos(clave):
    """[(página, párrafo)] de una ley escaneada transcrita de corrido en ese mismo archivo."""
    sale, pagina = [], 0
    for x in (c.FUENTES / f'transcripcion-coip-{clave}.txt').read_text('utf8').split('\n'):
        if m := re.fullmatch(r'\[\[p(\d+)\]\]', x.strip()):
            pagina = int(m[1])
        elif x.strip():
            sale.append((pagina, x.strip()))
    return sale


_ORDINALES = ('PRIMERA', 'SEGUNDA', 'TERCERA', 'CUARTA', 'QUINTA', 'SEXTA', 'SÉPTIMA', 'OCTAVA', 'NOVENA', 'DÉCIMA')


# ---------- las órdenes de una ley reformatoria ----------

_CITA = re.compile(r'(?:Art[íi]culo|Art)\s*\.?\s*[-–]?\s*(\d+(?:\.\d+)*(?:\s?[-.]?\s?[A-Z]\b)?)\s*[.:]?\s*[-–]*\s*')


def _pelado(t):
    """Sin las comillas que abren y cierran el texto que manda la orden."""
    t = re.sub(r'^["“”\s]+', '', t.strip())
    if t.count('”') + t.count('’’') > t.count('“') or t.count('"') % 2:
        t = re.sub(r'\s*(\.?)\s*(?:[”"]|’’)\s*([.;,]?)\s*$', lambda m: m[1] or m[2], t)
    return t.strip()


class Reforma:
    """Una ley dividida en sus órdenes numeradas: {número: [(página, párrafo)]}; el primer párrafo es la orden y los otros, el texto nuevo."""

    def __init__(self, clave, parrafos_, patron=r'Art[íi]culo\.? {}\s?\.\s?-', primero=1, fin=None, nombres=None):
        """`nombres`: ordinales, si las órdenes no llevan número (PRIMERA, SEGUNDA…)."""
        self.clave, self.ordenes, espera, actual = clave, {}, primero, None
        for p, t in parrafos_:
            if re.match(patron.format(nombres[espera - 1] if nombres and espera <= len(nombres) else espera), t):
                actual, espera = espera, espera + 1
                self.ordenes[actual] = [(p, t)]
            elif actual is not None:
                if fin and re.match(fin, t):
                    break
                self.ordenes[actual].append((p, t))

    def pagina(self, n):
        return self.ordenes[n][0][0]

    def cuerpo(self, n, desde=1, hasta=None):
        """(página, texto) que manda poner la orden `n`; `desde` y `hasta` cuentan párrafos, si trae más de un texto."""
        lista = self.ordenes[n][desde:hasta]
        return lista[0][0], _pelado('\n'.join(t for _, t in lista))

    def pegado(self, n, tras):
        """El texto nuevo que está en el mismo párrafo de la orden, después de `tras`."""
        p, t = self.ordenes[n][0]
        if t.count(tras) != 1:
            raise ValueError(f'{self.clave}, orden {n}: «{tras}» aparece {t.count(tras)} veces')
        return p, _pelado('\n'.join([t[t.index(tras) + len(tras):], *(x for _, x in self.ordenes[n][1:])]))


# ---------- el código ----------

def _publicado():
    lista = [(n, t) for n, t in leidos(O, 5, 144) if t]
    i = next(i for i, (_, t) in enumerate(lista) if t.startswith('LIBRO PRELIMINAR'))
    return [(n, t) for n, t in lista[i:] if not t.startswith('PÁRAGRAFO SEGUNDO Procedimiento expedito')]


class Coip(Codigo):
    def __init__(self):
        self.previos, self.avisos = {}, {}  # textos anteriores a una ley anulada; avisos por artículo
        super().__init__('COIP', NOMBRE, O, _publicado(), r'Dado y suscrito')

    def _version(self, clave, texto, pagina, manual):
        v = super()._version(clave, texto, pagina, manual)
        if clave in MIOS:
            v['fuente']['nombre'] = MIOS[clave][1]
        return v

    def guardar(self):
        antes = {k: c.DOCS[k] for k in self.fuentes}
        try:
            for k in antes:
                if k in MIOS:
                    dict.__setitem__(c.DOCS, k, MIOS[k])
            return super().guardar()
        finally:
            dict.update(c.DOCS, antes)

    # --- artículos enteros ---

    def pone(self, num, clave, hallado, tras=None, ubicacion=None):
        """El artículo entero, o uno nuevo después de `tras`. Su rótulo queda siempre «Artículo N.-»."""
        pagina, t = hallado
        m = _CITA.match(t) or re.match(r'(\d+(?:\.\d+)+)\s*\.?\s*[-–]*\s*', t)
        if not m or re.sub(r'[\s-]', '', m[1]) != re.sub(r'[\s-]', '', num):
            raise ValueError(f'COIP {num}: el texto empieza con «{t[:60]}»')
        t = f'Artículo {num}.- {t[m.end():]}'
        if tras:
            self._nueva(num, f'Art. {num}', t, clave, pagina, ubicacion or self.parte(tras)['ubicacion'], tras)
        else:
            self.poner(num, clave, pagina, t)
            self.parte(num)['derogado'] = False

    def sust(self, ley, *ordenes):
        """Órdenes que sustituyen un artículo completo."""
        for o in ordenes:
            hallado = ley.cuerpo(o)
            num = _CITA.match(hallado[1])[1]
            if not re.search(rf'art[íi]culo {re.escape(num)}\b', ley.ordenes[o][0][1]):
                raise ValueError(f'{ley.clave}, orden {o}: no nombra el artículo {num}')
            self.pone(num, ley.clave, hallado)

    def nuevo(self, ley, *ordenes, tras=None, ubicacion=None):
        """Órdenes que agregan un artículo a continuación del que nombran."""
        for o in ordenes:
            hallado = ley.cuerpo(o)
            m = _CITA.match(hallado[1]) or re.match(r'(\d+(?:\.\d+)+)', hallado[1])
            cabeza = ley.ordenes[o][0][1]
            antes = tras or (re.search(r'continuaci[óo]n del?(?: nuevo)? art[íi]culo (\d+(?:\.\d+)*)', cabeza) or re.search(r'art[íi]culo (\d+(?:\.\d+)*)', cabeza))[1]
            self.pone(m[1].replace(' ', ''), ley.clave, hallado, antes, ubicacion)

    def varios(self, ley, orden, nums, tras=None, ubicacion=None):
        """Una orden que trae varios artículos seguidos. El que ya existe se sustituye; el nuevo entra después del anterior."""
        lista = ley.ordenes[orden][1:]
        plano = [re.sub(r'^["“\s]+', '', t) for _, t in lista]
        cortes = []
        for num in nums:
            i = [i for i, t in enumerate(plano) if (m := _CITA.match(t)) and re.sub(r'[\s-]', '', m[1]) == re.sub(r'[\s-]', '', num)]
            if len(i) != 1:
                raise ValueError(f'{ley.clave}, orden {orden}: {len(i)} textos para el artículo {num}')
            cortes.append(i[0])
        antes = tras
        for num, a, b in zip(nums, cortes, [*cortes[1:], len(lista)]):
            existe = any(p['num'] == num for p in self.partes)
            self.pone(num, ley.clave, (lista[a][0], _pelado('\n'.join(t for _, t in lista[a:b]))), None if existe else antes, ubicacion)
            antes = num

    def guarda(self, *nums):
        """Recuerda el texto que regía antes de una ley que la Corte anuló después."""
        for num in nums:
            p = self.parte(num)
            self.previos.setdefault(num, (p['versiones'][-1]['texto'], p['derogado'], p['epigrafe']))

    # --- partes de un artículo ---

    def inc(self, num, ley, orden, i, modo='cambia', cuantos=1, **k):
        """El inciso `i` (posición o comienzo) cambia por el texto de la orden, o el texto entra antes o después."""
        self.linea(num, ley.clave, i, ley.cuerpo(orden, **k), modo, cuantos)

    def linea(self, num, clave, i, hallado, modo='cambia', cuantos=1):
        pagina, t = hallado
        m = _CITA.match(t)
        if i == 0 and modo == 'cambia' and m and m[1] == num:
            t = f'Artículo {num}.- {t[m.end():]}'
        self.lineas(num, clave, pagina, i, t, modo, cuantos)

    def fin(self, num, ley, *ordenes, **k):
        """El texto de la orden entra al final del artículo."""
        for o in ordenes:
            self.linea(num, ley.clave, -1, ley.cuerpo(o, **k), 'despues')

    def frase(self, num, ley, orden, viejo, nuevo, veces=1):
        self.cambiar(num, ley.clave, ley.pagina(orden), viejo, nuevo, veces)

    def en(self, num, ley, orden, i, viejo, nuevo):
        """Cambia unas palabras solo en el inciso `i`."""
        x = self.texto(num).split('\n')
        j = i if isinstance(i, int) else next(a for a, y in enumerate(x) if y.startswith(i))
        self.lineas(num, ley.clave, ley.pagina(orden), j, _una(x[j], viejo, nuevo))

    def cola(self, num, clave, pagina, i, texto):
        """Agrega palabras al final del inciso `i`."""
        x = self.texto(num).split('\n')
        j = i if isinstance(i, int) else next(a for a, y in enumerate(x) if y.startswith(i))
        self.lineas(num, clave, pagina, j, f'{x[j]} {texto}')

    def quita(self, num, clave, pagina, i, cuantos=1):
        self.lineas(num, clave, pagina, i, '', 'cambia', cuantos)

    def desde(self, num, dia):
        """Esta versión rige desde un día propio, distinto del resto de su publicación."""
        v = self.parte(num)['versiones'][-1]
        v['desde'], v['publicado'] = dia, c.DOCS[v['fuente']['ro']][0]

    def anotar(self, num, clave, pagina, texto):
        """Los avisos de un mismo artículo se suman, por fecha y cada uno con su fuente: el programa base guarda solo uno."""
        fecha, vistas, p = self.fecha, list(self.fuentes), self.parte(num)
        p.pop('nota', None)
        super().anotar(num, clave, pagina, texto)
        self.avisos.setdefault(num, []).append(p['nota'])
        todos = sorted(self.avisos[num], key=lambda x: x['desde'])
        p['nota'] = {**todos[-1], 'texto': texto if len(todos) == 1 else '\n'.join(f"{x['texto'].rstrip('.')} ({x['nombre']}, página {x['pagina']})." for x in todos)}
        self.fecha, self.fuentes = fecha, vistas if clave in vistas else [*vistas, clave]  # interpretar no es reformar

    def ubicar(self, nums, viejo, nuevo):
        """Cambia el nombre de un título, capítulo o sección en la ubicación de esos artículos."""
        for num in nums:
            p = self.parte(num)
            if viejo not in p['ubicacion']:
                raise ValueError(f"COIP {num}: su ubicación es «{p['ubicacion']}»")
            p['ubicacion'] = p['ubicacion'].replace(viejo, nuevo)


# ---------- 2014 a 2018 ----------

def _hasta_2018(n):
    k = COMF
    pagina, t = pasaje(k, '1. En el artículo 278 del Código Orgánico Integral Penal', '2. En el artículo 557', 96)
    n.lineas('278', k, pagina, 3, _pelado(t[t.index('“Son responsables'):]))
    n.cambiar('557', k, 96, 'para el efecto.', 'para el efecto. En caso de quiebra financiera fraudulenta de persona jurídica financiera con patrimonio negativo, el dinero obtenido del remate servirá para el pago de los derechos de las acreencias de la entidad.')

    ley = Reforma(L15, leidos(L15, 3, 4), fin='Disposición Derogatoria')
    n.quita('19', L15, 3, 1, 2)
    n.frase('186', ley, 2, 'mediante el empleo de fondos públicos', 'mediante el empleo de fondos privados, públicos')
    n.pone('208A', L15, ley.cuerpo(3), '208')
    n.frase('278', ley, 4, 'consejos de administración', 'consejos de administración y vigilancia')
    n.frase('298', ley, 5, 'sin prejuicio', 'sin perjuicio')
    n.inc('380', ley, 6, 3, 'despues')
    n.inc('415', ley, 7, '4. ')
    n.inc('473', ley, 8, 1)
    n.frase('581', ley, 9, 'emitido por la Contraloría General del Estado.', 'emitido por la Contraloría General del Estado, cuando el objeto de la infracción sea recursos públicos.')
    n.inc('640', ley, 10, 3)
    n.quita('643', L15, 4, '14. ')
    n.inc('663', ley, 12, '2. ')
    n.frase('Disposición reformatoria Décimo Segunda', ley, 13, 'plazo', 'término')

    k = DROGAS  # la reforma al COIP rige desde su publicación; la derogatoria, noventa días después (disposición final)
    n.lineas('220', k, 12, 'a) ', 'a) Mínima escala de uno a tres años.\nb) Mediana escala de tres a cinco años.', 'cambia', 2)
    viejo, nuevo = 'al organismo competente en materia de sustancias catalogadas sujetas a fiscalización', 'a la institución encargada de la administración y gestión inmobiliaria del Estado'
    seis = next(x for x in n.texto('474').split('\n') if x.startswith('6. '))
    n.cambiar('474', k, 12, seis, seis.replace(viejo, nuevo))
    n.cambiar('557', k, 12, viejo, nuevo)
    n.deroga('Disposición reformatoria Décimo Primera', k, 12, 'Disposición reformatoria Décimo Primera.- Derogada por la Ley Orgánica de Prevención Integral del Fenómeno Socio Económico de las Drogas.')
    n.desde('Disposición reformatoria Décimo Primera', '2016-01-24')

    pagina, t = pasaje(TIERRAS, '“7. Una vez dictada sentencia condenatoria', 'DISPOSICIONES TRANSITORIAS', 32)
    n.linea('557', TIERRAS, '6. ', (pagina, _pelado(t)), 'despues')
    k = UAFE
    pagina, t = pasaje(k, '“La persona que simule, oculte', 'b) Agregar', 7)
    n.lineas('298', k, pagina, 0, f'Artículo 298.- Defraudación tributaria.- {_pelado(t)}')
    pagina, t = pasaje(k, '“20.- Utilizar personas', 'c) En el quinto', 7)
    n.lineas('298', k, pagina, '19. ', _pelado(t), 'despues')
    n.cambiar('298', k, 7, 'En el caso de los numerales 18 y 19,', 'En el caso de los numerales 18, 19 y 20,')
    pagina, t = pasaje(k, '“Los representantes legales y el contador', '2.- “Incorpórese', 7)
    n.lineas('298', k, pagina, 'Las personas que ejercen control', _pelado(t))
    n.linea('299', REACTIVA, '6. ', transcrito(REACTIVA, '299'), 'despues')


def _hasta_2019(n):
    k = COGEP
    n.cambiar('Disposición general Primera', k, 62, 'Código de Procedimiento Civil', 'Código Orgánico General de Procesos')

    k = MUJER
    tras = lambda t, x: _pelado(t[t.index(x):])  # el artículo empieza en el mismo párrafo de la orden
    p, t = pasaje(k, 'CUARTA.- Agrégase, a continuación del artículo 558', 'QUINTA.-', 27)
    n.pone('558.1', k, (p, tras(t, 'Artículo 558.1')), '558')
    p, t = pasaje(k, 'QUINTA.- A continuación del artículo 78', 'SEXTA.-', 27)
    n.pone('78.1', k, (p, tras(t, '78.1. Mecanismos')), '78')
    p, t = pasaje(k, 'SEXTA.- Sustitúyase el artículo 157', 'SÉPTIMA.-', 27, 28)
    n.pone('157', k, (p, tras(t, 'Art. 157')))
    p, t = pasaje(k, 'SÉPTIMA.- Refórmase el artículo 159', 'OCTAVA.-', 27, 28)
    n.pone('159', k, (p, tras(t, 'Art. 159')))
    p, t = pasaje(k, 'DÉCIMA.- Refórmase el artículo 570', 'DÉCIMA PRIMERA', 27, 28)
    n.pone('570', k, (p, tras(t, 'Art. 570')))

    k = CONSULTA  # páginas escaneadas, transcritas a la vista
    n.linea('60', k, '13. ', transcrito(k, '60'), 'despues')
    n.linea('68', k, -1, transcrito(k, '68'), 'despues')
    n.linea('77', k, -1, transcrito(k, '77'), 'despues')
    n.linea('280', k, -1, transcrito(k, '280'), 'despues')
    n.linea('285', k, 1, transcrito(k, '285'), 'despues')
    n.linea('289', k, 0, transcrito(k, '289'), 'despues')
    n.linea('16', k, '4. ', transcrito(k, '16'))
    n.linea('75', k, -1, transcrito(k, '75'))

    k = ESTADIOS
    n.pone('397', k, pasaje(k, 'Artículo 397.-', 'DISPOSICIONES TRANSITORIAS', 11))
    k = DEFENSOR
    n.linea('675', k, 0, pasaje(k, 'Art. 675.- Directorio', 'OCTAVA.-', 10))
    pagina, t = pasaje(k, 'La Defensoría del Pueblo cooperará', 'NOVENA.-', 10, 11)
    n.tras('Disposición general Cuarta', 'Disposición general innumerada (Defensoría del Pueblo)', _pelado(t), k, pagina)

    # La Corte quita del primer inciso «o sin contar con los documentos o contratos que justifiquen su titularidad o tenencia» y todo el segundo
    n.pone('202', S14, (58, 'Artículo 202.- Receptación.- ' + transcrito(S14, '202')[1]))
    ultimo = n.texto('581').split('\n')[-1]
    if not ultimo.startswith('Para el ejercicio de la acción penal, por los delitos de peculado'):
        raise ValueError('COIP 581: el inciso final no es el del informe previo')
    n.quita('581', S5, 155, -1)

    # La Corte agrega palabras a los dos artículos («constitucionalidad condicionada aditiva, con efectos generales»)
    n.linea('653', S7, -1, transcrito(S7, '653'), 'despues')
    n.linea('630', S7, -1, transcrito(S7, '630'), 'despues')


def _ley_2019(n):
    """Ley reformatoria del 24/12/2019. Rige a los ciento ochenta días de publicada (disposición final, página 23)."""
    k = L19
    ley = Reforma(k, leidos(k, 3, 23), fin='DISPOSICIONES TRANSITORIAS')
    if len(ley.ordenes) != 127:
        raise ValueError(f'{k}: {len(ley.ordenes)} órdenes')
    n.fin('2', ley, 1)
    n.inc('12', ley, 2, 1, cuantos=4)
    n.inc('12', ley, 3, 'En los centros de privación de libertad de mujeres')
    n.fin('12', ley, 4)
    n.sust(ley, 5, 6, 10, 17, 20, 21, 22, 25, 28, 29, 30, 33, 44, 46, 48, 49, 50, 51, 53, 54, 61, 62, 63, 64, 65, 66, 84, 88, 99, 100, 107, 108, 109, 113, 114, 115, 116)
    n.nuevo(ley, 7, 9, 11, 32, 35, 39, 47, 55, 56, 71, 78, 79, 82, 87)
    n.nuevo(ley, 58, tras='250.2')
    n.nuevo(ley, 59)
    n.frase('30', ley, 8, 'deber legal.', 'deber legal, debidamente comprobados.')
    n.inc('47', ley, 12, '9. ', hasta=2)
    n.inc('47', ley, 12, '19. ', 'despues', desde=3)
    n.inc('48', ley, 13, '2. ')
    n.inc('57', ley, 14, 1)
    n.inc('60', ley, 15, '6. ')
    n.fin('62', ley, 16)
    n.inc('69', ley, 18, 'e) ', 'despues')
    n.inc('69', ley, 19, 'En caso de sentencia condenatoria ejecutoriada')
    n.fin('112', ley, 23)
    n.inc('114', ley, 24, -1)
    n.inc('122', ley, 26, 0, 'despues')
    n.frase('124', ley, 27, 'desastre natural', 'desastre de origen natural')
    n.frase('148', ley, 31, 'La persona que haga', 'La persona que obligue, fuerce o haga')
    n.frase('159', ley, 34, 'de diez a treinta días', 'de quince a treinta días')
    n.frase('170', ley, 36, 'de siete a diez años', 'de diez a trece años')
    uno, dos, tres = n.texto('170').split('\n')
    n.lineas('170', k, ley.pagina(36), 1, _una(dos, 'de cinco a siete años', 'de siete a diez años'))
    n.inc('171', ley, 37, '5. ')
    n.quita('171', k, ley.pagina(38), '6. ')
    n.frase('172', ley, 40, 'de cinco a siete años', 'de siete a diez años')
    n.inc('186', ley, 41, '5. ', 'despues')
    n.fin('186', ley, 42)
    n.cola('199', k, *_orden(ley, 43, -1))
    n.inc('204', ley, 45, '1. ')
    n.inc('283', ley, 67, 0)
    n.inc('289', ley, 68, 3)
    n.frase('299', ley, 69, 'La persona que perjudique', 'La persona natural o jurídica que perjudique')
    n.inc('308', ley, 70, '2. ')
    n.deroga('359', k, ley.pagina(72), 'Artículo 359.- Derogado por el artículo 72 de la Ley Orgánica Reformatoria publicada el 24 de diciembre de 2019.')
    n.fin('393', ley, 73)
    n.fin('412', ley, 74)
    n.fin('415', ley, 75)
    n.fin('421', ley, 76)
    n.fin('427', ley, 77)
    n.cola('443', k, *_orden(ley, 80, '4. '))
    n.fin('457', ley, 81)
    n.inc('478', ley, 83, '3. ', 'despues')
    n.fin('493', ley, 85)
    n.fin('520', ley, 86)
    n.fin('536', ley, 89)
    n.inc('537', ley, 90, '3. ', 'despues')
    n.inc('544', ley, 91, '4. ')
    n.cola('558', k, ley.pagina(92), '12. ', 'En caso de ratificarse la presunción de inocencia del procesado, la medida se revocará.')
    n.frase('558', ley, 92, 'fiscal de existir méritos, solicitará', 'fiscal solicitará')
    n.inc('570', ley, 93, 0, cuantos=2)
    n.fin('575', ley, 94)
    n.inc('585', ley, 95, '3. ', 'despues')
    n.poner('630', k, ley.pagina(96), n.texto('630'), True)  # la ley repite lo que ya había agregado la Corte (7-16-CN/19)
    if n.texto('630').split('\n')[-1] != ley.cuerpo(96)[1]:
        raise ValueError('COIP 630: la ley no repite el texto de la sentencia')
    n.fin('634', ley, 97)
    n.inc('635', ley, 98, '1. ')
    n.inc('647', ley, 101, '4. ', 'despues')
    _violencia(n, ley)
    n.poner('653', k, ley.pagina(103), n.texto('653'), True)
    if n.texto('653').split('\n')[-1] != ley.cuerpo(103)[1]:
        raise ValueError('COIP 653: la ley no repite el texto de la sentencia')
    n.inc('669', ley, 104, 1, 'despues')
    n.fin('669', ley, 105)
    n.fin('670', ley, 106)
    n.inc('677', ley, 110, 0, cuantos=2)  # el texto nuevo ya trae «sus funciones serán:»
    n.inc('678', ley, 111, 5)
    n.inc('694', ley, 112, -1)
    n.inc('723', ley, 117, '11. ', 'despues')
    n.fin('724', ley, 118)
    antes = 'Disposición general innumerada (Defensoría del Pueblo)'
    for orden, nombre in ((119, 'Sexta'), (120, 'Séptima'), (121, 'Octava')):
        pagina, t = ley.cuerpo(orden)
        n.tras(antes, f'Disposición general {nombre}', t, k, pagina)
        antes = f'Disposición general {nombre}'
    # Órdenes 52, 57 y 60: nombres de secciones y parágrafos
    capitulo = [p['num'] for p in n.partes if 'CAPÍTULO CUARTO Delitos contra el ambiente' in p['ubicacion']]
    seccion = lambda x: [a for a in capitulo if x in n.parte(a)['ubicacion']]
    for viejo, nuevo in (('SECCIÓN QUINTA Delitos', 'SECCIÓN SEXTA Delitos'), ('SECCIÓN CUARTA Disposiciones', 'SECCIÓN QUINTA Disposiciones'), ('SECCIÓN TERCERA Delitos', 'SECCIÓN CUARTA Delitos'), ('SECCIÓN SEGUNDA Delitos', 'SECCIÓN TERCERA Delitos')):
        n.ubicar(seccion(viejo), viejo, nuevo)
    viejo = 'SECCIÓN PRIMERA Delitos contra la biodiversidad · PARÁGRAFO ÚNICO Contravención de maltrato y muerte de mascotas o animales de compañía'
    n.ubicar(seccion(viejo), viejo, 'SECCIÓN SEGUNDA Delitos de acción privada contra animales que forman parte del ámbito para el manejo de la fauna urbana')
    for num in ('250.3', '250.4'):
        n.parte(num)['ubicacion'] += ' · PARÁGRAFO ÚNICO Contravenciones contra animales que formen parte de la Fauna Urbana'
    _transitorias(n, k, [(a, pasaje(k, f'Disposición Transitoria {a}.-', b, 23)) for a, b in (
        ('Primera', 'Disposición Transitoria Segunda'), ('Segunda', 'Disposición Transitoria Tercera'), ('Tercera', 'Disposición Transitoria Cuarta'), ('Cuarta', 'Disposición Transitoria Quinta'), ('Quinta', 'Disposición Transitoria Sexta'), ('Sexta', 'Disposición Final'))],
        'de la Ley reformatoria del 24/12/2019')


def _orden(ley, orden, i):
    pagina, t = ley.cuerpo(orden)
    return pagina, i, t


def _violencia(n, ley):
    """Orden 102: procedimiento unificado, artículos 651.1 a 651.6."""
    lista = ley.ordenes[102][1:]
    donde = n.parte('651')['ubicacion'].split(' · SECCIÓN')[0] + ' · SECCIÓN QUINTA Procedimiento unificado, especial y expedito para el juzgamiento y sanción de los delitos de violencia contra la mujer o miembros del núcleo familiar'
    inicios = [i for i, (_, t) in enumerate(lista) if re.match(r'Artículo\.? 651\.\d', t)]
    antes = '651'
    for a, b in zip(inicios, [*inicios[1:], len(lista)]):
        num = re.search(r'651\.\d', lista[a][1])[0]
        n.pone(num, ley.clave, (lista[a][0], _pelado('\n'.join(t for _, t in lista[a:b]))), antes, donde)
        antes = num


def _transitorias(n, clave, lista, de):
    """Las transitorias de la ley que reforma no son del Código, pero dicen desde cuándo y cómo se aplica su cambio."""
    antes = [p['etiqueta'] for p in n.partes if p['etiqueta'].startswith('Disposición transitoria')][-1]
    for nombre, (pagina, t) in lista:
        etiqueta = f'Disposición transitoria {nombre} {de}'
        n.tras(antes, etiqueta, t, clave, pagina, f'Disposiciones transitorias {de}')
        antes = etiqueta


def _una(t, viejo, nuevo):
    if t.count(viejo) != 1:
        raise ValueError(f'«{viejo[:70]}» aparece {t.count(viejo)} veces')
    return t.replace(viejo, nuevo)


# ---------- 2021 ----------

def _hasta_2021(n):
    n.linea('91', MOVIL, 0, transcrito(MOVIL, '91'))
    n.linea('452', DOMINIO, 1, transcrito(DOMINIO, '452'))
    n.cambiar('150', S34, 168, 'una violación en una mujer que padezca de discapacidad mental.', 'una violación.')
    k = TRANS21
    n.linea('17', k, 0, transcrito(k, '17'), 'despues')
    n.linea('404', k, -1, transcrito(k, '404'), 'despues')
    for num in ('388', '389', '390', '391', '392'):  # disposición reformatoria tercera: «Elimínese la sanción de reducción de puntos de la licencia»
        uno = n.texto(num).split('\n')[0]
        nuevo, veces = re.subn(r',? y reducción de [a-z ]+ puntos en su licencia de conducir', '', uno)
        if veces != 1:
            raise ValueError(f'COIP {num}: no está la reducción de puntos')
        n.lineas(num, k, 147, 0, nuevo)


def _corrupcion(n):
    """Ley reformatoria en materia anticorrupción (17/02/2021). Rige a los ciento ochenta días (disposición final, página 27)."""
    k = CORRUP
    ley = Reforma(k, transcritos(k))
    if len(ley.ordenes) != 25:
        raise ValueError(f'{k}: {len(ley.ordenes)} órdenes')
    n.inc('45', ley, 1, '6. ', 'despues')
    n.inc('47', ley, 2, '20. ', 'despues')
    n.inc('49', ley, 3, 0)
    n.inc('60', ley, 4, '14. ')
    n.inc('68', ley, 5, 1)
    n.inc('69', ley, 6, 'En caso de sentencia condenatoria ejecutoriada')
    n.inc('77', ley, 7, -1)
    n.nuevo(ley, 8, 14, 15, 16, 20, 22)
    n.sust(ley, 9, 10, 11, 12, 13)
    n.inc('430.1', ley, 17, 0)
    n.inc('430.2', ley, 18, 0)
    n.lineas('536', k, ley.pagina(19), 0, n.texto('536').split('\n')[0].rstrip('.') + ley.cuerpo(19)[1].replace(',ni', ', ni', 1))
    n.inc('581', ley, 21, '2. ')
    n.quita('630', k, ley.pagina(23), '4. ')
    n.inc('630', ley, 23, '3. ', 'despues')
    n.inc('698', ley, 24, -1)
    n.inc('699', ley, 25, '2.-')


def _comercio(n):
    """Ley contra el comercio ilícito (27/08/2021): capítulo I. Rige desde su publicación (página 28)."""
    k = COMERCIO
    ley = Reforma(k, transcritos(k))
    n.inc('60', ley, 1, '6. ')
    n.sust(ley, 2, 5, 6)
    n.varios(ley, 3, ('208A', '208B', '208C'))
    n.frase('267', ley, 4, 'del trabajador en general.', 'del trabajador en general y clausura temporal o definitiva de sus locales o establecimientos, dependiendo de la cuantía y reincidencia.')
    n.frase('301', ley, 7, 'multa de hasta tres veces el valor en aduana de la mercancía objeto del delito', 'multa de hasta seis veces el valor en aduana de la mercancía objeto del delito y el comiso de los bienes, medios o instrumentos para la comisión del delito')
    n.cola('301', k, ley.pagina(7), '2. ', 'La falta de presentación de la documentación constituye un indicio o elemento de convicción, y no configura por sí sola el cometimiento del delito.')
    n.fin('301', ley, 7, desde=4)
    texto = n.texto('303').split('\n')
    for i in range(6, 2, -1):  # el resto se numera de nuevo
        texto[i] = _una(texto[i], f'{i}. ', f'{i + 1}. ')
    n.poner('303', k, ley.pagina(8), '\n'.join(texto), True)
    n.inc('303', ley, 8, '2. ', 'despues', hasta=2)
    n.inc('303', ley, 8, -1, desde=3)
    n.inc('317', ley, 9, '6. ', 'despues', desde=2, hasta=3)
    n.inc('317', ley, 9, -1, desde=4)
    pagina, t = ley.cuerpo(10)
    n.poner('Disposición general Cuarta', k, pagina, t)
    x = n.texto('Disposición reformatoria Tercera').split('\n')
    a = next(i for i, y in enumerate(x) if y.startswith('3. '))
    if any(y.startswith('5. ') for y in x):
        raise ValueError('COIP: la reformatoria Tercera tiene más de cuatro números')
    n.poner('Disposición reformatoria Tercera', k, 28, '\n'.join([*x[:a], '3. Derogado.', '4. Derogado.']), True)


def _digital(n):
    """Ley sobre violencia sexual digital y delitos informáticos (30/08/2021). Rige desde su publicación (página 18)."""
    k = DIGITAL
    ley = Reforma(k, transcritos(k), fin='DISPOSICIONES TRANSITORIAS')
    n.inc('103', ley, 1, 0)
    n.varios(ley, 2, ('154.2', '154.3'), '154.1')
    n.sust(ley, 3, 5, 6, 11, 12, 13, 14)
    n.fin('47', ley, 4)  # la ley le puso el mismo número 21 que ya había usado la reforma anticorrupción
    n.fin('170', ley, 7)
    n.inc('171', ley, 8, '5. ', 'despues')
    n.nuevo(ley, 9, 17)
    n.inc('175', ley, 10, '2. ', 'despues')
    n.varios(ley, 15, ('234.1', '234.2', '234.3', '234.4'), '234')
    n.inc('396', ley, 16, '1. ', cuantos=2)  # el número 1 tenía dos incisos
    n.inc('497', ley, 18, 0)
    lista = [(p, t) for p, t in transcritos(k) if re.match(r'(?:PRIMERA|SEGUNDA)\.-', t)]
    _transitorias(n, k, [('Primera', lista[0]), ('Segunda', lista[1])], 'de la Ley reformatoria del 30/08/2021')


def _sentencias_2022(n):
    """Sentencias que quitan o agregan palabras, entre octubre de 2021 y marzo de 2022."""
    n.cambiar('536', S8, 66, 'No cabe la sustitución en las infracciones sancionadas con pena privativa de libertad superior a cinco años, ni en los delitos', 'No cabe la sustitución en los delitos')
    n.cambiar('75', S11, 72, 'prescribirán en el tiempo máximo de la pena privativa de libertad prevista en el tipo penal más', 'prescribirán en el tiempo de la pena privativa de libertad impuesta en la sentencia condenatoria más')
    n.quita('47', S53, 40, '20. ')
    k = S13
    pagina, t = pasaje(k, '5. En los delitos sexuales, el consentimiento', '2. Declarar que la presente', 83, 84)
    t = _una(_una(t, 'coerción70;', 'coerción;'), 'consentimiento71.', 'consentimiento.')  # llamadas a notas al pie
    n.lineas('175', k, pagina, '5. ', t)
    k = S77
    n.cambiar('476', k, 55, 'a los fines de la investigación, de conformidad con las siguientes reglas:', 'a los fines de la investigación y la medida sea idónea, necesaria y proporcional, de conformidad con las siguientes reglas:')
    pagina, t = pasaje(k, 'Toda información que no resulte', '(iii) Adicionalmente', 55, 56)
    t = _una(_una(t, 'no haya sido 54 considerada', 'no haya sido considerada'), ' (Las negritas se incluyen)', '')
    n.lineas('476', k, pagina, '6. ', t, 'despues')


def _fuerza(n):
    """Ley que regula el uso legítimo de la fuerza (22/08/2022): disposiciones reformatorias primera a décima. Rige desde su publicación (página 77)."""
    ley = Reforma(FUERZA, transcritos(FUERZA), r'{}\.-', nombres=_ORDINALES)
    n.sust(ley, 1, 4, 5, 6, 9, 10)
    n.nuevo(ley, 2, 7)
    n.fin('47', ley, 3)
    n.inc('537', ley, 8, '4. ')


def _seguridad_2023(n):
    """2023: Ley de la Economía Familiar Campesina (04/01) y Ley para la seguridad integral (29/03), artículos 38 a 126."""
    pagina, t = pasaje(JUVEN, '“4. La persona que, de manera habitual', 'DISPOSICIONES TRANSITORIAS', 52)
    n.lineas('308', JUVEN, pagina, -1, _pelado(t), 'despues')

    k = L23
    ley = Reforma(k, leidos(k, 29, 94), primero=38, fin='Capítulo IV REFORMAS')
    if max(ley.ordenes) != 126:
        raise ValueError(f'{k}: las órdenes llegan a {max(ley.ordenes)}')
    n.sust(ley, 38, 41, 42, 43, 44, 47, 49, 50, 51, 52, 53, 54, 55, 56, 80, 83, 85, 86, 87, 88, 89, 91, 92, 93, 95, 97, 98, 99, 101, 104, 105, 106, 107, 108, 110, 111, 112, 113, 114, 115, 116)
    n.nuevo(ley, 57, 58, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 79, 90, 94, 100, 102, 103, 117, 118, 119, 120, 121, 122, 123, 124)
    pagina, t = ley.cuerpo(67)  # la publicación rotuló «471.1» el artículo que manda sustituir, el 477.1
    n.pone('477.1', k, (pagina, _una(t, 'Art. 471.1.-', 'Art. 477.1.-')))
    n.frase('48', ley, 39, 'funcionaria o funcionario público', 'servidora o servidor público')
    n.fin('47', ley, 40)
    n.inc('219', ley, 45, '2. ')
    n.inc('220', ley, 46, 0)
    n.fin('260', ley, 48)
    n.fin('430.1', ley, 59)
    n.inc('444', ley, 60, '8. ', cuantos=2)
    n.inc('444', ley, 61, '14. ', 'despues')
    n.inc('459', ley, 62, '1. ')
    n.inc('471', ley, 63, 0)
    n.inc('474', ley, 64, '2. ', hasta=2)
    n.inc('474', ley, 64, '4. ', desde=2)
    n.inc('474', ley, 65, '6. ', 'despues')
    n.inc('484', ley, 78, '3. ', cuantos=2)
    n.frase('500', ley, 81, 'acto informático', 'dato informático')
    n.inc('520', ley, 82, '3. ')
    n.fin('529', ley, 84)
    n.inc('635', ley, 96, '1. ')
    n.fin('718', ley, 109)
    n.deroga('726', k, ley.pagina(125), 'Artículo 726.- Derogado por el artículo 125 de la Ley Orgánica Reformatoria publicada el 29 de marzo de 2023.')
    pagina, t = ley.cuerpo(126)
    n.tras('Disposición general Octava', 'Disposición general Novena', t, k, pagina)
    donde = n.parte('477')['ubicacion'].split(' · SECCIÓN')[0] + ' · SECCIÓN INNUMERADA Actuaciones especiales relativas a contenido digital'  # orden 66
    for i in range(1, 11):
        n.parte(f'477.{i}')['ubicacion'] = donde
    # Disposición transitoria séptima (página 94): las reformas al COIP rigen «en el término de treinta (30) días posteriores la publicación».
    # Treinta días hábiles desde el 29/03/2023, sin contar el 7 de abril (Viernes Santo) ni el 1 de mayo.
    for p in n.partes:
        if p['versiones'][-1]['fuente']['ro'] == k:
            n.desde(p['num'] or p['etiqueta'], '2023-05-12')


def _en_2024(n):
    n.pone('76', SALUD, transcrito(SALUD, '76'))
    n.linea('69', AHORRO, 'En las infracciones contra el ambiente', transcrito(AHORRO, '69'))
    n.linea('443', AHORRO, -1, transcrito(AHORRO, '443'), 'despues')
    n.cambiar('383', S61, 141, 'será sancionada con pena privativa de libertad de cinco a quince días y disminución', 'será sancionada con disminución')
    k = FEMI
    n.pone('77.1', k, transcrito(k, '77.1'), '77')
    for num in ('78.1', '558.1'):
        n.pone(num, k, transcrito(k, num))
    n.linea('441', k, '4. ', transcrito(k, '441'))
    n.linea('520', k, '9. ', transcrito(k, '520'), 'despues')
    n.linea('570', k, -1, transcrito(k, '570'), 'despues')
    _consulta_2024(n)


def _consulta_2024(n):
    """Ley para la aplicación de la consulta popular del 21/04/2024 (12/07/2024), capítulo I. Rige desde su publicación (página 24)."""
    k = CONS24
    ley = Reforma(k, transcritos(k))
    if len(ley.ordenes) != 16:
        raise ValueError(f'{k}: {len(ley.ordenes)} órdenes')
    n.sust(ley, 1, 7)
    pena = 'con pena privativa de libertad de {}'.format
    n.en('140', ley, 2, 0, pena('veintidós a veintiséis años'), pena('veintiséis a treinta años'))
    n.en('143', ley, 3, 0, 'veintidós a veintiséis años', 'veintiséis a treinta años')
    n.en('143', ley, 3, 3, pena('cinco a siete años'), pena('siete a diez años'))
    n.en('162', ley, 4, 0, pena('diez a trece años'), pena('trece a dieciséis años'))
    n.en('162', ley, 4, 1, 'Se aplicará la pena máxima cuando concurra alguna de las siguientes circunstancias:', 'Se aplicará la pena al máximo previsto en el párrafo anterior, aumentada en un tercio en los siguientes casos:')
    n.en('162', ley, 4, -1, pena('veintidós a veintiséis años'), pena('veintiséis a treinta años'))
    n.en('219', ley, 5, '1. ', pena('siete a diez años'), pena('trece a dieciséis años'))
    n.en('219', ley, 5, '2. ', pena('tres a cinco años'), pena('siete a diez años'))
    n.inc('220', ley, 6, 'a) ', cuantos=4, desde=2, hasta=6)
    n.en('220', ley, 6, '2. ', pena('cinco a siete años'), pena('siete a diez años'))
    incisos = n.texto('317').split('\n')
    desde = next(i for i, x in enumerate(incisos) if x == 'El lavado de activos se sanciona con las siguientes penas:')
    n.inc('317', ley, 8, desde, cuantos=len(incisos) - desde)
    n.nuevo(ley, 9)
    n.en('362', ley, 10, 0, pena('cinco a siete años'), pena('dieciséis a diecinueve años'))
    n.en('362', ley, 10, 1, pena('siete a diez años'), pena('diecinueve a veintidós años'))
    n.en('362', ley, 10, 2, 'la pena privativa de libertad, será de diez a trece años', 'la pena privativa de libertad será de veintidós a veintiséis años')
    n.en('362', ley, 10, 3, pena('diez a trece años'), pena('veintidós a veintiséis años'))
    n.en('366', ley, 11, 0, 'diez a trece años', 'diecinueve a veintidós años')
    n.en('366', ley, 11, 1, 'trece a dieciséis años', 'veintidós a veintiséis años')
    n.en('366', ley, 11, 11, pena('veintidós a veintiséis años'), pena('veintiséis a treinta años'))
    n.en('367', ley, 12, 0, pena('siete a diez años'), pena('veintidós a veintiséis años'))
    n.en('369', ley, 13, 0, pena('siete a diez años'), pena('veintidós a veintiséis años'))
    n.en('369', ley, 13, 1, pena('cinco a siete años'), pena('diez a trece años'))
    texto = next(t for _, t in ley.ordenes[13] if t.startswith('c) '))
    n.lineas('369', k, ley.pagina(13), 2, _pelado(texto[texto.index('“La pena') if '“La pena' in texto else texto.index('"La pena'):]))
    n.varios(ley, 14, ('474.2', '474.3', '474.4'), '474.1')
    n.inc('698', ley, 15, 5)
    n.inc('699', ley, 16, '2.-')


def _hasta_mayo_2025(n):
    # Decreto-ley 477: rigió del 10 al 20 de diciembre de 2024, cuando la Corte lo suspendió; en 2025 lo anuló con efecto retroactivo.
    k = DL700
    antes = {num: n.texto(num) for num in ('69', '552')}
    n.linea('69', k, 'Los valores comisados se transfieren', transcrito(k, '69'))
    n.pone('552', k, transcrito(k, '552'))
    for num, t in antes.items():
        n.poner(num, S94, 91, t, True)
        n.desde(num, '2024-12-20')

    k = S106
    n.cambiar('386', k, 34, 'y retención del vehículo por el plazo mínimo de siete días', 'y retención del vehículo por el plazo máximo de siete días')
    n.cola('386', S511, 66, '3. La o el conductor que con un vehículo automotor, exceda', 'Esta contravención no será sancionada con pena privativa de la libertad.')
    if not n.texto('536').split('\n')[-1].startswith('Tampoco se podrá sustituir la prisión preventiva'):
        raise ValueError('COIP 536: el último inciso no es el de la reincidencia')
    n.quita('536', S49, 19, -1)
    n.linea('388', TRANS25, '7. ', transcrito(TRANS25, '388'))


_VERBOS = r'{}\. ?(?:A continuación|Agréguese|Incorpórese|Sustitúyase|Elimínese|En el (?:artículo|último inciso))'


def _solidaridad(n):
    """Ley de Solidaridad Nacional (10/06/2025), disposición reformatoria segunda. Rige desde su publicación (página 52)."""
    k = SOLID
    lista = leidos(k, 34, 46)
    i = next(i for i, (_, t) in enumerate(lista) if t.startswith('SEGUNDA.- Refórmese en el Código Orgánico Integral Penal'))
    ley = Reforma(k, lista[i:], _VERBOS, fin='TERCERA')
    if len(ley.ordenes) != 21:
        raise ValueError(f'{k}: {len(ley.ordenes)} órdenes')
    n.guarda('47', '72', '77', '220', '228', '262', '264', '265', '266', '480', '482', '536', '562', '296')
    n.fin('47', ley, 1)
    n.inc('72', ley, 2, '7. ', 'despues')
    n.fin('77', ley, 3)
    donde = n.parte('139')['ubicacion'].split(' · SECCIÓN')[0] + ' · SECCIÓN QUINTA De los delitos cometidos en el marco de un conflicto armado interno'
    n.varios(ley, 4, ('139.1', '139.2'), '139', donde)
    n.inc('220', ley, 5, -4, cuantos=2)
    n.sust(ley, 6, 7, 8, 9, 10)
    n.nuevo(ley, 11, 12, 13, 16, 18, 21)
    n.inc('480', ley, 14, '7. ', 'despues')
    n.inc('482', ley, 15, '5. ', 'despues')
    n.fin('536', ley, 17)
    donde = n.parte('651.6')['ubicacion'].split(' · SECCIÓN')[0] + ' · SECCIÓN SEXTA Procedimiento unificado y especial para el juzgamiento y sanción de delitos en contra de las personas y bienes protegidos por el Derecho Internacional Humanitario durante conflicto armado interno y delitos conexos al conflicto armado interno'
    n.varios(ley, 19, ('651.7',), '651.6', donde)
    n.fin('562', ley, 20)
    n.deroga('296', k, 52, 'Artículo 296.- Derogado por la disposición derogatoria segunda de la Ley Orgánica de Solidaridad Nacional.')


def _integridad(n):
    """Ley de Integridad Pública (26/06/2025), disposición reformatoria segunda y derogatoria tercera."""
    k = INTEG
    lista = leidos(k, 115, 134)
    i = next(i for i, (_, t) in enumerate(lista) if t.startswith('Segunda.- Refórmese el Código Orgánico Integral Penal'))
    ley = Reforma(k, lista[i:], _VERBOS, fin='Tercera')
    if len(ley.ordenes) != 13:
        raise ValueError(f'{k}: {len(ley.ordenes)} órdenes')
    n.guarda('45', '61', '72', '268', '272', '277', '360', '480', '529', '698', '699')
    n.fin('45', ley, 1)
    n.frase('61', ley, 2, 'Procede en delitos sancionados con pena privativa de libertad mayor a cinco años', 'Procede en todos los delitos sancionados con pena privativa de libertad')
    n.fin('61', ley, 2, desde=3)
    n.nuevo(ley, 3, 11)
    n.inc('72', ley, 4, '8. ')
    n.sust(ley, 5, 6, 7, 8)
    n.frase('480', ley, 9, 'las fuerzas del orden', 'las fuerzas del orden o la entidad rectora del Sistema Nacional de Inteligencia')
    n.inc('529', ley, 10, 0, 'despues')
    nuevo = 'armas, extorsión, pertenencia a grupos armados organizados del conflicto armado interno y conexos.'
    n.frase('698', ley, 12, 'armas, y extorsión.', nuevo)
    n.frase('699', ley, 13, 'armas, y extorsión.', nuevo)
    n.deroga('699.1', k, 160, 'Artículo 699.1.- Derogado por la disposición derogatoria tercera de la Ley Orgánica de Integridad Pública.')


def _segundo_semestre_2025(n):
    k = LAVADO  # publicada el 29/07/2024, rige un año después (disposición final, página 76)
    for num in ('318', '368'):
        n.deroga(num, k, 72, f'Artículo {num}.- Derogado por la Ley Orgánica de Prevención, Detección y Combate del Delito de Lavado de Activos y de la Financiación de Otros Delitos.')
    pagina, t = pasaje(k, 'DISPOSICIONES REFORMATORIAS PRIMERA.- Refórmese en el Código Orgánico Integral Penal', 'SEGUNDA.- Refórmese en el Código Orgánico Monetario', 72)
    n.pone('553', k, (pagina, _pelado(t[t.index('Art. 553.-'):])))

    k = S129
    n.cambiar('294.1', k, 28, ' establecido por el mercado y determinado como tal por la Contraloría General del Estado, serán', ' establecido por el mercado, serán')
    if not n.texto('294.1').split('\n')[1].startswith('El informe de la Contraloría General del Estado que determina'):
        raise ValueError('COIP 294.1: el segundo inciso no es el del informe')
    n.quita('294.1', k, 28, 1)

    # Sentencias 51-25-IN/25 (Solidaridad Nacional, página 50) y 52-25-IN/25 (Integridad Pública, página 179): las dos leyes caen enteras
    # por la forma. Vuelve el texto anterior. En lo penal, las dos sentencias tienen efecto retroactivo.
    k = S52
    nuevos = {'139.1', '139.2', '267.1', '362.1', '474.5', '534.1', '542.1', '651.7', '699.1', '61.1', '633.1'}
    for p in n.partes:
        ro = p['versiones'][-1]['fuente']['ro']
        if ro in (SOLID, INTEG) and p['num'] not in n.previos and p['num'] not in nuevos:
            raise ValueError(f"COIP {p['num']}: falta su texto anterior a 2025")
    solidaridad = 'La Ley Orgánica de Solidaridad Nacional'
    integridad = 'La Ley Orgánica de Integridad Pública'
    for num, (texto, derogado, epigrafe) in n.previos.items():
        tocan = {v['fuente']['ro'] for v in n.parte(num)['versiones']} & {SOLID, INTEG}
        cual = f'{solidaridad} y la de Integridad Pública cambiaron' if len(tocan) == 2 else f"{solidaridad if SOLID in tocan else integridad} cambió"
        n.poner(num, k, 50 if SOLID in tocan and INTEG not in tocan else 179, texto, True)
        p = n.parte(num)
        p['derogado'], p['epigrafe'] = derogado, epigrafe
        n.anotar(num, k, 50 if SOLID in tocan and INTEG not in tocan else 179, f'{cual} este artículo en junio de 2025. La Corte Constitucional anuló {"esas leyes" if len(tocan) == 2 else "esa ley"} por la forma, con efecto retroactivo en materia penal: se lee como si el cambio no hubiera existido.')
    for num in sorted(nuevos):
        ley = 'de Integridad Pública' if num in ('61.1', '633.1') else 'de Solidaridad Nacional'
        n.deroga(num, k, 50 if ley.endswith('Nacional') else 179, f'Artículo {num}.- Sin efecto: la Corte Constitucional declaró inconstitucional, con efecto retroactivo en materia penal, la Ley Orgánica {ley}, que lo había agregado.')

    k = MOVIL25
    n.linea('12', k, '15. ', transcrito(k, '12'), 'despues')
    for num in ('61', '633.1', '730'):
        n.pone(num, k, transcrito(k, num))
    n.linea('667.1', k, -1, transcrito(k, '667.1'), 'despues')
    n.linea('729', k, '2. ', transcrito(k, '729'))


def _penitenciario(n):
    """Ley para el Fortalecimiento del Sistema Penitenciario (29/04/2026), artículos 7 a 24. Rige desde su publicación (página 50)."""
    k = PENIT
    ley = Reforma(k, leidos(k, 25, 44), primero=7, fin='Capítulo III')
    if max(ley.ordenes) != 24:
        raise ValueError(f'{k}: las órdenes llegan a {max(ley.ordenes)}')
    n.fin('565', ley, 7)
    n.sust(ley, 8, 10, 11, 12, 13, 14, 16, 17, 18, 22)
    n.inc('668.1', ley, 9, 1)
    n.varios(ley, 15, ('678-A', '678-B'), '678')
    n.nuevo(ley, 19)
    n.fin('698', ley, 20)
    n.inc('699', ley, 21, '2. ', 'despues')
    n.fin('724', ley, 23)
    n.varios(ley, 24, ('731', '732', '733', '734'), '730', 'LIBRO TERCERO EJECUCIÓN · TÍTULO VI RÉGIMEN PENITENCIARIO ESPECIAL')


def _en_2026(n):
    pagina, t = pasaje(CIBER, '“No constituyen delito las acciones de acceso', 'A LA LEY ORGÁNICA DE TRANSPORTE', 57)
    n.lineas('232', CIBER, pagina, -1, _pelado(t.replace('\n', ' ')), 'despues')

    k = UNIF
    n.linea('47', k, '13. ', transcrito(k, '47'))
    n.linea('69', k, -1, transcrito(k, '69'), 'despues')
    n.pone('362.1', k, transcrito(k, '362.1'))
    n.pone('362.2', k, transcrito(k, '362.2'), '362.1')
    n.deroga('296', k, 27, 'Artículo 296.- Derogado por la disposición derogatoria única de la Ley publicada el 1 de julio de 2026.')

    k = EXTRAD
    n.pone('72.1', k, transcrito(k, '72.1'), '72')
    n.linea('541', k, '10. ', transcrito(k, '541'), 'despues')
    n.linea('563', k, '14. ', transcrito(k, '563'), 'despues')

    k = TRANS26
    n.linea('388', k, '9. ', transcrito(k, '388'), 'despues')
    n.linea('389', k, 'Si el automotor es nuevo', transcrito(k, '389'), 'despues')  # la ley dice «a continuación del número 12»; el artículo va del 11 a un inciso sin número
    n.linea('392', k, '15. ', transcrito(k, '392'), 'despues')

    k = S33  # la Corte reescribe los párrafos que agregó el artículo 84 de la ley de 2023
    p, t = pasaje(k, 'En los casos de aprehensiones en situación de flagrancia', '41 CCE', 30)
    if not n.texto('529').split('\n')[1].startswith('En los casos de aprehensiones en situación de flagrancia') or len(n.texto('529').split('\n')) != 4:
        raise ValueError('COIP 529: cambiaron los párrafos de la ley de 2023')
    n.lineas('529', k, p, 1, t, 'cambia', 3)

    k = RECLU
    n.pone('127', k, transcrito(k, '127'))
    n.pone('369.1', k, transcrito(k, '369.1'))
    pagina, t = transcrito(k, '430.1')
    n.cambiar('430.1', k, pagina, 'tráfico ilícito de migrantes o sicariato, acoso sexual', f'tráfico ilícito de migrantes o sicariato, {t}, acoso sexual')

    k = TRATA
    ley = Reforma(k, leidos(k, 37, 42), r'{}\. -', nombres=('PRIMERA', 'SEGUNDA', 'TERCERA'), fin='DISPOSICI')
    n.sust(ley, 1)
    n.inc('92', ley, 2, '1. ', cuantos=4)
    n.nuevo(ley, 3)


def _mafias(n):
    """Ley Antimafias (11/11/2026). Rige desde su publicación (página 42)."""
    k = MAFIAS
    ley = Reforma(k, [(p, t) for p, t in transcritos(k) if not re.match('CAPÍTULO|TÍTULO|LIBRO', t)])
    if len(ley.ordenes) != 35:
        raise ValueError(f'{k}: {len(ley.ordenes)} órdenes')
    n.nuevo(ley, 1, 4, 20, 25)
    n.sust(ley, 2, 3, 5, 6, 7, 14, 16)
    n.varios(ley, 8, ('267.1',))
    n.frase('630', ley, 9, 'contra los recursos mineros,', 'contra los recursos mineros, delitos contra la actividad hidrocarburífera, derivados de hidrocarburos, gas licuado de petróleo y biocombustibles,')
    n.frase('630', ley, 9, 'oferta de tráfico de influencias,', 'oferta de realizar tráfico de influencias,')
    n.varios(ley, 15, ('369.2', '369.3', '369.4'), '369.1')
    n.inc('55', ley, 17, 0)
    n.inc('59', ley, 18, 0)
    n.fin('47', ley, 19)
    # El 163.2 ya existía desde el 9 de noviembre (matrimonio forzoso): la ley repite el número y no lo deroga.
    textos = ley.ordenes[21][1:]
    corte = next(i for i, (_, t) in enumerate(textos) if 'Artículo 163.3.' in t)
    otro = 'Art. 163.2 (desplazamiento interno forzado)'
    t = _pelado('\n'.join(t for _, t in textos[:corte])).replace('Artículo 163.2. - ', 'Artículo 163.2.- ', 1)
    n.tras('163.2', otro, t, k, textos[0][0])
    n.parte(otro)['epigrafe'] = c._titulo(t)
    n.pone('163.3', k, (textos[corte][0], _pelado('\n'.join(t for _, t in textos[corte:]))), otro)
    n.fin('417', ley, 22)
    n.inc('444', ley, 23, '17. ', 'despues')
    n.fin('459', ley, 24)
    n.inc('444', ley, 26, '14. ')
    n.fin('523', ley, 27)
    n.fin('534', ley, 28)
    n.fin('536', ley, 29)
    n.inc('65', ley, 30, 0, 'despues')
    n.inc('69', ley, 33, 'En las infracciones contra el ambiente', 'despues')
    n.inc('557', ley, 34, '3. ', desde=2, hasta=3)
    n.inc('557', ley, 34, '12. ', desde=4)
    n.varios(ley, 35, tuple(f'557.{i}' for i in range(1, 9)), '557')
    # Órdenes 10 a 13: capítulo nuevo y corrimiento de los dos siguientes
    octavo = 'CAPÍTULO OCTAVO DELITOS DE DELINCUENCIA ORGANIZADA Y ASOCIACIÓN ILÍCITA'
    n.ubicar([p['num'] for p in n.partes if 'CAPÍTULO NOVENO CONTRAVENCIONES' in p['ubicacion']], 'CAPÍTULO NOVENO CONTRAVENCIONES', 'CAPÍTULO DÉCIMO CONTRAVENCIONES')
    n.ubicar([p['num'] for p in n.partes if 'CAPITULO OCTAVO INFRACCIONES DE TRÁNSITO' in p['ubicacion']], 'CAPITULO OCTAVO INFRACCIONES DE TRÁNSITO', 'CAPÍTULO NOVENO INFRACCIONES DE TRÁNSITO')
    viejo = 'CAPÍTULO SÉPTIMO Terrorismo y su financiación'
    n.ubicar(('369', '369.1', '369.2', '369.3', '369.4'), viejo, f'{octavo} · SECCIÓN PRIMERA Delitos de Delincuencia Organizada')
    n.ubicar(('370', '370.1'), viejo, f'{octavo} · SECCIÓN SEGUNDA Asociación Ilícita')
    for num in ('61', '262', '264', '265', '266', '296'):  # reescritos enteros o derogados después: el aviso sobre las leyes anuladas de 2025 ya no hace falta
        n.parte(num).pop('nota', None)
        n.avisos.pop(num, None)


def _avisos(n):
    """Lo que la Corte Constitucional, la Corte Nacional y el Consejo de la Judicatura resolvieron sin cambiar palabras del Código."""
    cc, cn = 'La Corte Constitucional resolvió', 'La Corte Nacional de Justicia resolvió'
    a = n.anotar
    a('146', CN146, 13, f'{cn} en 2014 que el homicidio culposo por mala práctica profesional es simple (primer inciso) cuando solo se infringe el deber objetivo de cuidado, y agravado (tercer inciso) cuando, además, las acciones fueron innecesarias, peligrosas e ilegítimas.')
    a('652', S025, 23, f'{cc} en 2017, sobre el numeral 10, que la nulidad no se declara citando solo normas constitucionales: hay que indicar la norma procesal que la sanciona, por qué se aplica al caso y cómo influyó en la decisión.')
    a('649', S005, 25, f'{cc} en 2017, sobre el numeral 5, que la audiencia en ausencia de la persona querellada exige haber agotado los medios para citarla y que un defensor público la asista.')
    a('649', S12, 260, f'{cc} en 2019 que, en los procesos por estupro, el juez debe escuchar al adolescente antes de aprobar una conciliación, sin volver a victimizarlo.')
    a('653', CN653, 19, f'{cn} en 2020, sobre el numeral 2, que no se apela el auto de nulidad dictado por un tribunal de apelación o de casación.')
    a('301', S1419, 54, f'{cc} en 2020 que el numeral 2 es constitucional si se lee así: dentro de las setenta y dos horas la Fiscalía no puede iniciar la acción penal; si no se presentan los documentos, eso es solo un indicio; y la carga de probar el contrabando siempre es de la Fiscalía.')
    a('534', CN14, 14, f'{cn} en 2021 que la prisión preventiva es excepcional y de última ratio: se ordena solo si ninguna otra medida cautelar es útil y eficaz, y la decisión debe explicar los hechos, los elementos sobre la participación y por qué las otras medidas no bastan.')
    a('630', S5021, 71, f'{cc} en 2022 que este artículo es constitucional siempre que también puedan pedir la suspensión condicional de la pena quienes fueron sentenciados por procedimiento abreviado y cumplen los requisitos. El juez lo resuelve en la misma audiencia del procedimiento abreviado o dentro de las veinticuatro horas siguientes.')
    a('652', CN4, 16, 'Por orden de la Corte Constitucional (Sentencia 8-19-IN/21), la Corte Nacional de Justicia creó en 2022 el recurso especial de doble conforme: quien es condenado por primera vez en apelación o en casación puede pedir que otro tribunal revise íntegramente la sentencia. Rige hasta que la ley lo regule en este Código.')
    a('541', CN541, 14, f'{cn} en 2023 que los plazos de los numerales 1 y 2 se interrumpen desde que se dicta la decisión oral motivada en la audiencia de juicio; no hace falta que la sentencia esté ejecutoriada.')
    a('171', S17, 61, f'{cc} en 2023, sobre el numeral 1, que la imposibilidad de resistirse de una persona con discapacidad no es solo física, que la falta de oposición visible no significa consentimiento y que debe valorarse caso por caso. Vale para las partes de ese proceso y para casos análogos.')
    a('69', CN69, 72, f'{cn} en 2023 que, en la audiencia de juicio, el fiscal debe individualizar las armas, municiones y explosivos que podrían ser objeto de comiso, y que el juez, al imponerlo, puede declararlos de beneficio social o interés público y autorizar su uso por una institución pública.')
    a('144', S67, 61, f'{cc} en 2024 que este artículo es constitucional siempre que no se sancione al médico que practica una eutanasia activa a pedido de una persona que dio su consentimiento inequívoco, libre e informado (o por medio de su representante, si no puede expresarlo), y que sufre intensamente por una lesión corporal grave e irreversible o una enfermedad grave e incurable.')
    a('300', S6719, 19, f'{cc} en 2024 que no presentar los documentos de la mercadería en setenta y dos horas no hace presumir la culpabilidad: es un primer indicio que permite a la Fiscalía iniciar la acción penal, y antes de ese plazo no se puede procesar por delito flagrante.')
    for num in ('44', '45', '47'):
        a(num, CN44, 54, f'{cn} en 2024 que aplicar las atenuantes y las agravantes que no son parte del delito corresponde a los juzgadores, según los hechos probados en el juicio, aunque las partes no las hayan alegado.')
    a('474.2', CJ474, 49, 'El Consejo de la Judicatura fijó en 2024 los jueces competentes: el de garantías penales que conoce la causa, el tribunal penal que dictó la sentencia o el juez de fuero.')
    a('474.3', CJ474, 49, 'El Consejo de la Judicatura fijó en 2024 los jueces competentes: el de garantías penales del lugar donde se encontraron las armas y, si hay varios, por sorteo.')
    a('317', CN317, 10, f'{cn} en 2024 que el lavado de activos es un delito autónomo: basta la prueba indiciaria para demostrar el origen ilícito de los activos, sin necesidad de una condena por los delitos previos.')
    a('386', S106, 34, f'{cc} en 2024, sobre el numeral 1 del tercer grupo, que la frase «que realice un servicio diferente para el que fue autorizado» se aplica solo si existe una regulación que permita obtener la autorización para ese servicio.')
    a('541', S2220, 24, f'{cc} en 2024, sobre el numeral 3, que una sentencia condenatoria no ejecutoriada interrumpe la caducidad, pero no permite mantener la prisión preventiva de manera indefinida: mientras no se reforme la ley, el juez debe examinar con motivación reforzada si ya se superó el plazo razonable.')
    for num in ('69', '552'):
        a(num, S94, 91, 'Un decreto-ley publicado el 10 de diciembre de 2024 cambió este artículo. La Corte Constitucional lo suspendió el 20 de diciembre de 2024 y en 2025 lo anuló por la forma, con efecto retroactivo.')
    a('541', CN13, 12, f'{cn} en 2025, sobre el numeral 3, que en la extradición activa el plazo de caducidad se cuenta desde que la persona ingresa a un centro de detención en territorio ecuatoriano.')
    for num in ('439', '654'):
        a(num, S3822, 67, f'{cc} en 2025 que la dueña o el dueño de un vehículo, aunque no sea sujeto procesal, debe poder impugnar lo que se resuelva sobre la reparación de las víctimas. Vale para las partes de ese proceso y para casos análogos.')
    a('529.1', S28, 49, f'{cc} en 2026 que identificar físicamente a la persona aprehendida ante la comunidad y los medios solo es constitucional si lo pide la Fiscalía con fundamento, si el juez lo acepta con decisión motivada después de calificar la legalidad de la aprehensión, si sirve a un fin legítimo de la investigación o de protección de víctimas, y si se la presenta únicamente como aprehendida, sin sugerir que es culpable.')
    a('171', S47, 13, f'{cc} en 2026 que el numeral 3 es compatible con el derecho de los adolescentes menores de catorce años a decidir sobre su sexualidad; y aclaró que la edad, por sí sola, no implica la responsabilidad del adolescente procesado.')
    a('389', TRANS26, 106, 'La ley del 30 de septiembre de 2026 manda agregar los números 13, 14 y 15 «a continuación del número 12», pero este artículo no tiene número 12: se ponen después del 11 y del inciso que lo sigue.')
    dos = ' La ley del 11 de noviembre de 2026 agregó otro artículo con el mismo número, sin derogar el anterior.'
    a('163.2', MAFIAS, 22, f'Este artículo es del 9 de noviembre de 2026 y trata del matrimonio forzoso.{dos} El otro, sobre desplazamiento interno forzado, está a continuación.')
    a('Art. 163.2 (desplazamiento interno forzado)', MAFIAS, 22, 'Hay dos artículos con el número 163.2: el del 9 de noviembre de 2026, sobre matrimonio forzoso, y este, del 11 de noviembre de 2026. La segunda ley no derogó a la primera.')


def coip():
    n = Coip()
    # La disposición final (página 144) exceptúa del plazo de ciento ochenta días las reformas al Código Orgánico de la Función Judicial.
    v = n.parte('Disposición reformatoria Segunda')['versiones'][0]
    v['desde'] = c.DOCS[O][0]
    v.pop('publicado', None)
    _hasta_2018(n)
    _hasta_2019(n)
    _ley_2019(n)
    _hasta_2021(n)
    _corrupcion(n)
    _comercio(n)
    _digital(n)
    _sentencias_2022(n)
    _fuerza(n)
    _seguridad_2023(n)
    _en_2024(n)
    _hasta_mayo_2025(n)
    _solidaridad(n)
    _integridad(n)
    _segundo_semestre_2025(n)
    _penitenciario(n)
    _en_2026(n)
    _mafias(n)
    _avisos(n)
    return n
