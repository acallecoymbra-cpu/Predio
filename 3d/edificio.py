"""Edificio de preventa generado desde datos/proyecto.json: fachada, balcones, tabiques reales y barrio alrededor.
blender -b -P 3d/edificio.py -- <dia|tarde> <ancho> <muestras> <carpeta> [vistas: 0,9,18 | todas]
Escribe <carpeta>/<hora>-NN.png y datos/huellas.json (contorno de cada unidad en cada vista). Salta las imagenes ya hechas.
Con la vista 360:<letra> amuebla ese departamento del piso 6 y guarda en 360 grados cada punto de su recorrido: <carpeta>/<letra>-<punto>.png (360:A:sala,dorm1 hace solo esos)"""
import sys, os, math, json, random, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import numpy as np, bpy
from mathutils import Vector
import taller3d as T
from taller3d import Mat, Lote, simple, malla, fbm
A = sys.argv[sys.argv.index('--')+1:]; HORA, ANCHO, SPP, SAL = A[0], int(A[1]), int(A[2]), os.path.abspath(A[3]); TARDE = HORA == 'tarde'; NV = 24
D360, SOLO = (A[4].split(':')+[''])[1:3] if len(A) > 4 and A[4].startswith('360:') else (None, '')
VISTAS = [] if D360 else sorted(range(NV), key=lambda i: (i % 3 != 0, i)) if len(A) < 5 or A[4] == 'todas' else [int(q) for q in A[4].split(',')]
P = json.load(open(os.path.join(RAIZ, 'datos', 'proyecto.json'), encoding='utf-8')); S = T.limpiar(); random.seed(8); R = np.random.default_rng(8); T0 = time.time()
AN, FO, HP, PB, NP, BA = P['ancho'], P['fondo'], P['alturaPiso'], P['alturaPB'], P['pisos'], P['balcon']; X0, Y0 = -AN/2, -FO/2; ZT = PB+NP*HP
BRUMA = (.30, .27, .33) if TARDE else (.50, .60, .74)
def nb(m, sh): return m.fin(m.niebla(sh, BRUMA, dist=2100., alto=260., forma=1.35, bancos=.1))
L = {k: Lote() for k in 'muro losa urucu marco vidrio madera inte luz baranda cort hormi verde agua mueble'.split()}
def caja(l, x0, x1, y0, y1, z0, z1, col=(1, 1, 1), dat=(0, 0, 0)):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); q = L[l] if isinstance(l, str) else l; q.prisma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, col, dat)
    k = len(q.v); q.v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]; q.f.append((k+3, k+2, k+1, k)); q.uv += [(-9, -9)]*4; q.col.append(col); q.dat.append(dat)      # cara de abajo: balcones y losas se ven desde la calle
