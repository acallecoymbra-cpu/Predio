"""Taller 3D: piezas reutilizables para escenas de arquitectura realista en Blender (Cycles), todo por codigo.
Se importa desde otros scripts: materiales con operadores (Mat), mallas por lotes (Lote), ruido, niebla, camara y ajustes."""
import bpy, math
import numpy as np
from mathutils import Vector
S = None
def limpiar():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; return S
class N:
    """Valor de un nodo; permite escribir formulas con + - * / en vez de cablear nodos."""
    def __init__(s, t, o): s.t, s.o = t, o
    def m(s, op, b=None, c=None):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((s, b, c)):
            if v is None: continue
            if isinstance(v, N): s.t.links.new(v.o, n.inputs[i])
            else: n.inputs[i].default_value = v
        return N(s.t, n.outputs[0])
    def __add__(s, b): return s.m('ADD', b)
    def __sub__(s, b): return s.m('SUBTRACT', b)
    def __mul__(s, b): return s.m('MULTIPLY', b)
    def __truediv__(s, b): return s.m('DIVIDE', b)
    def __pow__(s, b): return s.m('POWER', b)
    def gt(s, b): return s.m('GREATER_THAN', b)
    def lt(s, b): return s.m('LESS_THAN', b)
    def mx(s, b): return s.m('MAXIMUM', b)
    def mn(s, b): return s.m('MINIMUM', b)
    def floor(s): return s.m('FLOOR')
    def fract(s): return s.m('FRACT')
    def abs(s): return s.m('ABSOLUTE')
    def exp(s): return s.m('EXPONENT')
    def no(s): return s*-1.+1.
