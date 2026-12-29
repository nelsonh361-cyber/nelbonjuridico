// Rutas, permisos, consulta de leyes y recepción de novedades desde la PC.
import { createHash, timingSafeEqual } from 'node:crypto';
import { renderSVG } from 'uqr';
import { Aviso, Cuentas, HORAS_SESION } from './cuentas.js';
import { FIN, INI, entender, epocaDe, expresion, porNombre, sinTildes, tocaArticulo } from './buscar.js';
import { menciones, normal } from './detector.js';

const GALLETA = '__Host-sesion';
const POR_MINUTO = 60;
const EXTRACTO = 300;
const AVISO = 'Texto armado desde la publicación oficial. Todavía no lo revisa una persona: compárelo con el documento oficial antes de citarlo.';
const MUESTRA = 60, TOPE_CUBO = 300; // ediciones que se muestran, y las que se leen de una vez: cada fila leída gasta cupo
const TIPOS = ['registro', 'suplemento', 'especial', 'constitucional', 'juridica', 'ley', 'decreto', 'resolucion', 'acta'];
const CLASES = ['ley', 'decreto', 'acuerdo', 'resolucion', 'ordenanza', 'sentencia', 'acta'];
const SITIOS = ['esacc.corteconstitucional.gob.ec', 'archivo.asambleanacional.gob.ec'];
const HORAS_ALARMA = 26; // la revisión es a las 7h00 y tarda unos minutos
const HORAS_ESTADO = 36;
const DIAS_SIN_EDICIONES = 7;
const CABECERAS = {
  'content-security-policy': "default-src 'none'; frame-ancestors 'none'", 'strict-transport-security': 'max-age=31536000', 'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY',
  'referrer-policy': 'no-referrer', 'cache-control': 'no-store',
};
export const respuesta = (dato, codigo = 200, extra = {}) => Response.json(dato, { status: codigo, headers: { ...CABECERAS, ...extra } });

