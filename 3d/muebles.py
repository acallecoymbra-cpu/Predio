"""Muebles y objetos realistas por codigo para interiores en Blender: cojines y mantas con simulacion de tela, alfombra con fibras,
plantas, jarrones, cortinas, y materiales de madera, tela, piedra y tejido andino. Se importa junto con taller3d."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Euler
import taller3d as T
from taller3d import Mat, malla
# ---------- mallas basicas ----------
def suave(o): o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); return o
def caja(c, d, mat, bis=.006, rot=0., seg=3):
    x, y, z = [k/2 for k in d]; v = [(sx*x, sy*y, sz*z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = malla('caja', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat); o.location = c; o.rotation_euler = rot if hasattr(rot, '__len__') else (0, 0, rot)
    if bis: b = o.modifiers.new('b', 'BEVEL'); b.width = bis; b.segments = seg; suave(o); o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o
def torno(c, perfil, mat, n=72, sub=1):
    """Pieza de revolucion; perfil: puntos (radio, altura). Repetir un punto deja el canto marcado."""
    k = len(perfil); V = [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for i in range(n) for r, z in perfil]
    o = malla('torno', V, [(i*k+j, ((i+1) % n)*k+j, ((i+1) % n)*k+j+1, i*k+j+1) for i in range(n) for j in range(k-1)], mat, True); o.location = c
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def tubo(puntos, r, mat, n=8, r1=None):
    P = [Vector(p) for p in puntos]; V, F = [], []; r1 = r if r1 is None else r1
    for i, p in enumerate(P):
        t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); b = t.cross(a); q = r+(r1-r)*i/max(1, len(P)-1)
        V += [tuple(p+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*q) for j in range(n)]
    for i in range(len(P)-1): F += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
    return malla('tubo', V, F+[tuple(range(n))[::-1], tuple(range((len(P)-1)*n, len(P)*n))], mat, True)
# ---------- tela simulada ----------
_hechos = {}; CACHE = None      # CACHE: carpeta donde se guarda la tela ya simulada (cada pieza se calcula una sola vez)
def _ruta(k): return os.path.join(CACHE, 'tela_'+'_'.join(str(q).replace('.', 'p') for q in k)+'.npz') if CACHE else None
def _guardar(k, me):
    if CACHE: os.makedirs(CACHE, exist_ok=True); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); np.savez_compressed(_ruta(k), v=co.reshape(-1, 3).astype(np.float32), f=np.array([list(p.vertices) for p in me.polygons], np.int32))
def _cargar(k):
    if not (CACHE and os.path.exists(_ruta(k))): return None
    q = np.load(_ruta(k)); me = bpy.data.meshes.new('tela'); me.from_pydata(q['v'].tolist(), [], q['f'].tolist()); me.update(); return me
def _simular(o, cuadros, **aj):
    m = o.modifiers.new('tela', 'CLOTH'); c = m.settings
    for k, v in aj.items(): setattr(c, k, v)
    m.point_cache.frame_end = cuadros; e = bpy.context.scene
    for f in range(1, cuadros+1): e.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); bpy.data.objects.remove(o); e.frame_set(1); return me
def cojin(c, d, mat, rot=(0, 0, 0), presion=2.5, nivel=4, semilla=0, base=.55):
    """Cojin inflado con presion. d: ancho, fondo y alto final aproximado; base: grosor inicial (.55 almohadon con puntas, .9 bloque de asiento). Las medidas iguales se simulan una sola vez."""
    k = (*d, presion, nivel, semilla)+((base,) if base != .55 else ())
    if k not in _hechos and _cargar(k): _hechos[k] = _cargar(k)
    if k not in _hechos:
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (d[0], d[1], d[2]*base); bpy.ops.object.transform_apply(scale=True)
        s = o.modifiers.new('s', 'SUBSURF'); s.subdivision_type = 'SIMPLE'; s.levels = nivel; bpy.ops.object.modifier_apply(modifier='s'); r = random.Random(semilla)
        a, b = r.random()*6, r.random()*6
        for v in o.data.vertices: v.co.z += .004*math.sin(v.co.x*23+a)*math.cos(v.co.y*19+b)
        m = o.modifiers.new('tela', 'CLOTH'); m.settings.effector_weights.gravity = 0; o.modifiers.remove(m)
        m = o.modifiers.new('tela', 'CLOTH'); q = m.settings; q.effector_weights.gravity = 0; q.quality = 5; q.mass = .3; q.air_damping = 6; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 6; q.bending_stiffness = .25; q.use_pressure = True; q.uniform_pressure_force = presion; q.shrink_min = -.03
        m.point_cache.frame_end = 26
        for f in range(1, 27): bpy.context.scene.frame_set(f)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.context.scene.frame_set(1)
        co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); co -= (co.max(0)+co.min(0))/2; co *= np.array(d)/(co.max(0)-co.min(0)); me.vertices.foreach_set('co', co.ravel()); _hechos[k] = me; _guardar(k, me)
    me = _hechos[k].copy(); me.materials.clear(); me.materials.append(mat); o = bpy.data.objects.new('cojin', me); T.S.collection.objects.link(o); o.location = c; o.rotation_euler = rot; suave(o)
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s.render_levels = 2; return o
def manta(centro, w, d, mat, rot, choques, cuadros=75, n=70):
    """Manta que cae y se acomoda sobre los objetos de 'choques'."""
    n = n or max(16, round(w/.028))      # n=0: detalle segun el tamano real
    kc = ('manta', *[round(q, 3) for q in (*centro, w, d, *rot)], cuadros, n); me = _cargar(kc)
    if me:
        me.materials.append(mat); o = bpy.data.objects.new('manta', me); T.S.collection.objects.link(o); suave(o); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .007; s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s.render_levels = 2; return o
    for o in choques:
        if 'choque' not in o.modifiers: o.modifiers.new('choque', 'COLLISION'); o.collision.thickness_outer = .008; o.collision.cloth_friction = 25
    k = int(n*d/w); g = [(w*(i/n-.5), d*(j/k-.5), .006*math.sin(i*.7)*math.cos(j*.5)) for j in range(k+1) for i in range(n+1)]
    o = malla('manta', g, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)], mat, True, uv=None); o.location = centro; o.rotation_euler = rot
    m = o.modifiers.new('tela', 'CLOTH'); q = m.settings; q.quality = 8; q.mass = .35; q.air_damping = 1.5; q.tension_stiffness = q.compression_stiffness = 12; q.bending_stiffness = .08; m.collision_settings.use_self_collision = True; m.collision_settings.distance_min = .006; m.collision_settings.self_distance_min = .006; m.point_cache.frame_end = cuadros
    for f in range(1, cuadros+1): bpy.context.scene.frame_set(f)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); _guardar(kc, me); bpy.data.objects.remove(o); bpy.context.scene.frame_set(1); o = bpy.data.objects.new('manta', me); T.S.collection.objects.link(o); suave(o)
    s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .007; s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s.render_levels = 2; return o
def cortina(x0, x1, y, z0, z1, mat, pliegues=16, fondo=.05, sem=1):
    r = np.random.default_rng(sem); n, k = pliegues*14, 40; u = np.linspace(0, 1, n); V = []; f1, f2 = r.uniform(0, 6, 2)
    for j in range(k+1):
        h = j/k; amp = fondo*(.75+.35*(1-h)); fase = 2*np.pi*pliegues*u+.5*np.sin(3*u*np.pi+f1)+.25*np.sin(h*3+u*9+f2); V.append(np.stack([x0+(x1-x0)*u+.012*np.sin(fase*2)*(1-h), y+amp*np.sin(fase)*(1+.25*np.sin(7*u+f1)), np.full(n, z0+(z1-z0)*h)], -1))
    i = np.arange(n*(k+1)).reshape(k+1, n); return malla('cortina', np.concatenate(V), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), mat, True)
def alfombra(c, w, d, col, largo=.020, cant=260000, sem=2, rot=0.):
    """Fibras una por una; col(x, y) devuelve colores (n, 3) segun la posicion en la alfombra."""
    r = np.random.default_rng(sem); x, y = r.uniform(-w/2, w/2, cant), r.uniform(-d/2, d/2, cant); a = r.uniform(0, 6.283, cant); g = .0026; dx, dy = np.cos(a)*g, np.sin(a)*g; q = T.fbm(x*3+9, y*3+4, 3); lx = r.normal(0, .006, cant)+(q-.45)*.02; ly = r.normal(0, .006, cant)+(T.fbm(x*3+30, y*3+14, 3)-.45)*.02; h = largo*r.uniform(.7, 1.1, cant)
    b0 = np.stack([x-dx, y-dy, 0*x], -1); b1 = np.stack([x+dx, y+dy, 0*x], -1); m0 = np.stack([x-dx+lx*.4, y-dy+ly*.4, h*.6], -1); m1 = np.stack([x+dx+lx*.4, y+dy+ly*.4, h*.6], -1); p = np.stack([x+lx, y+ly, h], -1)
    V = np.stack([b0, b1, m1, m0, p], 1).reshape(-1, 3); k = np.arange(cant)*5; F = [tuple(t) for t in np.stack([k, k+1, k+2, k+3], -1).tolist()]+[tuple(t) for t in np.stack([k+3, k+2, k+4], -1).tolist()]
    C = np.clip(col(x, y)*r.uniform(.72, 1.18, (cant, 1)), 0, 1); m = Mat('fibra'); mt = m.fin(m.bsdf(m.attr('col'), .95, **{'Sheen_Weight': .3}))
    o = malla('alfombra', V, F, mt, False, {'col': np.concatenate([C, C])}); o.location = c; o.rotation_euler[2] = rot
    f = caja((c[0], c[1], c[2]+.002), (w, d, .006), T.simple('base', (.20, .17, .13), .95), 0, rot); return o
# ---------- plantas ----------
def planta(c, alto, mat_h, mat_t, sem=3, ramas=9, hojas=26, tam=.115):
    r = random.Random(sem); V, F, UV = [], [], []
    def hoja(p, dr, s):
        z = Vector((0, 0, 1)); l = dr.cross(z).normalized() if abs(dr.z) < .98 else Vector((1, 0, 0)); u = l.cross(dr).normalized(); k = len(V); caida = r.uniform(.15, .55)
        for i in range(6):
            t = i/5; an = s*.34*math.sin(math.pi*min(1, t*.93+.05))**.8; q = p+dr*s*t-z*(caida*s*t*t)
            V.extend([tuple(q-l*an+u*an*.28), tuple(q), tuple(q+l*an+u*an*.28)]);
        for i in range(5):
            for j in (0, 1): F.append((k+i*3+j, k+i*3+j+1, k+i*3+j+4, k+i*3+j+3)); UV.extend([(j/2, i/5), ((j+1)/2, i/5), ((j+1)/2, (i+1)/5), (j/2, (i+1)/5)])
    b = Vector(c); tr = [b+Vector((.03*math.sin(i*.9), .03*math.cos(i*1.3), alto*.62*i/8)) for i in range(9)]; tubo(tr, .017, mat_t, 8, .010)
    for i in range(ramas):
        p = tr[3+i % 6].copy(); a = i*2.4+r.random()*.5; el = r.uniform(.5, 1.15); L = alto*r.uniform(.28, .48); d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); P = [p]
        for k in range(7): d = (d+Vector((math.cos(a)*.05, math.sin(a)*.05, -.055))).normalized(); p = p+d*L/7; P.append(p.copy())
        tubo(P, .007, mat_t, 6, .003)
        for k in range(hojas): q = P[1+int(k*6/hojas)].lerp(P[min(7, 2+int(k*6/hojas))], r.random()); g = a+r.uniform(-2.1, 2.1); hoja(q, Vector((math.cos(g), math.sin(g), r.uniform(-.1, .75))).normalized(), tam*r.uniform(.6, 1.2))
    return malla('hojas', V, F, mat_h, True, uv=UV)
def ramas_secas(c, alto, mat, sem=5, n=13):
    r = random.Random(sem)
    for i in range(n):
        a = r.random()*6.28; ab = r.uniform(.08, .30); P = []; h = alto*r.uniform(.72, 1.05)
        for k in range(9): t = k/8; P.append(Vector(c)+Vector((math.cos(a)*ab*t**1.6*alto+.006*math.sin(k+i), math.sin(a)*ab*t**1.6*alto+.006*math.cos(k*1.4+i), h*t)))
        tubo(P, .0022, mat, 5, .0010)
        for k in range(5, 9):
            for _ in range(7): q = P[k]+Vector((r.gauss(0, .013), r.gauss(0, .013), r.gauss(0, .022))); tubo([P[k-1].lerp(P[k], r.random()), q], .0008, mat, 4); esf(q, r.uniform(.0035, .0065), mat)
_esf = {}
def esf(c, r, mat):
    k = mat.name
    if k not in _esf: o = torno((0, 0, -50), [(math.sin(a), -math.cos(a)) for a in np.linspace(0, math.pi, 7)], mat, 8, 0); _esf[k] = o.data
    o = bpy.data.objects.new('e', _esf[k]); o.location = c; o.scale = (r, r, r*1.3); T.S.collection.objects.link(o); return o
# ---------- materiales ----------
def madera(n, a, b, eje=0, rug=(.30, .50), esc=1., obj=True):
    m = Mat(n); p = list(m.xyz(m.obj() if obj else m.pos())); q = [k*(1. if i == eje else 14.)*esc for i, k in enumerate(p)]; v = m.comb(*q); de = m.ruido(v, .7, 3.); f = m.ruido(m.comb(*[k*(1.5 if i == eje else 30.)*esc for i, k in enumerate(p)]), 3., 6.); an = ((de*9.).fract()-.5).abs()*2.
    c = m.mix(an*.34+f*.36+de*.2, a, b); return m.fin(m.bsdf(c, f*(rug[1]-rug[0])+rug[0], normal=m.bump(f*.6+an*.4, .18, .0015)))
def piso(n='piso', a=(.17, .098, .055), b=(.42, .275, .165), ancho=.19, largo=2.1):
    m = Mat(n); x, y, z = m.xyz(m.pos()); fy = (x/ancho).floor(); lx = y/largo+m.azar(m.comb(fy, 3.)); t = m.azar(m.comb(lx.floor(), fy, 1.)); f = m.ruido(m.comb(x*26.+t*40., y*1.3, t*9.), 2.6, 7.); de = m.ruido(m.comb(x*7.+t*31., y*.5, t*17.), 1.2, 3.); an = ((de*8.).fract()-.5).abs()*2.
    c = m.mix(an*.16+f*.24+t*.50, a, b); j = ((x/ancho).fract()-.5).abs().gt(.4885).mx((lx.fract()-.5).abs().gt(.499)); hu = m.ruido(m.pos(), 1.7, 4.)
    return m.fin(m.bsdf(m.mix(j, c, (.03, .017, .010)), f*.13+hu*.12+.19, normal=m.bump(f*.35+j*-1.5, .12, .0010)))
def tela(n, col, trama=2100., contraste=.5, brillo=.35, dos=None):
    """Tejido con hilos cruzados visibles de cerca."""
    m = Mat(n); x, y, z = m.xyz(m.obj()); u, v = x+z*.7, y+z*.7; hx = ((u*trama).m('SINE')*.5+.5); hy = ((v*trama).m('SINE')*.5+.5); ta = hx*hy; r = m.ruido(m.obj(), 7., 4.); f = m.ruido(m.obj(), 180., 2.); a = tuple(k*(1-contraste*.75) for k in col); b = tuple(min(1, k*(1+contraste*.35)) for k in (dos or col))
    return m.fin(m.bsdf(m.mix(ta*.45+r*.3+f*.35, a, b), .92, normal=m.bump(ta*.6+f*.6, .45, .0012), **{'Sheen_Weight': brillo, 'Sheen_Roughness': .4}))
def rizo(n, col):
    """Tela de rizos (boucle)."""
    m = Mat(n); p = m.obj(); r = m.ruido(p, 175., 3.); q = m.ruido(p, 60., 2.); b = m.rango(r, .36, .66)
    return m.fin(m.bsdf(m.mix(b*.7+q*.3, tuple(k*.66 for k in col), tuple(min(1, k*1.12) for k in col)), .95, normal=m.bump(b+q*.5, .8, .006), **{'Sheen_Weight': .5}))
def piedra(n, a, b, veta, rug=.16, esc=1.):
    m = Mat(n); p = m.obj(); w = m.ruido(p, 1.7*esc, 7.); x, y, z = m.xyz(p); v = m.ruido(m.comb(x+w*.55, y+w*.45, z+w*.3), 2.3*esc, 8.); ve = ((v-.5).abs()*-34.).exp()*m.rango(w, .38, .62); g = m.ruido(p, 34.*esc, 5.)
    return m.fin(m.bsdf(m.mix(ve, m.mix(g*.6+w*.4, a, b), veta), g*.08+rug, normal=m.bump(g, .04, .0008)))
def tejido(n, esc=1., plano='xz'):
    """Tejido andino de dibujo propio: franjas con rombos escalonados. plano: ejes del objeto donde va el dibujo."""
    m = Mat(n); eje = dict(zip('xyz', m.xyz(m.obj()))); x, z = eje[plano[0]], eje[plano[1]]; px = .0085; u, w = (x*esc/px).floor()*px, (z*esc/px).floor()*px; fr = (w/.235).floor(); s = m.azar(m.comb(fr, 5.)); lw = ((w/.235).fract()-.5).abs()*2.; lu = ((u/.17+(fr*.5)).fract()-.5).abs()*2.; ro = ((lu+lw)*4.).floor(); h = m.azar(m.comb(ro, fr, 3.)); an = lw.gt(.86)
    c = m.mix(h.gt(.24), (.32, .035, .028), (.66, .26, .05)); c = m.mix(h.gt(.46), c, (.025, .055, .12)); c = m.mix(h.gt(.66), c, (.70, .60, .43)); c = m.mix(h.gt(.86), c, (.05, .17, .14)); ray = ((w/.0255).floor()*.5).fract().gt(.2); c = m.mix(an, c, m.mix(ray, (.06, .02, .02), (.72, .58, .36))); f = m.ruido(m.obj(), 300., 2.); hx = ((x*esc/px*3.1416).m('SINE')).abs(); hz = ((z*esc/px*3.1416).m('SINE')).abs(); k = hx*hz
    return m.fin(m.bsdf(m.mix(f*.45, c, (.10, .06, .04)), .95, normal=m.bump(k*.7+f*.5, .6, .0022), **{'Sheen_Weight': .3}))