# ---------- cada departamento, segun el plano ----------
MAT, HU = {}, {}
def unidad(cod, piso, letra):
    lu = P['lugares'][letra]; t = P['tipos'][lu['tipo']]; z = PB+(piso-1)*HP; W, H = t['ancho'], t['fondo']; h = HP-.22; rn = random.Random(piso*31+ord(letra)); vacio = D360 and cod == f'6{D360}'
    ox = X0+lu['x']; sx = -1 if lu['espejoX'] else 1; oy, sy = (Y0+FO, -1) if lu['espejoY'] else (Y0, 1)
    def c(l, a, b, u, v, z0, z1, **k): caja(l, ox+sx*a, ox+sx*b, oy+sy*u, oy+sy*v, z+z0, z+z1, **k)
    def hueco(lado, v, e=.20):         # ventana: marco, vidrio y celosia corrediza
        f = (lambda l, a, b, p, q, z0, z1, **k: c(l, a, b, p, q, z0, z1, **k)) if lado == 'frente' else (lambda l, a, b, p, q, z0, z1, **k: c(l, p, q, a, b, z0, z1, **k))
        a, b, z0, z1 = v['a'], v['b'], v['z0'], v['z1']; n = max(1, round((b-a)/1.15))
        for i in range(n+1): m = a+(b-a)*i/n; f('marco', m-.025, m+.025, .06, .12, z0, z1)
        f('marco', a, b, .06, .12, z0, z0+.05); f('marco', a, b, .06, .12, z1-.05, z1); f('vidrio', a, b, .085, .095, z0, z1)
        if rn.random() < .55 and not vacio:          # cortina recogida o a medias
            w = (b-a)*rn.uniform(.18, .55); s = a if rn.random() < .5 else b-w
            for i in range(int(w/.07)): f('cort', s+i*.07, s+i*.07+.05, .20+.02*(i % 2), .23+.02*(i % 2), z0, z1)
        if v.get('celosia'):
            w = (b-a)*.52; s = a-.08 if (piso+int(a*2)) % 2 else b+.08-w; k = int(w/.115)
            for i in range(k+1): q = s+i*w/k; f('urucu', q-.018, q+.018, -.17, -.05, z0-.25, z1+.22)
            for zz in (z0-.27, z1+.19): f('marco', s-.03, s+w+.03, -.16, -.06, zz, zz+.05)
            f('marco', a-.25, b+.25, -.13, -.09, z1+.25, z1+.29)
    for lado, largo in (('frente', W), ('costado', H)):
        if lado == 'costado' and letra == 'B': continue
        vs = sorted((v for v in t['ventanas'] if v['lado'] == lado), key=lambda v: v['a']); p = 0.
        f = (lambda a, b, z0, z1: c('muro', a, b, 0, .20, z0, z1)) if lado == 'frente' else (lambda a, b, z0, z1: c('muro', 0, .20, max(a, .20), b, z0, z1))
        for v in vs:
            f(p, v['a'], 0, h); f(v['a'], v['b'], 0, v['z0']); f(v['a'], v['b'], v['z1'], h); hueco(lado, v); p = v['b']
        f(p, largo, 0, h)
    for x0, y0, x1, y1 in t['muros']:  # tabiques interiores, cortados en las puertas
        e = x0 == x1; cor = sorted((q['y'] if e else q['x'], q['l']) for q in t['puertas'] if (q['eje'] == 'y') == e and (q['x'] == x0 if e else q['y'] == y0)); p, fin = (y0, y1) if e else (x0, x1)
        for s, w in cor+[(fin, 0)]:
            if s > p: c('inte', *((x0-.05, x0+.05, max(p, .2), s) if e else (max(p, .2), s, y0-.05, y0+.05)), 0, h)
            p = s+w
    c('inte', W-.06, W, .2, H, 0, h); c('inte', 0, W, H-.06, H, 0, h)
    # muebles sencillos: solo se adivinan detras del vidrio
    sala = next(q for q in t['ambientes'] if 'Sala' in q['n']); to = rn.choice([(.30, .27, .23), (.12, .15, .20), (.36, .20, .13), (.42, .39, .33)])
    if not vacio: c('mueble', sala['x']+.25, sala['x']+1.15, 1.0, 3.2, 0, .42, col=to); c('mueble', sala['x']+.25, sala['x']+.45, 1.0, 3.2, .42, .80, col=to); c('mueble', sala['x']+1.7, sala['x']+2.4, 1.6, 2.6, 0, .36, col=(.16, .09, .05)); c('mueble', sala['x']+sala['w']-1.8, sala['x']+sala['w']-.8, 3.4, 4.7, .68, .74, col=(.22, .13, .07))
    for q in t['ambientes']:
        if 'ormitorio' in q['n'] and not (vacio and t.get('recorrido')): c('mueble', q['x']+.55, q['x']+q['w']-.55, q['h']-2.15, q['h']-.12, .1, .52, col=(.62, .59, .54)); c('mueble', q['x']+.45, q['x']+q['w']-.45, q['h']-.12, q['h']-.06, .1, 1.1, col=(.20, .12, .07))
        on = not (vacio and (t.get('recorrido') or q['n'] in ('Sala y comedor', 'Cocina', 'Ingreso'))) and rn.random() < (.72 if 'Sala' in q['n'] else .42 if 'ormitorio' in q['n'] else .0)
        if on: mx, my = q['x']+q['w']/2, q['y']+q['h']*.55; f = rn.uniform(.55, 1.); c('luz', mx-.42, mx+.42, my-.42, my+.42, h-.07, h-.03, col=(1, rn.uniform(.56, .70), rn.uniform(.26, .40)), dat=(f, 0, 0))
    b0, b1 = t['balcon']; c('losa', b0, b1, -BA, 0, -.22, 0.); c('madera', b0+.05, b1-.05, -BA+.06, 0, -.245, -.222)
    for q in (b0+.03, b1-.03): c('baranda', q-.006, q+.006, -BA+.05, -.02, .06, 1.02); c('marco', q-.02, q+.02, -BA+.03, 0, 1.02, 1.06)
    c('baranda', b0+.03, b1-.03, -BA+.045, -BA+.057, .06, 1.02); c('marco', b0, b1, -BA+.03, -BA+.07, 1.02, 1.06)
    if rn.random() < .8:
        s = b0+.25 if rn.random() < .5 else b1-1.75; c('hormi', s, s+1.5, -BA+.12, -BA+.44, 0, .42); MAT.setdefault('mata', []).append((ox+sx*(s+.75), oy-sy*(BA-.28), z+.42, rn.uniform(.8, 1.2)))
    if rn.random() < .6: s = (b0+b1)/2+rn.uniform(-.6, .6); [c('mueble', s+d, s+d+.62, -1.05, -.45, .22, .34, col=(.22, .13, .075)) for d in (-.75, .25)]; [c('mueble', s+d, s+d+.62, -.50, -.45, .34, .80, col=(.22, .13, .075)) for d in (-.75, .25)]
    z1 = z+HP-.2; g = lambda a, y: (ox+sx*a, oy+sy*y); fr = [(*g(0, 0), z), (*g(W, 0), z), (*g(W, 0), z1), (*g(0, 0), z1), (*g(b0, -BA), z-.2), (*g(b1, -BA), z-.2), (*g(b0, -BA), z+1.05), (*g(b1, -BA), z+1.05)]
    HU[cod] = dict(frente=(fr, (0, -sy, 0), g(W/2, 0)))
    if letra != 'B': HU[cod]['costado'] = ([(*g(0, 0), z), (*g(0, H), z), (*g(0, H), z1), (*g(0, 0), z1)], (-sx, 0, 0), g(0, H/2))
for p in range(1, NP+1):
    for l in P['lugares']: unidad(f'{p}{l}', p, l)
if D360:
    import interior; OJO, GIRO = interior.amoblar(P, D360, X0, Y0, FO, PB+5*HP, HP-.22, TARDE)
