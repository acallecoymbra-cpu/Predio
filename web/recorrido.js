// Recorrido por dentro: caminar de punto en punto con flechas o tocando un ambiente en el plano.
// Los puntos y los pasos salen de datos/proyecto.json, igual que las imágenes.
import { visor } from './pano.js';
const FLECHA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 15l7-7 7 7"/></svg>';
export function recorrido({ $, plano, enDibujo }) {
  let V, T = null; const cv = $('pano'), fl = $('flechas'), mp = $('mapa'), bm = $('verMapa'), solo = matchMedia('(max-width:820px)');
  const url = id => `360/${T.tipo}-${id}.webp?${T.sello}`, punto = id => T.puntos.find(p => p.id === id);
  // El modelo se calculó con la unidad que da nombre al tipo; las unidades espejadas lo ven espejado.
  const rumbo = (dx, dy) => T.espejo * Math.atan2(dx, T.sy * dy);
  const vecinos = id => T.pasos.filter(p => p[0] === id || p[1] === id).map(p => ({ p: punto(p[0] === id ? p[1] : p[0]), por: p[2] })).filter(v => v.p);
  function pintado({ yaw, proyectar }) {
    if (!T) return; const pila = [0, 0]; for (const b of fl.children) { const q = proyectar(+b.dataset.a, +b.dataset.b), W = cv.clientWidth, H = cv.clientHeight, si = q && q[0] > 30 && q[0] < W - 30 && q[1] > 70; const der = Math.sin(+b.dataset.a - yaw) > 0; b.className = `${b.classList.contains('yendo') ? 'yendo ' : ''}${si ? '' : der ? 'borde der' : 'borde'}`;
      // Fuera de la vista: la flecha espera en el borde del lado hacia donde hay que girar.
      b.style.transform = si ? `translate(${q[0].toFixed(1)}px,${Math.min(q[1], H - (solo.matches ? 130 : 60)).toFixed(1)}px) translate(-50%,-50%)` : `translate(${der ? W - 12 : 12}px,${(H * .3 + 58 * pila[+der]++).toFixed(1)}px) translate(${der ? -100 : 0}%,-50%)`; }
    const c = mp.querySelector('.yo'); if (c) { const w = T.espejo * yaw, dx = Math.sin(w) * (T.dib.gira ? -1 : 1), dy = Math.cos(w) * T.sy; c.style.transform = `translate(-50%,-50%) rotate(${Math.atan2(dx, dy)}rad)`; }
  }
  function llegar(p, foco) {
    T.en = p.id; const vs = vecinos(p.id);
    fl.innerHTML = vs.map(v => { const [x, y] = v.por ?? [v.p.x, v.p.y], d = Math.hypot(x - p.x, y - p.y); return `<button data-ir="${v.p.id}" data-a="${rumbo(x - p.x, y - p.y)}" data-b="${-Math.min(.5, Math.max(.27, Math.atan(1.0 / d)))}"><i>${FLECHA}</i><span>${v.p.n}</span></button>`; }).join('');
    for (const b of mp.querySelectorAll('[data-ir]')) b.toggleAttribute('aria-current', b.dataset.ir === p.id); const yo = mp.querySelector('.yo'); if (yo) { const [a, b] = T.dib.punto(p.x, p.y); yo.style.left = a + '%'; yo.style.top = b + '%'; }
    $('donde').textContent = p.n; if (foco) cv.focus({ preventScroll: true }); for (const v of vs) new Image().src = url(v.p.id);
  }
  async function ir(id, salto) {
    const p = punto(id), de = punto(T.en); if (!p || id === T.en) return; const b = fl.querySelector(`[data-ir="${id}"]`); b?.classList.add('yendo'); if (!salto && b) V.mirar(+b.dataset.a);
    try { if (await V.abrir(url(id), { espejo: T.espejo, giro: salto ? rumbo(p.mira[0] - p.x, p.mira[1] - p.y) : undefined }) && T) { llegar(p, true); if (!salto) { const s = vecinos(id).find(v => v.p === de)?.por; V.mirar(s ? rumbo(p.mira[0] - p.x, p.mira[1] - p.y) : rumbo(p.x - de.x, p.y - de.y)); } } } catch { b?.classList.remove('yendo'); $('donde').textContent = 'No se pudo cargar. Toca otra vez.'; }
  }
  fl.onclick = mp.onclick = e => { const b = e.target.closest('[data-ir]'); if (!b) return; ir(b.dataset.ir, !fl.contains(b)); if (solo.matches && mp.contains(b)) mapa(false); };
  const mapa = v => { mp.hidden = !v; bm.setAttribute('aria-expanded', v); bm.textContent = v ? 'Ocultar plano' : 'Ver plano'; }; bm.onclick = () => mapa(mp.hidden);
  return {
    async abrir(P, letra, pano, sello) {
      V ??= visor(cv, pintado); if (!V) throw new Error('Este navegador no puede mostrar el recorrido'); const lu = P.lugares[letra], mod = P.lugares[lu.tipo], t = P.tipos[lu.tipo], rec = t.recorrido;
      T = { tipo: lu.tipo, sello, sy: mod.espejoY ? -1 : 1, espejo: lu.espejoX === mod.espejoX ? 1 : -1, dib: enDibujo(P, letra), puntos: rec ? rec.puntos.filter(p => pano.puntos.includes(p.id)) : [], pasos: rec?.pasos ?? [] };
      document.body.classList.add('dentro'); cv.classList.remove('no'); cv.tabIndex = 0; const p = T.puntos[0], varios = T.puntos.length > 1;
      await V.abrir(url(p?.id ?? 'sala'), { espejo: T.espejo, giro: p ? rumbo(p.mira[0] - p.x, p.mira[1] - p.y) : T.espejo * pano.giro }); $('guia').hidden = !varios; fl.innerHTML = '';
      if (varios) { mp.innerHTML = plano(P, letra, true) + t.ambientes.map(a => { const q = T.puntos.find(q => q.x > a.x && q.x < a.x + a.w && q.y > a.y && q.y < a.y + a.h); if (!q) return ''; const [x, y] = T.dib.punto(a.x + a.w / 2, a.y + a.h / 2), [w, h] = T.dib.medida(a.w, a.h); return `<button data-ir="${q.id}" aria-label="Ir a ${q.n.toLowerCase()}" title="${q.n}" style="left:${x - w / 2}%;top:${y - h / 2}%;width:${w}%;height:${h}%"></button>`; }).join('') + '<i class="yo"></i>'; mapa(!solo.matches); llegar(p); }
      cv.focus({ preventScroll: true });
    },
    cerrar() { V?.cerrar(); T = null; fl.innerHTML = ''; $('guia').hidden = true; document.body.classList.remove('dentro'); cv.classList.add('no'); cv.tabIndex = -1; },
  };
}
