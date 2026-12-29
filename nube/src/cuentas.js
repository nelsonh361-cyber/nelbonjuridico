// Usuarios, invitaciones, claves, códigos y sesiones. Todo es síncrono: dos pedidos nunca se cruzan a la mitad.
import { createHash, createHmac, randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';

export const ROLES = ['lector', 'revisor', 'admin'];
export const TOPE_CUENTAS = 10;
export const HORAS_SESION = 12;
const HORAS_INVITACION = 48;
const FALLOS = 5;
const FALLOS_IP = 20; // la oficina sale a internet con una sola IP: su tope es más alto
const DESCONOCIDOS = 60; // intentos con correos que no existen antes de contestar sin gastar proceso
const ESPERA = 15 * 60;
const FALSA = `scrypt$${'A'.repeat(22)}==$${'A'.repeat(43)}=`; // para tardar lo mismo cuando el correo no existe
const MINIMO_CLAVE = 12;
const SCRYPT = { N: 32768, r: 8, p: 3, maxmem: 64 * 1024 * 1024 };

export class Aviso extends Error { constructor(texto, codigo = 400) { super(texto); this.codigo = codigo; } }

const huella = (t) => createHash('sha256').update(String(t)).digest('hex');
const nuevoToken = () => randomBytes(32).toString('base64url');

export function cifrar(clave, sal = randomBytes(16)) {
  return `scrypt$${sal.toString('base64')}$${scryptSync(clave.normalize('NFC'), sal, 32, SCRYPT).toString('base64')}`;
}
export function coincide(clave, guardada) {
  const [, sal, valor] = guardada.split('$');
  return timingSafeEqual(scryptSync(clave.normalize('NFC'), Buffer.from(sal, 'base64'), 32, SCRYPT), Buffer.from(valor, 'base64'));
}

// Una casa u oficina con IPv6 tiene millones de direcciones: se cuenta por su red (/64).
function conexion(ip) {
  if (!ip.includes(':')) return ip;
  const [a, b] = ip.split('::'), izq = a ? a.split(':') : [], der = b ? b.split(':') : [];
  return [...izq, ...(b === undefined ? [] : Array(Math.max(0, 8 - izq.length - der.length)).fill('0')), ...der].slice(0, 4).join(':');
}

const BASE32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
export function nuevoSecreto() { return [...randomBytes(32)].map((b) => BASE32[b & 31]).join(''); }
function deBase32(t) {
  let bits = 0, valor = 0;
  const sale = [];
  for (const c of t) {
    valor = ((valor << 5) | BASE32.indexOf(c)) & 0xfff;
    bits += 5;
    if (bits >= 8) { bits -= 8; sale.push((valor >> bits) & 255); }
  }
  return Buffer.from(sale);
}
export function codigoDe(secreto, paso) {
  const cuenta = Buffer.alloc(8);
  cuenta.writeBigUInt64BE(BigInt(paso));
  const h = createHmac('sha1', deBase32(secreto)).update(cuenta).digest();
  return String((h.readUInt32BE(h[19] & 15) & 0x7fffffff) % 1_000_000).padStart(6, '0');
}

export class Cuentas {
  constructor({ todas, junto, ahora }) {
    Object.assign(this, { todas, junto, ahora });
    // Los fallos de extraños se cuentan en memoria: escribirlos gastaría el cupo diario gratis de toda la cuenta.
    this.fallos = new Map();
    this.desconocidos = [];
    for (const t of [
      'usuario(id INTEGER PRIMARY KEY, correo TEXT UNIQUE, rol TEXT, clave TEXT, totp TEXT, ultimo INTEGER DEFAULT 0, activo INTEGER DEFAULT 1, creado TEXT)',
      'invitacion(huella TEXT PRIMARY KEY, correo TEXT, rol TEXT, clave TEXT, totp TEXT, caduca REAL, usada INTEGER DEFAULT 0)',
      'sesion(huella TEXT PRIMARY KEY, usuario INTEGER, caduca REAL)', 'intento(quien TEXT, cuando REAL)', 'registro(cuando TEXT, quien TEXT, accion TEXT)',
    ]) todas(`CREATE TABLE IF NOT EXISTS ${t}`);
    todas('CREATE INDEX IF NOT EXISTS intento_quien ON intento(quien, cuando)');
  }

  una(q, ...v) { return this.todas(q, ...v)[0]; }
  hora() { return new Date(this.ahora() * 1000).toISOString(); }
  anotar(quien, accion) {
    this.todas('INSERT INTO registro VALUES(?,?,?)', this.hora(), quien, accion);
    this.todas('DELETE FROM registro WHERE rowid <= (SELECT max(rowid) FROM registro) - 2000');
  }

  correo(c) {
    c = String(c ?? '').trim().toLowerCase();
    if (c.length > 200 || !/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(c)) throw new Aviso('Escriba un correo válido.');
    return c;
  }

  exigirAdmin(id) {
    const f = this.una("SELECT * FROM usuario WHERE id=? AND rol='admin' AND activo=1", id);
    if (!f) throw new Aviso('Solo un administrador puede hacer esto.', 403);
    return f;
  }

  // ---------- invitar y activar ----------
  #invitar(correo, rol, quien) {
    correo = this.correo(correo);
    if (!ROLES.includes(rol)) throw new Aviso('Rol desconocido.');
    return this.junto(() => {
      this.todas('DELETE FROM invitacion WHERE correo=? OR caduca<?', correo, this.ahora());
      const { n } = this.una('SELECT count(*) n FROM (SELECT correo FROM usuario WHERE activo=1 UNION SELECT correo FROM invitacion WHERE usada=0) WHERE correo<>?', correo);
      if (n >= TOPE_CUENTAS) throw new Aviso(`Ya hay ${TOPE_CUENTAS} cuentas. Desactive una para invitar a otra persona.`);
      const token = nuevoToken();
      this.todas('INSERT INTO invitacion(huella,correo,rol,caduca) VALUES(?,?,?,?)', huella(token), correo, rol, this.ahora() + HORAS_INVITACION * 3600);
      this.anotar(quien, `invitó a ${correo} como ${rol}`);
      return token;
    });
  }

  invitar(adminId, correo, rol) {
    const admin = this.exigirAdmin(adminId);
    if (this.correo(correo) === admin.correo && rol !== 'admin') throw new Aviso('No puede quitarse a sí mismo el rol de administrador.');
    return this.#invitar(correo, rol, admin.correo);
  }

  crearAdmin(correo) { return this.#invitar(correo, 'admin', 'PC del administrador'); }

  invitacion(token) {
    const f = this.una('SELECT * FROM invitacion WHERE huella=? AND usada=0 AND caduca>?', huella(token), this.ahora());
    if (!f) throw new Aviso('La invitación caducó o ya se usó. Pida una nueva al administrador.');
    return f;
  }

  activar(token, clave) {
    const inv = this.invitacion(token);
    clave = String(clave ?? '');
    if (clave.length < MINIMO_CLAVE || clave.length > 200) throw new Aviso(`La clave debe tener al menos ${MINIMO_CLAVE} caracteres.`);
    if (clave.toLowerCase().includes(inv.correo.split('@')[0]) || new Set(clave).size < 5) throw new Aviso('La clave es muy fácil de adivinar. Pruebe con una frase de varias palabras.');
    const secreto = nuevoSecreto();
    this.todas('UPDATE invitacion SET clave=?, totp=? WHERE huella=?', cifrar(clave), secreto, inv.huella);
    return { correo: inv.correo, secreto };
  }

  confirmar(token, codigo) {
    const inv = this.invitacion(token);
    const quien = `inv:${inv.huella.slice(0, 16)}`;
    if (this.bloqueado(quien)) throw new Aviso('Demasiados intentos. Espere 15 minutos.');
    const paso = inv.totp && this.pasoValido(inv.totp, codigo, 0);
    if (!paso) {
      this.todas('INSERT INTO intento VALUES(?,?)', quien, this.ahora());
      return false;
    }
    this.junto(() => {
      this.todas(`INSERT INTO usuario(correo,rol,clave,totp,ultimo,activo,creado) VALUES(?,?,?,?,?,1,?) ON CONFLICT(correo) DO UPDATE SET
        rol=excluded.rol, clave=excluded.clave, totp=excluded.totp, ultimo=excluded.ultimo, activo=1`, inv.correo, inv.rol, inv.clave, inv.totp, paso, this.hora().slice(0, 10));
      this.todas('DELETE FROM sesion WHERE usuario=(SELECT id FROM usuario WHERE correo=?)', inv.correo);
      this.todas('UPDATE invitacion SET usada=1, clave=NULL, totp=NULL WHERE huella=?', inv.huella);
      this.todas('DELETE FROM intento WHERE quien IN (?,?)', quien, `cuenta:${inv.correo}`);
      this.anotar(inv.correo, 'activó su cuenta');
    });
    return true;
  }

  // ---------- entrar ----------
  // Intervalo de 30 s al que corresponde el código, si vale y no se usó. Tolera un intervalo de diferencia.
  pasoValido(secreto, codigo, ultimo) {
    codigo = String(codigo ?? '').replace(/\s/g, '');
    if (!/^[0-9]{6}$/.test(codigo)) return null;
    const ahora = Math.floor(this.ahora() / 30);
    return [ahora, ahora - 1, ahora + 1].find((p) => p > ultimo && timingSafeEqual(Buffer.from(codigoDe(secreto, p)), Buffer.from(codigo))) ?? null;
  }

  bloqueado(quien) {
    this.todas('DELETE FROM intento WHERE quien=? AND cuando<?', quien, this.ahora() - ESPERA);
    return this.una('SELECT count(*) n FROM intento WHERE quien=?', quien).n >= FALLOS;
  }

  recientes(lista) { return (lista || []).filter((t) => t > this.ahora() - ESPERA); }

  fallo(desde) {
    if (this.fallos.size > 5000) this.fallos = new Map([...this.fallos].filter(([, l]) => this.recientes(l).length).slice(-2500));
    this.fallos.set(desde, [...this.recientes(this.fallos.get(desde)), this.ahora()]);
  }

  entrar(correo, clave, codigo, ip) {
    correo = String(correo ?? '').trim().toLowerCase().slice(0, 200);
    clave = String(clave ?? '').slice(0, 200);
    const quien = `cuenta:${correo}`, desde = conexion(ip), aviso = 'Demasiados intentos. Espere 15 minutos y vuelva a probar.';
    if (this.recientes(this.fallos.get(desde)).length >= FALLOS_IP) throw new Aviso(aviso);
    const f = this.una('SELECT * FROM usuario WHERE correo=? AND activo=1', correo);
    if (!f) {
      this.fallo(desde);
      this.desconocidos = [...this.recientes(this.desconocidos), this.ahora()].slice(-DESCONOCIDOS - 1);
      if (this.desconocidos.length <= DESCONOCIDOS) coincide(clave, FALSA);
      return null;
    }
    if (this.bloqueado(quien)) throw new Aviso(aviso);
    this.todas('INSERT INTO intento VALUES(?,?)', quien, this.ahora());
    const paso = coincide(clave, f.clave) && this.pasoValido(f.totp, codigo, f.ultimo);
    if (!paso) {
      this.fallo(desde);
      this.anotar(correo, `no pudo entrar desde ${ip}`);
      return null;
    }
    const token = nuevoToken();
    this.junto(() => {
      this.fallos.delete(desde);
      this.todas('DELETE FROM intento WHERE quien=?', quien);
      this.todas('UPDATE usuario SET ultimo=? WHERE id=?', paso, f.id);
      this.todas('DELETE FROM sesion WHERE caduca<?', this.ahora());
      this.todas('INSERT INTO sesion VALUES(?,?,?)', huella(token), f.id, this.ahora() + HORAS_SESION * 3600);
      this.anotar(correo, `entró desde ${ip}`);
    });
    return token;
  }

  sesion(token) {
    return token ? this.una('SELECT u.id, u.correo, u.rol FROM sesion s JOIN usuario u ON u.id=s.usuario WHERE s.huella=? AND s.caduca>? AND u.activo=1', huella(token), this.ahora()) : undefined;
  }

  salir(token) { this.todas('DELETE FROM sesion WHERE huella=?', huella(token || '')); }

  desactivar(adminId, id) {
    const admin = this.exigirAdmin(adminId);
    if (admin.id === id) throw new Aviso('No puede desactivar su propia cuenta.');
    const f = this.una('SELECT correo FROM usuario WHERE id=?', id);
    if (!f) throw new Aviso('Esa cuenta no existe.');
    this.junto(() => {
      this.todas('UPDATE usuario SET activo=0 WHERE id=?', id);
      this.todas('DELETE FROM sesion WHERE usuario=?', id);
      this.todas('DELETE FROM invitacion WHERE correo=?', f.correo);
      this.anotar(admin.correo, `desactivó a ${f.correo}`);
    });
  }

  lista(adminId) {
    this.exigirAdmin(adminId);
    return {
      usuarios: this.todas('SELECT id, correo, rol, activo, creado FROM usuario ORDER BY activo DESC, correo'),
      pendientes: this.todas('SELECT correo, rol FROM invitacion WHERE usada=0 AND caduca>? ORDER BY correo', this.ahora()), tope: TOPE_CUENTAS,
    };
  }
}
