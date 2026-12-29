// La revisión diaria, sin la PC: lee el Registro Oficial, guarda lo nuevo y anota qué leyes puede reformar.
// Avanza por pasos cortos, porque el plan gratis limita los pedidos de cada vuelta. Cada paso dice en cuánto tiempo sigue el próximo.
import { LISTAS, ajeno, clasesDe, detectar, interes, leerArbol, leerCanal, leerEnlaces, tipoDe } from './detector.js';

const SITIO = 'https://www.registroficial.gob.ec/', PDF = 'https://esacc.corteconstitucional.gob.ec/storage/api/v1/10_DWL_FL/';
const LISTA_DE = { registro: 'registro oficial', suplemento: 'suplemento', especial: 'edicion especial', constitucional: 'edicion constitucional', juridica: 'edicion juridica' };
const VUELTAS = 400, PAGINAS = 12, REPASO = 10, REPASO_LARGO = 60, SIN_ENLACE = 45; // páginas del canal por paso; días hacia atrás
const ESPERAS = [60, 600, 1800, 3600, 3600, 7200, 7200]; // segundos, si el sitio oficial falla
const TOPE_PDF = 40_000_000, PAGINAS_PDF = 12, MIRADAS = 5; // páginas por vuelta: con texto, y escaneadas
const menos = (fecha, dias) => new Date(Date.parse(fecha) - dias * 86400_000).toISOString().slice(0, 10);

export class Revision {
  // traer(url, {datos, tope}) devuelve {ok, estado, texto(), bytes()}; abrir(bytes) devuelve {paginas, texto(n), escaneada(t), mirar(n)}.
  constructor({ nucleo, traer, abrir }) {
    Object.assign(this, { nucleo, traer, abrir, abierto: null });
    nucleo.todas('CREATE TABLE IF NOT EXISTS lectura(edicion INTEGER, pagina INTEGER, texto TEXT, PRIMARY KEY(edicion, pagina)) WITHOUT ROWID');
  }

  get estado() { return JSON.parse(this.nucleo.ajuste('revision') || 'null'); }
  set estado(e) { this.nucleo.ajuste('revision', JSON.stringify(e)); }
  ahora() { return new Date(this.nucleo.ahora() * 1000).toISOString(); }

  // Falso si ya hay una en marcha.
  empezar(leer = []) {
    const e = this.estado;
    if (e?.paso && this.nucleo.ahora() - Date.parse(e.movida) / 1000 < 3 * 3600) return false;
    const hasta = this.nucleo.ajuste('hasta') || menos(this.ahora(), 30), domingo = new Date(this.nucleo.ahora() * 1000).getUTCDay() === 0;
    this.estado = { paso: 'canal', inicio: this.ahora(), movida: this.ahora(), pagina: 1, limite: menos(hasta, domingo ? REPASO_LARGO : REPASO), leer: [...leer], nuevas: 0, leidas: 0, avisos: [], sin_leer: [], fallas: 0 };
    return true;
  }

