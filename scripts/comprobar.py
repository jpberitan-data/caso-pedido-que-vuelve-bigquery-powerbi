"""Recalcula las cifras principales desde los archivos crudos, sin SQL, y las compara con resultados/*.csv.

Uso:  python3 scripts/comprobar.py
"""
import csv, os
from collections import defaultdict as dd
from datetime import datetime

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
leer = lambda n: list(csv.DictReader(open(f'{B}/{n}.csv', encoding='utf-8')))
crudo = lambda n: leer('datos/crudo/crudo_' + n)
fe = lambda s: datetime.strptime(s, '%Y-%m-%d' if s[4] == '-' else '%d/%m/%Y')
num = lambda s: float((s or '0').replace(',', '.'))
sin = str.maketrans('áéíóú', 'aeiou'); CH = {'nicolas': 'Nicolás', 'andrea': 'Andrea', 'rodrigo': 'Rodrigo'}
motivo = lambda s: 'Entregado' if s.startswith('entregado') else 'Nadie para recibir' if 'nadie' in s else 'Dirección incompleta' if s.startswith('dir') else 'Producto equivocado' if 'equivocado' in s else 'Producto dañado'
vistas, porped = set(), dd(list)
for v in sorted(crudo('visitas'), key=lambda v: int(v['id_visita'])):
    if v['nro_pedido'].startswith('PRUEBA') or v['id_visita'] in vistas: continue
    vistas.add(v['id_visita']); mo = motivo(v['resultado'].strip().lower().translate(sin)); no = mo != 'Entregado'
    porped[v['nro_pedido'].strip()].append(dict(f=fe(v['fecha_visita']), ch=CH[v['chofer'].strip().lower().translate(sin)], ruta=v['cod_ruta'], mo=mo, no=no, costo=(300 if no else 0) + num(v['mercaderia_perdida'])))
P = []
for p in crudo('pedidos'):
    vs = porped[p['nro_pedido'].strip()]; c = sum(v['costo'] for v in vs); de = num(p['importe']) - num(p['costo_mercaderia'])
    P.append(dict(n=sum(v['no'] for v in vs), costo=c, dejo=de - c, dias=(max(v['f'] for v in vs if not v['no']) - fe(p['fecha_pedido'])).days))
mal = 0


def igual(que, a, b, tol=.006):
    global mal
    ok = abs(float(a) - float(b)) <= tol; mal += not ok; print('  ok ' if ok else ' MAL ', que, a if ok else f'{a} contra {b}')


for r in leer('resultados/03_cuanto_cuesta_que_vuelva'):
    g = [p for p in P if (p['n'] == 0) == r['pedido'].startswith('Salió')]
    igual(r['pedido'] + ', pedidos', len(g), r['pedidos']); igual(r['pedido'] + ', costo', sum(p['costo'] for p in g), r['costo_total']); igual(r['pedido'] + ', dejó cada uno', round(sum(p['dejo'] for p in g) / len(g)), r['dejo_cada_uno'], 1)
T = [v for vs in porped.values() for v in vs]
for r in leer('resultados/04_los_motivos'):
    g = [v for v in T if v['mo'] == r['motivo']]; igual(r['motivo'] + ', veces', len(g), r['veces']); igual(r['motivo'] + ', costo', sum(v['costo'] for v in g), r['costo'])
r = leer('resultados/05_el_promedio_engana')[0]; d = sorted(p['dias'] for p in P)
igual('Espera promedio', round(sum(d) / len(d), 1), r['promedio']); igual('La mitad', d[len(d) // 2], r['la_mitad_espero_hasta']); igual('Nueve de diez', d[int(len(d) * .9)], r['nueve_de_diez_hasta'])
prim = [vs[0] for vs in porped.values()]; peso = {k: sum(v['ruta'] == k for v in prim) / len(prim) for k in ('R1', 'R2', 'R3')}
for r in leer('resultados/06_choferes_y_rutas'):
    g = [v for v in prim if v['ch'] == r['chofer']]; t = lambda k: (lambda h: sum(v['no'] for v in h) / len(h))([v for v in g if v['ruta'] == k])
    igual(r['chofer'] + ', le vuelve', round(100 * sum(v['no'] for v in g) / len(g), 1), r['le_vuelve_pct'], .06); igual(r['chofer'] + ', con las mismas rutas', round(100 * sum(t(k) * peso[k] for k in peso), 1), r['con_las_mismas_rutas_pct'], .06)
print(len(P), 'pedidos,', len(T), 'visitas'); print('Todo coincide' if not mal else f'{mal} diferencias'); raise SystemExit(bool(mal))
