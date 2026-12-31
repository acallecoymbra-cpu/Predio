"""Pasa los renders terminados a imagenes livianas para la web (grande y celular) y escribe web/giro/vistas.json. Uso: python 3d/armar_web.py"""
import json, pathlib, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageEnhance
R = pathlib.Path(__file__).resolve().parent.parent; G, W, I = R/'renders/giro', R/'web/giro', R/'web/360'; W.mkdir(exist_ok=True); I.mkdir(exist_ok=True)
def pasar(p, dst, anchos, q):
    try: im = Image.open(p).convert('RGB')
    except Exception: return False      # render a medio escribir
    for pre, a in anchos:
        a = min(a, im.width)
        o = dst/f'{pre}{p.stem}.webp'
        if not o.exists() or o.stat().st_mtime < p.stat().st_mtime: im.resize((a, round(a*im.height/im.width)), Image.LANCZOS).save(o, 'WEBP', quality=q, method=4)
    return True
D = {}
with ThreadPoolExecutor(3) as ex:
    for h in ('dia', 'tarde'): L = sorted(G.glob(f'{h}-*.png')); ok = list(ex.map(lambda p: pasar(p, W, (('', 1280), ('m-', 800)), 80), L)); D[h] = [int(p.stem[-2:]) for p, k in zip(L, ok) if k]
D['interiores'] = {}
for p in sorted((R/'renders/360').glob('*.png')):
    if pasar(p, I, (('', 4096), ('m-', 2048)), 84): D['interiores'].setdefault(p.stem[0], dict(puntos=[], giro=json.loads((R/'renders/360/giro.json').read_text()).get(p.stem[0], 0)))['puntos'].append(p.stem[2:])
D['huellas'] = json.loads((R/'datos/huellas.json').read_text()); D['vistas'] = len(D['huellas']); D['sello'] = format(int(time.time()), 'x')
(W/'vistas.json').write_text(json.dumps(D, separators=(',', ':')), encoding='utf-8'); print({k: len(v) if hasattr(v, '__len__') else v for k, v in D.items()}, round(sum(f.stat().st_size for f in W.glob('*.webp'))/1e6, 1), 'MB')
