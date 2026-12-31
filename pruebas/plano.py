"""Control automatico del plano: superficies, muros, puertas y ventanas coherentes. Uso: python pruebas/plano.py"""
import json, pathlib, sys
P = json.loads((pathlib.Path(__file__).resolve().parent.parent/'datos/proyecto.json').read_text(encoding='utf-8')); mal = []
def ok(c, t): c or mal.append(t)
for k, t in P['tipos'].items():
    W, H, A = t['ancho'], t['fondo'], t['ambientes']; suma = sum(a['w']*a['h'] for a in A)
    ok(abs(suma-W*H) < .01, f'{k}: los ambientes suman {suma:.2f} m2 y el departamento mide {W*H:.2f}')
    for i, a in enumerate(A):
        ok(a['x'] >= 0 and a['y'] >= 0 and a['x']+a['w'] <= W+1e-6 and a['y']+a['h'] <= H+1e-6, f"{k}: {a['n']} sale del departamento")
        for b in A[i+1:]: ok(min(a['x']+a['w'], b['x']+b['w'])-max(a['x'], b['x']) < 1e-6 or min(a['y']+a['h'], b['y']+b['h'])-max(a['y'], b['y']) < 1e-6, f"{k}: {a['n']} pisa {b['n']}")
        x0, x1, y0, y1 = a['x']-.01, a['x']+a['w']+.01, a['y']-.01, a['y']+a['h']+.01; abierto = a['n'] in ('Sala y comedor', 'Cocina', 'Ingreso')
        ok(abierto or any(x0 <= p['x'] <= x1 and y0 <= p['y'] <= y1 and (p['x']+(p['l'] if p['eje'] == 'x' else 0)) <= x1 and (p['y']+(p['l'] if p['eje'] == 'y' else 0)) <= y1 for p in t['puertas']), f"{k}: {a['n']} no tiene puerta")
        if 'ormitorio' in a['n'] or 'Sala' in a['n']: ok(any(v['lado'] == 'frente' and v['a'] >= x0 and v['b'] <= x1 for v in t['ventanas']), f"{k}: {a['n']} no tiene ventana")
    for p in t['puertas']:
        e = p['eje'] == 'x'; a, b = (p['x'], p['x']+p['l']) if e else (p['y'], p['y']+p['l']); f = p['y'] if e else p['x']
        m = [(q[0], q[2]) if e else (q[1], q[3]) for q in t['muros'] if (q[1] == q[3] == f if e else q[0] == q[2] == f)]; ok(p.get('principal') or any(a > u and b < v for u, v in m), f'{k}: puerta en {p["x"]},{p["y"]} fuera de un muro')
    # muebles y recorrido: nada tapa una puerta, nada se pisa y se puede caminar de un punto al otro
    M = t.get('muebles', []); pisa = lambda a, b: min(a[1], b[1])-max(a[0], b[0]) > .005 and min(a[3], b[3])-max(a[2], b[2]) > .005; R = [(q['x'], q['x']+q['w'], q['y'], q['y']+q['h']) for q in M]
    for i, q in enumerate(M):
        ok(any(q['x'] >= a['x'] and q['y'] >= a['y'] and q['x']+q['w'] <= a['x']+a['w']+1e-6 and q['y']+q['h'] <= a['y']+a['h']+1e-6 for a in A), f"{k}: {q['k']} en {q['x']},{q['y']} no cabe en su ambiente")
        for j in range(i): ok(not pisa(R[i], R[j]), f"{k}: {q['k']} pisa {M[j]['k']}")
        for p in t['puertas']:
            if p.get('vano') or p.get('principal'): continue
            e = p['eje'] == 'x'; d = p.get('abre', 1 if e else -1)*p['l']; a, b = (p['x'], p['x']+p['l']) if e else sorted((p['x'], p['x']+d)); u, v = sorted((p['y'], p['y']+d)) if e else (p['y'], p['y']+p['l'])
            ok(not pisa(R[i], (a, b, u, v)), f"{k}: {q['k']} estorba la puerta de {p['x']},{p['y']}"); c = .5; lado = (a, b, p['y']-c, p['y']+c) if e else (p['x']-c, p['x']+c, u, v); ok(not pisa(R[i], lado), f"{k}: {q['k']} tapa el paso de la puerta {p['x']},{p['y']}")
    if 'recorrido' in t:
        PT = {q['id']: q for q in t['recorrido']['puntos']}; visto = {next(iter(PT))}
        for q in PT.values(): ok(not any(pisa(r, (q['x']-.2, q['x']+.2, q['y']-.2, q['y']+.2)) for r in R), f"{k}: el punto {q['id']} esta dentro de un mueble")
        for _ in PT:
            for s in t['recorrido']['pasos']:
                if visto & {s[0], s[1]}: visto |= {s[0], s[1]}
        ok(visto == set(PT), f'{k}: hay puntos a los que no se llega'); hueco = lambda x, y: any((abs(p['y']-y) < .06 and p['x'] < x < p['x']+p['l']) if p['eje'] == 'x' else (abs(p['x']-x) < .06 and p['y'] < y < p['y']+p['l']) for p in t['puertas'])
        for s in t['recorrido']['pasos']:
            L = [(PT[s[0]]['x'], PT[s[0]]['y'])]+[tuple(q) for q in s[2:]]+[(PT[s[1]]['x'], PT[s[1]]['y'])]
            for (xa, ya), (xb, yb) in zip(L, L[1:]):
                for i in range(101):
                    x, y = xa+(xb-xa)*i/100, ya+(yb-ya)*i/100; ok(not any(r[0] < x < r[1] and r[2] < y < r[3] for r in R), f'{k}: el paso {s[0]}-{s[1]} atraviesa un mueble')
                    if any((abs(q[1]-y) < .04 and q[0] < x < q[2]) if q[1] == q[3] else (abs(q[0]-x) < .04 and q[1] < y < q[3]) for q in t['muros']): ok(hueco(x, y), f'{k}: el paso {s[0]}-{s[1]} atraviesa un muro en {x:.2f},{y:.2f}')
    print(f"Tipo {k}: {W*H:.1f} m2 cubiertos + {(t['balcon'][1]-t['balcon'][0])*P['balcon']:.1f} m2 de balcon")
mal = list(dict.fromkeys(mal)); print('\n'.join(mal) if mal else 'PLANO CORRECTO'); sys.exit(bool(mal))
