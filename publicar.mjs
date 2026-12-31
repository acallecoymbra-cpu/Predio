// Arma la versión para GitHub Pages: página fija, sin panel ni servidor, con los precios y estados del momento.
// Uso: npm start en otra ventana y luego: node publicar.mjs <carpeta de salida>
import { cpSync, rmSync, readFileSync, writeFileSync, existsSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
const RAIZ = import.meta.dirname, SAL = resolve(process.argv[2] ?? join(RAIZ, 'renders', 'publico')), URL_ = process.env.ORIGEN ?? 'http://localhost:4180';
const r = await fetch(URL_ + '/api/datos'); if (!r.ok) throw new Error('El servidor no respondió. Abre la demo primero.');
const datos = await r.json(); if (existsSync(SAL)) for (const f of readdirSync(SAL)) if (f !== '.git') rmSync(join(SAL, f), { recursive: true });
cpSync(join(RAIZ, 'web'), SAL, { recursive: true, filter: f => !/panel\.(html|js)$/.test(f) });
writeFileSync(join(SAL, 'datos.json'), JSON.stringify(datos)); writeFileSync(join(SAL, '.nojekyll'), '');
const h = readFileSync(join(SAL, 'index.html'), 'utf8'), n = h.replace('<html lang="es">', '<html lang="es" data-fija>').replace('<link rel="icon"', '<meta name="robots" content="noindex">\n<link rel="icon"');
if (n === h) throw new Error('No se pudo marcar la página como fija'); writeFileSync(join(SAL, 'index.html'), n);
console.log('Lista en', SAL, '·', datos.unidades.length, 'unidades');
