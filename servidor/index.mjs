// Servidor de la demo: página pública, panel y datos de unidades. Sin dependencias; necesita Node 24.
import { createServer } from 'node:http';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync, writeFileSync, existsSync, statSync, createReadStream, mkdirSync } from 'node:fs';
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';
import { join, resolve, extname, sep } from 'node:path';

const RAIZ = resolve(import.meta.dirname, '..'), WEB = join(RAIZ, 'web');
const LOCAL = process.env.DATOS_DIR ? resolve(process.env.DATOS_DIR) : join(RAIZ, 'datos', 'local');
mkdirSync(LOCAL, { recursive: true });
export const proyecto = JSON.parse(readFileSync(join(RAIZ, 'datos', 'proyecto.json'), 'utf8'));
const ESTADOS = ['disponible', 'reservado', 'vendido'];

/* ---------- datos ---------- */
const db = new DatabaseSync(join(LOCAL, 'predio.db'));
db.exec(`PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS unidad(codigo TEXT PRIMARY KEY, piso INTEGER NOT NULL, letra TEXT NOT NULL, precio INTEGER NOT NULL CHECK(precio>0), estado TEXT NOT NULL CHECK(estado IN('disponible','reservado','vendido')), actualizado TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ajuste(clave TEXT PRIMARY KEY, valor TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS evento(dia TEXT NOT NULL, codigo TEXT NOT NULL, tipo TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY(dia,codigo,tipo));
CREATE TABLE IF NOT EXISTS cambio(id INTEGER PRIMARY KEY, cuando TEXT NOT NULL, codigo TEXT NOT NULL, campo TEXT NOT NULL, antes TEXT, despues TEXT);`);
const ahora = () => new Date().toISOString();
const hoy = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/La_Paz' }).format(new Date());

function sembrar() {
  if (db.prepare('SELECT count(*) n FROM unidad').get().n) return;
  // Precios y estados de ejemplo, en bolivianos: no son de un proyecto real.
  const vendidas = ['1B', '2A', '2B', '3B', '3D', '4E', '5B', '6A', '7C', '8A'], reservadas = ['1D', '4C', '5D', '6B', '8E'];
  const poner = db.prepare('INSERT INTO unidad VALUES(?,?,?,?,?,?)');
  for (let p = 1; p <= proyecto.pisos; p++) for (const [l, lu] of Object.entries(proyecto.lugares)) {
    const t = proyecto.tipos[lu.tipo], m2 = t.ancho * t.fondo + (t.balcon[1] - t.balcon[0]) * proyecto.balcon * 0.5, c = p + l;
    const precio = Math.round(m2 * (14600 + p * 260 + (l === 'A' || l === 'C' ? 350 : 0)) / 1000) * 1000;
    poner.run(c, p, l, precio, vendidas.includes(c) ? 'vendido' : reservadas.includes(c) ? 'reservado' : 'disponible', ahora());
  }
}
sembrar();
const AJUSTES = { cambio: '11.80', whatsapp: '', anticipo: '30', cuotas: '24' };
for (const [k, v] of Object.entries(AJUSTES)) db.prepare('INSERT OR IGNORE INTO ajuste VALUES(?,?)').run(k, v);
const ajustes = () => Object.fromEntries(db.prepare('SELECT clave,valor FROM ajuste').all().map(a => [a.clave, a.valor]));
const unidades = () => db.prepare('SELECT codigo,piso,letra,precio,estado,actualizado FROM unidad ORDER BY piso,letra').all();

/* ---------- clave del panel: se crea sola la primera vez y queda fuera del repositorio ---------- */
const ARCHIVO = join(LOCAL, 'clave-panel.txt');
let clave = process.env.PANEL_CLAVE;
if (!clave) {
  if (!existsSync(ARCHIVO)) { writeFileSync(ARCHIVO, randomBytes(9).toString('base64url') + '\n', { mode: 0o600 }); }
  clave = readFileSync(ARCHIVO, 'utf8').trim();
}
const SAL = randomBytes(16), HUELLA = scryptSync(clave, SAL, 32), sesiones = new Map(), intentos = new Map(), HORAS = 8 * 3600e3;
const sesionDe = req => { const s = /(?:^|;\s*)predio=([\w-]+)/.exec(req.headers.cookie ?? '')?.[1], v = s && sesiones.get(s); if (!v) return null; if (v < Date.now()) { sesiones.delete(s); return null; } return s; };