class Mat:
    def __init__(s, nombre):
        s.mt = bpy.data.materials.new(nombre); s.mt.use_nodes = True; s.t = s.mt.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
    def nodo(s, tipo, ent=None, k=0, **props):
        n = s.t.nodes.new(tipo)
        for a, v in props.items(): setattr(n, a, v)
        for a, v in (ent or {}).items():
            if isinstance(v, N): s.t.links.new(v.o, n.inputs[a])
            else: n.inputs[a].default_value = v
        return N(s.t, n.outputs[k])
    def attr(s, a, k='Vector'): return s.nodo('ShaderNodeAttribute', attribute_name=a, k=k)
    def uv(s): return s.xyz(s.nodo('ShaderNodeUVMap', uv_map='UV'))
    def xyz(s, v):
        n = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.t.links.new(v.o, n.inputs[0]); return [N(s.t, n.outputs[i]) for i in range(3)]
    def comb(s, x, y, z=0.): return s.nodo('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z})
    def mix(s, f, a, b, modo='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = modo
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, N): s.t.links.new(v.o, n.inputs[i])
            else: n.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
        return N(s.t, n.outputs[2])
    def rango(s, v, a, b, c=0., d=1., suave=True): return s.nodo('ShaderNodeMapRange', {'Value': v, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type='SMOOTHSTEP' if suave else 'LINEAR')
    def ruido(s, vec, esc, det=3.): return s.nodo('ShaderNodeTexNoise', {'Vector': vec, 'Scale': esc, 'Detail': det})
    def azar(s, vec): return s.nodo('ShaderNodeTexWhiteNoise', {'Vector': vec})
    def pos(s): return s.nodo('ShaderNodeNewGeometry', k='Position')
    def obj(s): return s.nodo('ShaderNodeTexCoord', k='Object')
    def bump(s, h, f=.3, d=.01): return s.nodo('ShaderNodeBump', {'Height': h, 'Strength': f, 'Distance': d})
    def bsdf(s, col, rug=.6, metal=0., em=None, emf=0., normal=None, **mas):
        e = {'Base Color': (*col, 1) if isinstance(col, tuple) and len(col) == 3 else col, 'Roughness': rug, 'Metallic': metal}
        if em is not None: e['Emission Color'] = (*em, 1) if isinstance(em, tuple) and len(em) == 3 else em; e['Emission Strength'] = emf
        if normal is not None: e['Normal'] = normal
        e.update({k.replace('_', ' '): v for k, v in mas.items()}); return s.nodo('ShaderNodeBsdfPrincipled', e)
    def fin(s, sh): s.t.links.new(sh.o, s.out.inputs[0]); return s.mt
    def niebla(s, sh, color, dist=2600., alto=520., forma=1.35, bancos=.35):
        """Niebla sin volumen (rapida y sin grano): crece con la distancia a la camara, es mas densa abajo y forma bancos."""
        d = s.nodo('ShaderNodeCameraData', k='View Distance'); x, y, z = s.xyz(s.pos())
        b = s.ruido(s.comb(x*.0011, y*.0011, z*.003), 1., 3.); b = s.rango(b, .38, .68)
        den = s.rango(z, 0., alto, 1., .22)*(b*bancos*2.+(1.-bancos)); f = ((((d/dist)**forma)*den)*-1.).exp().no()
        return s.nodo('ShaderNodeMixShader', {0: f, 1: sh, 2: s.nodo('ShaderNodeEmission', {0: (*color, 1), 1: 1.})})
def simple(n, col, rug=.6, metal=0., em=0., **mas):
    m = Mat(n); return m.fin(m.bsdf(col, rug, metal, col if em else None, em, **mas))
def malla(nombre, v, f, mat, suave=False, attrs=None, uv=None):
    me = bpy.data.meshes.new(nombre); me.from_pydata(np.asarray(v, dtype=float).tolist(), [], [tuple(int(i) for i in q) for q in f]); me.update()
    for k, a in (attrs or {}).items(): me.attributes.new(k, 'FLOAT_VECTOR', 'FACE').data.foreach_set('vector', np.asarray(a, dtype=np.float32).ravel())
    if uv is not None: me.uv_layers.new(name='UV').data.foreach_set('uv', np.asarray(uv, dtype=np.float32).ravel())
    if suave: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(nombre, me); S.collection.objects.link(o); return o
class Lote:
    """Junta miles de piezas en una sola malla (mucho mas rapido que miles de objetos)."""
    def __init__(s): s.v, s.f, s.uv, s.col, s.dat = [], [], [], [], []
    def prisma(s, base, z0, z1, col=(1, 1, 1), dat=(0, 0, 0), techo=0., tapa=True):
        """base: 4 o mas puntos xy en sentido antihorario; techo: cuanto baja la azotea dejando antepecho."""
        k = len(s.v); n = len(base); z0 = z0 if hasattr(z0, '__len__') else [z0]*n; ref = max(z0)
        s.v += [(p[0], p[1], z) for p, z in zip(base, z0)]+[(p[0], p[1], z1) for p in base]; u = 0
        for j in range(n):
            q = (j+1) % n; w = math.hypot(base[q][0]-base[j][0], base[q][1]-base[j][1])
            s.f.append((k+j, k+q, k+n+q, k+n+j)); s.uv += [(u, z0[j]-ref), (u+w, z0[q]-ref), (u+w, z1-ref), (u, z1-ref)]; s.col.append(col); s.dat.append(dat); u += w+3.
        if tapa:
            if techo: s.v += [(p[0], p[1], z1-techo) for p in base]; t = k+2*n
            else: t = k+n
            s.f.append(tuple(range(t, t+n))); s.uv += [(-9, -9)]*n; s.col.append(col); s.dat.append(dat)
    def crear(s, nombre, mat, suave=False): return malla(nombre, s.v, s.f, mat, suave, {'col': s.col, 'dat': s.dat}, s.uv) if s.f else None
# ---------- ruido en numpy (terreno) ----------
_t = np.random.default_rng(11).random((256, 256))
def vruido(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-xi, y-yi; u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10)
    g = lambda a, b: _t[a % 256, b % 256]
    return (g(xi, yi)*(1-u)+g(xi+1, yi)*u)*(1-v)+(g(xi, yi+1)*(1-u)+g(xi+1, yi+1)*u)*v
def fbm(x, y, oct=6, cresta=False):
    s = 0; a = .5; p = 1.
    for i in range(oct):
        n = vruido(x+i*17.3, y+i*9.1)
        if cresta: n = (1-np.abs(2*n-1))**2*p; p = np.clip(n*1.6, 0, 1)
        s = s+a*n; a *= .5; x, y = x*2.03, y*2.03
    return s
def eros(x, y, oct=9):
    """Relieve erosionado: cada octava pesa menos donde la pendiente acumulada ya es fuerte (quedan aristas y laderas con surcos)."""
    s = 0; a = .5; dx = dy = 0
    for i in range(oct):
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-xi, y-yi; g = lambda p, q: _t[p % 256, q % 256]
        A, B, C, D = g(xi, yi), g(xi+1, yi), g(xi, yi+1), g(xi+1, yi+1); du, dv = 30*u*u*(u*(u-2)+1), 30*v*v*(v*(v-2)+1); u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10)
        k = A-B-C+D; dx = dx+du*((B-A)+k*v); dy = dy+dv*((C-A)+k*u); s = s+a*(A+(B-A)*u+(C-A)*v+k*u*v)/(1+dx*dx+dy*dy); a *= .5
        x, y = 1.6*x-1.2*y+3.1, 1.2*x+1.6*y+7.7
    return s
def cielo(tonos, fuerza, nubes=None):
    w = bpy.data.worlds.new('cielo'); S.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); m = Mat.__new__(Mat); m.t = t
    g = m.nodo('ShaderNodeTexCoord', k='Generated'); x, y, z = m.xyz(g); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(m.rango(z, -.05, .75, suave=False).o, r.inputs[0]); cr = r.color_ramp
    while len(cr.elements) < len(tonos): cr.elements.new(.5)
    for e, (p, c) in zip(cr.elements, tonos): e.position = p
    for e, (p, c) in zip(cr.elements, tonos): e.color = (*c, 1)
    c = N(t, r.outputs[0])
    if nubes: q = m.ruido(m.comb(x*1.2, y*1.2, z*8.), 1.7, 8.); c = m.mix(m.rango(q, .48, .75)*m.rango(z, 0., .12)*.6, c, nubes)
    t.links.new(c.o, bg.inputs[0]); bg.inputs[1].default_value = fuerza