  // Hace un paso. Devuelve los segundos hasta el próximo, o null si terminó.
  async seguir() {
    const e = this.estado;
    if (!e?.paso) return null;
    e.vueltas = (e.vueltas || 0) + 1;
    if (e.vueltas > VUELTAS) { // seguro: una revisión trabada no puede gastar el cupo del día
      e.error = `Se detuvo tras ${VUELTAS} vueltas, en el paso «${e.paso}»`;
      this.#soltar(e); this.#anotar(e, false); e.paso = null; this.estado = e;
      return null;
    }
    try {
      await this[`_${e.paso}`](e);
      e.fallas = 0;
    } catch (x) {
      e.fallas++; e.error = String(x.message || x).slice(0, 200);
      console.warn('Revisión, paso', e.paso, 'falla', e.fallas, e.error);
      if (e.paso === 'leer' && e.fallas >= 3) { this.#soltar(e); this.#sinLeer(e, e.leer.shift(), 'no se pudo abrir el documento'); e.fallas = 0; }
      if (e.fallas > ESPERAS.length) { this.#anotar(e, false); e.paso = null; }
    }
    e.movida = this.ahora();
    this.estado = e;
    return e.paso ? (e.fallas ? ESPERAS[e.fallas - 1] : 1) : null;
  }

  async _canal(e) {
    for (let i = 0; i < PAGINAS; i++) {
      const lote = leerCanal(await this.#texto(`${SITIO}feed/${e.pagina > 1 ? `?paged=${e.pagina}` : ''}`, e.pagina > 1));
      if (!lote.length && e.pagina === 1) throw new Error('El Registro Oficial respondió sin ninguna edición');
      const nuevas = lote.filter((x) => !this.nucleo.una('SELECT 1 FROM edicion WHERE id=?', x.id));
      const filas = nuevas.map((x) => {
        const grado = interes(x.titulo, x.sumario), limpia = ajeno(x.sumario) ? 'Vea el sumario en el Registro Oficial.' : x.sumario;
        if (grado === 2) e.leer.push(x.id);
        return { id: x.id, titulo: x.titulo, fecha: x.fecha, sumario: limpia, enlace: /^https:\/\/www\.registroficial\.gob\.ec\//.test(x.enlace) ? x.enlace : null, pdf: null, tipo: tipoDe(`${x.categoria} ${x.titulo}`), clases: clasesDe(x.sumario), leyes: [], interesa: grado > 0, huella: 'nube' };
      });
      if (filas.length) this.nucleo.cargarEdiciones(filas);
      e.nuevas += filas.length;
      if (!lote.length || lote.every((x) => x.fecha < e.limite)) { e.paso = 'enlaces'; e.listas = null; return; }
      e.pagina++;
    }
  }

  // El enlace de cada PDF sale de las listas mensuales del sitio: una lista por paso.
  async _enlaces(e) {
    if (!e.listas) {
      const faltan = {};
      for (const x of this.nucleo.todas('SELECT id, titulo, fecha FROM edicion WHERE fecha>=? AND pdf IS NULL', menos(this.ahora(), SIN_ENLACE))) {
        const l = LISTA_DE[tipoDe(x.titulo)];
        for (const mes of new Set([x.fecha.slice(0, 7), menos(x.fecha, 12).slice(0, 7)])) (faltan[l] ??= {})[mes] = [...(faltan[l][mes] || []), x.id];
      }
      e.listas = Object.entries(faltan).flatMap(([l, meses]) => Object.entries(meses).sort().reverse().map(([mes, ids]) => ({ l, mes, ids })));
    }
    const t = e.listas.shift();
    if (!t) { e.paso = 'leer'; return; }
    const buscadas = new Set(t.ids.filter((id) => this.nucleo.una('SELECT 1 FROM edicion WHERE id=? AND pdf IS NULL', id)));
    if (!buscadas.size) return;
    const carpeta = leerArbol(await this.#texto(`${SITIO}${LISTAS[t.l]}/`))[t.mes], vistos = new Set();
    for (let pagina = 1; carpeta && buscadas.size && pagina <= 35; pagina++) {
      const r = JSON.parse(await this.#texto(`${SITIO}wp-admin/admin-ajax.php`, false, { action: 'get_term_post_kilur_con_imagen', ...carpeta, page: pagina }));
      const lote = leerEnlaces(r.data), antes = vistos.size;
      for (const [id, url] of lote) {
        vistos.add(id);
        if (buscadas.delete(id) && url.startsWith(PDF)) this.nucleo.todas('UPDATE edicion SET pdf=? WHERE id=?', url, id);
      }
      if (vistos.size === antes) break;
    }
  }

  // Lee un documento de a pocas páginas: varias si traen texto, una sola si hay que reconocer las letras.
  async _leer(e) {
    const id = e.leer[0];
    if (!id) { e.paso = 'cerrar'; return; }
    const x = this.nucleo.una('SELECT id, titulo, fecha, sumario, enlace, pdf FROM edicion WHERE id=?', id);
    if (!x?.pdf) { this.#sinLeer(e, id, 'el sitio todavía no muestra el PDF'); e.leer.shift(); return; }
    if (this.abierto?.id !== id) { // entre un paso y otro suele seguir en memoria
      const r = await this.traer(x.pdf, { tope: TOPE_PDF });
      if (!r.ok) { if (r.estado === 413) { this.#sinLeer(e, id, 'el documento es muy grande'); e.leer.shift(); return; } throw new Error(`El documento respondió ${r.estado}`); }
      this.abierto = { id, doc: await this.abrir(await r.bytes()) };
    }
    const { doc } = this.abierto;
    if (e.doc?.id !== id) { this.nucleo.todas('DELETE FROM lectura'); e.doc = { id, pagina: 1, total: doc.paginas, lote: MIRADAS, miradas: 0, malas: 0 }; }
    // Si la vuelta anterior no terminó una página, primero se intenta sola; si aun así no se puede, se sigue sin ella.
    const trabada = e.doc.mirando === e.doc.pagina, saltar = trabada && e.doc.lote === 1;
    if (trabada) e.doc.lote = 1;
    const antes = e.doc.pagina;
    e.doc.lote ??= MIRADAS;
    for (let hojas = 0, miradas = 0; hojas < PAGINAS_PDF && miradas < e.doc.lote && e.doc.pagina <= doc.paginas; hojas++) {
      const n = e.doc.pagina;
      let t = await doc.texto(n);
      if (doc.escaneada(t)) {
        if (saltar && !hojas) e.doc.malas++;
        else {
          e.doc.mirando = n; this.estado = e;
          const vista = await doc.mirar(n);
          miradas++;
          if (vista) e.doc.miradas++;
          if (vista.length > t.length) t = vista;
        }
      }
      this.nucleo.todas('INSERT OR REPLACE INTO lectura VALUES(?,?,?)', id, n, t);
      e.doc.pagina++;
    }
    if (e.doc.pagina === antes) throw new Error('La lectura no avanza');
    if (e.doc.pagina <= doc.paginas) return;
    const paginas = this.nucleo.todas('SELECT texto FROM lectura WHERE edicion=? ORDER BY pagina', id).map((p) => p.texto);
    if (e.doc.malas) e.sin_leer.push({ titulo: x.titulo, fecha: x.fecha, porque: `${e.doc.malas} de sus ${doc.paginas} páginas no se pudieron leer` });
    this.#reformas(e, x, detectar(paginas, x.sumario));
    e.leidas++;
    this.#soltar(e);
    e.leer.shift();
  }

  #soltar(e) { this.abierto?.doc.cerrar?.(); this.abierto = null; e.doc = null; this.nucleo.todas('DELETE FROM lectura'); }

  // Cuando no se puede leer, vale lo que dice el sumario y queda anotado para una persona.
  #sinLeer(e, id, porque) {
    const x = this.nucleo.una('SELECT id, titulo, fecha, sumario, enlace, pdf FROM edicion WHERE id=?', id);
    if (!x) return;
    e.sin_leer.push({ titulo: x.titulo, fecha: x.fecha, porque });
    this.#reformas(e, x, detectar([x.sumario], x.sumario));
  }

  #reformas(e, x, halladas) {
    if (!halladas.length) return;
    this.nucleo.todas('UPDATE edicion SET leyes=?, interesa=1 WHERE id=?', JSON.stringify(halladas.map((h) => h.sigla)), x.id);
    for (const h of halladas) {
      const detalle = Object.fromEntries(Object.entries(h.detalle).map(([a, [p, t]]) => [a, [p, t.slice(0, 400)]]));
      const dato = { titulo: x.titulo, fecha: x.fecha, articulos: h.articulos, pagina: h.pagina, pdf: x.pdf, enlace: x.enlace, extracto: h.extracto.slice(0, 400), detalle };
      if (ajeno(JSON.stringify(dato))) Object.assign(dato, { extracto: 'Vea el texto en el Registro Oficial.', detalle: {} });
      this.nucleo.sumarReforma(h.sigla, dato);
      e.avisos.push({ sigla: h.sigla, titulo: x.titulo, fecha: x.fecha, articulos: h.articulos });
    }
  }

  async _cerrar(e) {
    this.nucleo.cerrarRevision(this.ahora());
    this.#anotar(e, true);
    e.paso = null;
  }

  #anotar(e, bien) {
    const todas = JSON.parse(this.nucleo.ajuste('revisiones') || '[]');
    todas.unshift({ cuando: this.ahora(), bien, nuevas: e.nuevas, leidas: e.leidas, avisos: e.avisos, sin_leer: e.sin_leer, error: bien ? '' : e.error });
    this.nucleo.ajuste('revisiones', JSON.stringify(todas.slice(0, 15)));
  }

  async #texto(url, vacioSiFalta = false, datos = null) {
    const r = await this.traer(url, { datos });
    if (vacioSiFalta && r.estado === 404) return ''; // el canal responde 404 cuando se acaban las páginas
    if (!r.ok) throw new Error(`El Registro Oficial respondió ${r.estado}`);
    return r.texto();
  }
}