# ---------- losas, nucleo, planta baja y terraza ----------
for p in range(NP+1): z = PB+p*HP; caja('losa', X0-.12, -X0+.12, Y0-.12, -Y0+.12, z-.22, z)
for p in range(NP):
    z = PB+p*HP; caja('inte', X0+.3, -X0-.3, -.88, -.82, z, z+HP-.22); 
    for s in (-1, 1): caja('vidrio', s*(-X0-.10), s*(-X0-.09), -.8, .8, z+.05, z+HP-.3); caja('marco', s*(-X0-.13), s*(-X0-.06), -.03, .03, z, z+HP-.22); caja('luz', s*(-X0-1.6), s*(-X0-1.2), -.2, .2, z+HP-.29, z+HP-.25, (1, .74, .46), (.7, 0, 0))
    caja('inte', -3, 3, -Y0-1.6, -Y0-1.54, z, z+HP-.22, (.8, .6, .45)); caja('luz', -.5, .5, -Y0-1.2, -Y0-.8, z+HP-.29, z+HP-.25, (1, .70, .40), (.8, 0, 0))
    n = 26; m = 9                      # celosia de ladrillo color urucu en la escalera
    for j in range(m):
        zz = z+j*(HP-.22)/m; caja('urucu', -3, 3, -Y0-.16, -Y0-.02, zz, zz+.055)
        for i in range(n): q = -3+(i+.5*(j % 2))*6/n; caja('urucu', q, q+.055, -Y0-.16, -Y0-.02, zz+.05, zz+(HP-.22)/m)
for x in (-13.6, -8.4, -3.2, 3.2, 8.4, 13.6):
    for y in (Y0+.4, -Y0-.4): caja('hormi', x-.22, x+.22, y-.22, y+.22, .15, PB-.22)
caja('inte', -9.5, 9.5, -1.2, -1.0, .15, PB-.22, (.55, .30, .17)); caja('losa', X0-.3, -X0+.3, Y0-.3, -Y0+.3, 0, .15)
for x0, x1, y in ((-11, 11, Y0+2.2), (-11, 11, -Y0-2.2)):
    caja('vidrio', x0, x1, y-.01, y, .15, PB-.25); n = 16
    for i in range(n+1): q = x0+(x1-x0)*i/n; caja('marco', q-.03, q+.03, y-.05, y+.05, .15, PB-.22)
for s in (-1, 1):
    caja('vidrio', s*11, s*11.01, Y0+2.2, -Y0-2.2, .15, PB-.25)
    for i in range(7): caja('luz', s*(2+i*1.6)-.09, s*(2+i*1.6)+.09, Y0+1.0, Y0+1.18, PB-.25, PB-.225, (1, .72, .44), (2.2, 0, 0)); caja('luz', s*(2+i*1.3)-.3, s*(2+i*1.3)+.3, -4.2, -3.6, PB-.5, PB-.46, (1, .70, .42), (.9, 0, 0))
caja('madera', -14.1, 14.1, Y0-.1, Y0+2.2, PB-.245, PB-.225); caja('mueble', -2.4, 2.4, -3.2, -2.5, .15, 1.2, (.16, .09, .05)); [caja('mueble', s*6-1.1, s*6+1.1, -4.6, -3.7, .15, .85, (.40, .36, .30)) for s in (-1, 1)]
caja('urucu', -3.2, 3.2, Y0-2.4, Y0+.2, PB-.62, PB-.42)                       # alero de ingreso
for s in (-1, 1): caja('marco', s*3-.05, s*3+.05, Y0-2.2, Y0-2.1, .1, PB-.6)
for x0, x1, y0, y1 in ((X0, -X0, Y0, Y0+.16), (X0, -X0, -Y0-.16, -Y0), (X0, X0+.16, Y0, -Y0), (-X0-.16, -X0, Y0, -Y0)): caja('muro', x0, x1, y0, y1, ZT, ZT+.55); caja('marco', x0, x1, y0+.05*(y1-y0 < 1), y1-.05*(y1-y0 < 1), ZT+1.10, ZT+1.14)
for x0, x1, y0, y1 in ((X0+.2, -X0-.2, Y0+.07, Y0+.08), (X0+.2, -X0-.2, -Y0-.08, -Y0-.07), (X0+.07, X0+.08, Y0+.2, -Y0-.2), (-X0-.08, -X0-.07, Y0+.2, -Y0-.2)): caja('baranda', x0, x1, y0, y1, ZT+.55, ZT+1.1)
caja('madera', X0+.3, -X0-.3, Y0+.3, -.4, ZT, ZT+.05); caja('hormi', -12.2, -4.2, -7.0, -3.6, ZT, ZT+.62); caja('agua', -11.9, -4.5, -6.7, -3.9, ZT+.55, ZT+.585)
caja('muro', -3, 3, .9, 8.2, ZT, ZT+2.9); caja('losa', -3.3, 3.3, .6, 8.4, ZT+2.9, ZT+3.08)
for i in range(30): caja('madera', 1.6+i*.38, 1.68+i*.38, -7.6, -1.4, ZT+2.62, ZT+2.80)
for x in (1.7, 7.2, 12.6):
    for y in (-7.4, -1.6): caja('marco', x-.06, x+.06, y-.06, y+.06, ZT, ZT+2.62)
