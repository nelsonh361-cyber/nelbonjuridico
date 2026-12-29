"""Estatuto del Régimen Jurídico y Administrativo de la Función Ejecutiva (Decreto 2428, R.O. 536, 18/03/2002), con todas sus reformas en orden de fecha.

El texto sale siempre de los documentos de `fuentes/`: aquí solo están las marcas de dónde empieza y termina cada parte.
Lo publicado como imagen se transcribió a la vista en `fuentes/transcripcion-erjafe-CLAVE.txt`.

Lo que no se consiguió: R.O. 175, 199-S, 210 y 239 de 2003 (el archivo del Registro Oficial no tiene ninguna edición de agosto a diciembre de ese año)
y el Suplemento del R.O. 263 de 2014 (el archivo entrega en su lugar el Segundo Suplemento). Cada una lleva su aviso en el artículo que tocó.
"""
import contextlib
import re

import cambios_rgbienes as g
import consolidar as c
from nucleo import lector

NOMBRE = 'Estatuto del Régimen Jurídico y Administrativo de la Función Ejecutiva'
_SITIO = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/'
MIOS = {
    'ro2002-536': ('2002-03-18', 'Decreto Ejecutivo 2428, R.O. 536', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZjRkY2I1ODItOWUwMy00NmViLTk2ZjYtOGI0NGFjMGU1MGYwLnBkZiJ9'),
    'ro2002-616': ('2002-07-11', 'Decreto Ejecutivo 2772, R.O. 616', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmU2M2I1ZTEtOTMzNy00NWRmLTg5NDctOThmYTE5ODlhZjA4LnBkZiJ9'),
    'ro2002-733': ('2002-12-27', 'Decreto Ejecutivo 3389, R.O. 733', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODQ1MWYwZTEtMWIxZi00MzFmLWI2ZDgtZWMxMmYyZjZmNjhlLnBkZiJ9'),
    'ro2003-4': ('2003-01-21', 'Fe de erratas del Decreto Ejecutivo 3389, R.O. 4', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDc2NjVkMzgtODMyNC00YmJkLWJhYTQtYWFiOGRiMzYxZTc3LnBkZiJ9'),
    'ro2003-25': ('2003-02-19', 'Decreto Ejecutivo 122, R.O. 25', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWU4YjUwODctYzI3ZS00OTI1LTk3NGItMGE5YWQ4YzQ1ZWQ2LnBkZiJ9'),
    'ro2003-68': ('2003-04-24', 'Decreto Ejecutivo 314, R.O. 68', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGRhMGI0NjYtMGRlNC00ODYxLThiMzQtZGI2YjRlNjI0NGY4LnBkZiJ9'),
    'ro2004-251': ('2004-01-14', 'Decreto Ejecutivo 1148, R.O. 251', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzQzMDhiZWYtZDcyNi00OWMxLWEwNWYtNDU3YzUzOGUyZTlmLnBkZiJ9'),
    'ro2004-278': ('2004-02-20', 'Decreto Ejecutivo 1372, R.O. 278', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDg4YWQyMzUtOTM3YS00M2Q1LTk5NDUtOGY1NjY0OTM0YzUzLnBkZiJ9'),
    'ro2004-282': ('2004-03-01', 'Decreto Ejecutivo 1387, R.O. 282', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTlmM2U1OTItZGRiZi00NTk0LTliMjktNDFmOGU2NjIwMzQ5LnBkZiJ9'),
    'ro2004-341': ('2004-05-25', 'Decreto Ejecutivo 1665, R.O. 341', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDZiZWYyOTktY2I5MS00ZTI0LWI3MjMtMzJlMTczOGJlYjliLnBkZiJ9'),
    'ro2004-491': ('2004-12-28', 'Decreto Ejecutivo 2371, R.O. 491', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTUwODNiZjEtMDEwYi00ZmQ1LTgwMTYtZTA5OWFiNTc2YWU1LnBkZiJ9'),
    'ro2005-116': ('2005-10-03', 'Decreto Ejecutivo 526, R.O. 116', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTRkOTY3YTQtNDZiMy00ZmE1LWEyYTAtNjMyZDM0NmU5ZmEzLnBkZiJ9'),
    'ro2006-257': ('2006-04-25', 'Decreto Ejecutivo 1332, R.O. 257', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiM2U5Y2YzYTEtNGUzZC00YTE2LWFlYjEtZTAxYzQ3MDllNWU1LnBkZiJ9'),
    'ro2006-324': ('2006-07-31', 'Decreto Ejecutivo 1653, R.O. 324', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNmE2MTNiZTMtZTUxNi00NWIwLTgwOGMtYTc3YWQ2MTg3MWZlLnBkZiJ9'),
    'ro2007-18': ('2007-02-08', 'Decreto Ejecutivo 8, R.O. 18', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDkyZjQ4ZjItMDZiNS00NDE5LWJjZDktZjdmMTA0Mzc5ZmFmLnBkZiJ9'),
    'ro2007-22': ('2007-02-14', 'Decretos Ejecutivos 5 y 6, R.O. 22', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWFhMzBhZmItYTY3NC00ZGI5LWFiYTAtNjkyNTI0Nzk2OTA1LnBkZiJ9'),
    'ro2007-33': ('2007-03-05', 'Decreto Ejecutivo 117-A, R.O. 33', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzJlMjY5ZDEtODE1Yi00NTJiLTg1MzItZDAzMjYyMjkzNTY0LnBkZiJ9'),
    'ro2007-35': ('2007-03-07', 'Decreto Ejecutivo 131, R.O. 35', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDk4ZTU0YzUtYThhMi00MGYyLWFiODUtODc3NTJhMDJhNTI0LnBkZiJ9'),
    'ro2007-36': ('2007-03-08', 'Decreto Ejecutivo 7, R.O. 36', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDA4YzE4MTYtODI3My00MjY2LWFjOTItYTdiMjIyNjE0ZDE3LnBkZiJ9'),
    'ro2007-37': ('2007-03-09', 'Decreto Ejecutivo 144, R.O. 37', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTFhZDdlZWYtYzFiZS00M2YxLTkxYjEtNmYyYmQ5MmIxYjk4LnBkZiJ9'),
    'ro2007-45': ('2007-03-19', 'Decreto Ejecutivo 159, R.O. 45', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzA1MTMzZDgtZjFlMi00Njc1LThlZTktNTA5ZmE1NjEyNjdlLnBkZiJ9'),
    'ro2007-47': ('2007-03-21', 'Decreto Ejecutivo 171, R.O. 47', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjgwNDZiMmEtZTAxYS00YTlkLWJmOTgtMTk5NzIxNWNiZDExLnBkZiJ9'),
    'ro2007-64': ('2007-04-16', 'Decreto Ejecutivo 242, R.O. 64', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzc4Y2U2MDYtZjQwZi00ZWJhLTg4ZjktMDQyNzYxODJlMThhLnBkZiJ9'),
    'ro2007-110': ('2007-06-21', 'Decreto Ejecutivo 387, R.O. 110', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDA3NWRkZjYtNmIzNS00NDMwLWIwMzktYjg1ZWMxNmVhYjJjLnBkZiJ9'),
    'ro2007-122': ('2007-07-09', 'Decreto Ejecutivo 444, R.O. 122', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTU2MzJlZDctZjFlYS00MjQ4LWI0ZWYtNDRjMWZkNzY5Yjg1LnBkZiJ9'),
    'ro2007-131': ('2007-07-20', 'Decreto Ejecutivo 458, R.O. 131', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzdjNmVkMzUtNDMwYi00MDAyLTg4MDAtMGYyZWIxYjQzMGViLnBkZiJ9'),
    'ro2007-132': ('2007-07-23', 'Decreto Ejecutivo 475, R.O. 132', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDBiYjU0MGYtZmVmOS00MTIxLTgzYmQtNDg5N2JiZGFjYmJmLnBkZiJ9'),
    'ro2007-144': ('2007-08-08', 'Decreto Ejecutivo 494, R.O. 144', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjVjMjUyMGMtNzM5ZC00MzBhLWJiOGItZjMzY2Q3NDM4MmNhLnBkZiJ9'),
    'ro2007-158-S': ('2007-08-29', 'Decreto Ejecutivo 580, Suplemento del R.O. 158', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjFmYmU5NmUtZTNjMS00YmE4LTk1ODYtMGZmMTYxZjIwMjg3LnBkZiJ9'),
    'ro2007-220-S': ('2007-11-27', 'Decreto Ejecutivo 748, Suplemento del R.O. 220', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzYzOThjMTctYzNjNC00ZjVhLWJhNWEtMmUwMjA5Yjc3MzM5LnBkZiJ9'),
    'ro2007-242': ('2007-12-29', 'Decreto Ejecutivo 803, R.O. 242', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiY2IzZjBiNmItMzFiYS00NzJkLTk4NDctZGZlYjYzZjJlOWVkLnBkZiJ9'),
    'ro2008-253': ('2008-01-16', 'Decretos Ejecutivos 848 y 854, R.O. 253', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGUyOGRmN2UtNzJmMC00YzA1LWFjZWQtOTYwZWM4YmZmMWQwLnBkZiJ9'),
    'ro2008-254': ('2008-01-17', 'Decreto Ejecutivo 849, R.O. 254', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGQ1ZDU0NjYtNTk4ZS00Y2FiLWFiZWYtYjIzN2U1MTExZjM1LnBkZiJ9'),
    'ro2008-311': ('2008-04-08', 'Decreto Ejecutivo 980, R.O. 311', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTNmYWY1YWQtY2E3OS00YjlkLTk1MjEtMTY4Mjg4NDkwOWIxLnBkZiJ9'),
    'ro2008-372': ('2008-07-02', 'Decreto Ejecutivo 1153, R.O. 372', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzkzODRlYzEtZjYzZi00YjZhLWIwZDctMmMzODUyNGE4MDc2LnBkZiJ9'),
    'ro2008-378': ('2008-07-10', 'Decreto Ejecutivo 1168, R.O. 378', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTU2ZjY4YjgtNmJmMS00MmQ3LWEyZmItNWQyYjY4ZTA3MDU3LnBkZiJ9'),
    'ro2008-428': ('2008-09-18', 'Decreto Ejecutivo 1318, R.O. 428', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmMzZjVkNzgtZDFmOC00MmYzLWFhOGItNzYwZWVjZjNmYjg5LnBkZiJ9'),
    'ro2008-442': ('2008-10-08', 'Decreto Ejecutivo 1351, R.O. 442', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWE0YTM4OTktN2EwYS00NTVlLWI3ODgtOTQ0ODBmNGU0OGYzLnBkZiJ9'),
    'ro2008-447': ('2008-10-16', 'Decreto Ejecutivo 1367, R.O. 447', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWI2MzEzZWEtNmVhNC00YTk3LWE5MDctM2IzNjIwNWM4ZWRkLnBkZiJ9'),
    'ro2008-482': ('2008-12-05', 'Decreto Ejecutivo 1450, R.O. 482', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiM2UyMDE0YmUtNmFkYS00YTUzLWE3NzItYTNlOTc1NmQ0ZjYzLnBkZiJ9'),
    'ro2008-485': ('2008-12-10', 'Decreto Ejecutivo 1454, R.O. 485', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjQwMzAyMzQtNmM3Zi00OTI0LWFhYjMtYjI4NDc2YTM2NWFlLnBkZiJ9'),
    'ro2009-525': ('2009-02-10', 'Decreto Ejecutivo 1558, R.O. 525', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzkwZDNiNTAtMzg2MC00YWVkLTgyNDQtNjE4MjFkYjlmMzBmLnBkZiJ9'),
    'ro2009-540': ('2009-03-04', 'Decreto Ejecutivo 1588, R.O. 540', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZmUyOWNiYTAtMWY2Yy00OTA0LWE5OTgtYzY5YWNkODY3OGRhLnBkZiJ9'),
    'ro2009-566': ('2009-04-08', 'Decreto Ejecutivo 1633, R.O. 566', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMWU5NjdjMDgtNDA1MC00MDA0LTkxYWEtYWM5MjczOGUyOTkzLnBkZiJ9'),
    'ro2009-626': ('2009-07-03', 'Decreto Ejecutivo 1787, R.O. 626', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNGZhMTczZGMtY2RkMC00OTBiLTk5OTQtODY1ODdjYzljM2Q4LnBkZiJ9'),
    'ro2009-628': ('2009-07-07', 'Decreto Ejecutivo 1795, R.O. 628', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYTE2YTVhY2UtZDVmOS00MmQwLWE1MmYtNzVjOGMxYjQ3NzYyLnBkZiJ9'),
    'ro2009-10': ('2009-08-24', 'Decretos Ejecutivos 8 y 10, R.O. 10', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTVlMWZhNTAtNDY4YS00YzQ0LWEyYTktMzQ4OWM1MDFmZmQ0LnBkZiJ9'),
    'ro2009-36': ('2009-09-29', 'Decreto Ejecutivo 46, R.O. 36', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOGY0ZjI0YzItZmE5ZC00YmRkLTlkNzQtOThhNDRlNjg4ZDg2LnBkZiJ9'),
    'ro2009-52-2S': ('2009-10-22', 'Ley Orgánica de Garantías Jurisdiccionales y Control Constitucional, Segundo Suplemento del R.O. 52', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNDQ2NDNjYWUtMDdiNS00YTI3LWE2YTktYTk5MTUyMmI3OGZlLnBkZiJ9'),
    'ro2009-58-S': ('2009-10-30', 'Decreto Ejecutivo 109, Suplemento del R.O. 58', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjIyMmE3ZTktZTcyMS00ZjBlLTg4ZWQtNTQ4MWU0MTI3OTI1LnBkZiJ9'),
    'ro2010-119': ('2010-01-29', 'Decreto Ejecutivo 221, R.O. 119', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYmM5YmQzOTUtNjQyNy00NzE5LTgzOWQtNzEwNzM3YTg2NDVlLnBkZiJ9'),
    'ro2010-128': ('2010-02-11', 'Decreto Ejecutivo 237, R.O. 128', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzU5YzVjYzEtNjZiZC00N2JkLTliNjYtYWQ2NWZlZjM2MjRkLnBkZiJ9'),
    'ro2010-167': ('2010-04-08', 'Decreto Ejecutivo 296, R.O. 167', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWFmNmQ3N2EtYjRjYy00NjAxLTkyNDctNjRmNjRhYzA1MDZmLnBkZiJ9'),
    'ro2010-205': ('2010-06-02', 'Decreto Ejecutivo 355, R.O. 205', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNjc5ZWFhMGQtNDllNS00OWU2LTk3ZTctZWYxZDc5MDljZDNlLnBkZiJ9'),
    'ro2010-235': ('2010-07-14', 'Decreto Ejecutivo 410, R.O. 235', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMzQyZTg0YWQtOTAzYy00MjhhLTlmYjQtNmJjYjlkMTc1MjE4LnBkZiJ9'),
    'ro2011-433': ('2011-04-25', 'Decreto Ejecutivo 726, R.O. 433', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjNlNzFjOTItYmI4Mi00N2E1LWI2MTItZGI4YjNkYTZjZTJlLnBkZiJ9'),
    'ro2011-468': ('2011-06-13', 'Decreto Ejecutivo 790, R.O. 468', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjkzYjVmMDYtZGMzOC00MzUzLWFlYzEtOGNjNzk3YTM2MDIxLnBkZiJ9'),
    'ro2012-774': ('2012-08-24', 'Decreto Ejecutivo 1269, R.O. 774', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZmFkYjFhZDctNjY5Yy00N2E3LTlhMmEtNDdlODBjMDA0NTBjLnBkZiJ9'),
    'ro2013-960-S': ('2013-05-23', 'Decreto Ejecutivo 1507, Suplemento del R.O. 960', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTZiZmEyZTgtM2ZhMC00MDBlLTlhNDItZjVhYmE4NmNkODQ1LnBkZiJ9'),
    'ro2013-13-S': ('2013-06-12', 'Decreto Ejecutivo 1522, Suplemento del R.O. 13', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTg1ODc1MGYtMjIyZC00NmJhLTk4Y2YtMjlhZWRiMWNjZTQxLnBkZiJ9'),
    'ro2013-14-S': ('2013-06-13', 'Decreto Ejecutivo 3, Suplemento del R.O. 14', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODAwMjdhMWQtNzAxNC00MzkzLWIxYTAtYTBlNmEwOGI0OWFkLnBkZiJ9'),
    'ro2013-19-S': ('2013-06-20', 'Decreto Ejecutivo 25, Suplemento del R.O. 19', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDZiYTE0NTYtMGVhZi00YTliLWJmYWYtMzQzZWFmZDY4ZDBiLnBkZiJ9'),
    'ro2013-44-S': ('2013-07-25', 'Decreto Ejecutivo 31, Suplemento del R.O. 44', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODBkMzk1NzgtNWQxNi00NTcyLWIwNTEtZWJmMjBkYzdkYmZjLnBkZiJ9'),
    'ro2013-57-S': ('2013-08-13', 'Decretos Ejecutivos 46, 47 y 50, Suplemento del R.O. 57', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGQyMTEwOWEtYTUxMS00OTUwLTgzNzUtOWNmNTU2NjY5YjE0LnBkZiJ9'),
    'ro2013-63': ('2013-08-21', 'Decreto Ejecutivo 62, R.O. 63', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMGFjMTk0ZjMtODdkNi00ODE4LWI2NDgtNTQ4YzAyYWY4MjVkLnBkZiJ9'),
    'ro2013-105-S': ('2013-10-21', 'Decreto Ejecutivo 131, Suplemento del R.O. 105', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTFmMDBmYmUtYjhlYy00MmJhLWIyNjMtYTMxNDdlNTViMmExLnBkZiJ9'),
    'ro2013-146-S': ('2013-12-18', 'Decreto Ejecutivo 149, Suplemento del R.O. 146', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNGI0ZDZjYTgtNWUzZS00ZjFhLWFkOWMtODM4ZDhhNWQ2OGY5LnBkZiJ9'),
    'ro2014-262-S': ('2014-06-06', 'Decreto Ejecutivo 339, Suplemento del R.O. 262', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNTJmYzA4MmMtNDYyOS00ZTkzLWJiNGMtNTQxZDFmYzg2OWY2LnBkZiJ9'),
    'ro2014-395-S': ('2014-12-12', 'Decreto Ejecutivo 500, Suplemento del R.O. 395', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzllOWM3N2ItZmMxZS00NmY3LWJhMjUtM2U4NzQ3NjkyYWI4LnBkZiJ9'),
    'ro2015-448': ('2015-02-28', 'Decreto Ejecutivo 578, R.O. 448', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWM4NTAzYjUtMmRiMC00YjhhLWE3MzUtYzZiYjJkM2VjZTU3LnBkZiJ9'),
    'ro2015-475': ('2015-04-08', 'Decreto Ejecutivo 618, R.O. 475', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjAzMGIzOWYtYWFkZi00NWU1LTk3ZjEtMDBiNDA0MGI2MTllLnBkZiJ9'),
    'ro2016-874': ('2016-11-01', 'Decreto Ejecutivo 1197, R.O. 874', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOTQxYWMwNzgtZTg3ZS00N2RmLTg0ZWUtYTIxYjJjNGE2MDJkLnBkZiJ9'),
    'ro2017-989-S': ('2017-04-21', 'Decreto Ejecutivo 1363, Suplemento del R.O. 989', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZDU0MjE4MzUtZmM2MC00NzNjLTgyZTAtYjVkMDk5YjIwNzNiLnBkZiJ9'),
    'ro2017-16-2S': ('2017-06-16', 'Decretos Ejecutivos 5, 6 y 7, Segundo Suplemento del R.O. 16', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZGJkNzExOGMtMDIxNS00ZDIwLWE4NjItODNmMTNiOTEzNTU3LnBkZiJ9'),
    'ro2017-23-S': ('2017-06-27', 'Decreto Ejecutivo 31, Suplemento del R.O. 23', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjJhOWQyZmUtZTBmZS00YTJmLThlMzYtNGU1M2UxNmFiZDE3LnBkZiJ9'),
    'ro2018-234-S': ('2018-05-04', 'Decreto Ejecutivo 373, Suplemento del R.O. 234', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOWNmYjFmOTUtZTU1OC00YWY2LTgzNzEtNDQzNWM1ZjQxYmJjLnBkZiJ9'),
    'ro2018-248-S': ('2018-05-24', 'Decreto Ejecutivo 395, Suplemento del R.O. 248', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjU1NDc2NTUtODY2YS00NDY3LWI4NTQtNjExNjlhOTk3MTZhLnBkZiJ9'),
    'ro2018-255-S': ('2018-06-05', 'Decreto Ejecutivo 399, Suplemento del R.O. 255', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYzUxZGRmMzItOGI5Yi00YzkyLWJkMzEtZmVhZDc2N2I0OTYzLnBkZiJ9'),
    'ro2018-278-2S': ('2018-07-06', 'Decreto Ejecutivo 438, Segundo Suplemento del R.O. 278', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWZkZGMyMzctNWRkMi00YmM3LWE4YTYtMTZlN2Q0ZTQwNTBmLnBkZiJ9'),
    'ro2018-358-S': ('2018-10-30', 'Decreto Ejecutivo 526, Suplemento del R.O. 358', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzExNDg0MDItMjg1MC00MWM1LWE4MzItMzI4MmI4OWI1NDEyLnBkZiJ9'),
    'ro2018-360-S': ('2018-11-05', 'Decreto Ejecutivo 534, Suplemento del R.O. 360', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTMxOTVkODQtNzRjMy00NjFiLWJjODktOTRmMWRhN2RkNDdiLnBkZiJ9'),
    'ro2018-364-S': ('2018-11-09', 'Decreto Ejecutivo 535, Suplemento del R.O. 364', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMThiOGQ2YTEtYzQ0Yy00ZGI2LTk4MDktMjIyODE5Y2Y4ZjQ3LnBkZiJ9'),
    'ro2018-387-S': ('2018-12-13', 'Decretos Ejecutivos 559 y 560, Suplemento del R.O. 387', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMmQ4ZjU1NzUtOTdhMS00ODM3LTlmMTItY2NjN2RmMTMwZWI3LnBkZiJ9'),
    'ro2019-483-S': ('2019-05-08', 'Decreto Ejecutivo 718, Suplemento del R.O. 483', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYWYzNzAzMjEtM2Y1Ni00Zjc3LTllYmMtYWYxNTU1NmZiYmFlLnBkZiJ9'),
    'ro2019-496-S': ('2019-05-28', 'Decreto Ejecutivo 732, Suplemento del R.O. 496', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZWE1N2U4OTAtY2EwOC00M2IxLWIxZWQtNDVlMTg0OGRhZWJkLnBkZiJ9'),
    'ro2020-194-2S': ('2020-04-30', 'Decreto Ejecutivo 1007, Segundo Suplemento del R.O. 194', _SITIO + 'eyJjYXJwZXRhIjogInJvIiwgInV1aWQiOiAiMWQ0NDczYzEtOTRhZC00YTYzLWI5NWUtMWZkOGEzNmY3MzYxLnBkZiJ9'),
    'ro2021-459-7S': ('2021-05-26', 'Decreto Ejecutivo 3, Séptimo Suplemento del R.O. 459', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTY2YzU3YzUtY2UwMy00YmI0LWFjNTktM2YyMThmODAwM2UxLnBkZiJ9'),
    'ro2021-478-4S': ('2021-06-22', 'Decreto Ejecutivo 59, Cuarto Suplemento del R.O. 478', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMDI1MGUxODgtNmFjOS00NmIxLWJiMzktNGExMzJkYzYzZmZkLnBkZiJ9'),
    'ro2022-46-2S': ('2022-04-20', 'Decretos Ejecutivos 381 y 400, Segundo Suplemento del R.O. 46', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzdiNGE3OTMtM2NmYS00ZGZiLTk5MGItODQ1YzE1ZGYwZWE5LnBkZiJ9'),
    'ro2022-217-2S': ('2022-12-27', 'Decreto Ejecutivo 608, Segundo Suplemento del R.O. 217', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNWM4ZmJiNGUtNzE0MS00MzVmLThkMTgtYTVkYmNkZjEzZjU0LnBkZiJ9'),
    'ro2023-235-2S': ('2023-01-23', 'Decreto Ejecutivo 641, Segundo Suplemento del R.O. 235', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMTdjMDk1YmUtNzFiOC00OGQ2LWE0NjYtNWQ5NDUyNjkzYzA0LnBkZiJ9'),
    'ro2025-154-7S': ('2025-10-29', 'Decreto Ejecutivo 194, Séptimo Suplemento del R.O. 154', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiYjQzNDViZjYtMWI3Mi00MzhkLTg0ZTQtMzQyOTIzZjA3MzQxLnBkZiJ9'),
    'ro2014-263-S': ('2014-06-09', 'Decreto Ejecutivo 338, Suplemento del R.O. 263 (texto según el Segundo Suplemento del R.O. 529, 01/04/2024)', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiZTFkYTRlNDUtZGNkYi00NTE5LWI2ODEtYzFhNTYzOTBkMzA1LnBkZiJ9'),
    'ro2015-428-S': ('2015-01-30', 'Decreto Ejecutivo 546, Suplemento del R.O. 428 (ejemplar del Registro Civil)', 'https://www.registrocivil.gob.ec/wp-content/uploads/2015/04/DECRETO%20EJECUTIVO%20No.%20546.pdf'),
    'ro2010-351-S': ('2010-12-29', 'Código Orgánico de la Producción, Comercio e Inversiones, Suplemento del R.O. 351', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiODk5N2JjYTAtOTQ3MC00NWNlLWFjYjktZTZhN2RmNDRkMzRiLnBkZiJ9'),
    'ro2014-180-S': ('2014-02-10', 'Código Orgánico Integral Penal, Suplemento del R.O. 180', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiMjkwYzMxODUtNTY0OC00MzNjLTk1ZDEtZDg0NjY1NDc5NWI0LnBkZiJ9'),
    'ro2015-506-S': ('2015-05-22', 'Código Orgánico General de Procesos, Suplemento del R.O. 506', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiOGZmZjFhOTEtYWFiYi00YjE0LTllYzEtODkxODAxYjk3MTQ2LnBkZiJ9'),
    '100-2S': ('2013-10-14', 'Ley reformatoria a la LOSNCP, Segundo Suplemento del R.O. 100', c.DOCS['100-2S'][2]),
    'ro2026-312-4S': ('2026-06-24', 'Decretos Ejecutivos 425, 426 y 427, Cuarto Suplemento del R.O. 312', _SITIO + 'eyJjYXJwZXRhIjoicm8iLCJ1dWlkIjoiNzY3MjA4NzctNDhiZi00NDY2LWE1ZDktOGI1MjAxMzkwZDM3LnBkZiJ9'),
    '31-2S': ('2017-07-07', 'Código Orgánico Administrativo, Segundo Suplemento del R.O. 31', c.DOCS['31-2S'][2]),
}
c.DOCS.update({k: v for k, v in MIOS.items() if k not in c.DOCS})

# Desde cuándo rige cada decreto, según su disposición final: el día de la firma, o el día en que terminó el plazo de la fusión que lo condicionaba.
DESDE = {
    'ro2004-251': '2003-12-03', 'ro2004-491': '2004-12-16', 'ro2005-116': '2005-09-20', 'ro2006-257': '2006-04-07', 'ro2006-324': '2006-07-10', 'ro2007-18': '2007-01-15',
    'ro2007-33': '2007-02-15', 'ro2007-35': '2007-02-23', 'ro2007-45': '2007-03-06', 'ro2007-64': '2007-03-30', 'ro2007-110': '2007-06-11', 'ro2007-122': '2007-06-27', 'ro2007-131': '2007-07-05',
    'ro2007-132': '2007-07-09', 'ro2007-144': '2007-07-25', 'ro2007-220-S': '2007-11-14', 'ro2008-253': '2008-01-03', 'ro2008-254': '2008-01-03', 'ro2008-311': '2008-03-25', 'ro2008-428': '2008-09-09',
    'ro2008-482': '2008-11-24', 'ro2008-485': '2008-11-27', 'ro2009-525': '2009-01-27', 'ro2009-540': '2009-02-18', 'ro2009-566': '2009-03-20', 'ro2009-628': '2009-06-22', 'ro2009-10': '2009-08-13',
    'ro2010-119': '2010-01-14', 'ro2010-128': '2010-01-28', 'ro2010-167': '2010-03-24', 'ro2010-205': '2010-05-20', 'ro2013-960-S': '2013-05-08', 'ro2013-13-S': '2013-05-17', 'ro2013-14-S': '2013-05-30',
    'ro2013-19-S': '2013-06-12', 'ro2013-44-S': '2013-06-24', 'ro2013-57-S': '2013-07-22', 'ro2013-63': '2013-08-05', 'ro2013-105-S': '2013-10-08', 'ro2014-262-S': '2014-05-16', 'ro2014-395-S': '2014-11-26',
    'ro2015-428-S': '2015-01-14', 'ro2015-448': '2015-02-13', 'ro2015-475': '2015-03-17', 'ro2017-16-2S': '2017-05-24', 'ro2017-23-S': '2017-06-14', 'ro2018-234-S': '2018-04-19', 'ro2018-248-S': '2018-05-15',
    'ro2018-278-2S': '2018-06-14', 'ro2018-358-S': '2018-09-21', 'ro2018-360-S': '2018-10-03', 'ro2018-364-S': '2018-10-11', 'ro2021-459-7S': '2021-05-24', 'ro2022-46-2S': '2022-03-30',
    'ro2022-217-2S': '2022-11-29', 'ro2023-235-2S': '2023-01-06',
    'ro2014-180-S': '2014-08-10', 'ro2015-506-S': '2016-05-22', '31-2S': '2018-07-07',
    # «Una vez concluido el proceso»: vale el último día del plazo, contado desde la firma.
    'ro2018-255-S': '2018-09-07',  # 90 días que el Decreto 471 amplió 30 más desde el 08/08/2018 (R.O. 357-S, 29/10/2018, página 7)
    'ro2018-387-S': '2019-01-13',  # 60 días desde el 14/11/2018
    'ro2019-483-S': '2019-08-09',  # 120 días desde el 11/04/2019
    'ro2019-496-S': '2019-08-11',  # 90 días desde el 13/05/2019
    'ro2020-194-2S': '2020-05-03',  # 60 días desde el 04/03/2020
}
ENERGIA, INTERIOR = '2022-05-31', '2022-08-23'  # 30 días hábiles desde el 14/04/2022 y 100 desde el 30/03/2022, sin contar feriados nacionales


# ---------- leer ----------

_FOLIO = re.compile(r'\d{1,3}|(?:\d{1,3} ?[-–—]+ ?)?(?:(?:\w+ )?Suplemento ?[-–—]+ ?)?Registro Oficial ?(?:N\S{0,2} ?\d+)? ?(?:[-–—]+ ?.*\d{4})?(?: ?[-–—]+ ?\d{1,3})?|(?:\d{1,3} ?[-–—]+ ?)?(?:Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo),? \d+º? de \w+ del? \d{4}(?: ?[-–—]+ ?\d{1,3})?|'
                    r'(?:\w+ )?Suplemento ?[-–—]+ ?Registro Oficial N\S{0,2} ?\d+|Documento con posibles errores digitalizado.*|No imprima este documento.*', re.I)
_PAGINAS = {}


def _hoja(clave, n):
    """Renglones de una página, como `cambios_rgbienes.renglones`, pero sin sacar las imágenes del PDF (en algunos tardan minutos) y quitando solo el folio."""
    if (clave, n) in _PAGINAS:
        return _PAGINAS[clave, n]
    import pymupdf
    filas = []
    with lector.UNO, pymupdf.open(c.FUENTES / (f'{clave}.pdf' if clave.startswith('ro') else f'ro-{clave}.pdf')) as doc:
        p = doc[n - 1]
        bloques, medio = p.get_text('dict', flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)['blocks'], p.rect.width / 2
        cajas = [r['bbox'] for b in bloques for r in b.get('lines', [])]
        corrido = sum(x[0] < medio - 40 and x[2] > medio + 40 for x in cajas) > 0.25 * len(cajas)
        for b in bloques:
            for r in b.get('lines', []):
                t = g._letras(''.join(s['text'] for s in r['spans']))
                x0, y0, x1, y1 = r['bbox']
                if not t or r['dir'] != (1.0, 0.0) or (y0 < 90 or y1 > p.rect.height - 70) and _FOLIO.fullmatch(t):
                    continue
                if any(abs(f[1] - y0) < 3 and f[0] - 1.5 <= x0 and x1 <= f[2] + 1.5 for f in filas):
                    continue
                negra = sum(len(s['text']) for s in r['spans'] if 'Bold' in s['font'] or s['flags'] & 16) > len(t) * 0.8
                if filas and abs(filas[-1][1] - y0) < 3 and -1 <= x0 - filas[-1][2] < 200 and (corrido or x0 > medio - 8) == (corrido or filas[-1][6]):
                    a = filas[-1]
                    filas[-1] = (a[0], a[1], x1, max(a[3], y1), f'{a[4]} {t}', a[5] and negra, a[6])
                else:
                    filas.append((x0, y0, x1, y1, t, negra, not corrido and x0 > medio - 8))
    _PAGINAS[clave, n] = filas
    return filas


@contextlib.contextmanager
def _ligera(desde, hasta):
    antes = g.renglones
    g.renglones = lambda clave: {n: _hoja(clave, n) for n in range(desde, hasta + 1)}
    try:
        yield
    finally:
        g.renglones = antes


TRANSCRITAS = ['erjafe']  # el reglamento de `cambios_ralrti.py` agrega las suyas


def _transcrita(clave):
    for norma in TRANSCRITAS:
        archivo = c.FUENTES / f'transcripcion-{norma}-{clave}.txt'
        if archivo.is_file():
            return archivo.read_text('utf8')


def parrafos(clave, desde, hasta):
    t = _transcrita(clave)
    if t is None:
        with _ligera(desde, hasta):
            return g.parrafos(clave, desde, hasta)
    hojas, sale = re.split(r'\[\[p(\d+)\]\]\n', t), []
    for n, h in zip(map(int, hojas[1::2]), hojas[2::2]):
        for i, x in enumerate(filter(None, h.split('\n'))):
            if desde <= n <= hasta:
                if not i and sale and not re.search(r'[.:;”"]$', sale[-1][1]):  # sigue de la página anterior
                    sale[-1] = (sale[-1][0], f'{sale[-1][1]} {x}', False)
                else:
                    sale.append((n, x, False))
    return sale


def pasaje(clave, empieza, termina=None, desde=1, hasta=None, cual=None, incluye=False):
    """(página, texto) entre dos marcas de una publicación; `desde` y `hasta` son las páginas donde está."""
    junto, inicio = '', []
    for n, t, _ in parrafos(clave, desde, hasta or desde):
        inicio.append((len(junto), n))
        junto += t + '\n'
    halladas = list(re.finditer(g.l._flexible(empieza), junto))
    if not halladas or len(halladas) != 1 and cual is None:
        raise ValueError(f'{clave}, página {desde}: «{empieza[:70]}» aparece {len(halladas)} veces')
    a, b = halladas[cual or 0].start(), len(junto)
    if termina:
        m = re.compile(g.l._flexible(termina)).search(junto, a + len(empieza) // 2)
        if not m:
            raise ValueError(f'{clave}, página {desde}: no se halló el final «{termina[:70]}»')
        b = m.end() if incluye else m.start()
    return next(n for i, n in reversed(inicio) if i <= a), _limpio(junto[a:b])


def _limpio(t):
    """Quita las comillas con las que el decreto encierra el texto nuevo."""
    t = re.sub(r'^[“"\s]+', '', t.strip())
    if t.count('”') > t.count('“') or t.count('"') % 2:
        t = re.sub(r'\s*[”"]\s*\.?\s*$', '', t)
    return _guiones(t.strip())


def _guiones(t):
    return re.sub(r'(?<=[A-ZÁÉÍÓÚÑ]{3})- (?=[A-ZÁÉÍÓÚÑ]{3})', '', t)


_ART = re.compile(r'^(?:Artículo|Art\.) (\d+)(?:\.\s?-|-|\.)\s*')
_TITULO = re.compile(r'[^a-z]{6,}')


def partes(clave, desde, hasta, empieza, fin, titulos=()):
    """[{num, texto, pagina, ubicacion}] de una publicación con artículos seguidos."""
    sale, dentro, ubicacion, titulo_antes = [], False, '', False
    for n, bloque, centro in parrafos(clave, desde, hasta):
        for t in re.split(r'\s(?=Art\. \d+\.- [A-ZÁÉÍÓÚÑ]{4})', bloque):
            if not dentro:
                dentro = t.startswith(empieza)
                continue
            if t.startswith(fin):
                return sale
            m = _ART.match(t)
            if m:
                sale.append({'num': m[1], 'texto': f'Art. {m[1]}.- ' + _guiones(t[m.end():]), 'pagina': n, 'ubicacion': ubicacion})
            elif _TITULO.fullmatch(t) or centro and not re.match(r'[A-Z]+\.-', t):
                ubicacion = f'{ubicacion} {t}' if titulo_antes else t
                titulo_antes = True
                continue
            else:
                sale[-1]['texto'] += '\n' + t
            titulo_antes = False
    raise ValueError(f'{clave}: no se halló el cierre «{fin}»')


# ---------- piezas ----------

SECRETARIAS, INN15, INN17, INN50, INN117 = 'Art. innumerado después del 16', 'Art. innumerado después del 15 ({})', 'Art. innumerado después del 17.2 ({})', 'Art. innumerado después del 50 ({})', 'Art. innumerado después del 117'


def _epigrafe(t):
    m = re.match(r'Art\. [\d.]+-\s*([A-ZÁÉÍÓÚÑ][^.:;]{3,150}?)\s?\.(?:\s?-|$|\s)|Art\. \(\.\.\.\)\.-\s*([A-ZÁÉÍÓÚÑ][^.:;]{3,150}?)\s?\.\s?-', t.split('\n')[0])
    if m and len((m[1] or m[2]).split()) <= 20:
        return (m[1] or m[2]).strip()
    m = re.match(r'Art\. [\d.]+-\s*([A-ZÁÉÍÓÚÑ ,]{10,}):', t)
    return m[1].strip() if m else ''


class Estatuto(g.Reglamento):
    ROTULO = 'Art.'
    lee = staticmethod(pasaje)
    MIOS, DESDE = MIOS, DESDE

    def _version(self, clave, texto, pagina, manual):
        v = c.Norma._version(clave, texto, pagina, manual)
        fecha, nombre, url = self.MIOS[clave]
        v = {k: x for k, x in v.items() if k not in ('desde', 'publicado')}
        v['fuente'].update(nombre=nombre, url=url)
        return {'desde': self.DESDE.get(clave, fecha), **({'publicado': fecha} if clave in self.DESDE else {}), **v}

    def _nueva(self, num, etiqueta, texto, clave, *resto):
        super()._nueva(num, etiqueta, texto, clave, *resto)
        self.parte(etiqueta)['epigrafe'] = _epigrafe(texto) if etiqueta.startswith('Art') else ''

    def poner(self, num, clave, pagina, texto, manual=False):
        antes = self.parte(num)['epigrafe']
        super().poner(num, clave, pagina, texto, manual)
        self.parte(num)['epigrafe'] = _epigrafe(texto) or (antes if manual else '')
        self.parte(num)['derogado'] = False

    def guardar(self):
        antes = {k: c.DOCS[k] for k in self.fuentes}
        try:
            for k in antes:
                dict.__setitem__(c.DOCS, k, self.MIOS[k])
            for p in self.partes:  # cada artículo, en orden de fecha
                dias = [v['desde'] for v in p['versiones']]
                if dias != sorted(dias):
                    raise ValueError(f"{self.sigla} {p['etiqueta']}: versiones sin orden {dias}")
            self.fuentes.sort(key=lambda k: self.MIOS[k][0])
            return super().guardar()
        finally:
            dict.update(c.DOCS, antes)

    def exige(self, clave, pagina, orden):
        """La orden de reforma tiene que estar en esa página."""
        if not re.search(g.l._flexible(orden), '\n'.join(t for _, t, _ in parrafos(clave, pagina, pagina))):
            raise ValueError(f'{clave}: la orden «{orden[:70]}» no está en la página {pagina}')

    def cambia(self, num, clave, pagina, orden, *pares, veces=1):
        """Cambia unas palabras; `orden` es como empieza la orden de reforma en esa página."""
        self.exige(clave, pagina, orden)
        for viejo, nuevo in pares:
            self.cambiar(num, clave, pagina, viejo, nuevo, veces)

    def letra(self, num, clave, pagina, orden, letra, texto):
        """Cambia la letra completa. Texto vacío la quita."""
        self.exige(clave, pagina, orden)
        self.lineas(num, clave, pagina, letra, texto)

    def suma_letra(self, num, clave, pagina, orden, tras, texto):
        self.exige(clave, pagina, orden)
        self.lineas(num, clave, pagina, tras, texto, 'despues')

    def en_toda(self, clave, pagina, orden, *pares, salvo=()):
        """Cambio general de nombres: «donde diga X, dirá Y»."""
        self.exige(clave, pagina, orden)
        for p in self.partes:
            viejo = nuevo = p['versiones'][-1]['texto']
            for a, b in pares:
                nuevo = re.sub(a, b, nuevo)
            if nuevo != viejo and not p['derogado'] and p['num'] not in salvo:
                self.poner(p['num'] or p['etiqueta'], clave, pagina, nuevo, True)

    def desde_dia(self, num, clave, pagina, texto, dia):
        """Versión que rige desde un día propio, distinto del resto de su publicación."""
        p = self.parte(num)
        v = self._version(clave, texto.strip(), pagina, True)
        v['desde'] = dia
        p['versiones'].append(v)
        if clave not in self.fuentes:
            self.fuentes.append(clave)
        self.fecha = max(self.fecha, self.MIOS[clave][0])

    def inn(self, tras, etiqueta, clave, pagina, texto):
        """Artículo sin número."""
        t = re.sub(r'^Art(?:[íi]culo)?\.?\s?-?\s*(?:…|\.\s?\.\s?\.*|\.{2,})?\s?\.*\s?-?\s*["“]?', 'Art. (...).- ', texto, count=1)
        if t.count('”') > t.count('“'):
            t = re.sub(r'”(\.?)$', r'\1', t)
        self._nueva('', etiqueta, t, clave, pagina, self.parte(tras)['ubicacion'], tras)

    def pone(self, num, clave, empieza, termina, tras=None, **k):
        pagina, t = pasaje(clave, empieza, termina, **k)
        t, veces = re.subn(r'^(?:Artículo|Art)\.?\s*\d+(?:[.-]\d+)?\s*\.?\s?-?\s*', f'Art. {num}.- ', t, count=1)
        if not veces:
            raise ValueError(f'{clave} {num}: el pasaje empieza con «{t[:60]}»')
        if tras:
            return self._nueva(num, f'Art. {num}', t, clave, pagina, self.parte(tras)['ubicacion'], tras)
        return self.poner(num, clave, pagina, t)

    def anotar(self, num, clave, pagina, texto, dia=None):
        fuentes, fecha = list(self.fuentes), self.fecha
        super().anotar(num, clave, pagina, texto)
        self.fuentes, self.fecha = fuentes if clave in fuentes else [*fuentes, clave], fecha  # un aviso no es una reforma
        self.parte(num)['nota'].update(nombre=self.MIOS[clave][1], url=self.MIOS[clave][2], desde=dia or self.DESDE.get(clave, self.MIOS[clave][0]))


# ---------- 2002 ----------

def _original():
    k = 'ro2002-536'
    n = Estatuto('ERJAFE', NOMBRE, k)
    for x in partes(k, 2, 15, 'ESTATUTO DEL REGIMEN', 'Dado en el Palacio'):
        n._nueva(x['num'], f"Art. {x['num']}", x['texto'], k, x['pagina'], f"Libro 1 · {x['ubicacion']}")
    return n


def _decreto_2772(n):
    k = 'ro2002-616'
    n.exige(k, 3, 'Art. 1.- En el literal i) del artículo 11')
    n.cambiar('11', k, 3, ' que dupliquen funciones y actividades o cuya naturaleza haya dejado de ser prioritaria e indispensable para el desarrollo nacional o que no presten una atención eficiente y oportuna a las demandas de la sociedad;',
              pasaje(k, ', así como dictar las regulaciones', 'Art. 2.- En el artículo 11', 3)[1].rstrip('".') + ';')
    n.lineas('11', k, 3, -1, pasaje(k, 'm) Designar y remover al Subsecretario Jurídico', 'Art. 3.- En el literal c)', 3)[1], 'despues')
    n.cambiar('15', k, 3, 'El Director y los asesores de la Dirección General de Asesoría serán designados y removidos por el Presidente de la República a petición del Secretario General de la Administración;',
              pasaje(k, 'Los asesores de la Subsecretaría Jurídica', 'Art. 4.- En el literal i)', 3)[1].rstrip('".') + ';')
    n.cambia('15', k, 3, 'Art. 4.- En el literal i) del artículo 15, sustitúyase', ('Ministerio de Finanzas y Crédito Público', 'Ministerio de Economía y Finanzas'))
    n.letra('16', k, 3, 'Art. 5.- En el artículo 16, sustitúyanse', 'd) ', pasaje(k, 'd) Ministerio de Economía y Finanzas', 'i) Ministerio', 3)[1])
    n.letra('16', k, 3, 'i) Ministerio de Comercio Exterior', 'i) ', pasaje(k, 'i) Ministerio de Comercio Exterior', 'Art. 6.- Agréguese', 3)[1])
    n.cambia('21', k, 3, 'Art. 6.- Agréguese a continuación del artículo 21', ('Ministro de Economía y Finanzas.', 'Ministro de Economía y Finanzas' + pasaje(k, ', siempre que ello implique', 'Art. 7.-', 3)[1]))
    n.cambia('22', k, 3, 'Art. 7.- En el artículo 22', ('se regirán en su estructura por', 'se regirán en su estructura según sus normas de creación y por'), ('reglamentos orgánicos funcionales.', 'reglamentos orgánicos funcionales o reglamentos orgánicos por procesos.'))
    n.cambia('24', k, 3, 'Art. 8.- En el artículo 24 suprímase', ('la de Galápagos y Pichincha habrá', 'la de Galápagos habrá'))
    n.inciso_de('24', k, 0, 'En la Provincia de Pichincha, las competencias', 'Art. 9.- El artículo 25', 'despues', desde=3)
    n.poner('25', k, 3, 'Art. 25.- ' + pasaje(k, 'REQUISITOS.- Para ser Gobernador', 'Art. 10.- En el artículo 44', 3)[1])
    n.cambia('44', k, 3, 'Art. 10.- En el artículo 44, suprímase', (' que ejerzan funciones de dirección, ejecución, consultoría, asesoramiento o cualquier otra atribución', ''))
    n.inciso_de('55', k, 0, 'Los delegados de las autoridades y funcionarios', 'Art. 12.- En el artículo 61', 'despues', desde=3)
    n.lineas('61', k, 3, 0, 'Art. 61.- ' + pasaje(k, 'OPORTUNIDAD Y REQUISITOS.- Si la avocación', 'Art. 13.- En el primer', 3)[1], cuantos=2)
    n.cambia('86', k, 3, 'Art. 13.- En el primer inciso del artículo 86', ('peticiones o imputaciones', 'peticiones o impugnaciones'))
    n.poner('87', k, 4, 'Art. 87.- ' + pasaje(k, 'INCOMPETENCIA.- Frente a las peticiones', 'Art. 15.- El segundo', 4)[1])
    n.inciso_de('97', k, 1, 'La lesividad deberá ser declarada mediante Decreto Ejecutivo', 'Art. 16.- En el artículo 104', cuantos=2, desde=4)
    n.cambia('104', k, 4, 'Art. 16.- En el artículo 104 sustitúyase la palabra "plazo" por "hábiles"', ('quince días plazo contados', 'quince días hábiles contados'))
    n.cambia('105', k, 4, 'Art. 17.- En el artículo 105 sustitúyase', ('dentro del plazo de quince días', 'dentro del término de quince días'))
    n.cambia('113', k, 4, 'Art. 18.- En el primer inciso del artículo 113', ('en el plazo de siete días', 'en el término de siete días'))
    n.cambia('119', k, 4, 'Art. 19.- En el artículo 119', ('un plazo de diez días', 'un término de diez días'))
    n.poner('122', k, 4, 'Art. 122.- ' + pasaje(k, 'PREVALENCIA.- Ninguna disposición administrativa', 'Art. 21.- A continuación', 4)[1])
    n.inciso_de('130', k, 0, 'Están legitimados para interponer esta petición', 'Art. 22.- El primer inciso', 'despues', desde=4)
    n.lineas('136', k, 4, 0, 'Art. 136.- ' + pasaje(k, 'COMPETENCIA.- Sin perjuicio de lo dispuesto', 'Art. 23.- El literal c)', 4)[1].rstrip('".'))
    n.lineas('136', k, 4, 'c) ', 'c) ' + pasaje(k, 'Las sentencias expedidas con ocasión', 'Art. 24.- Después del artículo 137', 4)[1])
    n.exige(k, 4, 'deróganse los artículos 138 y 139')
    for num in ('138', '139'):
        n.deroga(num, k, 4, f'Art. {num}.- Derogado por el Decreto Ejecutivo 2772.')
    pagina, t = pasaje(k, 'Disposición Transitoria.- De conformidad con lo dispuesto', 'Art. 26.- El presente decreto', 4)
    n._nueva('', 'Disposición transitoria del Decreto 2772', t, k, pagina, 'Disposición transitoria', '137')


def _decreto_3389(n):
    k = 'ro2002-733'
    n.exige(k, 4, 'se sustituyen los artículos 100 al 140 del Estatuto')
    libro = 'Libro II PROCEDIMIENTO ADMINISTRATIVO COMUN DE LA FUNCION EJECUTIVA · '
    for x in partes(k, 4, 21, 'Libro II', 'Disposiciones finales'):
        num, donde = x['num'], libro + x['ubicacion'].replace('PROCEDIMIENTO ADMINISTRATIVO COMUN DE LA FUNCION EJECUTIVA ', '')
        if int(num) <= 140:
            n.poner(num, k, x['pagina'], x['texto'])
            n.parte(num)['ubicacion'] = donde
        else:
            n._nueva(num, f'Art. {num}', x['texto'], k, x['pagina'], donde, str(int(num) - 1))
    n.deroga('Disposición transitoria del Decreto 2772', k, 4, 'Sin vigencia desde el Decreto Ejecutivo 3389, que sustituyó los artículos 100 al 140, entre los que estaba, y puso sus propias disposiciones transitorias.')
    previa = '215'
    for clase, nombre, empieza, termina in (('final', 'Primera', 'PRIMERA.- Las normas procesales', 'SEGUNDA.- El Presidente'), ('final', 'Segunda', 'SEGUNDA.- El Presidente', 'TERCERA.- El Presidente'), ('final', 'Tercera', 'TERCERA.- El Presidente', 'Disposiciones transitorias'),
                                            ('transitoria', 'Primera', 'PRIMERA.- Régimen transitorio', 'SEGUNDA.- Se crea el Sistema'), ('transitoria', 'Segunda', 'SEGUNDA.- Se crea el Sistema', 'No. 125')):
        pagina, t = pasaje(k, empieza, termina, 21, 22)
        etiqueta = f'Disposición {clase} {nombre}'
        n._nueva('', etiqueta, t.replace('procedimientos. A\nlos', 'procedimientos. A los'), k, pagina, 'Disposiciones finales' if clase == 'final' else 'Disposiciones transitorias', previa)
        previa = etiqueta


# ---------- 2003 a 2006 ----------

def _hasta_2006(n):
    k = 'ro2003-4'
    n.exige(k, 40, 'en el artículo 111, donde se lee "ciudadanos", debe leerse "ciudadanos o interesados"')
    n.poner('111', k, 40, re.sub(r'\bciudadanos\b', 'ciudadanos o interesados', n.texto('111')), True)
    n.cambia('173', k, 40, 'En el artículo 173 donde se lee "130 y 131"', ('130 y 131', '129, 130 y 131'))
    k = 'ro2003-25'
    marcas = ['Art.- ... Declaración Juramentada', 'Art. “Las Administraciones Públicas', 'Art. Cualquier ciudadano', 'Art. Reconócese', 'SISTEMA ANTICORRUPCION']
    for i in range(4):
        pagina, t = pasaje(k, marcas[i], marcas[i + 1], 4)
        n.inn(INN50.format(i) if i else '50', INN50.format(i + 1), k, pagina, t)
    n.cambia('16', 'ro2003-68', 2, 'Artículo 1.- En el Art. 16, letra e)', ('Ministerio de Educación, Cultura, Deportes y Recreación', 'Ministerio de Educación y Culturas'))
    n.suma_letra('16', 'ro2004-251', 2, 'Art. 3.- En el Art. 16 del Estatuto', 'o) ', '...) Secretaría General de la Presidencia de la República.')
    n.suma_letra('16', 'ro2004-278', 6, 'Artículo 6.- En el artículo 16 del Estatuto', '...) Secretaría General', '... Secretaría Nacional de Planificación y Desarrollo.')
    k = 'ro2004-282'
    n.pone('15', k, 'Art. 15.- ATRIBUCIONES DEL SECRETARIO GENERAL', 'Art. 4.- Deróganse', desde=2, hasta=3)
    n.exige(k, 3, 'a) El último inciso del artículo 14 del Estatuto')
    n.lineas('14', k, 3, -1, '')
    n.letra('16', k, 3, 'b) El artículo 3 del Decreto Ejecutivo N° 1148', '...) Secretaría General', '')
    k = 'ro2004-341'
    pagina, t = pasaje(k, 'La máxima autoridad de la unidad de asesoría jurídica', 'Art. 2.- Deróganse', 17)
    n.lineas('195', k, pagina, -1, '3. ' + t, 'despues')
    n.letra('16', 'ro2004-491', 5, 'Art. 1.- En el artículo 16, sustitúyase la denominación del literal g)', 'g) ', 'g) Ministerio de Trabajo y Empleo;')
    n.cambia('15', 'ro2005-116', 4, 'suprímase en la letra d), a continuación del punto seguido, desde "Los asesores" hasta "Pública"',
             (' Los asesores de la Subsecretaría General Jurídica de la Presidencia de la República serán designados y removidos por el Secretario General de la Administración Pública', ''))
    # Decreto 1332
    k = 'ro2006-257'
    n.pone('13', k, 'Art. 13.- SECRETARIA GENERAL', '“Art. 14.- DEL MINISTRO', desde=4, hasta=5)
    n.pone('14', k, 'Art. 14.- DEL MINISTRO', '"Art. 15.- ATRIBUCIONES', desde=4, hasta=5)
    n.pone('15', k, 'Art. 15.- ATRIBUCIONES DEL MINISTRO', 'Art. 2.- A continuación del artículo 15', desde=5)
    for i, (a, b) in enumerate((('Art....- Dependerán de la Secretaría', '“Art...- El Subsecretario'), ('Art...- El Subsecretario General', 'Art. 3.- En el artículo 16')), 1):
        pagina, t = pasaje(k, a, b, 5)
        n.inn('15' if i == 1 else INN15.format(1), INN15.format(i), k, pagina, t)
    n.letra('16', k, 5, 'Art. 3.- En el artículo 16 del Estatuto', '... Secretaría Nacional de Planificación', '')
    n.letra('11', k, 5, 'Art. 4.- Sustitúyase el literal m) del artículo 11', 'm) ', pasaje(k, 'm) Designar y remover', 'Art. 5.- Sustitúyase', 5)[1])
    n.en_toda(k, 6, 'Art. 6.- En todo el texto del Estatuto', (r'(?<!Ministro - )\bSecretario General de la Administración Pública', 'Ministro - Secretario General de la Administración Pública'))
    # Decreto 1653
    k = 'ro2006-324'
    pagina, t = pasaje(k, 'Art. 13.- SECRETARIA GENERAL', 'Art. 2.- En el artículo 14', 7)
    n.lineas('13', k, pagina, 0, t)
    n.cambia('14', k, 7, 'Art. 2.- En el artículo 14 del Estatuto', ('con los demás Ministros', 'con los Ministros'))
    n.en_toda(k, 8, 'Art. 5.- En todo el texto del Estatuto', (r'\bMinistro ?- ?Secretario General de la Administración Pública', 'Secretario General de la Administración Pública'), (r'MINISTRO ?- ?SECRETARIO GENERAL', 'SECRETARIO GENERAL'))


# ---------- 2007 a 2009 ----------

AREAS = '17.4'  # «Áreas de trabajo»: nació en 2007 con el número 17.2 y desde el Decreto 109 lleva el 17.4
_SECRETARIAS_109 = ((r'\bSecretaría General (?:de la|de) Administración Pública(?! y Comunicación)', 'Secretaría Nacional de la Administración Pública'), (r'\bSecretario General de la Administración Pública', 'Secretario Nacional de la Administración Pública'),
                    (r'\bSecretaría General de Comunicación', 'Secretaría Nacional de Comunicación'), (r'\bSecretaría General Jurídica de la Presidencia de la República', 'Secretaría Nacional Jurídica'),
                    (r'\bSecretario General Jurídico de la Presidencia de la República', 'Secretario Nacional Jurídico'))


def _hasta_2009(n):
    n.letra('16', 'ro2007-18', 5, 'Art. 10.- Sustitúyese la letra f) del artículo 16', 'f) ', 'f) Ministerio de Transporte y Obras Públicas;')
    n.suma_letra('16', 'ro2007-22', 4, 'Art. 2. Refórmase el artículo 16', 'o) ', 'p) Ministerio del Deporte;')
    n.suma_letra('16', 'ro2007-22', 4, 'Art. 5. Refórmase el artículo 16', 'p) ', 'q) Ministerio de Cultura')
    k = 'ro2007-33'
    pagina, t = pasaje(k, 'r) Ministerio de Coordinación de la Producción', 'Art. 2.- Agréguese', 5)
    n.lineas('16', k, pagina, -1, t, 'despues')
    n.pone('17.1', k, 'Art. 17.1.- Ministerios de coordinación', 'Art. 17.2.- Areas', '17', desde=5)
    pagina, t = pasaje(k, 'Art. 17.2.- Areas de trabajo', 'Art. 17.3. Secretarías', 5)
    n._nueva(AREAS, f'Art. {AREAS}', t, k, pagina, n.parte('17')['ubicacion'], '17.1')
    n.pone('17.3', k, 'Art. 17.3. Secretarías técnicas', 'Art. 3.- Se sustituye', '17.1', desde=5)
    n.inciso_de('17', 'ro2007-35', 0, 'Los Ministros de Estado, dentro de la esfera', 'Artículo 2.- El presente decreto', 'despues', desde=9)
    n.cambia('16', 'ro2007-45', 6, 'Refórmase el literal e) del artículo 16', ('Ministerio de Educación y Culturas', 'Ministerio de Educación'))
    k = 'ro2007-36'
    for letra, sigue in (('b) ', '“h) '), ('h) ', '“i) '), ('i) ', 'Artículo 2.- Suprímase')):
        n.lineas('16', k, 5, letra, pasaje(k, letra + 'Ministerio de', sigue, 5)[1] + ';')
    n.cambia('16', 'ro2007-37', 7, 'Artículo 1.- Refórmase el artículo 1 del Decreto No. 7', ('Ministerio de Industrialización y Competitividad', 'Ministerio de Industrias y Competitividad'))
    n.cambia('189', 'ro2007-47', 8, 'Artículo 1.- En el artículo 189 número 2', (' Si el recurso se fundamenta en alguna de las causas de nulidad de pleno derecho previstas en el artículo 130 de este estatuto, la ejecución del acto se suspenderá inmediatamente con la presentación del recurso.', ''))
    _areas_2007(n)
    k = 'ro2007-110'
    pagina, t = pasaje(k, 'Art. .- Dependerán de la Secretaría', 'DISPOSICION TRANSITORIA PRIMERA', 10)
    n.poner(INN15.format(1), k, pagina, re.sub(r'^Art\. \.-', 'Art. (...).-', t))
    k = 'ro2007-132'
    n.letra('16', k, 9, 'Artículo 10.- Refórmase el artículo 16', 'j) ', 'j) Ministerio de Minas y Petróleos;')
    n.lineas('16', k, 9, -1, 'x) Ministerio de Electricidad y Energía Renovable', 'despues')
    n.exige('ro2007-144', 6, 'Art. 4.- En el Art. 16 del Estatuto')
    n.lineas('16', 'ro2007-144', 6, -1, 'y) Ministerio del Litoral', 'despues')
    k = 'ro2007-158-S'
    n.exige(k, 5, 'Artículo 7.- Sustitúyase en el artículo 16')
    n.en_toda(k, 5, 'Artículo 6.- En los reglamentos, decretos, acuerdos', (r'\bMinisterio de Bienestar Social', 'Ministerio de Inclusión Económica y Social'))
    n.exige('ro2007-220-S', 4, 'Art. 10.- En el artículo 16 del Estatuto')
    n.lineas('16', 'ro2007-220-S', 4, -1, '... Ministerio de Justicia y Derechos Humanos', 'despues')
    n.pone('211', 'ro2007-242', 'Art. 211.- Indemnización', 'Art. 2.- El presente decreto', desde=5)
    k = 'ro2008-253'
    n.letra('16', k, 7, 'Art. 1- Refórmase el literal d) de artículo 16', 'd) ', 'd) Ministerio de Finanzas;')
    n.en_toda(k, 7, 'Art. 2.- En todo cuerpo normativo hasta con un nivel jerárquico de decreto ejecutivo', (r'\bMinisterio de Economía y Finanzas', 'Ministerio de Finanzas'))
    n.en_toda(k, 6, 'En consecuencia, en todas las disposiciones estatutarias y reglamentarias', (r'\bSecretaría General de la Administración Pública(?! y Comunicación)', 'Secretaría General de la Administración Pública y Comunicación'))
    n.exige('ro2008-254', 7, 'Art. 7.- En el artículo 16 del Estatuto')
    n.lineas('16', 'ro2008-254', 7, -1, 'aa.) Ministerio de Coordinación de los Sectores Estratégicos', 'despues')
    k = 'ro2008-311'
    n.inciso_de('17.1', k, 1, 'De igual manera, los Ministerios Coordinadores', 'Art. 2.- A continuación', 'despues', desde=9)
    n.inciso_de('17.3', k, 0, 'Exceptúase de lo dispuesto en el inciso precedente', 'DISPOSICION TRANSITORIA', 'despues', desde=9)
    n.lineas(AREAS, 'ro2008-372', 6, 1, pasaje('ro2008-372', 'El Ministerio Coordinador de la Política Económica concertará', 'Art. 2.- De la ejecución', 6)[1])
    n.letra('17.1', 'ro2008-378', 5, 'Art. 4.- Elimínese el párrafo segundo del artículo uno, ubicado a continuación del artículo diecisiete', 'De lo dispuesto en el inciso precedente', '')
    k = 'ro2008-428'
    n.inciso_de('17.1', k, 1, 'De igual manera, los Ministerios Coordinadores', 'Art. 2.- Sustitúyase', desde=7)
    n.inciso_de('17.3', k, 1, 'Exceptuase de lo dispuesto', 'Disposición Transitoria', desde=7)
    k = 'ro2008-442'
    n.lineas('209', k, 6, 0, 'Art. 209.- ' + pasaje(k, 'De la responsabilidad patrimonial.- Para', 'Art. 2.- Refórmase', 6)[1])
    n.pone('212', k, 'Art. 212.- Acción judicial', 'Art. 3.- El presente decreto', desde=6)
    k = 'ro2008-447'
    n.cambia('25', k, 2, 'Art. 1.- En el artículo 25', ('mayor de 30 años', 'mayor de 25 años'))
    n.cambia('32', k, 2, 'Art. 2.- En el artículo 32', ('al menos 30 años', 'al menos 25 años'))
    n.cambia('36', k, 2, 'Art. 3.- En el artículo 36', ('más de veinte y cinco años', 'más de 21 años'))
    n.cambia('40', k, 3, 'Art. 4.- En el artículo 40', ('al menos veinte y cinco años', 'al menos 21 años'))
    _areas_2009(n)
    k = 'ro2009-10'
    n.suma_letra('16', k, 6, 'Artículo 5.- Añádase en el artículo 16', 'aa.) ', 'ab) Ministerio de Telecomunicaciones y de la Sociedad de la Información')
    n.letra('16', k, 9, 'Art. 7.- Sustitúyase la letra g) del artículo 16', 'g) ', 'g) Ministerio de Relaciones Laborales;')
    k = 'ro2009-36'
    n.letra('16', k, 6, 'Artículo 1.- Reemplazar las letras j) y r)', 'j) ', pasaje(k, 'j) Ministerio de Recursos', 'r) Ministerio', 6)[1])
    n.lineas('16', k, 6, 'r) ', pasaje(k, 'r) Ministerio de Coordinación', 'Artículo 2.- En el primer', 6)[1])
    n.cambia(AREAS, k, 6, 'Artículo 2.- En el primer inciso del artículo 17.2', ('Ministerio Coordinador de la Producción, Competitividad y Comercialización', 'Ministerio de Coordinación de la Producción, Empleo y Competitividad'), ('en el área productiva', 'en las áreas productiva y de comercio exterior'),
             (' y Ministerio de Trabajo y Empleo.', ', Ministerio de Trabajo y Empleo, Secretaría Nacional de Ciencia y Tecnología, Instituto Ecuatoriano de Propiedad Intelectual y Consejo Nacional de Capacitación y Formación Profesional.'))
    n.cambia(AREAS, k, 6, 'Artículo 3.- En el tercer inciso del artículo 17.2', ('Secretaría del Migrante.', 'Secretaría del Migrante y Ministerio de Agricultura, Ganadería, Acuacultura y Pesca.'))
    n.en_toda('ro2009-52-2S', 37, 'Primera.- En todas las disposiciones legales donde se diga “Tribunal Constitucional”', (r'\bdel Tribunal Constitucional', 'de la Corte Constitucional'))
    _decreto_109(n)


def _inciso(n, i, clave, pagina, orden, *pares):
    """Cambia unas palabras solo en el inciso `i` del artículo de las áreas de trabajo."""
    n.exige(clave, pagina, orden)
    x = n.texto(AREAS).split('\n')
    for viejo, nuevo in pares:
        if x[i].count(viejo) != 1:
            raise ValueError(f'{clave}: «{viejo}» aparece {x[i].count(viejo)} veces en el inciso {i + 1}')
        x[i] = x[i].replace(viejo, nuevo)
    n.poner(AREAS, clave, pagina, '\n'.join(x), True)


_PUEBLOS, _PLAN, _IESS = 'Secretaría de Pueblos, Movimientos Sociales y Participación Ciudadana', 'Secretaría Nacional de Planificación y Desarrollo', 'Instituto Ecuatoriano de Seguridad Social'


def _areas_2007(n):
    k = 'ro2007-64'
    _inciso(n, 1, k, 7, 'Art. 1.- En el segundo inciso del artículo 17.2', ('Banco Nacional de Fomento.', f'Banco Nacional de Fomento, e {_IESS}.'))
    _inciso(n, 2, k, 7, 'Art. 2.- En el tercer inciso', (', y Ministerio de Economía.', f', Ministerio de Economía y Finanzas, {_PUEBLOS}, Secretaría de Solidaridad Ciudadana, Secretaría del Migrante, e {_IESS}.'))
    _inciso(n, 3, k, 7, 'Art. 3.- En el cuarto inciso', ('Secretaría General de la Administración Pública.', f'Secretaría General de la Administración Pública, y {_PUEBLOS}.'))
    _inciso(n, 5, k, 7, 'Art. 4.- En el sexto inciso', (f'{_PLAN}.', f'{_PLAN}, y {_PUEBLOS}.'))
    k = 'ro2007-122'
    n.inciso_de('17.1', k, 0, 'De lo dispuesto en el inciso precedente', 'Art. 2.- En el tercer inciso', 'despues', desde=8)
    _inciso(n, 2, k, 8, 'Art. 2.- En el tercer inciso', (f'{_IESS}.', f'{_IESS}, Ministerio de Agricultura, Ganadería, Acuacultura y Pesca.'))
    for i, final in ((1, f'{_IESS}.'), (3, f'{_PUEBLOS}.'), (4, 'Ministerio de Salud.')):
        _inciso(n, i, 'ro2007-131', 5, 'Artículo 1.- Agregar al final del segundo, cuarto y quinto incisos del Art. 17.2', (final, f'{final[:-1]}, {_PLAN}.'))


def _areas_2009(n):
    """Órdenes de noviembre de 2008 a julio de 2009 sobre los artículos 17.1 a 17.3 y las letras del 16."""
    k = 'ro2008-482'
    n.lineas('17.1', k, 5, 1, pasaje(k, 'Se exceptúa de lo dispuesto en el inciso anterior', 'Art. 2.- Reemplácese', 5)[1])
    n.lineas(AREAS, k, 5, 0, 'Art. 17.2.- Areas de trabajo.- ' + pasaje(k, 'El Ministerio Coordinador de la Producción concertará', 'Art. 3.- Reemplácese', 5)[1])
    n.inciso_de('17.3', k, 1, 'Exceptúase de lo dispuesto en el inciso precedente', 'Art. 4.- Fusiónese', desde=5)
    k = 'ro2008-485'
    _inciso(n, 1, k, 6, 'Art. 1.- En el segundo inciso del artículo 17.2', ('Banco Ecuatoriano de Desarrollo, ', ''))
    _inciso(n, 2, k, 6, 'Art. 2.- En el tercer inciso', ('Ministerio de Agricultura, Ganadería, Acuacultura y Pesca.', 'Ministerio de Agricultura, Ganadería, Acuacultura y Pesca y Banco Ecuatoriano de Desarrollo.'))
    _inciso(n, 5, k, 6, 'Art. 3.- En el sexto inciso', (f', y {_PUEBLOS}.', f', {_PUEBLOS}, Ministerio de Justicia y Derechos Humanos.'))
    k = 'ro2009-525'
    n.letra('16', k, 5, 'Art. 1.- Sustitúyanse las letras i) y r) del artículo 16', 'i) ', 'i) Ministerio de Industrias;')
    n.lineas('16', k, 5, 'r) ', 'r) Ministerio de Coordinación de la Producción, Competitividad y Comercialización;')
    n.cambia('17.1', k, 5, 'Art. 2.- Sustitúyase en el segundo inciso del artículo 17.1', ('de la Producción, de Patrimonio', 'de la Producción, Competitividad y Comercialización de Patrimonio'))
    _inciso(n, 0, k, 5, 'Art. 3.- Reemplácese en el primer inciso', ('Ministerio Coordinador de la Producción', 'Ministerio Coordinador de la Producción, Competitividad y Comercialización'), ('Ministerio de Industrias y Competitividad', 'Ministerio de Industrias'))
    k = 'ro2009-540'
    _inciso(n, 1, k, 6, 'Art. 1.- En el segundo inciso', ('Instituto Ecuatoriano de Crédito Educativo y Becas.', 'Instituto Ecuatoriano de Crédito Educativo y Becas, Banco Central del Ecuador y Banco del Estado.'))
    _inciso(n, 2, k, 6, 'Art. 2.- En el tercer inciso', ('Banco Ecuatoriano de Desarrollo', 'Banco del Estado'))
    k = 'ro2009-566'
    n.letra('16', k, 5, 'Art. 1.- Sustitúyase la letra i) del artículo 16', 'i) ', 'i) Ministerio de Industrias y Productividad;')
    _inciso(n, 0, k, 5, 'Art. 2.- Reemplácese en el primer inciso', ('Ministerio de Industrias,', 'Ministerio de Industrias y Productividad,'))
    n.en_toda('ro2009-628', 6, 'Art. 2.- Cámbiase la denominación', (r'\bSecretaría General de la Administración Pública y Comunicación', 'Secretaría General de la Administración Pública'))
    k = 'ro2009-626'
    n.letra('16', k, 5, 'Art. 1.- En el artículo 16, reemplazar las letras u) y v)', 'u) ', 'u) Ministerio de Coordinación de Seguridad;')
    n.lineas('16', k, 5, 'v) ', 'v) Ministerio de Coordinación de Patrimonio; y')
    _inciso(n, 0, k, 5, 'Art. 2.- En el primer inciso', (' y Corporación Aduanera Ecuatoriana.', ', Corporación Aduanera Ecuatoriana y Ministerio de Trabajo y Empleo.'))
    _inciso(n, 1, k, 5, 'Art. 3.- En el inciso segundo', (f'{_IESS} e ', ''), (' y Banco del Estado.', ', Banco del Estado, Banco del Afiliado y Banco del Pacífico.'))
    _inciso(n, 2, k, 5, 'Art. 4.- En el inciso tercero', ('Ministerio de Finanzas, ', ''), (f'{_PUEBLOS}, ', ''), (f', e {_IESS}, Ministerio de Agricultura, Ganadería, Acuacultura y Pesca y Banco del Estado.', '.'))
    _inciso(n, 3, k, 5, 'Art. 5.- En el cuarto inciso', ('Seguridad Interna y Externa', 'Seguridad'), (f'Secretaría General de la Administración Pública, y {_PUEBLOS}, {_PLAN}.', f'Ministerio de Justicia y Derechos Humanos y {_PLAN}.'))
    _inciso(n, 4, k, 5, 'Art. 6.- En el quinto inciso', ('Patrimonio Natural y Cultural', 'Patrimonio'), ('Ministerio de Turismo, ', ''), (' y Ministerio de Salud,', ''), (f'{_PLAN}.', f'{_PLAN} e Instituto Nacional Galápagos.'))
    _inciso(n, 5, k, 5, 'Art. 7.- En el sexto inciso', ('Ministerio de Justicia y Derechos Humanos.', 'Ministerio de Justicia y Derechos Humanos e Instituto para el Ecodesarrollo de la Región Amazónica Ecuatoriana.'))
    n.lineas(AREAS, k, 5, -1, pasaje(k, 'Los Ministros Coordinadores informarán', 'Art. 9.- El presente', 5)[1], 'despues')


def _decreto_109(n):
    k = 'ro2009-58-S'
    n.pone('10.1', k, 'Art. 10.1.- FORMAS', 'Art. 10.2.- ATRIBUCIONES', '10', desde=6)
    n.pone('10.2', k, 'Art. 10.2.- ATRIBUCIONES', 'Art. 2.- En el artículo 15', '10.1', desde=6, hasta=7)
    n.exige(k, 7, 'Art. 2.- En el artículo 15 cámbiese la frase')
    n.lineas('15', k, 7, 'o) ', 'o.1) Coordinar con los ministerios coordinadores la realización de las acciones, actividades y proyectos de corto plazo.', 'despues')
    n.exige(k, 7, 'Art. 3.- Elimínese los artículos 17.1, 17.3, reenumérese el artículo 17.2 por 17.4')
    n.pone('17.1', k, 'Art. 17.1.- De los Ministerios Sectoriales', 'Art. 17.2.- De las Secretarías', desde=7)
    n.pone('17.2', k, 'Art. 17.2.- De las Secretarías Nacionales', 'Art. 17.3.- De los Ministerios', '17.1', desde=7)
    n.pone('17.3', k, 'Art. 17.3.- De los Ministerios de Coordinación', 'Art. 17.5.- Secretarías', desde=7)
    n.cambiar(AREAS, k, 7, 'Art. 17.2.- Areas de trabajo', 'Art. 17.4.- Areas de trabajo')
    n.pone('17.5', k, 'Art. 17.5.- Secretarías Técnicas', 'Art. 4.- En todas las disposiciones', AREAS, desde=7)
    n.en_toda(k, 7, 'Art. 4.- En todas las disposiciones normativas donde conste', *_SECRETARIAS_109, (r'SECRETARIO GENERAL DE LA ADMINISTRACION PUBLICA', 'SECRETARIO NACIONAL DE LA ADMINISTRACION PUBLICA'), (r'SECRETARIA GENERAL DE LA ADMINISTRACION PUBLICA', 'SECRETARIA NACIONAL DE LA ADMINISTRACION PUBLICA'))
    n.exige(k, 8, 'Art. 5.- Derógase la Disposición Final Segunda')
    n.deroga('Disposición final Segunda', k, 8, 'Disposición final Segunda.- Derogada por el Decreto Ejecutivo 109.')


# ---------- 2010 a 2017 ----------

def _hasta_2017(n):
    _inciso(n, 1, 'ro2010-119', 5, 'Art. 1.- En el segundo inciso del artículo 17.4', (' y Banco del Pacífico.', ', Banco del Pacífico y Corporación del Seguro de Depósitos.'))
    # El Decreto 237 suprime el Ministerio del Litoral y deroga el Decreto 494, que había puesto la letra y).
    n.letra('16', 'ro2010-128', 5, 'Artículo 5.- Deróguese el Decreto Ejecutivo No. 494', 'y) ', '')
    _inciso(n, 0, 'ro2010-167', 5, 'Art. 1.- En el primer inciso del artículo 17.4', ('Ministerio de Trabajo y Empleo, ', ''),
            (' y Consejo Nacional de Capacitación y Formación Profesional.', ', Consejo Nacional de Capacitación y Formación Profesional, Instituto Nacional de Contratación Pública, Ministerio de Transporte y Obras Públicas, y Ministerio de Relaciones Laborales.'))
    k = 'ro2010-205'
    n.letra('15', k, 5, 'Artículo 2.- Suprímase la letra k) del artículo 15', 'k) ', '')
    n.letra('15', k, 5, 'Artículo 6.- En el artículo 15 del Estatuto', 'j) ', '')
    n.lineas('15', k, 5, 'g) ', pasaje(k, 'g) Expedir acuerdos', 'Artículo 7.- Créase', 5)[1].rstrip('".') + ';')
    pagina, t = pasaje(k, 'Artículo...- Dependerán de la Secretaría Nacional', 'Artículo 6.- En el artículo 15', 5)
    n.poner(INN15.format(1), k, pagina, re.sub(r'^Artículo\.\.\.-', 'Art. (...).-', t))
    n.letra('11', k, 5, 'Artículo 8.- Sustitúyase la letra m) del artículo 11', 'm) ', pasaje(k, 'm) Designar y remover', 'Artículo 9.- En el Decreto', 5)[1].rstrip('".') + '.')
    k = 'ro2010-235'
    n.letra('16', k, 5, 'Artículo 7.- Sustitúyase en el artículo 16', 'a) ', 'a) Ministerio del Interior;')
    n.lineas('16', k, 5, 'w) ', 'w) Ministerio de Coordinación de la Política y Gobiernos Autónomos Descentralizados;')
    n.lineas('16', k, 5, '... Ministerio de Justicia', 'z) Ministerio de Justicia, Derechos Humanos y Cultos.')
    n.en_toda(k, 5, 'Artículo 6.- En los reglamentos, acuerdos, resoluciones', (r'\bMinisterio de Justicia y Derechos Humanos', 'Ministerio de Justicia, Derechos Humanos y Cultos'))
    n.en_toda('ro2010-351-S', 43, 'TERCERA.- En toda disposición legal y reglamentaria donde diga: “Corporación Aduanera Ecuatoriana”', (r'\bCorporación Aduanera Ecuatoriana', 'Servicio Nacional de Aduana del Ecuador'))
    # Decreto 726
    k = 'ro2011-433'
    n.pone('15', k, 'Artículo 15.- ATRIBUCIONES', 'Artículo 2.- Dependerán', desde=3, hasta=4)
    n.pone('17.3', k, 'Artículo 17-3.- De los Ministerios de Coordinación', 'TÍTULO IV', desde=5, hasta=6)
    n.exige(k, 9, 'SEGUNDA.- Agréguese en el artículo 16 del Estatuto')
    n.lineas('16', k, 9, 'ab) ', 'ac) Ministerio de Coordinación de Conocimiento y Talento Humano.', 'despues')
    n.pone('13', k, 'Art. 13.- SECRETARÍA NACIONAL', 'CUARTA.- Sustitúyase', desde=9)
    n.pone('14', k, 'Art. 14.- DEL SECRETARIO NACIONAL', 'QUINTA.- En el literal d)', desde=9, hasta=10)
    n.cambia('10.1', k, 10, 'QUINTA.- En el literal d) del artículo 10-1', ('Solo podrán ser creados por ley;', 'Solo podrán ser creados por ley. Exceptúese de esta disposición al Consejo Nacional de la Administración Pública;'))
    n.exige(k, 10, 'SEGUNDA: Derógase en el Estatuto')
    n.deroga(INN15.format(1), k, 10, 'Art. (...).- Derogado por el Decreto Ejecutivo 726.')
    n.inciso_de('10.1', 'ro2011-468', -1, 'h).- Servicio.- Organismo público', 'DISPOSICIÓN TRANSITORIA', 'despues', desde=4)
    n.cambia('98', 'ro2012-774', 6, 'Artículo único.- En el artículo 98', (' hasta tres años después de la vigencia de éste', ''))
    k = 'ro2013-960-S'
    n.en_toda(k, 3, 'Artículo 5.- Refórmase el Decreto Ejecutivo No. 5', (r'\bMinisterio de Cultura(?! y Patrimonio)', 'Ministerio de Cultura y Patrimonio'))
    n.letra('16', k, 4, 'Segunda.- Suprímase la letra v) del artículo 16', 'v) ', '')
    n.letra(AREAS, k, 4, 'Primera.- Suprímase el inciso quinto del artículo 17-4', 'El Ministro Coordinador de Patrimonio', '')
    k = 'ro2013-13-S'
    n.cambia('24', k, 5, 'Tercera.- En el primer inciso del Artículo 24', (' pero dependerá en el ejercicio de sus funciones del Ministro de Gobierno.', ', dependerá en el ejercicio de sus funciones del Ministerio del Interior y coordinará sus acciones con la Secretaría Nacional de la Gestión de la Política.'))
    n.letra('16', k, 5, 'Primera.- Derógase la letra w) del Artículo 16 y las letras l) y p) del Artículo 26', 'w) ', '')
    for letra in ('l) ', 'p) '):
        n.lineas('26', k, 5, letra, '')
    n.letra(AREAS, k, 5, 'Segunda.- Derógase el inciso sexto del Artículo 17.4', 'El Ministro Coordinador de la Política concertará', '')
    k = 'ro2013-14-S'
    n.lineas('13', k, 3, 0, 'Art. 13.- ' + pasaje(k, 'SECRETARÍA NACIONAL DE LA ADMINISTRACIÓN PÚBLICA.- La', 'Artículo 2.- Sustitúyase', 3)[1])
    k = 'ro2013-19-S'
    n.letra('16', k, 16, 'Primera.- En el Artículo 16 del Estatuto', 'b) ', 'b) Ministerio de Relaciones Exteriores y Movilidad Humana.')
    n.exige(k, 17, 'y) Ministerio de Comercio Exterior.')
    n.lineas('16', k, 17, 'x) ', 'y) Ministerio de Comercio Exterior.', 'despues')
    n.en_toda(k, 17, 'Segunda.- En el Estatuto del Régimen Jurídico y Administrativo de la Función Ejecutiva, donde diga', (r'\bMinisterio de Relaciones Exteriores, Comercio e Integración', 'Ministerio de Relaciones Exteriores y Movilidad Humana'))
    n.cambia('10.1', 'ro2013-44-S', 8, 'Disposición Reformatoria: En la letra h) del Artículo 10.1', ('en materia tributaria central, aduanera y de contratación pública', 'en materia tributaria central, de contratación pública, seguridad y contratación de obra de infraestructura y gestión inmobiliaria de la administración pública central e institucional'))
    k = 'ro2013-57-S'
    n.lineas('13', k, 4, 1, pasaje(k, 'La Secretaría Nacional de la Administración Pública establecerá las políticas, metodologías', 'Disposición Derogatoria.- Derógase la letra p)', 4)[1])
    n.letra('15', k, 4, 'Disposición Derogatoria.- Derógase la letra p) del Artículo 15', 'p) ', '')
    n.letra('15', k, 4, 'Artículo 2.- Reenumérense las letras u) y v)', 'v) ', 'w) ' + next(x for x in n.texto('15').split('\n') if x.startswith('v) '))[3:])
    n.lineas('15', k, 4, 'u) ', 'v) ' + next(x for x in n.texto('15').split('\n') if x.startswith('u) '))[3:])
    n.lineas('15', k, 4, 't) ', pasaje(k, 'u) Expedir acuerdos de autorización', 'Artículo 2.- Reenumérense', 4)[1].rstrip('".') + ';', 'despues')
    n.letra('15', k, 8, 'Disposición Derogatoria.- Derógase la letra q) del Artículo 15', 'q) ', '')
    _decreto_62(n)
    n.letra(SECRETARIAS, 'ro2013-105-S', 9, 'Artículo 1.- Sustitúyase el numeral 7 del artículo innumerado', '7. ', '7. Secretaría de Educación Superior, Ciencia, Tecnología e Innovación;')
    n.en_toda('100-2S', 8, 'TERCERA.- Sustitúyase la denominación del Instituto Nacional de Contratación Pública', (r'\bInstituto Nacional de Contratación Pública', 'Servicio Nacional de Contratación Pública'))
    n.cambia('15', 'ro2013-146-S', 7, 'suprimiéndose en la letra r) las palabras', (' y de la Presidencia de la República;', ';'))
    n.pone('17.3', 'ro2014-262-S', 'Artículo 17-3.- De los Ministerios de Coordinación', 'Artículo 3.- Refórmese', desde=5)
    # Decreto 338: su publicación no se consigue. El texto de la letra h) sale de la cita que hace el Segundo Suplemento del R.O. 529 (01/04/2024), página 25.
    pagina, t = pasaje('ro2024-529-2S', 'h) Servicio.- Organismo público encargado', 'Que el artículo 11, literal h)', 25)
    n.lineas('10.1', 'ro2014-263-S', pagina, 'h).- ', re.sub(r'[”"]?;?$', '', t))
    k = 'ro2014-180-S'
    n.en_toda(k, 121, 'PRIMERA: Sustitúyanse en todas las disposiciones del ordenamiento jurídico nacional en lo que diga', (r'\bdel Código Penal', 'del Código Orgánico Integral Penal'))
    n.anotar(INN50.format(2), k, 121, 'El Código Orgánico Integral Penal mandó cambiar el nombre «Código Penal» por el suyo en todas las normas, sin ajustar los números: el artículo 213 que aquí se cita es del Código Penal anterior.')
    k = 'ro2014-395-S'
    n.exige(k, 4, 'sustitúyase el texto de la letra g)')
    n.lineas('16', k, 4, 'g) ', 'g) Ministerio del Trabajo.')
    n.en_toda(k, 4, 'Disposición General.- En el Decreto Ejecutivo No. 10', (r'\bMinisterio de Relaciones Laborales', 'Ministerio del Trabajo'))
    k = 'ro2015-428-S'
    n.pone('117', k, 'Artículo 117.- Régimen de fedatarios', 'Artículo 2.- Añádase', desde=6)
    pagina, t = pasaje(k, 'Artículo... .- Potestad administrativa', 'El presente Decreto Ejecutivo entrará', 6)
    n.inn('117', INN117, k, pagina, t)
    k = 'ro2015-448'
    n.letra('16', k, 10, 'En la letra j) sustitúyanse las palabras', 'j) ', 'j) Ministerio de Hidrocarburos;')
    n.lineas('16', k, 10, 'ac) ', 'ad) Ministerio de Minería', 'despues')
    k = 'ro2015-475'
    pagina, t = pasaje(k, 'Tercera.- Las entidades y organismos autónomos', 'Artículo 2.- El presente Decreto', 2, 3)
    n._nueva('', 'Disposición general Tercera', t, k, pagina, 'Disposiciones generales', '215')
    k = 'ro2015-506-S'
    n.exige(k, 62, '1. “Código de Procedimiento Civil”; “Ley de la Jurisdicción Contencioso Administrativa”')
    n.cambiar('207', k, 62, 'Código de Procedimiento Civil', 'Código Orgánico General de Procesos')
    n.anotar('207', k, 62, 'El Código Orgánico General de Procesos mandó cambiar el nombre «Código de Procedimiento Civil» por el suyo, sin ajustar los números: el artículo 450 que aquí se cita es del Código de Procedimiento Civil anterior.')
    k = 'ro2016-874'
    n.exige(k, 5, '1.- En el artículo el artículo 13 suprímanse los incisos segundo y tercero')
    n.poner('13', k, 5, n.texto('13').split('\n')[0], True)
    n.cambia('14', k, 5, '2.- En el artículo 14, suprímanse', (' y Jefe del Consejo Nacional de la Administración Pública', ''))
    pagina, t = pasaje(k, 'Artículo 15.- Corresponde al Secretario Nacional', '4.- Sustitúyase el último inciso', 5, 6)
    n.poner('15', k, pagina, 'Art. 15.- ' + t.split('.- ', 1)[1])
    n.inciso_de(INN50.format(3), k, -1, 'Las denuncias recibidas por las instituciones públicas', '5- Sustitúyase', desde=6, cual=0)
    n.inciso_de(INN50.format(4), k, 1, 'Las denuncias recibidas por las instituciones públicas', 'Artículo 5.- En el Decreto', desde=6, cual=1)
    n.cambia('24', 'ro2017-989-S', 17, 'ÚNICA: En el artículo 24 del Estatuto', ('incluyendo la de Galápagos ', ''))
    _mayo_2017(n)


def _decreto_62(n):
    k = 'ro2013-63'
    n.letra('10.1', k, 6, 'Artículo 1.- Sustitúyase el texto de la letra g) del Artículo 10.1', 'g) ', pasaje(k, 'g) Secretaría Técnica.- Organismo público', 'Artículo 2.- Añádase', 6)[1])
    pagina, t = pasaje(k, 'Artículo ... .- La Función Ejecutiva se organiza en las Secretarías', 'Artículo 3.- Sustitúyase', 6, 7)
    n.inn('16', SECRETARIAS, k, pagina, t)
    n.pone('17.2', k, 'Artículo 17.2.- De las Secretarías Nacionales', 'Artículo 4.- Añádanse', desde=7)
    pagina, t = pasaje(k, 'Artículo ... .- De las Secretarías Generales', '"Artículo ... .- De las Secretarías.-', 7)
    n.inn('17.2', INN17.format(1), k, pagina, t)
    pagina, t = pasaje(k, 'Artículo ... .- De las Secretarías.-', 'Artículo 5.- Sustitúyase', 7)
    n.inn(INN17.format(1), INN17.format(2), k, pagina, t)
    n.pone('17.5', k, 'Artículo 17.5.- Secretario Técnico', 'Disposición General.- En todas', desde=7)


def _mayo_2017(n):
    """Decretos 5, 6 y 7."""
    k = 'ro2017-16-2S'
    n.exige(k, 7, 'a.- Los artículos 13, 14 y 15.')
    for num in ('13', '14', '15'):
        n.deroga(num, k, 7, f'Art. {num}.- Derogado por el Decreto Ejecutivo 5.')
    n.exige(k, 7, 'b.- El artículo innumerado añadido luego del artículo 15')
    n.deroga(INN15.format(2), k, 7, 'Art. (...).- Derogado por el Decreto Ejecutivo 5.')
    n.letra('16', k, 9, '1.- En la letra h) sustitúyanse las palabras', 'h) ', 'h) Ministerio de Agricultura y Ganadería;')
    n.lineas('16', k, 9, 'ad) ', 'ae) Ministerio de Acuacultura y Pesca.', 'despues')
    n.exige(k, 12, 'PRIMERA.- Deróguese las letras r), s), t), u) aa) y cc) del artículo 16 y el artículo 17-3')
    for letra in ('r) ', 's) ', 't) ', 'u) ', 'aa.) ', 'ac) '):  # el decreto dice «cc)», que nunca existió: la del ministerio que suprime es la ac)
        n.lineas('16', k, 12, letra, '')
    n.lineas('16', k, 12, 'd) ', 'd) Ministerio de Economía y Finanzas;')
    n.deroga('17.3', k, 12, 'Art. 17.3.- Derogado por el Decreto Ejecutivo 7.')
    n.inciso_de('24', 'ro2017-23-S', 1, 'En todos los cuerpos normativos', 'Este Decreto entrará', 'despues', desde=4)


# ---------- 2018 a 2025 ----------

def _suma_secretaria(n, clave, pagina, orden, texto):
    n.exige(clave, pagina, orden)
    n.lineas(SECRETARIAS, clave, pagina, -1, texto, 'despues')


def _hasta_2025(n):
    k = 'ro2018-234-S'
    n.letra('16', k, 12, '1. En el artículo 16 sustitúyase la letra e)', 'e) ', 'e) Ministerio de Educación y Deporte;')
    n.letra('16', k, 12, '2. En el artículo 16 suprímase la letra p)', 'p) ', '')
    n.en_toda(k, 11, 'PRIMERA.- En la normativa vigente en donde se haga referencia al “Ministerio del Deporte”', (r'\bMinisterio de Educación(?! y Deporte)', 'Ministerio de Educación y Deporte'))
    k = 'ro2018-248-S'
    n.letra('11', k, 6, 'PRIMERA.- Reemplazar el literal m) del Art. 11', 'm) ', pasaje(k, 'm) Designar y remover a las máximas', 'SEGUNDA.- Suprimir', 6)[1])
    n.letra(SECRETARIAS, k, 6, 'SEGUNDA.- Suprimir el numeral 1 del artículo innumerado', '1. ', '')
    n.lineas(SECRETARIAS, k, 6, -1, '... Las demás Secretarías que el Presidente de la República creare en uso de sus atribuciones', 'despues')
    k = 'ro2018-278-2S'
    n.letra('16', k, 24, '1. En el artículo 16 sustitúyase la letra e)', 'e) ', 'e) Ministerio de Educación;')
    n.en_toda(k, 24, 'b) Sustitúyase en toda la norma la denominación', (r'\bMinisterio de Educación y Deporte', 'Ministerio de Educación'))
    _suma_secretaria(n, k, 24, '2. En el artículo innumerado agregado a continuación del artículo 16', '... Secretaría del Deporte')
    k = 'ro2018-255-S'
    n.letra('16', k, 5, '1. En el artículo 16 sustitúyase la letra j)', 'j) ', 'j) Ministerio de Energía y Recursos Naturales No Renovables;')
    n.exige(k, 5, '2. En el artículo 16 suprímanse las letras x) y ad)')
    for letra in ('x) ', 'ad) '):
        n.lineas('16', k, 5, letra, '')
    n.letra(SECRETARIAS, 'ro2018-358-S', 7, 'suprímase el numeral 8 del artículo innumerado', '8. ', '')
    n.letra(SECRETARIAS, 'ro2018-360-S', 9, '1. En el artículo innumerado a continuación del artículo 16 suprímase el numeral 9', '9. ', '')
    n.letra(SECRETARIAS, 'ro2018-364-S', 3, '1. En el artículo agregado a continuación del artículo 16', '4. ', '')
    k = 'ro2018-387-S'
    n.letra('16', k, 11, '1. En el artículo 16 sustitúyase la letra y)', 'y) ', pasaje(k, 'y) Ministerio de Producción', '2. En el artículo 16', 11)[1].rstrip('”.'))
    n.exige(k, 11, '2. En el artículo 16 suprímase las letras i), y ae)')
    for letra in ('i) ', 'ae) '):
        n.lineas('16', k, 11, letra, '')
    n.en_toda(k, 10, 'SEGUNDA.- Una vez concluido el proceso de fusión por absorción, en la normativa vigente en donde se haga referencia', (r'\bMinisterio de Industrias y Productividad', 'Ministerio de Producción, Comercio Exterior, Inversiones y Pesca'))
    n.letra('16', k, 16, '1. En el artículo 16 suprímase el literal z)', 'z) ', '')
    _suma_secretaria(n, k, 16, '2. En el artículo innumerado agregado a continuación del artículo 16', '... Secretaría de Derechos Humanos')
    k = 'ro2019-483-S'
    n.letra('16', k, 11, 'a) Sustitúyase en el literal a) del artículo 16', 'a) ', 'a) Ministerio de Gobierno;')
    n.letra(SECRETARIAS, k, 12, 'b) Suprímase el numeral 3 del artículo innumerado', '3. ', '')
    n.lineas('24', k, 12, 1, pasaje(k, 'En la Provincia de Pichincha, las competencias', 'DISPOSICIONES DEROGATORIAS', 12)[1])
    n.en_toda(k, 11, 'PRIMERA.- Una vez concluido el proceso de transformación institucional dispuesta en el presente Decreto Ejecutivo, en la normativa vigente en donde se haga referencia al “Ministerio del Interior”', (r'\bMinisterio del Interior', 'Ministerio de Gobierno'))
    n.letra(SECRETARIAS, 'ro2019-496-S', 8, 'SEXTA.- Una vez concluido el proceso de transferencia', '2. ', '')
    k = 'ro2020-194-2S'
    n.letra(SECRETARIAS, k, 8, 'En el artículo innumerado primero a continuación del artículo 16 suprímase el numeral 10', '10. ', '')
    n.letra('16', k, 8, 'En el artículo 16 sustitúyase la letra o)', 'o) ', 'o) Ministerio del Ambiente y Agua;')
    k = 'ro2021-459-7S'
    _suma_secretaria(n, k, 8, 'agréguese un numeral que diga: “Secretaría Nacional de Planificación”', '... Secretaría Nacional de Planificación')
    n.exige(k, 8, 'Artículo 1.- La Secretaría del Deporte se denominará Ministerio del Deporte')
    n.en_toda(k, 9, 'En toda disposición donde se lean las anteriores denominaciones', (r'\bSecretaría del Deporte', 'Ministerio del Deporte'))
    n.letra('16', 'ro2021-478-4S', 5, 'sustitúyase el literal “o) Ministerio del Ambiente y Agua”', 'o) ', 'o) Ministerio del Ambiente, Agua y Transición Ecológica;')
    # Segundo Suplemento del R.O. 46: el Decreto 381 cambia el artículo 24 desde su firma; las letras del 16 esperan el fin de cada proceso.
    k = 'ro2022-46-2S'
    n.pone('24', k, 'Art. 24.-DE LOS GOBERNADORES', 'CUARTA.- Deróguese', desde=13, hasta=14)
    n.exige(k, 52, 'En el artículo 16 reemplácese el texto del literal j)')
    n.desde_dia('16', k, 52, n.texto('16').replace('j) Ministerio de Energía y Recursos Naturales No Renovables;', 'j) Ministerio de Energía y Minas;'), ENERGIA)
    n.exige(k, 13, 'agréguese el siguiente literal: “af) Ministerio del Interior”')
    n.desde_dia('16', k, 13, n.texto('16') + '\naf) Ministerio del Interior.', INTERIOR)
    k = 'ro2022-217-2S'
    n.inciso_de('26', k, 'i) ', 'i) Nombrar bajo su responsabilidad', '1.2. Sustitúyase', desde=5, hasta=6)
    n.pone('39', k, 'Art. 39.- DE LOS INTENDENTES', '1.3. Sustitúyase', desde=6)
    n.pone('43', k, 'Art. 43.- DE LOS SUBINTENDENTES', 'SEGUNDA.- Refórmese', desde=6)
    n.en_toda(k, 14, 'SEGUNDA.- En toda la normativa vigente en donde se haga referencia a la “Secretaría de Derechos Humanos”', (r'\bSecretaría de Derechos Humanos', 'Ministerio de la Mujer y Derechos Humanos'))
    _suma_secretaria(n, 'ro2023-235-2S', 6, 'agréguese al final el siguiente numeral: “11) Secretaría de Gestión de Riesgos”', '11) Secretaría de Gestión de Riesgos')
    pagina, t = pasaje('ro2025-154-7S', 'g) Secretaría Técnica.', None, 4)
    n.lineas('10.1', 'ro2025-154-7S', pagina, 'g) ', t)


# ---------- avisos ----------

_COA = 'El Código Orgánico Administrativo, que rige desde el 7 de julio de 2018, derogó sin nombrar artículos «todas las disposiciones concernientes al procedimiento administrativo, procedimiento administrativo sancionador, recursos en vía administrativa, caducidad de las competencias y del procedimiento y la prescripción de las sanciones». Esta parte trata de esa materia: confirme en ese Código antes de aplicarla.'
_COA_OTRAS = 'El Código Orgánico Administrativo, que rige desde el 7 de julio de 2018, regula también esta materia y derogó las disposiciones que se le opongan, sin nombrar artículos: confirme en ese Código antes de aplicarla.'


def _avisos(n):
    k = '31-2S'
    n.exige(k, 50, 'PRIMERA.- Deróganse todas las disposiciones concernientes al procedimiento administrativo, procedimiento administrativo sancionador')
    n.exige(k, 50, 'NOVENA.- Deróganse otras disposiciones generales y especiales')
    for num in map(str, range(100, 207)):
        n.anotar(num, k, 50, _COA)
    for parte in (INN117, 'Disposición final Primera', 'Disposición final Tercera', 'Disposición transitoria Primera', 'Disposición general Tercera'):
        n.anotar(parte, k, 50, _COA)
    for num in map(str, (*range(64, 100), *range(209, 214))):
        n.anotar(num, k, 50, _COA_OTRAS)
    n.anotar('215', 'ro2002-733', 21, 'El Tribunal Constitucional declaró inconstitucional una parte de este artículo con la Resolución 029-2003-TC (R.O. 210, 13 de noviembre de 2003). El archivo del Registro Oficial no tiene esa edición, así que aquí no se puede señalar cuál es la parte.', '2003-11-13')
    n.anotar('10.1', 'ro2014-263-S', 25, 'La letra h) es la que puso el Decreto Ejecutivo 338 (Suplemento del R.O. 263, 9 de junio de 2014). El archivo del Registro Oficial no entrega esa edición: el texto se tomó de la cita completa que hace el Segundo Suplemento del R.O. 529, del 1 de abril de 2024, página 25.')
    n.anotar(AREAS, 'ro2009-58-S', 7, 'Este artículo nació en 2007 con el número 17.2 y el Decreto Ejecutivo 109 le puso el 17.4. Los ministerios de coordinación que nombra se suprimieron el 24 de mayo de 2017 (Decreto Ejecutivo 7), pero ningún decreto derogó este artículo.')
    n.anotar(AREAS, 'ro2013-13-S', 5, 'El Decreto Ejecutivo 1522 derogó «el inciso sexto». Nueve días antes el Decreto Ejecutivo 1507 había suprimido el quinto, y contando de nuevo el sexto sería el último («Los Ministros Coordinadores informarán…»). Aquí se quitó el del Ministro Coordinador de la Política, que era el sexto y es la entidad que ese decreto transformó.')
    for num, tema in (('17.1', 'los ministerios de coordinación'), ('17.3', 'las secretarías técnicas de los ministerios de coordinación')):
        n.anotar(num, 'ro2009-58-S', 7, f'Entre febrero de 2007 y octubre de 2009 este número correspondió a {tema}.')
    n.anotar('16', 'ro2007-158-S', 4, 'No se consiguieron tres publicaciones de 2003 que cambiaron nombres de esta lista: el Decreto Ejecutivo 828 (R.O. 175, 23 de septiembre), que llamó Ministerio de Desarrollo Humano al de Bienestar Social; el 1017 (R.O. 199, 28 de octubre), que le devolvió su nombre; y el 1179 (R.O. 239, 24 de diciembre), que cambió la letra e).')
    k = 'ro2017-16-2S'
    n.anotar('16', k, 12, 'El Decreto Ejecutivo 7 de 2017 derogó la letra «cc)», que no existe: se entendió la ac), del ministerio que ese decreto suprime.')
    fusiones = 'Los decretos ejecutivos 94 a 102 de 2025 (Suplementos Segundo y Tercero del R.O. 105, 19 de agosto) y 425 a 427 de 2026 fusionaron varias de estas instituciones sin reformar este artículo: la lista no muestra la organización actual.'
    for parte in ('16', SECRETARIAS):
        n.anotar(parte, 'ro2026-312-4S', 1, fusiones)


def un_dia(n):
    """Dos publicaciones que rigen desde el mismo día dejan un solo texto: el último, que ya trae los dos cambios."""
    for p in n.partes:
        p['versiones'] = [v for v, sigue in zip(p['versiones'], [*p['versiones'][1:], None]) if not sigue or sigue['desde'] != v['desde']]


def erjafe():
    n = _original()
    _decreto_2772(n)
    _decreto_3389(n)
    _hasta_2006(n)
    _hasta_2009(n)
    _hasta_2017(n)
    _hasta_2025(n)
    _avisos(n)
    un_dia(n)
    return n