/* ---------- respuestas ---------- */
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.png': 'image/png' };
const SEGURIDAD = { 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'strict-origin-when-cross-origin', 'X-Frame-Options': 'SAMEORIGIN', 'Content-Security-Policy': "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'self'; base-uri 'none'; form-action 'self'" };
class Fallo extends Error { constructor(codigo, texto) { super(texto); this.codigo = codigo; } }
const json = (res, dato, codigo = 200, mas = {}) => { res.writeHead(codigo, { 'Content-Type': TIPOS['.json'], 'Cache-Control': 'no-store', ...SEGURIDAD, ...mas }); res.end(JSON.stringify(dato)); };
async function cuerpo(req, tope = 64e3) {
  if (!/^application\/json\b/.test(req.headers['content-type'] ?? '')) throw new Fallo(415, 'Se esperaba JSON.');
  const o = req.headers.origin; if (o && new URL(o).host !== req.headers.host) throw new Fallo(403, 'Origen no permitido.');
  let n = 0; const p = []; for await (const c of req) { n += c.length; if (n > tope) throw new Fallo(413, 'Demasiados datos.'); p.push(c); }
  let d; try { d = JSON.parse(Buffer.concat(p).toString('utf8')); } catch { throw new Fallo(400, 'Datos mal formados.'); }
  if (!d || typeof d !== 'object') throw new Fallo(400, 'Datos mal formados.'); return d;
}
function estatico(req, res, ruta) {
  const f = resolve(WEB, '.' + (ruta === '/' ? '/index.html' : ruta === '/panel' ? '/panel.html' : ruta));
  if (!f.startsWith(WEB + sep) || !existsSync(f) || !statSync(f).isFile()) throw new Fallo(404, 'No encontrado.');
  const s = statSync(f), et = `"${s.size.toString(36)}-${Math.round(s.mtimeMs).toString(36)}"`, h = { 'Content-Type': TIPOS[extname(f)] ?? 'application/octet-stream', ETag: et, 'Cache-Control': extname(f) === '.webp' ? 'public, max-age=86400' : 'no-cache', ...SEGURIDAD };
  if (req.headers['if-none-match'] === et) { res.writeHead(304, h); return res.end(); }
  res.writeHead(200, { ...h, 'Content-Length': s.size }); if (req.method === 'HEAD') return res.end(); createReadStream(f).pipe(res);
}

/* ---------- cambios de unidades ---------- */
function validar(c) {
  const u = db.prepare('SELECT * FROM unidad WHERE codigo=?').get(String(c.codigo ?? '').toUpperCase()); if (!u) throw new Fallo(400, `No existe la unidad ${String(c.codigo).slice(0, 12)}.`);
  const precio = c.precio === undefined ? u.precio : Number(c.precio), estado = c.estado ?? u.estado;
  if (!Number.isInteger(precio) || precio < 1000 || precio > 1e8) throw new Fallo(400, `${u.codigo}: el precio debe ser un número entero en bolivianos.`);
  if (!ESTADOS.includes(estado)) throw new Fallo(400, `${u.codigo}: el estado debe ser disponible, reservado o vendido.`);
  return { u, precio, estado };
}
function guardar(lista) {
  if (!Array.isArray(lista) || !lista.length || lista.length > 500) throw new Fallo(400, 'No hay cambios para guardar.');
  const v = lista.map(validar), t = ahora(); let n = 0; // primero se valida todo: o entra completo o no entra nada
  db.exec('BEGIN');
  try {
    for (const { u, precio, estado } of v) {
      if (precio === u.precio && estado === u.estado) continue; n++;
      db.prepare('UPDATE unidad SET precio=?,estado=?,actualizado=? WHERE codigo=?').run(precio, estado, t, u.codigo);
      const a = db.prepare('INSERT INTO cambio(cuando,codigo,campo,antes,despues) VALUES(?,?,?,?,?)');
      if (precio !== u.precio) a.run(t, u.codigo, 'precio', String(u.precio), String(precio)); if (estado !== u.estado) a.run(t, u.codigo, 'estado', u.estado, estado);
    }
    db.exec('COMMIT');
  } catch (e) { db.exec('ROLLBACK'); throw e; }
  return n;
}
const REGLAS = { cambio: v => /^\d{1,3}(\.\d{1,4})?$/.test(v) && +v > 0, whatsapp: v => v === '' || /^\d{8,15}$/.test(v), anticipo: v => /^\d{1,2}$/.test(v) && +v >= 5, cuotas: v => /^\d{1,3}$/.test(v) && +v >= 1 };
const NOMBRES = { cambio: 'El tipo de cambio', whatsapp: 'El número de WhatsApp (con código de país, solo números)', anticipo: 'La cuota inicial', cuotas: 'El número de cuotas' };