const huella = (t) => createHash('sha256').update(t).digest();
const dia = (f) => f.slice(0, 10).split('-').reverse().join('/');
const limpia = (q) => String(q ?? '').replace(/[\x00-\x1f\x7f]/g, ' ').trim().slice(0, 200);
const enlace = (url, pagina) => (/^https:\/\//.test(url || '') ? `${url}#page=${pagina || 1}` : null);

const enFecha = (q) => {
  const f = q.get('fecha') || '';
  if (f && (!/^\d{4}-\d{2}-\d{2}$/.test(f) || Number.isNaN(Date.parse(f)))) throw new Aviso('La fecha no es válida.');
  return f;
};
// Versión que regía ese día; null si el artículo todavía no existía o ya no tenía vigencia.
// Las primeras palabras de un artículo sin epígrafe, para reconocerlo en la lista.
const comienzo = (t) => { const s = t.replace(/^\s*(?:Art(?:ículo|\.)?\s*\d+\S*?|\S+)\s*\.?[-–—]+\s*/i, '').replace(/\s+/g, ' ').trim(); return s.length > 90 ? `${s.slice(0, s.lastIndexOf(' ', 90))}…` : s; };
const vigenteEn = (versiones, fecha) => { const v = versiones.find((x) => x.desde <= fecha); return v && !v.sin ? v : null; };

export function recortar(texto, tope = EXTRACTO) {
  if (texto.replace(/[\x02\x03]/g, '').length <= tope) return texto;
  let visibles = 0, i = 0;
  while (visibles < tope - 1) if (!/[\x02\x03]/.test(texto[i++])) visibles++;
  const t = texto.slice(0, i).replace(/\s+\S*$/, '');
  return `${t}${t.split(INI).length > t.split(FIN).length ? FIN : ''}…`;
}

// Publicaciones de las dos listas, sin repetir y de la más nueva a la más vieja; con `desde`, solo las posteriores.
const unir = (a, b, desde) => [...new Map([...a, ...b].map((r) => [`${r.fecha} ${r.titulo}`, r])).values()].filter((r) => !desde || r.fecha > desde).sort((x, y) => (x.fecha < y.fecha ? 1 : x.fecha > y.fecha ? -1 : 0));

export class Nucleo {
  constructor({ todas, junto, claveCarga, escritas = () => 0, ahora = () => Date.now() / 1000, revisar = null }) {
    Object.assign(this, { todas, junto, claveCarga, escritas, ahora, revisar });
    this.usos = new Map();
    this.cuentas = new Cuentas({ todas, junto, ahora });
    for (const t of [
      'TABLE IF NOT EXISTS ajuste(clave TEXT PRIMARY KEY, valor TEXT)',
      'TABLE IF NOT EXISTS ley(sigla TEXT PRIMARY KEY, orden INTEGER, nombre TEXT, huella TEXT, aprobada INTEGER, revisado_el TEXT, reforma TEXT, estado TEXT, detalle TEXT, fuentes TEXT, reformas TEXT)',
      'TABLE IF NOT EXISTS parte(id INTEGER PRIMARY KEY, sigla TEXT, orden INTEGER, num TEXT, etiqueta TEXT, epigrafe TEXT, ubicacion TEXT, texto TEXT, versiones TEXT, nota TEXT, derogado INTEGER)',
      'INDEX IF NOT EXISTS parte_sigla ON parte(sigla, orden)',
      'VIRTUAL TABLE IF NOT EXISTS indice USING fts5(etiqueta, epigrafe, texto, tokenize="unicode61 remove_diacritics 2")',
      'TABLE IF NOT EXISTS edicion(id INTEGER PRIMARY KEY, titulo TEXT, fecha TEXT, sumario TEXT, enlace TEXT, pdf TEXT, leyes TEXT, interesa INTEGER, huella TEXT)',
      'INDEX IF NOT EXISTS edicion_fecha ON edicion(fecha DESC, id DESC)',
      'INDEX IF NOT EXISTS edicion_interes ON edicion(fecha DESC, id DESC) WHERE interesa=1',
      'VIRTUAL TABLE IF NOT EXISTS indice_ro USING fts5(titulo, sumario, tokenize="unicode61 remove_diacritics 2")',
      'TABLE IF NOT EXISTS anio(anio TEXT PRIMARY KEY, cuantas INTEGER, con_sumario INTEGER) WITHOUT ROWID',
    ]) todas(`CREATE ${t}`);
    if (!this.una('SELECT 1 FROM anio LIMIT 1')) todas("INSERT INTO anio SELECT substr(fecha,1,4), count(*), sum(sumario<>'') FROM edicion GROUP BY 1");
  }

  una(q, ...v) { return this.todas(q, ...v)[0]; }
  ajuste(clave, valor) {
    if (valor === undefined) return this.una('SELECT valor FROM ajuste WHERE clave=?', clave)?.valor;
    this.todas('INSERT OR REPLACE INTO ajuste VALUES(?,?)', clave, String(valor));
  }

  // ---------- pedidos ----------
  async atender(pedido) {
    try {
      return await this.#atender(pedido);
    } catch (e) {
      if (e instanceof Aviso) return respuesta({ error: e.message }, e.codigo);
      console.error('Falla no prevista', e);
      return respuesta({ error: 'Algo falló en el servidor. Intente de nuevo.' }, 500);
    }
  }

  async #atender(pedido) {
    const url = new URL(pedido.url), ruta = url.pathname, enviar = pedido.method === 'POST', q = url.searchParams;
    if (ruta === '/salud') return respuesta({ estado: 'bien' });
    if (ruta === '/api/carga') return this.#carga(pedido);
    if (!enviar && pedido.method !== 'GET') throw new Aviso('Pedido no permitido.', 405);
    let d = null;
    if (enviar) {
      const origen = pedido.headers.get('origin');
      if (!origen || !URL.canParse(origen) || new URL(origen).host !== url.host) throw new Aviso('Pedido no permitido.', 403);
      if ((pedido.headers.get('content-type') || '').split(';')[0].trim() !== 'application/json') throw new Aviso('Pedido no permitido.', 415);
      try { d = await pedido.json(); } catch { throw new Aviso('Pedido no válido.'); }
      if (!d || typeof d !== 'object' || Array.isArray(d) || !Object.values(d).every((v) => typeof v === 'number' || typeof v === 'string' && v.isWellFormed())) throw new Aviso('Pedido no válido.');
    }
    const token = (pedido.headers.get('cookie') || '').split(/;\s*/).find((c) => c.startsWith(`${GALLETA}=`))?.slice(GALLETA.length + 1);
    const galleta = (valor, segundos) => ({ 'set-cookie': `${GALLETA}=${valor}; Max-Age=${segundos}; Path=/; Secure; HttpOnly; SameSite=Lax` });

    if (enviar && ruta === '/api/entrar') {
      const t = this.cuentas.entrar(d.correo, d.clave, d.codigo, pedido.headers.get('cf-connecting-ip') || '?');
      if (!t) throw new Aviso('Los datos no coinciden. Revise el correo, la clave y el código. Si el código ya se usó, espere el siguiente.', 401);
      return respuesta({ bien: true }, 200, galleta(t, HORAS_SESION * 3600));
    }
    if (enviar && ruta === '/api/salir') { this.cuentas.salir(token); return respuesta({ bien: true }, 200, galleta('', 0)); }
    if (enviar && ruta === '/api/activar') {
      if ('codigo' in d) {
        if (!this.cuentas.confirmar(d.token, d.codigo)) throw new Aviso('Ese código no es correcto. Escriba el que muestra ahora la aplicación.');
        return respuesta({ listo: true });
      }
      const { correo, secreto } = this.cuentas.activar(d.token, d.clave);
      const uri = `otpauth://totp/${encodeURIComponent(`NelbonJuridico:${correo}`)}?secret=${secreto}&issuer=${encodeURIComponent('NelbonJuridico')}`;
      return respuesta({ correo, secreto, qr: `data:image/svg+xml;base64,${Buffer.from(renderSVG(uri, { ecc: 'M', border: 3 })).toString('base64')}` });
    }

    const esPdf = /^\/api\/pdf\/\d{1,16}$/.test(ruta);
    if (esPdf && this.#esLaPC(pedido)) return respuesta(this.pdf(+ruta.slice(9))); // para comprobar que los documentos llegan
    const u = this.cuentas.sesion(token);
    if (!u) throw new Aviso('Ingrese con su cuenta.', 401);
    if (ruta === '/api/cuentas') {
      if (u.rol !== 'admin') throw new Aviso('Solo un administrador puede hacer esto.', 403);
      if (!enviar) return respuesta(this.cuentas.lista(u.id));
      if (d.accion === 'invitar') return respuesta({ token: this.cuentas.invitar(u.id, d.correo, d.rol) });
      if (d.accion === 'desactivar' && Number.isInteger(d.id)) { this.cuentas.desactivar(u.id, d.id); return respuesta({ bien: true }); }
      throw new Aviso('Pedido no válido.');
    }
    if (enviar && ruta === '/api/revisar') {
      if (u.rol !== 'admin') throw new Aviso('Solo un administrador puede hacer esto.', 403);
      if (this.ahora() - Date.parse(this.ajuste('revisado') || 0) / 1000 < 600) throw new Aviso('Se acaba de revisar. Espere unos minutos.', 429);
      return respuesta({ empezo: !!this.revisar?.() });
    }
    if (enviar) throw new Aviso('No existe.', 404);
    if (ruta === '/api/yo') return respuesta({ correo: u.correo, rol: u.rol });
    if (ruta === '/api/estado') return respuesta(this.resumen());
    if (ruta === '/api/normas') return respuesta(this.normas());
    this.#medir(u.id);
    if (ruta === '/api/buscar') return respuesta(this.buscar(limpia(q.get('q'))));
    if (ruta === '/api/ediciones') return respuesta(this.ediciones(limpia(q.get('q')), { todas: q.get('todas') === 'true', anio: q.get('anio') || '', mes: q.get('mes') || '', clase: q.get('clase') || '', hasta: q.get('hasta') || '' }));
    if (esPdf) return respuesta(this.pdf(+ruta.slice(9)));
    let partes;
    try { partes = ruta.split('/').slice(2).map(decodeURIComponent); } catch { throw new Aviso('Pedido no válido.'); }
    if (partes[0] === 'norma' && partes.length === 2) return respuesta(this.norma(partes[1], enFecha(q)));
    if (partes[0] === 'texto' && partes.length === 2) return respuesta(this.textoDe(partes[1], enFecha(q)));
    if (partes[0] === 'articulo' && partes.length === 3) return respuesta(this.articulo(partes[1], partes[2]));
    throw new Aviso('No existe.', 404);
  }

  #medir(id) {
    const ahora = this.ahora(), usos = (this.usos.get(id) || []).filter((t) => t > ahora - 60);
    if (usos.length >= POR_MINUTO) throw new Aviso('Demasiadas consultas seguidas. Espere un minuto.', 429);
    this.usos.set(id, [...usos, ahora]);
  }

  // ---------- consultar ----------
  horasSinRevisar() {
    const r = this.ajuste('revisado');
    return r ? (this.ahora() - Date.parse(r) / 1000) / 3600 : Infinity;
  }

  resumen() {
    const revisado = this.ajuste('revisado'), hasta = this.ajuste('hasta') || null, horas = this.horasSinRevisar();
    const hora = revisado && new Date(Date.parse(revisado) - 5 * 3600_000).toISOString().replace(/^(\d+)-(\d+)-(\d+)T(\d+:\d+).*/, '$3/$2/$1 $4'); // hora de Ecuador
    let alarma = '';
    if (horas > HORAS_ALARMA) alarma = `El Registro Oficial no se ha podido revisar${revisado ? ` desde el ${hora}` : ' todavía'}. Puede haber reformas que la app no conoce.`;
    else if (hasta && (this.ahora() - Date.parse(hasta) / 1000) / 86400 > DIAS_SIN_EDICIONES + 1) alarma = `La última edición del Registro Oficial que conoce la app es del ${dia(hasta)}. Puede faltar alguna más nueva.`;
    const revisiones = JSON.parse(this.ajuste('revisiones') || '[]'), paso = JSON.parse(this.ajuste('revision') || 'null')?.paso;
    return { revisado: hora || null, ultima_edicion: hasta, alarma, en_marcha: !!paso, revisiones: revisiones.slice(0, 7) };
  }

  // El estado lo calcula la PC; si lleva mucho sin avisar, aquí deja de darse por bueno.
  control(l) {
    const viejo = ['Vigente', 'Sin reformas detectadas'].includes(l.estado) && this.horasSinRevisar() > HORAS_ESTADO;
    return {
      estado: viejo ? 'Sin verificar' : l.estado, detalle: viejo ? 'Hace más de un día que no se revisa el Registro Oficial' : l.detalle, reforma: l.reforma,
      reformas: JSON.parse(l.reformas).map(({ detalle, ...r }) => ({ ...r, extracto: recortar(r.extracto || '') })),
    };
  }

  ley(sigla) {
    const l = this.una('SELECT * FROM ley WHERE sigla=?', sigla);
    if (!l) throw new Aviso('Esa ley no está en la app.', 404);
    return l;
  }

  // Una norma y las que reemplazó: qué texto regía en cada tramo. Vacío si no tiene anteriores.
  familia(sigla) {
    return Object.values(JSON.parse(this.ajuste('familias') || '{}')).find((f) => f.some((x) => x.sigla === sigla)) || [];
  }

  normas() {
    return {
      anios: this.anios(),
      normas: this.todas('SELECT * FROM ley ORDER BY orden').map((l) => {
        const { reformas, ...c } = this.control(l);
        return { sigla: l.sigla, nombre: l.nombre, completa: !!l.huella, aprobada: !!l.aprobada, publicaciones: reformas.length, ...c };
      }),
    };
  }

  anios() { return this.todas('SELECT anio, cuantas, con_sumario FROM anio WHERE cuantas>0 ORDER BY anio DESC').map((a) => [a.anio, a.cuantas, a.con_sumario]); }

  norma(sigla, fecha = '') {
    const l = this.ley(sigla), filas = this.todas(`SELECT num, orden, etiqueta, epigrafe, ubicacion, derogado, substr(texto,1,160) AS inicio${fecha ? ', versiones' : ''} FROM parte WHERE sigla=? ORDER BY orden`, sigla), igual = !fecha || fecha >= (l.reforma || '9999'); // desde la última reforma, los títulos son los del texto guardado
    const partes = filas.flatMap(({ num, orden, versiones, derogado, inicio, ...p }) => {
      const clave = num || `~${orden}`;
      if (!fecha) return derogado ? [] : [{ clave, ...p, inicio: p.epigrafe ? '' : comienzo(inicio) }];
      const v = vigenteEn(JSON.parse(versiones), fecha);
      const epigrafe = v && (v.epigrafe ?? p.epigrafe);
      return v ? [{ clave, ...p, epigrafe, ubicacion: igual ? p.ubicacion : '', inicio: epigrafe ? '' : comienzo(v.texto?.slice(0, 160) ?? inicio) }] : [];
    });
    return { sigla, nombre: l.nombre, completa: !!l.huella, control: this.control(l), fuentes: JSON.parse(l.fuentes), revisado_el: l.revisado_el, fecha, familia: this.familia(sigla), sin_vigencia: fecha ? 0 : filas.length - partes.length, partes };
  }

  // La norma entera, para el PDF.
  textoDe(sigla, fecha = '') {
    const l = this.ley(sigla);
    if (!l.huella) throw new Aviso('El texto de esa ley todavía no está en la app.', 404);
    return { sigla, nombre: l.nombre, aviso: l.aprobada ? '' : AVISO, fuentes: JSON.parse(l.fuentes), fecha, partes: fecha
      ? this.todas('SELECT texto, ubicacion, versiones FROM parte WHERE sigla=? ORDER BY orden', sigla).flatMap((p) => { const v = vigenteEn(JSON.parse(p.versiones), fecha); return v ? [{ ubicacion: fecha >= (l.reforma || '9999') ? p.ubicacion : '', texto: v.texto ?? p.texto }] : []; })
      : this.todas('SELECT ubicacion, texto FROM parte WHERE sigla=? AND derogado=0 ORDER BY orden', sigla) };
  }

  articulo(sigla, clave) {
    const l = this.ley(sigla), porOrden = /^~\d{1,5}$/.test(clave);
    const f = this.una(`SELECT * FROM parte WHERE sigla=? AND ${porOrden ? 'orden' : 'lower(num)'}=?`, sigla, porOrden ? +clave.slice(1) : clave.toLowerCase());
    if (!f) throw new Aviso(l.huella ? `No existe el artículo ${clave.slice(0, 20)} en esta norma (${sigla}).` : 'El texto de esa ley todavía no está en la app.', 404);
    const vecino = (n) => { const v = this.una('SELECT num, orden, etiqueta FROM parte WHERE sigla=? AND orden=?', sigla, n); return v ? { clave: v.num || `~${v.orden}`, etiqueta: v.etiqueta } : null; };
    const versiones = JSON.parse(f.versiones), nota = f.nota && JSON.parse(f.nota);
    return {
      sigla, nombre: l.nombre, clave, num: f.num, etiqueta: f.etiqueta, epigrafe: f.epigrafe, ubicacion: f.ubicacion, reforma: l.reforma, derogado: !!f.derogado, revisado_el: l.revisado_el, control: this.control(l), familia: this.familia(sigla),
      texto: f.texto, aviso: l.aprobada ? '' : AVISO,
      fuente: versiones[0].nombre, pagina: versiones[0].pagina, enlace: enlace(versiones[0].url, versiones[0].pagina),
      versiones: versiones.map((v) => ({ desde: v.desde, publicado: v.publicado || v.desde, sin: !!v.sin, epigrafe: v.epigrafe ?? f.epigrafe, pagina: v.pagina, nombre: v.nombre, enlace: enlace(v.url, v.pagina), texto: v.texto ?? f.texto })),
      nota: nota ? { texto: nota.texto, desde: nota.desde, nombre: nota.nombre, enlace: enlace(nota.url, nota.pagina) } : null,
      reformas: JSON.parse(l.reformas).map((r) => tocaArticulo(r, f.num, sigla === 'NCI')).filter(Boolean).map((r) => ({ ...r, extracto: recortar(r.extracto || '') })),
      anterior: vecino(f.orden - 1), siguiente: vecino(f.orden + 1),
    };
  }

  #nombres() { return this.todas('SELECT sigla, nombre, estado FROM ley ORDER BY orden'); }

  buscar(texto) {
    const nada = { filas: [], total: 0, aviso: '', norma: null }, alias = JSON.parse(this.ajuste('alias') || '{}');
    let { sigla, num, palabras, frases } = entender(texto, alias);
    if (!/-\d{4}$/.test(sigla || '')) { // "RGLOSNCP 2009" ya nombra un reglamento
      const { resto, epoca } = epocaDe(texto);
      if (epoca) return { ...nada, ...this.#enEpoca(resto, epoca, alias) };
    }
    if (!sigla && !frases.length) { sigla = porNombre(palabras.join(' '), this.#nombres()); if (sigla) palabras = []; }
    const ley = sigla && this.una('SELECT * FROM ley WHERE sigla=?', sigla);
    if (ley && !ley.huella) return palabras.length || frases.length || num ? { ...nada, aviso: `El texto de ${sigla} todavía no está en la app. Abra esa ley para ver qué publicó sobre ella el Registro Oficial.`, ver: sigla } : { ...nada, norma: sigla };
    const campos = 'p.sigla, p.orden, p.num, p.etiqueta, p.epigrafe', cual = sigla ? 'AND p.sigla=?' : "AND p.sigla NOT IN (SELECT sigla FROM ley WHERE estado='Derogada')"; // lo derogado, solo si lo piden
    const armar = (filas, total, aviso = '') => {
      const leyes = new Map();
      return {
        ...nada, total, aviso, filas: filas.map((f) => {
          if (!leyes.has(f.sigla)) leyes.set(f.sigla, JSON.parse(this.ley(f.sigla).reformas));
          return { sigla: f.sigla, clave: f.num || `~${f.orden}`, etiqueta: f.etiqueta, epigrafe: f.epigrafe, extracto: recortar(f.trozo || ''), reformado: leyes.get(f.sigla).some((r) => tocaArticulo(r, f.num, f.sigla === 'NCI')) };
        }),
      };
    };
    if (num && !palabras.length && !frases.length) {
      const filas = this.todas(`SELECT ${campos}, substr(p.texto,1,400) trozo FROM parte p JOIN ley l ON l.sigla=p.sigla WHERE lower(p.num)=? ${cual} ORDER BY l.orden LIMIT 40`, ...[num.toLowerCase(), ...(sigla ? [sigla] : [])]);
      if (filas.length) return armar(filas, filas.length);
      const nombrado = ley && JSON.parse(ley.reformas).some((r) => tocaArticulo(r, num, sigla === 'NCI'));
      return { ...nada, aviso: `No existe el artículo ${num} en ${sigla ? `esta norma (${sigla})` : 'las normas de la app'}.${nombrado ? ' Una publicación posterior lo nombra: revise las posibles reformas.' : ''}` };
    }
    let previo = '';
    if (num) {
      // "artículo 121 compra corporativa": primero ese artículo, si de verdad habla de eso.
      const filas = this.todas(`SELECT ${campos}, snippet(indice, 2, char(2), char(3), '…', 34) trozo FROM indice JOIN parte p ON p.id=indice.rowid WHERE indice MATCH ? AND lower(p.num)=? ${cual} LIMIT 10`, ...[expresion(palabras, frases, 'AND'), num.toLowerCase(), ...(sigla ? [sigla] : [])]);
      if (filas.length) return armar(filas, filas.length);
      previo = `El artículo ${num} no trata de eso en ${sigla ? `esta norma (${sigla})` : 'las normas de la app'}. Esto es lo que hay sobre el tema. `;
    }
    if (!palabras.length && !frases.length) return { ...nada, norma: sigla };
    for (const union of ['AND', 'OR']) {
      const q = expresion(palabras, frases, union), donde = `FROM indice JOIN parte p ON p.id=indice.rowid WHERE indice MATCH ? AND p.derogado=0 ${cual}`, v = [q, ...(sigla ? [sigla] : [])];
      const total = this.una(`SELECT count(*) n ${donde}`, ...v).n;
      if (total) return armar(this.todas(`SELECT ${campos}, snippet(indice, 2, char(2), char(3), '…', 34) trozo ${donde} ORDER BY bm25(indice, 1, 9, 1) LIMIT 40`, ...v), total, previo + (union === 'OR' && palabras.length + frases.length > 1 ? 'Ningún artículo tiene todas las palabras. Estos tienen alguna.' : ''));
    }
    return nada;
  }

  // "constitución 1950", "ínfima cuantía marzo de 2015": qué norma regía entonces y qué decían sus artículos en ese momento.
  #enEpoca(consulta, epoca, alias) {
    let resto = consulta, { sigla, num, palabras, frases } = entender(resto, alias);
    if (!sigla && !frases.length && (sigla = porNombre(palabras.join(' '), this.#nombres()))) palabras = [];
    if (!sigla) { // por su nombre: "código del trabajo", "constitución"
      const t = normal(resto), m = menciones(t)[0] || (() => { const c = /\bconstitucion(?:al|es)?(?: politica)?(?: de la republica)?(?: del ecuador)?\b/.exec(t); return c && [c.index, c.index + c[0].length, 'CRE']; })();
      if (m && t.length === resto.length) { sigla = m[2]; resto = `${resto.slice(0, m[0])} ${resto.slice(m[1])}`.replace(/\s+/g, ' ').trim(); ({ num, palabras, frases } = entender(resto, {})); }
    }
    const leyes = new Map(this.todas('SELECT sigla, nombre, huella, estado FROM ley ORDER BY orden').map((l) => [l.sigla, l]));
    const tramos = (s) => { const f = this.familia(s); return (f.length ? f : [{ sigla: s, desde: '0000', hasta: null }]).filter((x) => x.desde <= epoca.hasta && (!x.hasta || x.hasta > epoca.desde)); };
    const vispera = (f) => new Date(Date.parse(f) - 86400_000).toISOString().slice(0, 10);
    const enTramo = (x) => ({ ...x, desde: x.desde === '0000' ? null : x.desde, nombre: leyes.get(x.sigla)?.nombre || '', completa: !!leyes.get(x.sigla)?.huella, ultimo: x.hasta && vispera(x.hasta), fecha: x.hasta && x.hasta <= epoca.hasta ? vispera(x.hasta) : epoca.hasta });
    const normas = sigla && leyes.has(sigla) ? tramos(sigla).map(enTramo) : [];
    // Una ley sin textos anteriores en la app: antes de su primera versión no se muestra otra cosa en su lugar.
    const inicio = sigla && leyes.get(sigla)?.huella && !this.familia(sigla).length && this.una("SELECT min(json_extract(versiones, '$[#-1].desde')) d FROM parte WHERE sigla=?", sigla).d;
    if (inicio && inicio > epoca.hasta) return { epoca, normas: [], filas: [], total: 0, aviso: '', sigla, pide: true, falta: { sigla, nombre: leyes.get(sigla).nombre, inicio }, resto: consulta.replace(/(?<!\p{L})org[áa]nic[oa](?!\p{L})/giu, ' ').replace(/\s+/g, ' ').trim() };
    const pide = num || palabras.length || frases.length, donde = sigla ? normas : [...new Set([...leyes.values()].filter((l) => l.huella).map((l) => this.familia(l.sigla)[0]?.sigla || l.sigla))].flatMap((s) => tramos(s).map(enTramo));
    const exactas = [...palabras.map((p) => { const q = sinTildes(p).toLowerCase(), r = q.replace(/(?:es|s)$/, ''); return r.length >= 4 ? r : q; }), ...frases.map((f) => sinTildes(f).toLowerCase())];
    const raices = exactas.map((b) => (b.length >= 7 && !b.includes(' ') ? b.slice(0, Math.ceil(b.length * 0.6)) : b));
    // Se lee por tandas y solo se guarda lo que coincide: todas las leyes con sus versiones no caben juntas en la memoria.
    const hallados = [[], []];
    for (const x of pide ? donde.filter((y) => y.sigla && y.completa) : []) {
      for (let desde = -1, ps; (ps = this.todas(`SELECT num, orden, etiqueta, epigrafe, texto, versiones FROM parte WHERE sigla=? AND orden>? ${num ? 'AND lower(num)=?' : ''} ORDER BY orden LIMIT 100`, x.sigla, desde, ...(num ? [num.toLowerCase()] : []))).length; desde = ps.at(-1).orden) {
        for (const p of ps) {
          const v = vigenteEn(JSON.parse(p.versiones), x.fecha);
          if (!v) continue;
          const t = v.texto ?? p.texto, epigrafe = v.epigrafe ?? p.epigrafe, plano = sinTildes(t).toLowerCase(), titulo = sinTildes(epigrafe).toLowerCase();
          [exactas, raices].forEach((buscadas, cual) => {
            const halladas = buscadas.filter((b) => plano.includes(b));
            if (buscadas.length && !halladas.length) return;
            const i = halladas.length ? plano.indexOf(halladas[0]) : 0, ini = i > 120 ? t.lastIndexOf(' ', i - 80) + 1 : 0;
            hallados[cual].push({ sigla: x.sigla, clave: p.num || `~${p.orden}`, etiqueta: p.etiqueta, epigrafe, extracto: `${ini ? '…' : ''}${t.slice(ini, ini + 260)}…`, fecha: x.fecha, halladas: halladas.length, puntos: buscadas.filter((b) => titulo.includes(b)).length * 10 + Math.min(9, buscadas.reduce((s, b) => s + plano.split(b).length - 1, 0)) });
          });
        }
        if (ps.length < 100) break;
      }
    }
    // Primero las palabras tal cual; si ningún artículo las tiene todas, las de su familia ("reelección" halla "reelecto"); al final, las que más se acercan.
    const con = (fs) => Math.max(0, ...fs.map((f) => f.halladas));
    let [filas, otras] = hallados, aviso = '';
    if (con(filas) < exactas.length) {
      if (con(otras) > con(filas)) { filas = otras; aviso = 'Ningún artículo de esa época tiene esas palabras exactas. Estos tienen palabras parecidas.'; }
      if (con(filas) < exactas.length) aviso = 'Ningún artículo de esa época tiene todas las palabras. Estos son los que más se acercan.';
    }
    const tope = con(filas), mejores = tope === exactas.length || tope > exactas.length / 2 ? filas.filter((f) => f.halladas === tope) : [];
    if (!mejores.length) aviso = '';
    mejores.sort((a, b) => b.puntos - a.puntos);
    return { epoca, normas, aviso, filas: mejores.slice(0, 40).map(({ puntos, halladas, ...f }) => f), total: mejores.length, sigla: sigla || null, resto: consulta, pide: !!pide };
  }

  // El año, el mes y el tipo se guardan como palabras del índice: filtrar así no recorre la tabla.
  ediciones(texto, { todas = false, anio = '', mes = '', clase = '', hasta = '' } = {}) {
    if (hasta && !/^\d{4}-\d{2}-\d{2}$/.test(hasta) || anio && !/^\d{4}$/.test(anio) || mes && !/^(0[1-9]|1[0-2])$/.test(mes) || clase && !CLASES.includes(clase)) throw new Aviso('Pedido no válido.');
    const { palabras, frases, num, sigla } = entender(texto, {});
    const p = [...palabras, ...(num ? [num] : []), ...(sigla ? [sigla] : [])], campos = 'id, titulo, fecha, sumario, enlace, pdf, leyes';
    const anios = this.anios();
    let filas = [], mas = false;
    if (p.length || frases.length || anio || clase) {
      const fijo = [...(p.length || frases.length ? [expresion(p, frases, 'AND')] : []), ...(clase ? [`(clase${clase} OR ${TIPOS.includes(clase) ? `tipo${clase}` : `"${clase}"*`})`] : [])];
      const pedir = (cubo) => this.todas(`SELECT ${campos} FROM edicion WHERE id IN (SELECT rowid FROM indice_ro WHERE indice_ro MATCH ? LIMIT ${TOPE_CUBO + 1}) ORDER BY fecha DESC, id DESC`, [...fijo, cubo].join(' AND '));
      const meses = (a) => Array.from({ length: 12 }, (_, i) => `mes${a}${String(12 - i).padStart(2, '0')}`);
      const tope = anio && mes ? TOPE_CUBO : MUESTRA;
      const juntar = (cubos, partir) => {
        for (const c of cubos) {
          if (filas.length > tope) return;
          const r = pedir(c);
          if (partir && r.length > TOPE_CUBO) juntar(meses(c.slice(4)), false); else filas.push(...r);
        }
      };
      juntar(anio && mes ? [`mes${anio}${mes}`] : anio ? [`anio${anio}`] : anios.filter(([a]) => !hasta || a <= hasta.slice(0, 4)).map(([a]) => `anio${a}`), true);
      if (hasta) filas = filas.filter((f) => f.fecha <= hasta);
      mas = filas.length > tope;
      filas = filas.slice(0, tope);
    } else {
      filas = this.todas(`SELECT ${campos} FROM edicion ${todas ? '' : 'WHERE interesa=1'} ORDER BY fecha DESC, id DESC LIMIT ${MUESTRA + 1}`);
      mas = filas.length > MUESTRA;
      filas = filas.slice(0, MUESTRA);
    }
    return { mas, anios, desde: this.ajuste('desde') || null, hasta: this.ajuste('hasta') || null, pendientes: +(this.ajuste('pendientes') || 0), filas: filas.map((f) => ({ ...f, leyes: JSON.parse(f.leyes) })) };
  }

  // Dirección oficial del documento y un nombre claro para el archivo. Lo trae `index.js`.
  pdf(id) {
    const e = this.una('SELECT titulo, fecha, pdf FROM edicion WHERE id=?', id);
    if (!e?.pdf || !URL.canParse(e.pdf) || new URL(e.pdf).protocol !== 'https:' || !SITIOS.includes(new URL(e.pdf).hostname)) throw new Aviso('Esa publicación no tiene PDF en el sitio oficial.', 404);
    return { url: e.pdf, nombre: `${sinTildes(e.titulo).replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 80)}-${e.fecha}.pdf` };
  }

  // ---------- novedades que envía la PC ----------
  #esLaPC(pedido) {
    const clave = (pedido.headers.get('authorization') || '').replace(/^Bearer /, '');
    return !!this.claveCarga && this.claveCarga.length >= 32 && timingSafeEqual(huella(clave), huella(this.claveCarga));
  }

  async #carga(pedido) {
    if (!this.#esLaPC(pedido)) throw new Aviso('No autorizado.', 401);
    if (pedido.method === 'GET') {
      return respuesta({ leyes: Object.fromEntries(this.todas('SELECT sigla, huella FROM ley').map((l) => [l.sigla, l.huella])), ediciones: Object.fromEntries(this.todas('SELECT id, huella FROM edicion WHERE fecha>=?', this.ajuste('desde') || '').map((e) => [e.id, e.huella])),
        revision: JSON.parse(this.ajuste('revision') || 'null'), revisiones: JSON.parse(this.ajuste('revisiones') || '[]').slice(0, 3) });
    }
    if (pedido.method !== 'POST') throw new Aviso('Pedido no permitido.', 405);
    let d;
    try { d = await pedido.json(); } catch { throw new Aviso('Pedido no válido.'); }
    if (d.accion === 'crear-admin') return respuesta({ token: this.cuentas.crearAdmin(d.correo) });
    if (d.accion === 'revisar') return respuesta({ empezo: !!this.revisar?.((d.leer || []).filter(Number.isSafeInteger).slice(0, 5)) }); // para probar la revisión con documentos ya conocidos
    if (d.accion === 'norma') return respuesta(this.#cargarNorma(d));
    if (d.accion === 'ediciones') return respuesta(this.cargarEdiciones(d.filas, d.pendientes));
    if (d.accion === 'estados') return respuesta(this.#cargarEstados(d));
    throw new Aviso('Pedido no válido.');
  }

  #cargarNorma({ sigla, huella: h, partes }) {
    const bien = (p) => p && typeof p.etiqueta === 'string' && typeof p.texto === 'string' && p.texto && Array.isArray(p.versiones) && p.versiones.length && p.versiones.every((v) => v && v.desde && v.nombre && typeof v.url === 'string'); // url vacía: publicación que no está en línea
    if (!sigla || !h || !Array.isArray(partes) || !partes.length || !partes.every(bien)) throw new Aviso('Norma incompleta.');
    const antes = this.escritas();
    this.junto(() => {
      this.#borrarPartes(sigla);
      for (const [orden, p] of partes.entries()) {
        const { id } = this.una('INSERT INTO parte(sigla,orden,num,etiqueta,epigrafe,ubicacion,texto,versiones,nota,derogado) VALUES(?,?,?,?,?,?,?,?,?,?) RETURNING id',
          sigla, orden, p.num || '', p.etiqueta, p.epigrafe || '', p.ubicacion || '', p.texto, JSON.stringify(p.versiones), p.nota ? JSON.stringify(p.nota) : null, p.derogado ? 1 : 0);
        this.todas('INSERT INTO indice(rowid,etiqueta,epigrafe,texto) VALUES(?,?,?,?)', id, p.etiqueta, p.epigrafe || '', p.texto);
      }
      // Sin aprobar hasta que lleguen los estados: nunca se muestra completo por adelantado.
      this.todas(`INSERT INTO ley(sigla,orden,nombre,huella,aprobada,estado,detalle,fuentes,reformas) VALUES(?,99,?,?,0,'Sin verificar','','[]','[]')
        ON CONFLICT(sigla) DO UPDATE SET huella=excluded.huella, aprobada=0, estado='Sin verificar'`, sigla, sigla, h);
    });
    return { partes: partes.length, escritas: this.escritas() - antes };
  }

  // ---------- lo que anota la revisión diaria ----------

  sumarReforma(sigla, dato) {
    const l = this.una('SELECT huella, reforma, reformas FROM ley WHERE sigla=?', sigla);
    if (l) this.todas('UPDATE ley SET reformas=? WHERE sigla=?', JSON.stringify(unir(JSON.parse(l.reformas), [dato], l.huella ? l.reforma : null)), sigla);
  }

  cerrarRevision(cuando) {
    this.junto(() => {
      this.ajuste('revisado', cuando);
      const hasta = this.una('SELECT max(fecha) f FROM edicion').f;
      if (hasta) this.ajuste('hasta', hasta);
      this.#recalcular();
    });
  }

  // Estado de cada ley con texto, según las publicaciones posteriores a su última reforma incorporada.
  #recalcular() {
    const desde = this.ajuste('desde') || '', hasta = this.ajuste('hasta'), cotejadas = JSON.parse(this.ajuste('cotejadas') || '{}');
    for (const l of this.todas("SELECT sigla, aprobada, reforma, reformas FROM ley WHERE huella IS NOT NULL AND estado<>'Derogada'")) {
      const nuevas = JSON.parse(l.reformas).filter((r) => r.fecha > l.reforma);
      const [estado, detalle] = nuevas.length
        ? ['Posible reforma, en revisión', `${nuevas.length === 1 ? 'Hay una publicación posterior que puede reformarla' : `Hay ${nuevas.length} publicaciones posteriores que pueden reformarla. La última`}: ${nuevas[0].titulo}, ${dia(nuevas[0].fecha)}`]
        : l.reforma < desde && !(cotejadas[l.sigla] >= desde) ? ['Sin verificar', `El Registro Oficial se revisó solo desde el ${dia(desde)}`]
          : [l.aprobada ? 'Vigente' : 'Sin reformas detectadas', `Registro Oficial revisado del ${dia(l.reforma < desde ? desde : l.reforma)} al ${dia(hasta)}${l.reforma < desde ? `. Lo anterior se cotejó con otra copia, del ${dia(cotejadas[l.sigla])}` : ''}`];
      this.todas('UPDATE ley SET estado=?, detalle=? WHERE sigla=?', estado, detalle + (l.aprobada ? '' : '. Texto sin revisar por una persona'), l.sigla);
    }
  }

  #borrarPartes(sigla) {
    this.todas('DELETE FROM indice WHERE rowid IN (SELECT id FROM parte WHERE sigla=?)', sigla);
    this.todas('DELETE FROM parte WHERE sigla=?', sigla);
  }

  cargarEdiciones(filas, pendientes) {
    if (!Array.isArray(filas) || filas.length > 1000) throw new Aviso('Envíe hasta 1000 ediciones.');
    if (!filas.every((e) => e && Number.isSafeInteger(e.id) && /^\d{4}-\d{2}-\d{2}$/.test(e.fecha) && typeof e.titulo === 'string' && e.titulo && typeof e.sumario === 'string' && e.huella && TIPOS.includes(e.tipo) && Array.isArray(e.clases) && e.clases.every((c) => CLASES.includes(c)))) throw new Aviso('Hay ediciones incompletas.');
    const antes = this.escritas(), suma = (a, n, s) => this.todas('INSERT INTO anio VALUES(?,?,?) ON CONFLICT(anio) DO UPDATE SET cuantas=cuantas+excluded.cuantas, con_sumario=con_sumario+excluded.con_sumario', a, n, s);
    this.junto(() => {
      const cambios = new Map(), anotar = (a, n, s) => { const c = cambios.get(a) || [0, 0]; cambios.set(a, [c[0] + n, c[1] + s]); };
      for (const e of filas) {
        const vieja = this.una("SELECT fecha, sumario<>'' s FROM edicion WHERE id=?", e.id);
        if (vieja) { anotar(vieja.fecha.slice(0, 4), -1, -vieja.s); this.todas('DELETE FROM indice_ro WHERE rowid=?', e.id); }
        anotar(e.fecha.slice(0, 4), 1, e.sumario ? 1 : 0);
        this.todas('INSERT OR REPLACE INTO edicion VALUES(?,?,?,?,?,?,?,?,?)', e.id, e.titulo, e.fecha, e.sumario, e.enlace ?? null, e.pdf ?? null, JSON.stringify(e.leyes || []), e.interesa || e.leyes?.length ? 1 : 0, e.huella);
        this.todas('INSERT INTO indice_ro(rowid,titulo,sumario) VALUES(?,?,?)', e.id, `${e.titulo} anio${e.fecha.slice(0, 4)} mes${e.fecha.slice(0, 7).replace('-', '')} tipo${e.tipo}${e.clases.map((c) => ` clase${c}`).join('')}`, e.sumario);
      }
      for (const [a, [n, s]] of cambios) if (n || s) suma(a, n, s);
      if (Number.isInteger(pendientes)) this.ajuste('pendientes', pendientes);
    });
    return { ediciones: filas.length, escritas: this.escritas() - antes };
  }

  #cargarEstados({ leyes, alias, familias, cotejadas, revisado, desde, hasta }) {
    if (!Array.isArray(leyes) || !leyes.length || !revisado || Number.isNaN(Date.parse(revisado)) || Date.parse(revisado) / 1000 > this.ahora() + 300) throw new Aviso('Estados incompletos.');
    // Si la nube ya revisó por su cuenta, sus avisos y su fecha mandan: de la PC solo se toman los textos y sus datos.
    const propia = JSON.parse(this.ajuste('revisiones') || '[]').some((r) => r.bien), vieja = Date.parse(revisado) < Date.parse(this.ajuste('revisado') || 0);
    if (vieja && !propia) throw new Aviso('La app ya tiene una revisión más reciente.', 409);
    this.junto(() => {
      const quedan = new Set(leyes.map((l) => l.sigla));
      for (const { sigla } of this.todas('SELECT sigla FROM ley')) if (!quedan.has(sigla)) { this.#borrarPartes(sigla); this.todas('DELETE FROM ley WHERE sigla=?', sigla); }
      for (const [orden, l] of leyes.entries()) {
        const antes = this.una('SELECT huella, reformas FROM ley WHERE sigla=?', l.sigla), h = antes?.huella ?? null;
        if ((l.huella ?? null) !== h) throw new Aviso(`El texto de ${l.sigla} no coincide con el que tiene la app. Envíe la norma primero.`, 409);
        this.todas('INSERT OR REPLACE INTO ley VALUES(?,?,?,?,?,?,?,?,?,?,?)', l.sigla, orden, l.nombre, h, h && l.aprobada ? 1 : 0, l.revisado_el ?? null, l.reforma ?? null, l.estado, l.detalle, JSON.stringify(l.fuentes || []), JSON.stringify(propia ? unir(JSON.parse(antes?.reformas || '[]'), l.reformas || [], h ? l.reforma : null) : l.reformas || []));
      }
      this.ajuste('alias', JSON.stringify(alias || {})); this.ajuste('familias', JSON.stringify(familias || {})); this.ajuste('cotejadas', JSON.stringify(cotejadas || {}));
      for (const [k, v] of Object.entries(vieja ? {} : { revisado, desde, hasta })) if (v) this.ajuste(k, v);
      if (propia) this.#recalcular();
    });
    return { leyes: leyes.length };
  }
}
