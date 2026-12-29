// Puerta de entrada. Las pantallas salen de `web/`; todo lo demás lo atiende un solo objeto con su base de datos.
import { DurableObject } from 'cloudflare:workers';
import { abrir } from './lector.js';
import { motor } from './motor.js';
import { Nucleo, respuesta } from './nucleo.js';
import { Revision } from './revision.js';

// Pedidos de la revisión diaria: solo a los dos sitios oficiales y sin seguir desvíos a otros.
const OFICIALES = ['www.registroficial.gob.ec', 'esacc.corteconstitucional.gob.ec'];
async function pedir(url, { datos = null, tope = 5_000_000 } = {}) {
  if (!OFICIALES.includes(new URL(url).hostname)) throw new Error('Dirección no permitida');
  const r = await fetch(url, { redirect: 'manual', method: datos ? 'POST' : 'GET', body: datos ? new URLSearchParams(datos) : undefined, headers: { 'user-agent': 'Mozilla/5.0 (NelbonJuridico; uso personal)' }, signal: AbortSignal.timeout(60_000) });
  const grande = +(r.headers.get('content-length') || 0) > tope;
  if (!r.ok || grande) await r.body?.cancel();
  return { ok: r.ok && !grande, estado: grande ? 413 : r.status, texto: () => r.text(), bytes: async () => new Uint8Array(await r.arrayBuffer()) };
}

// Trae el PDF del sitio oficial en el momento, sin guardarlo. Si el sitio no lo entrega, abre el enlace oficial.
async function traer(dato, descargar) {
  const { url, nombre } = await dato.json();
  let r = null;
  try { r = await fetch(url, { redirect: 'manual', headers: { 'user-agent': 'Mozilla/5.0 (LeyesEnLinea)' }, signal: AbortSignal.timeout(25_000) }); } catch (e) { console.warn('El sitio oficial no respondió', e.message); }
  if (!r?.ok || !/pdf/i.test(r.headers.get('content-type') || '')) return new Response(null, { status: 302, headers: { location: url, 'cache-control': 'no-store', 'referrer-policy': 'no-referrer' } });
  const largo = r.headers.get('content-length');
  return new Response(r.body, { headers: {
    'content-type': 'application/pdf', ...(largo ? { 'content-length': largo } : {}), 'content-disposition': `${descargar ? 'attachment' : 'inline'}; filename="${nombre}"`,
    'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'no-referrer', 'strict-transport-security': 'max-age=31536000', 'cache-control': 'private, max-age=3600',
  } });
}

const TOPE = 20_000;
const TOPE_CARGA = 20_000_000;

export class Leyes extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    const { sql } = ctx.storage;
    this.filas = { leidas: 0, escritas: 0 }; // el plan gratis cuenta filas por día
    this.nucleo = new Nucleo({
      todas: (q, ...v) => {
        const c = sql.exec(q, ...v), r = c.toArray();
        this.filas.leidas += c.rowsRead;
        this.filas.escritas += c.rowsWritten;
        return r;
      },
      junto: (f) => ctx.storage.transactionSync(f),
      claveCarga: env.CLAVE_CARGA,
      escritas: () => this.filas.escritas,
      revisar: (leer) => this.revisar(leer),
    });
    this.revision = new Revision({ nucleo: this.nucleo, traer: pedir, abrir: (bytes) => abrir(bytes, motor) });
  }

  // La llama el reloj de Cloudflare a las 7h00 de Ecuador, o un administrador con el botón.
  revisar(leer = []) {
    if (this.env.REVISION !== 'si') return false; // apagada mientras la app se termina de armar en la PC
    const empezo = this.revision.empezar(leer);
    if (empezo) this.ctx.storage.setAlarm(Date.now() + 500);
    return empezo;
  }

  async alarm() {
    if (this.env.REVISION !== 'si') return;
    const antes = { ...this.filas }, paso = this.revision.estado?.paso, espera = await this.revision.seguir();
    console.log(`Revisión, ${paso}: sigue en ${espera ?? 'mañana'}, filas leídas ${this.filas.leidas - antes.leidas}, escritas ${this.filas.escritas - antes.escritas}`);
    if (espera !== null) await this.ctx.storage.setAlarm(Date.now() + espera * 1000);
  }

  async fetch(pedido) {
    const antes = { ...this.filas }, r = await this.nucleo.atender(pedido);
    console.log(`${pedido.method} ${new URL(pedido.url).pathname.split('/').slice(0, 3).join('/')} ${r.status}, filas leídas ${this.filas.leidas - antes.leidas}, escritas ${this.filas.escritas - antes.escritas}`);
    return r;
  }
}

export default {
  async scheduled(evento, env) {
    await env.LEYES.get(env.LEYES.idFromName('unica'), { locationHint: 'sam' }).revisar();
  },

  async fetch(pedido, env) {
    const { pathname, searchParams } = new URL(pedido.url);
    if (!pathname.startsWith('/api/') && pathname !== '/salud') return env.PAGINA.fetch(pedido);
    if (!['GET', 'HEAD'].includes(pedido.method)) {
      const largo = pedido.headers.get('content-length');
      if (!/^\d+$/.test(largo || '') || +largo > (pathname === '/api/carga' ? TOPE_CARGA : TOPE)) return respuesta({ error: 'Pedido demasiado grande.' }, 413);
    }
    try {
      const r = await env.LEYES.get(env.LEYES.idFromName('unica'), { locationHint: 'sam' }).fetch(pedido);
      return pathname.startsWith('/api/pdf/') && r.ok ? await traer(r, searchParams.get('descargar') === '1') : r;
    } catch (e) {
      console.error('El objeto no respondió', e);
      return respuesta({ error: 'La app no está disponible en este momento. Intente en unos minutos.' }, 503);
    }
  },
};