const RUTAS = {
  'GET /api/datos': (q, r) => { const { cambio, whatsapp, anticipo, cuotas } = ajustes(); json(r, { proyecto, unidades: unidades(), ajustes: { cambio: +cambio, whatsapp, anticipo: +anticipo, cuotas: +cuotas } }); },
  'POST /api/evento': async (q, r) => {
    const { codigo, tipo } = await cuerpo(q, 500); if (!['vista', 'whatsapp'].includes(tipo) || !db.prepare('SELECT 1 FROM unidad WHERE codigo=?').get(String(codigo))) throw new Fallo(400, 'Evento no válido.');
    db.prepare('INSERT INTO evento VALUES(?,?,?,1) ON CONFLICT DO UPDATE SET n=n+1').run(hoy(), codigo, tipo); json(r, { ok: true }); // solo cuenta: no guarda datos de la persona
  },
  'POST /api/entrar': async (q, r) => {
    const ip = q.socket.remoteAddress, i = intentos.get(ip) ?? { n: 0, hasta: 0 }; if (i.hasta > Date.now()) throw new Fallo(429, 'Demasiados intentos. Espera un minuto.');
    const d = await cuerpo(q, 1000); if (!timingSafeEqual(scryptSync(String(d.clave ?? ''), SAL, 32), HUELLA)) { i.n++; if (i.n >= 5) { i.n = 0; i.hasta = Date.now() + 60e3; } intentos.set(ip, i); throw new Fallo(401, 'La clave no es correcta.'); }
    intentos.delete(ip); const s = randomBytes(24).toString('base64url'); sesiones.set(s, Date.now() + HORAS);
    json(r, { ok: true }, 200, { 'Set-Cookie': `predio=${s}; HttpOnly; SameSite=Strict; Path=/; Max-Age=${HORAS / 1000}${process.env.HTTPS === '1' ? '; Secure' : ''}` });
  },
};
const PANEL = {
  'GET /api/panel': (q, r) => json(r, { proyecto, unidades: unidades(), ajustes: ajustes(), eventos: db.prepare('SELECT codigo,tipo,sum(n) n FROM evento GROUP BY codigo,tipo').all(), cambios: db.prepare('SELECT cuando,codigo,campo,antes,despues FROM cambio ORDER BY id DESC LIMIT 12').all() }),
  'POST /api/panel/unidades': async (q, r) => { const d = await cuerpo(q); json(r, { cambiadas: guardar(d.unidades), unidades: unidades() }); },
  'POST /api/panel/ajustes': async (q, r) => {
    const d = await cuerpo(q), e = Object.entries(d).filter(([k]) => k in REGLAS).map(([k, v]) => [k, String(v).trim()]);
    for (const [k, v] of e) if (!REGLAS[k](v)) throw new Fallo(400, `${NOMBRES[k]} no es válido.`);
    for (const [k, v] of e) db.prepare('UPDATE ajuste SET valor=? WHERE clave=?').run(v, k); json(r, { ajustes: ajustes() });
  },
  'POST /api/salir': async (q, r) => { sesiones.delete(sesionDe(q)); json(r, { ok: true }, 200, { 'Set-Cookie': 'predio=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0' }); },
};
export const servidor = createServer(async (req, res) => {
  try {
    const ruta = decodeURIComponent(new URL(req.url, 'http://x').pathname), k = `${req.method} ${ruta}`;
    if (RUTAS[k]) return await RUTAS[k](req, res);
    if (PANEL[k]) { if (!sesionDe(req)) throw new Fallo(401, 'Tu sesión terminó. Vuelve a entrar.'); return await PANEL[k](req, res); }
    if (ruta.startsWith('/api/')) throw new Fallo(404, 'No encontrado.');
    if (!['GET', 'HEAD'].includes(req.method)) throw new Fallo(405, 'Método no permitido.');
    estatico(req, res, ruta);
  } catch (e) {
    if (!(e instanceof Fallo) && !(e instanceof URIError)) console.error(e);
    if (!res.headersSent) json(res, { error: e instanceof Fallo ? e.message : 'Algo falló. Vuelve a intentar.' }, e.codigo > 99 ? e.codigo : e instanceof URIError ? 400 : 500); else res.destroy();
  }
});
if (process.argv[1] && resolve(process.argv[1]) === import.meta.filename) {
  const puerto = +(process.env.PUERTO ?? 4180), anfitrion = process.env.ANFITRION ?? '127.0.0.1';
  servidor.listen(puerto, anfitrion, () => console.log(`Demo: http://localhost:${puerto}   Panel: http://localhost:${puerto}/panel   Clave del panel: ${process.env.PANEL_CLAVE ? 'la de PANEL_CLAVE' : ARCHIVO}`));
}