def camara(pos, mira, lente, despl=0.):
    d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); S.collection.objects.link(o); S.camera = o; d.clip_end = 40000; d.lens = lente; d.shift_y = despl
    o.location = pos; o.rotation_euler = (Vector(mira)-Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
def luz(tipo, pos, hacia, energia, color, tam=1., tam2=None):
    l = bpy.data.lights.new('luz', tipo); l.energy = energia; l.color = color
    if tipo == 'SUN': l.angle = tam
    elif tipo == 'AREA':
        l.size = tam
        if tam2: l.shape = 'RECTANGLE'; l.size_y = tam2
    o = bpy.data.objects.new('luz', l); S.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(pos)-Vector(hacia)).to_track_quat('Z', 'Y').to_euler(); return o
def ajustes(w, h, spp, exposicion=0., look='AgX - Medium High Contrast'):
    S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'CUDA'; p.refresh_devices()
    for d in p.devices: d.use = d.type == 'CUDA'
    c = S.cycles; c.device = 'GPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transparent_max_bounces = 10; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1; c.use_light_tree = True
    S.render.resolution_x, S.render.resolution_y = w, h; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = exposicion
    try: S.view_settings.look = look
    except TypeError: pass
    S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_depth = '16'
def render(ruta): S.render.filepath = ruta; bpy.ops.render.render(write_still=True); print('HECHO', ruta, flush=True)