for y in (-7.4, -1.6): caja('marco', 1.6, 12.8, y-.05, y+.05, ZT+2.50, ZT+2.62)
for x in (3, 6, 9.2): caja('mueble', x, x+1.9, -6.0, -5.2, ZT+.05, ZT+.48, (.58, .54, .47)); caja('mueble', x+.4, x+1.5, -4.4, -3.6, ZT+.05, ZT+.40, (.20, .12, .07)); caja('luz', x+.9, x+1.02, -4.1, -3.98, ZT+2.3, ZT+2.45, (1, .66, .34), (3., 0, 0))
for i in range(4): caja('mueble', -11.6+i*1.9, -10.9+i*1.9, -3.2, -1.5, ZT+.12, ZT+.34, (.70, .67, .61))
for x in np.arange(-13.2, 13.4, 1.65): MAT['mata'].append((x, Y0+.55, ZT+.1, random.uniform(.9, 1.4)))
for x in (-13, -10, -7, 7, 10, 13): MAT['mata'].append((x, 7.6, ZT, random.uniform(1.4, 2.0)))
# ---------- lote y calle ----------
GX, GY = 23, 21; caja('verde', -GX, GX, -GY+3, GY, -.05, .06); caja('hormi', -4, 4, -GY+3, Y0-1.8, .0, .10); caja('hormi', 15.6, 20.6, -GY+3, 13, .0, .09); caja('hormi', X0-1.6, -X0+1.6, Y0-1.8, Y0-.3, .0, .10)
for i in range(9): caja('hormi', -12+i*2.4, -10.2+i*2.4, 12.6, 14.4, .0, .10)
for x0, x1, y0, y1 in ((-GX, GX, GY-.1, GY+.1), (-GX-.1, -GX+.1, -GY+3, GY), (GX-.1, GX+.1, -GY+3, GY)): caja('muro', x0, x1, y0, y1, 0, 1.9)
for x in np.arange(-GX, GX, 1.1):
    if not (-4.4 < x < 4.4 or 15 < x < 21): caja('hormi', x, x+1.1, -GY+3, -GY+3.35, 0, .55); MAT['mata'].append((x+.55, -GY+3.2, .5, random.uniform(.7, 1.)))
for x in np.arange(X0, -X0, 1.5):
    if abs(x) > 4: MAT['mata'].append((x, Y0-2.4, .05, random.uniform(.7, 1.3)))
    MAT['mata'].append((x, -Y0+1.6, .05, random.uniform(.7, 1.4)))
# ---------- barrio: calles en cuadricula, casas bajas cerca y edificios lejos ----------
CX, CY, AC = 92., 74., 9.; EJX = [46+CX*i for i in range(-19, 20)]; EJY = [-GY-3.5+CY*i for i in range(-22, 23)]; CA, CB, CE, TE, AS = Lote(), Lote(), Lote(), Lote(), Lote(); ARB, AUT = [], []
for i, x in enumerate(EJX): w = AC*(1.7 if i % 5 == 2 else 1); AS.prisma([(x-w/2, -1750), (x+w/2, -1750), (x+w/2, 1750), (x-w/2, 1750)], -.09, -.02)
for y in EJY: AS.prisma([(-1750, y-AC/2), (1750, y-AC/2), (1750, y+AC/2), (-1750, y+AC/2)], -.09, -.018)
def techo(x0, x1, y0, y1, z, col, tipo):
    e = .55; x0 -= e; x1 += e; y0 -= e; y1 += e; w, d = x1-x0, y1-y0; q = min(w, d)/2; h = q*.42; k = len(TE.v)
    if w >= d: a, b = (x0+q, (y0+y1)/2, z+h), (x1-q, (y0+y1)/2, z+h); F = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]
    else: a, b = ((x0+x1)/2, y0+q, z+h), ((x0+x1)/2, y1-q, z+h); F = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]
    TE.v += [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), a, b]
    for f in F: TE.f.append(tuple(k+j for j in f)); TE.uv += [(0, 0)]*len(f); TE.col.append(col); TE.dat.append((0, 0, 0))
for ix in range(len(EJX)-1):
    for iy in range(len(EJY)-1):
        x0, x1, y0, y1 = EJX[ix]+AC/2+1.2, EJX[ix+1]-AC/2-1.2, EJY[iy]+AC/2+.8, EJY[iy+1]-AC/2-.8; mx, my = (x0+x1)/2, (y0+y1)/2; r = math.hypot(mx, my)
        if r > 1650: continue
        CA.prisma([(x0-1.2, y0-.8), (x1+1.2, y0-.8), (x1+1.2, y1+.8), (x0-1.2, y1+.8)], -.05, .015); nx, ny = (6, 2) if r < 700 else (4, 2); dens = np.clip(fbm(mx/420+4, my/420+9, 3)*1.9-.55, 0, 1)
        for i in range(nx):
            for j in range(ny):
                a, b, c, d = x0+(x1-x0)*i/nx+.8, x0+(x1-x0)*(i+1)/nx-.8, y0+(y1-y0)*j/ny+1.2, y0+(y1-y0)*(j+1)/ny-1.2
                if a < GX+2 and b > -GX-2 and c < GY+2 and d > -GY-4: continue
                rr = math.hypot((a+b)/2, (c+d)/2); u = random.random(); alto = rr > 118 and u < .06+.34*dens
                if alto:
                    n = random.choice((3, 4, 5, 6, 8, 10, 12, 16) if rr > 230 else (3, 4, 5)); z = 4+n*3.1; k = random.uniform(.55, .9); col = random.choice([(.62, .58, .52), (.70, .68, .64), (.45, .40, .36), (.60, .46, .36), (.50, .53, .55), (.66, .60, .48)]); CE.prisma([(a+1, c+2), (b-1, c+2), (b-1, d-2*k), (a+1, d-2*k)], 0, z, col, (random.random(), 0, 0), techo=.5); CE.prisma([(a+3, c+5), (a+7, c+5), (a+7, c+9), (a+3, c+9)], z-.5, z+2.4, col)
                elif u < .93:
                    dos = random.random() < .30; z = 6.0 if dos else 3.2; col = random.choice([(.72, .68, .60), (.78, .74, .68), (.70, .52, .36), (.62, .62, .58), (.74, .62, .44), (.58, .42, .32)]); f = random.uniform(.50, .72); g0 = c if j == 0 else d-(d-c)*f; g1 = g0+(d-c)*f; CB.prisma([(a+.4, g0+2), (b-.4, g0+2), (b-.4, g1-.5), (a+.4, g1-.5)], 0, z, col, (random.random(), 0, 0))
                    tc = random.choice([(.42, .15, .075), (.36, .12, .06), (.48, .20, .10), (.33, .14, .08), (.40, .37, .34)]); techo(a+.4, b-.4, g0+2, g1-.5, z, tc, 0); caja(CB, a, b, c if j == 0 else d-.15, c+.15 if j == 0 else d, 0, 2.1, col)
                    if random.random() < .10 and rr < 500: caja('agua', a+2, a+5.5, (d-6 if j == 0 else c+3), (d-3.4 if j == 0 else c+5.6), .05, .09)
                    if random.random() < .8: ARB.append((random.uniform(a+1, b-1), (d-random.uniform(2, 5)) if j == 0 else c+random.uniform(2, 5), 0, random.uniform(.55, .95)))
                else: ARB += [(random.uniform(a, b), random.uniform(c, d), 0, random.uniform(.6, 1.1)) for _ in range(5)]
        if r < 900:
            for x in np.arange(x0+4, x1, 11.5):
                for y in (y0-.4, y1+.4):
                    if random.random() < .62 and not (abs(x) < 26 and abs(y) < 34): ARB.append((x+random.uniform(-2, 2), y, 0, random.uniform(.5, .85)))
            for y in np.arange(y0+4, y1, 12.):
                for x in (x0-.5, x1+.5):
                    if random.random() < .5: ARB.append((x, y, 0, random.uniform(.5, .85)))
