// Dibuja el plano con las mismas medidas que generan el edificio 3D. La fachada siempre queda abajo.
const n1 = v => v.toLocaleString('es-BO', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
export function plano(proyecto, letra, mapa = false) {
  const lu = proyecto.lugares[letra], t = proyecto.tipos[lu.tipo], W = t.ancho, H = t.fondo, B = proyecto.balcon, gira = lu.espejoX !== lu.espejoY;
  const X = (x, w = 0) => +(gira ? W - x - w : x).toFixed(3), Y = (y, h = 0) => +(H - y - h).toFixed(3), r = (x, y, w, h, e = '') => `<rect x="${X(x, w)}" y="${Y(y, h)}" width="${w}" height="${h}" ${e}/>`;
  const corto = { 'Dormitorio principal': 'Dormitorio 1', 'Baño en suite': 'Baño 1', 'Lavandería': 'Lavand.' };
  let s = '';
  for (const a of t.ambientes) s += r(a.x, a.y, a.w, a.h, `fill="${/Baño|Lavand/.test(a.n) ? '#e6ecef' : /Cocina|Ingreso|Pasillo|Vestidor/.test(a.n) ? '#f3f0f1' : '#fbf6ef'}"`);
  s += r(t.balcon[0], -B, t.balcon[1] - t.balcon[0], B, 'fill="#ecd9cf" stroke="#a4341a" stroke-width=".05"');
  const linea = (x0, y0, x1, y1, g, c = '#241a1b') => `<path d="M${X(x0)} ${Y(y0)}L${X(x1)} ${Y(y1)}" stroke="${c}" stroke-width="${g}"/>`;
  const mueble = 'fill="#fff" stroke="#a3969a" stroke-width=".035"';
  for (const q of t.muebles ?? []) {
    s += r(q.x, q.y, q.w, q.h, mueble); const h = q.f[0] === 'x', mas = q.f[1] === '+', la = h ? q.h : q.w;
    if (q.k === 'cama') for (let n = la > 1.4 ? 2 : 1, i = 0; i < n; i++) { const w = la / n - .16, p = q[h ? 'y' : 'x'] + i * la / n + .08, d = mas ? .14 : (h ? q.w : q.h) - .5; s += h ? r(q.x + d, p, .36, w, mueble) : r(p, q.y + d, w, .36, mueble); }
    if (q.k === 'ducha') s += linea(q.x, q.y, q.x + q.w, q.y + q.h, .03, '#a3969a') + linea(q.x, q.y + q.h, q.x + q.w, q.y, .03, '#a3969a');
    if (q.k === 'lavabo') s += `<circle cx="${X(q.x, q.w) + q.w / 2}" cy="${Y(q.y, q.h) + q.h / 2}" r=".15" ${mueble}/>`;
  }
  for (const a of t.ambientes) {
    if (!t.muebles && a.n.startsWith('Dormitorio')) { const w = a.w > 2.9 ? 1.6 : 1.3, x = a.x + (a.w - w) / 2; s += r(x, a.h - 2.1, w, 1.95, mueble) + r(x + .1, a.h - .62, w / 2 - .15, .36, mueble) + r(x + w / 2 + .05, a.h - .62, w / 2 - .15, .36, mueble); }
    if (a.n.startsWith('Sala')) s += r(a.x + .2, 1.0, .85, 2.1, mueble) + r(a.x + 1.5, 1.55, .6, 1., mueble) + r(a.x + a.w - 1.75, 3.3, .85, 1.3, mueble);
    if (a.n === 'Cocina') s += r(a.x + .1, a.y + a.h - .68, a.w - .2, .6, mueble);
  }
  for (const m of t.muros) s += linea(...m, .1);
  s += `<rect x="0" y="0" width="${W}" height="${H}" fill="none" stroke="#241a1b" stroke-width=".2"/>`;
  for (const p of t.puertas) { const e = p.eje === 'x', x1 = p.x + (e ? p.l : 0), y1 = p.y + (e ? 0 : p.l); s += linea(p.x, p.y, x1, y1, .24, p.vano ? '#f3f0f1' : '#fff'); if (!p.vano) { const d = (p.principal ? -1 : p.abre ?? (e ? 1 : -1)) * p.l, [bx, by, ox, oy] = p.bisagra ? [x1, y1, p.x, p.y] : [p.x, p.y, x1, y1], hx = e ? bx : bx + d, hy = e ? by + d : by; s += linea(bx, by, hx, hy, .045, '#65575a') + `<path d="M${X(hx)} ${Y(hy)}Q${X(e ? ox : hx)} ${Y(e ? hy : oy)} ${X(ox)} ${Y(oy)}" fill="none" stroke="#a3969a" stroke-width=".03"/>`; } }
  for (const v of t.ventanas) s += v.lado === 'frente' ? linea(v.a, 0, v.b, 0, .24, '#fff') + linea(v.a, 0, v.b, 0, .07, '#2467c9') : linea(0, v.a, 0, v.b, .24, '#fff') + linea(0, v.a, 0, v.b, .07, '#2467c9');
  if (!mapa) for (const a of t.ambientes) { if (a.w < 1.4 && a.h < 2 || a.h < 1.15) continue; const cx = a.texto ? X(a.texto) - (a.w < 1.6 ? .1 : 0) : X(a.x, a.w) + a.w / 2, cy = Y(a.y, a.h) + a.h * (a.n.startsWith('Dormitorio') ? .84 : a.n.startsWith('Sala') ? .24 : .55); const ang = a.w < 1.6 ? ` transform="rotate(-90 ${cx} ${cy})"` : ''; s += `<g${ang}><text x="${cx}" y="${cy}">${(corto[a.n] ?? a.n).replace(' y comedor', '')}</text><text class="m" x="${cx}" y="${cy + .27}">${n1(a.w * a.h)} m²</text></g>`; }
  if (!mapa) s += `<text x="${X(t.balcon[0], t.balcon[1] - t.balcon[0]) + (t.balcon[1] - t.balcon[0]) / 2}" y="${H + B * .6}">Balcón ${n1((t.balcon[1] - t.balcon[0]) * B)} m²</text>`;
  return `<svg ${mapa ? 'aria-hidden="true"' : 'id="planoU"'} viewBox="-.25 -.25 ${W + .5} ${H + B + .4}" role="img" aria-label="Plano del departamento: ${n1(W)} por ${n1(H)} metros">${s}</svg>`;
}
// Convierte un punto del plano (metros) en porcentaje dentro del dibujo, para poner botones encima.
export function enDibujo(proyecto, letra) {
  const lu = proyecto.lugares[letra], t = proyecto.tipos[lu.tipo], W = t.ancho, H = t.fondo, gira = lu.espejoX !== lu.espejoY, aw = W + .5, ah = H + proyecto.balcon + .4;
  return { gira, punto: (x, y) => [((gira ? W - x : x) + .25) / aw * 100, (H - y + .25) / ah * 100], medida: (w, h) => [w / aw * 100, h / ah * 100] };
}
export { n1 };
