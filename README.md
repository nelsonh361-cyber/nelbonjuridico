# NelbonJuridico

Seguimiento de las reformas a las leyes del Ecuador, armado desde el Registro Oficial.

*English: an open-source tool that tracks changes to Ecuadorian law. It reads the official gazette (Registro Oficial), flags reforms and builds consolidated texts from official documents, keeping every version of each article and the publication it came from.*

> **Los textos son borradores.** Ninguna norma de este repositorio tiene todavía la aprobación de una persona (`"estado": "borrador"`). No reemplazan a la publicación oficial ni son asesoría legal. Verifique siempre en el Registro Oficial.

## Qué hace
- Lee los sumarios públicos del [Registro Oficial](https://www.registroficial.gob.ec/) y marca los que pueden reformar una ley.
- Arma el texto de cada norma desde los documentos oficiales. Cada artículo guarda sus versiones y la publicación de la que sale cada una (`normas/*.json`).
- Marca como `manual` los cambios parciales, para que una persona los revise.
- Muestra todo en una app web con cuentas, sobre Cloudflare Workers.

El detector de reformas no es infalible: en su última medición halló 47 de 57.

El proyecto no usa textos, encabezados ni enlaces de plataformas jurídicas comerciales. `novedades.py` se niega a enviar una norma que las mencione.

## Probar
Se ha probado en Windows con Python 3.14 y Node 24.

```
pip install -r requirements.txt
python -X utf8 -m unittest discover -s pruebas

cd nube
npm install
npm test
```

Para ver la app en su equipo, cree `nube/.dev.vars` con `CLAVE_CARGA=` y una clave larga suya, ponga la misma clave en `nube/clave_carga.txt` y `http://localhost:8791` en `nube/direccion.txt`. Luego ejecute `npx wrangler dev --port 8791` dentro de `nube/`. Esos tres archivos están en `.gitignore`: no los suba nunca.

Con la app abierta, desde la carpeta principal:

```
python novedades.py
python novedades.py crear-admin correo@ejemplo.com
```

## Consulta pública, sin cuentas
Está en <https://nelsonh361-cyber.github.io/nelbonjuridico/>. GitHub la arma y la publica con cada cambio en `main`.

`python consulta.py` arma en `publica/` una página que solo lee archivos: muestra las normas, busca y enseña cómo regía un artículo en una fecha. No necesita servidor ni guarda lo que se busca. `python consulta.py ver` la abre en su equipo.

## Los PDF oficiales
Pesan más de 1 GB y no están en el repositorio, salvo uno que usan las pruebas. Para volver a armar una norma con `consolidar.py`, baje a `fuentes/` los documentos que necesite: sus direcciones están en `DOCS` (`consolidar.py` y `cambios_*.py`). Las transcripciones de páginas escaneadas sí están incluidas.

## Aprobar una norma
1. Compare el texto con el documento oficial. `python revision.py` genera una guía para algunas normas.
2. `python consolidar.py aprobar SIGLA "Nombre de quien revisó"`

## Agregar una reforma
Ponga el PDF oficial en `fuentes/`, regístrelo en `DOCS`, escriba el cambio en el archivo `cambios_*.py` de esa ley y ejecute `python consolidar.py` y las pruebas.

## Archivos
| Ruta | Contenido |
|---|---|
| `novedades.py` | Revisa el Registro Oficial y envía lo nuevo a la app |
| `consolidar.py`, `cambios*.py`, `revision.py` | Arman y revisan las normas |
| `nucleo/` | Lectura del Registro Oficial y detector de reformas |
| `normas/` | Normas armadas, en JSON |
| `nube/` | Servidor en Cloudflare Workers |
| `web/` | Pantallas |
| `consulta.py`, `consulta/` | Consulta pública sin cuentas |

## Colaborar
Sirve mucho avisar de una reforma que falte o de un artículo mal armado. Indique la norma, el artículo y el número del Registro Oficial.

## Licencia
El código se publica con la licencia [AGPL-3.0](LICENSE). Los componentes ajenos conservan la suya: vea [TERCEROS.md](TERCEROS.md). Los textos legales son documentos oficiales del Estado ecuatoriano.