for x, y, s in ((-20.5, -15.2, .62), (-9.5, -15.0, .50), (10.2, -15.0, .50), (-20, 2, .62), (-20, 14, .70), (-10, 17.5, .62), (0, 18, .58), (10, 17.3, .66), (21.6, 16, .55)): ARB.append((x, y, .05, s))
for y in EJY:
    if abs(y) < 420:
        for _ in range(26): x = random.uniform(-420, 420); s = random.choice((-1, 1)); AUT.append((x, y+s*2.2, 0 if s < 0 else math.pi))
        for _ in range(16): AUT.append((random.uniform(-420, 420), y+random.choice((-1, 1))*3.9, random.choice((0, math.pi))))
for x in EJX:
    if abs(x) < 420:
        for _ in range(22): s = random.choice((-1, 1)); AUT.append((x+s*2.2, random.uniform(-420, 420), math.pi/2 if s > 0 else -math.pi/2))
# ---------- arboles: hojas de verdad en grupos, copiados con giro y tamaño ----------
def arbol(sem, alto, copa, hojas, mh, mt, forma):
    r = np.random.default_rng(sem); V, F = [], []
    def rama(p, q, a, b):
        d = np.array(q)-p; u = np.cross(d, (0, 0, 1.)) if abs(d[2]) < .95*np.linalg.norm(d) else np.array((1., 0, 0)); u = u/np.linalg.norm(u); w = np.cross(d, u); w = w/np.linalg.norm(w); k = len(V)
        for c, g in ((np.array(p), a), (np.array(q), b)): V.extend([tuple(c+(u*math.cos(t)+w*math.sin(t))*g) for t in np.arange(6)*math.pi/3])
        F.extend([(k+j, k+(j+1) % 6, k+6+(j+1) % 6, k+6+j) for j in range(6)])
    f = np.array((r.normal(0, .25), r.normal(0, .25), alto*.42)); rama((0, 0, 0), f, .05*alto*.42, .032*alto*.42); C = []
    for i in range(19): a = i*2.4; t = r.uniform(.3, 1.08); q = f+np.array((math.cos(a)*copa*.80*t, math.sin(a)*copa*.80*t, alto*(.12+.34*(1-t*t)*forma+r.uniform(0, .20)))); rama(f*.92, q, .018*alto*.4, .006*alto*.4); C.append((q, copa*r.uniform(.17, .36)))
    n = hojas; w = r.integers(0, len(C), n); c = np.array([C[i][0] for i in w]); g = np.array([C[i][1] for i in w]); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; ra = r.uniform(.45, 1., n)**.5; p = c+d*(g*ra)[:, None]*(1, 1, .72); no = d*.6+r.normal(size=(n, 3))*.55+(0, 0, .5); no /= np.linalg.norm(no, axis=1)[:, None]; u = np.cross(no, r.normal(size=(n, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(no, u); s = r.uniform(.10, .19, n)[:, None]*(copa/3.2)
    H = np.stack([p-u*s, p-v*s*.55, p+u*s, p+v*s*.55], 1).reshape(-1, 3); k = len(V); nf = len(F); F += [tuple(q) for q in (np.arange(n*4).reshape(-1, 4)+k).tolist()]; o = malla('arbol', np.concatenate([np.array(V), H]), F, mt, False, {'tono': np.concatenate([np.ones((nf, 3)), np.stack([r.uniform(.6, 1.3, n)*(.55+.6*ra), ra, r.random(n)], -1)])})
    o.data.materials.append(mh); o.data.polygons.foreach_set('material_index', [0]*nf+[1]*n); S.collection.objects.unlink(o); return o.data
def follaje(n, a, b):
    m = Mat(n); t, _, h = m.xyz(m.attr('tono')); az = m.nodo('ShaderNodeObjectInfo', k='Random'); c = m.mix(h*.6+az*.4, a, b); c = m.mix(1., c, m.comb(t, t, t), 'MULTIPLY'); return m.fin(m.niebla(m.nodo('ShaderNodeMixShader', {0: .32, 1: m.bsdf(c, .5), 2: m.nodo('ShaderNodeBsdfTranslucent', {0: c})}), BRUMA, dist=2100., alto=260., bancos=.1))
tronco = simple('tronco', (.13, .095, .07), .9); v1, v2, v3, rosa = follaje('verde1', (.045, .115, .020), (.120, .215, .040)), follaje('verde2', (.060, .125, .024), (.165, .235, .050)), follaje('verde3', (.030, .085, .024), (.085, .165, .040)), follaje('tajibo', (.42, .10, .22), (.62, .24, .36))
MA = [arbol(1, 9.5, 4.6, 15000, v1, tronco, 1.), arbol(2, 8., 5.2, 15000, v2, tronco, .5), arbol(3, 11., 4.2, 15000, v3, tronco, 1.3), arbol(4, 8.5, 4.4, 12000, rosa, tronco, .9)]; LEJ = [arbol(5, 9.5, 4.8, 1500, v1, tronco, 1.), arbol(6, 8.5, 5., 1500, v2, tronco, .7), arbol(7, 9., 4.6, 1300, rosa, tronco, .9)]
def poner(me, x, y, z, s, g=None): o = bpy.data.objects.new('i', me); S.collection.objects.link(o); o.location = (x, y, z); o.scale = (s, s, s*random.uniform(.9, 1.12)); o.rotation_euler[2] = random.uniform(0, 6.28) if g is None else g; return o
for x, y, z, s in ARB: r = math.hypot(x, y); poner(random.choices(MA, (4, 4, 3, 1.2))[0] if r < 210 else random.choices(LEJ, (5, 4, .7))[0], x, y, z, s)
def palma(sem, alto):
    r = np.random.default_rng(sem); V, F, M = [], [], []; n = 9
    for j in range(8): z = alto*j/7; q = .16-.05*j/7; V += [(q*math.cos(t)+.12*math.sin(j*.5), q*math.sin(t), z) for t in np.arange(n)*2*math.pi/n]
    F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(7) for i in range(n)]; M += [0]*len(F)
    for i in range(22):
        a = i*2.4; el = 1.25-1.45*i/22; d = np.array((math.cos(a), math.sin(a), 0)); lado = np.array((-math.sin(a), math.cos(a), 0)); la = r.uniform(2.9, 3.7)
        for j in range(34):
            t = (j+3)/37; p = np.array((.1, 0, alto))+d*(la*t*math.cos(el*(1-t*.5)))+np.array((0, 0, la*(t*math.sin(el)-.62*t*t))); w = .75*math.sin(math.pi*min(1, t*.9+.12))
            for sg in (-1, 1): k = len(V); e = p+lado*sg*w+d*.35-np.array((0, 0, .30*w)); V += [tuple(p), tuple(p+d*.07), tuple(e+d*.02), tuple(e)]; F.append((k, k+1, k+2, k+3)); M.append(1)
    o = malla('palma', V, F, tronco, False, {'tono': [(r.uniform(.7, 1.2), 1, r.random()) for _ in F]}); o.data.materials.append(v2); o.data.polygons.foreach_set('material_index', M); S.collection.objects.unlink(o); return o.data
PAL = [palma(1, 7.), palma(2, 9.)]
for _ in range(150): a, q = random.uniform(0, 6.28), 45+330*random.random()**.8; poner(random.choice(PAL), math.cos(a)*q, math.sin(a)*q, 0, random.uniform(.75, 1.05))
for x, y in ((-18.5, -12.5), (-16.6, -14.4), (13.2, -14.2), (-21, 8.5), (-16, 19), (5, 19.2), (21.7, 9)): poner(PAL[0], x, y, .05, random.uniform(.72, .9))
mata = arbol(9, 1.0, .62, 1500, v2, tronco, .6)
for x, y, z, s in MAT['mata']: poner(mata, x, y, z-.12, s*.62)
# ---------- autos ----------
def auto():
    pf = [(-2.1, .32), (-2.12, .72), (-1.95, .92), (-1.35, .98), (-.75, 1.42), (.55, 1.44), (1.25, .98), (2.0, .84), (2.12, .60), (2.08, .32)]; n = len(pf); V, F, M = [], [], []
    for s in (-1, 1): V += [(x, s*(.86 if z < 1 else .68), z) for x, z in pf]
    for j in range(n): q = (j+1) % n; F.append((j, q, n+q, n+j)); M.append(1 if j in (3, 5) else 0)
    F += [tuple(range(n))[::-1], tuple(range(n, 2*n))]; M += [0, 0]
    for s in (-1, 1):
        k = len(V); V += [(-1.25, s*.80, 1.0), (1.12, s*.80, 1.0), (.52, s*.695, 1.38), (-.72, s*.695, 1.38)]; F.append((k, k+1, k+2, k+3)); M.append(1)
        for x in (-1.3, 1.3):
            k = len(V); V += [(x+.32*math.cos(t), s*w, .32+.32*math.sin(t)) for w in (.70, .885) for t in np.arange(14)*2*math.pi/14]; F += [(k+j, k+(j+1) % 14, k+14+(j+1) % 14, k+14+j) for j in range(14)]+[tuple(range(k+14, k+28))]; M += [1]*15
    for y0, y1, x, c in ((-.75, -.45, 2.13, 2), (.45, .75, 2.13, 2), (-.78, -.5, -2.14, 3), (.5, .78, -2.14, 3)): k = len(V); V += [(x, y0, .62), (x, y1, .62), (x, y1, .74), (x, y0, .74)]; F.append((k, k+1, k+2, k+3)); M.append(c)
    m = Mat('auto'); az = m.nodo('ShaderNodeObjectInfo', k='Random'); c = m.mix(az.gt(.35), (.72, .72, .70), (.05, .055, .06)); c = m.mix(az.gt(.62), c, (.32, .33, .35)); c = m.mix(az.gt(.82), c, (.32, .03, .025)); pin = m.fin(m.bsdf(c, .28, **{'Coat_Weight': .6})); o = malla('auto', V, F, pin); S.collection.objects.unlink(o); e = 1. if TARDE else 0.
    for q in (simple('negro', (.012, .013, .015), .15), simple('faro', (1, .86, .66), .4, 0, 22.*e+.01), simple('stop', (1, .05, .02), .4, 0, 7.*e+.01)): o.data.materials.append(q)
    o.data.polygons.foreach_set('material_index', M); return o.data
au = auto()
for x, y, g in AUT: o = poner(au, x, y, 0, 1, g); o.scale = (1, 1, 1)
# ---------- materiales ----------
def crear(k, mt): L[k].crear(k, mt)
m = Mat('revoque'); g = m.ruido(m.pos(), .7, 6.); f = m.ruido(m.pos(), 38., 3.); crear('muro', m.fin(m.bsdf(m.mix(g, (.66, .61, .53), (.76, .72, .645)), .85, normal=m.bump(f, .12, .004))))
m = Mat('losa'); g = m.ruido(m.pos(), 1.1, 6.); crear('losa', m.fin(m.bsdf(m.mix(g, (.74, .71, .66), (.83, .80, .755)), .7)))
m = Mat('urucu'); g = m.ruido(m.pos(), 2.3, 6.); crear('urucu', m.fin(m.bsdf(m.mix(g, (.40, .085, .035), (.55, .15, .062)), .72, normal=m.bump(g, .1, .003))))
crear('marco', simple('marco', (.035, .031, .029), .42, .6)); crear('inte', simple('interior', (.70, .655, .59), .85)); crear('cort', simple('cortina', (.72, .68, .61), .9))
m = Mat('hormigon'); g = m.ruido(m.pos(), 1.6, 8.); crear('hormi', m.fin(m.bsdf(m.mix(g, (.38, .36, .33), (.52, .49, .45)), .8)))
m = Mat('madera'); x, y, z = m.xyz(m.pos()); g = m.ruido(m.comb(x*9., y*1.2, z*9.), 1.4, 5.); j = ((x/.14).fract()-.5).abs().gt(.47); crear('madera', m.fin(m.bsdf(m.mix(j, m.mix(g, (.26, .135, .065), (.44, .26, .145)), (.05, .028, .016)), .5)))
def vidrio(n, tinte, base): m = Mat(n); fr = m.nodo('ShaderNodeLayerWeight', {0: .5}, 1)**3.4; return m.fin(m.nodo('ShaderNodeMixShader', {0: fr*.75+base, 1: m.nodo('ShaderNodeBsdfTransparent', {0: (*tinte, 1)}), 2: m.nodo('ShaderNodeBsdfAnisotropic', {'Color': (.92, .96, 1, 1), 'Roughness': .012})}))
crear('vidrio', vidrio('vidrio', (.86, .87, .84), .12)); crear('baranda', vidrio('baranda', (.90, .95, .93), .05))
m = Mat('lampara'); f, _, _ = m.xyz(m.attr('dat')); crear('luz', m.fin(m.bsdf((.8, .8, .8), .5, em=m.attr('col'), emf=f*(17. if TARDE else 2.2)))); m = Mat('mueble'); crear('mueble', m.fin(m.bsdf(m.attr('col'), .8)))
def pasto(n): m = Mat(n); g = m.ruido(m.pos(), .11, 6.); h = m.ruido(m.pos(), 9., 4.); return nb(m, m.bsdf(m.mix(g*.6+h*.4, (.055, .095, .022), (.15, .19, .055)), .95, normal=m.bump(h, .6, .03)))
crear('verde', pasto('pasto')); m = Mat('agua'); crear('agua', m.fin(m.bsdf((.05, .30, .36), .04, normal=m.bump(m.ruido(m.pos(), 2.4, 3.), .12, .03), em=(.05, .42, .50), emf=.55 if TARDE else .05)))
m = Mat('vereda'); g = m.ruido(m.pos(), .05, 7.); CA.crear('manzanas', nb(m, m.bsdf(m.mix(m.rango(g, .40, .56), (.095, .135, .038), (.33, .27, .19)), .95)))
m = Mat('asfalto'); g = m.ruido(m.pos(), .25, 8.); AS.crear('asfalto', nb(m, m.bsdf(m.mix(g, (.055, .055, .058), (.105, .10, .10)), .82))); malla('suelo', [(-9e3, -9e3, -.12), (9e3, -9e3, -.12), (9e3, 9e3, -.12), (-9e3, 9e3, -.12)], [(0, 1, 2, 3)], pasto('campo'))
m = Mat('teja'); x, y, z = m.xyz(m.pos()); w = ((z*13.).fract()-.5).abs(); g = m.ruido(m.pos(), .8, 6.); TE.crear('tejas', nb(m, m.bsdf(m.mix(g*.75, m.attr('col'), (.16, .08, .05)), .85, normal=m.bump(w, .5, .05))))
def fachada(n, casa):
    m = Mat(n); u, v, _ = m.uv(); s, _, _ = m.xyz(m.attr('dat')); px, pz = (3.4, 3.1) if not casa else (3.7, 3.0); fu, fv = (u/px).fract(), ((v+.0)/pz).fract(); nz = m.xyz(m.nodo('ShaderNodeNewGeometry', k='Normal'))[2].abs().lt(.5); ve = ((fu-.5).abs().lt(.25 if casa else .34))*((fv-.52).abs().lt(.20 if casa else .29))*nz*u.gt(-5.); idd = m.azar(m.comb((u/px).floor()+s*91., (v/pz).floor(), s*37.)); on = idd.gt(.62 if casa else .55)
    b = m.bsdf(m.mix(m.ruido(m.pos(), .5, 5.)*.35, m.attr('col'), (.30, .27, .23)), .85); vi = m.bsdf((.05, .065, .08), .10, em=m.mix(((idd*7.).fract()), (1, .50, .20), (1, .76, .46)), emf=on*(idd-.5)*(2.1 if TARDE else .0)); return nb(m, m.nodo('ShaderNodeMixShader', {0: ve, 1: b, 2: vi}))
CB.crear('casas', fachada('casas', True)); CE.crear('edificios', fachada('edificios', False))
# ---------- cielo y sol ----------
if TARDE: T.cielo([(0, (.62, .40, .30)), (.06, (.78, .46, .30)), (.14, (.56, .40, .42)), (.30, (.20, .24, .42)), (.6, (.075, .12, .30)), (1, (.04, .075, .22))], .95, (.80, .46, .38)); T.luz('SUN', (0, 0, 0), (.80, .42, -.15), 2.4, (1, .50, .26), .02)
else: T.cielo([(0, (.60, .68, .78)), (.07, (.50, .63, .80)), (.2, (.27, .45, .74)), (.5, (.12, .28, .62)), (1, (.07, .19, .50))], 1.0, (.92, .93, .95)); T.luz('SUN', (0, 0, 0), (.52, .62, -.62), 4.6, (1, .93, .82), .012)
cam = T.camara((0, -66, 21), (0, 0, 14.4), 40); T.ajustes(ANCHO, ANCHO*3//4, SPP, .6 if TARDE else -.15, 'AgX - Medium High Contrast'); S.render.use_persistent_data = True; S.cycles.max_bounces = 6; S.render.image_settings.color_depth = '8'
for q in bpy.data.materials:      # solo las lamparas propias iluminan; lo demas brilla pero no se calcula como fuente
    if q.name != 'lampara': q.cycles.emission_sampling = 'NONE'
S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 3; S.cycles.adaptive_threshold = .04; S.cycles.transparent_max_bounces = 8
print('ESCENA', round(time.time()-T0), 's', len(S.objects), 'objetos', sum(len(o.data.polygons) for o in S.objects if o.type == 'MESH' and o.data.users == 1), 'caras propias', flush=True)
if D360:
    os.makedirs(SAL, exist_ok=True); g = os.path.join(SAL, 'giro.json'); d = json.load(open(g)) if os.path.exists(g) else {}; d[D360] = round(GIRO, 3); json.dump(d, open(g, 'w'))
    cam.location = OJO; cam.rotation_euler = (math.pi/2, 0, 0); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; S.render.resolution_y = ANCHO//2; S.cycles.diffuse_bounces = 4; S.cycles.max_bounces = 8; S.cycles.transparent_max_bounces = 14; S.view_settings.exposure += .7 if TARDE else 1.0
    lu = P['lugares'][D360]; rec = P['tipos'][lu['tipo']].get('recorrido'); PT = [('sala', OJO)]
    if rec: PT = [(q['id'], (X0+lu['x']+q['x'], (Y0+FO-q['y']) if lu['espejoY'] else Y0+q['y'], PB+5*HP+rec['altura'])) for q in rec['puntos']]
    for n, pos in PT:
        ruta = os.path.join(SAL, f'{D360}-{n}.png')
        if (SOLO and n not in SOLO.split(',')) or os.path.exists(ruta): continue
        cam.location = pos; t1 = time.time(); T.render(ruta); print('PUNTO', n, round(time.time()-t1), 's', flush=True)
    print('TOTAL', round(time.time()-T0), 's', flush=True); sys.exit()
# ---------- vistas y huellas ----------
def ubicar(i):
    a = math.radians(-118+i*360/NV); c = Vector((math.cos(a)*66, math.sin(a)*66, 21.)); cam.location = c; cam.rotation_euler = (Vector((0, 0, 14.4))-c).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); return c
def casco(p):
    p = sorted(set(p)); cz = lambda o, a, b: (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def m(q):
        h = []
        for k in q:
            while len(h) > 1 and cz(h[-2], h[-1], k) <= 0: h.pop()
            h.append(k)
        return h[:-1]
    return m(p)+m(p[::-1])
from bpy_extras.object_utils import world_to_camera_view as proy
S.render.resolution_percentage = 100; todo = []
for i in range(NV):
    c = ubicar(i); q = {}
    for cod, ca in HU.items():
        g = []
        for pts, n, ce in ca.values():
            if (c.x-ce[0])*n[0]+(c.y-ce[1])*n[1] < 4: continue
            g.append([list(k) for k in casco([(round(v.x*1000), round((1-v.y)*1000)) for v in (proy(S, cam, Vector(p)) for p in pts)])])
        if g: q[cod] = g
    todo.append(q)
json.dump(todo, open(os.path.join(RAIZ, 'datos', 'huellas.json'), 'w'), separators=(',', ':')); os.makedirs(SAL, exist_ok=True)
for i in VISTAS:
    r = os.path.join(SAL, f'{HORA}-{i:02d}.png')
    if os.path.exists(r): continue
    ubicar(i); t = time.time(); T.render(r); print('VISTA', i, round(time.time()-t), 's', flush=True)
print('TOTAL', round(time.time()-T0), 's', flush=True)
