"""Genera los archivos crudos de un comercio INVENTADO que reparte con tres camionetas, con errores puestos a propósito.

Uso:  python3 scripts/generar_datos.py
No usa datos de ninguna empresa real: las rutas, los choferes, los pedidos y los costos son inventados.
Con la misma semilla sale siempre lo mismo.
"""
import csv, os, random
from datetime import date, timedelta

R = random.Random(808)
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INI, FIN = date(2025, 12, 1), date(2026, 11, 30)


def guardar(nombre, cab, filas):
    with open(f'{B}/datos/crudo/{nombre}.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(cab); w.writerows(filas)


RUTAS = {'R1': ('Ruta corta', .40, .042), 'R2': ('Ruta media', .34, .068), 'R3': ('Ruta larga', .26, .158)}      # parte de los pedidos, cuánto vuelve
CHOF = {'Nicolás': (1.22, {'R1': .62, 'R2': .33, 'R3': .06}), 'Andrea': (1.10, {'R1': .33, 'R2': .55, 'R3': .16}), 'Rodrigo': (.80, {'R1': .05, 'R2': .12, 'R3': .78})}
RUB = {'Muebles chicos': (3900, .24, 2.1), 'Electrodomésticos chicos': (3200, .22, 1.5), 'Vajilla y vidrio': (1450, .38, 3.0), 'Textiles': (1300, .40, .15), 'Organización y limpieza': (980, .36, .35)}
MOT = ['Nadie para recibir', 'Dirección incompleta', 'Producto equivocado', 'Producto dañado']
guardar('crudo_rutas', ['cod_ruta', 'ruta'], [(k, v[0]) for k, v in RUTAS.items()])
guardar('crudo_costos', ['concepto', 'importe'], [('Viaje', 190), ('Reprogramar', 110)])
FER = {date(2025, 12, 25), date(2026, 1, 1), date(2026, 1, 6), date(2026, 5, 1), date(2026, 7, 18), date(2026, 8, 25)}
habil = lambda d: d.weekday() < 6 and d not in FER


def sumar(d, n):                 # n días de reparto después (domingos y feriados no se reparte)
    while n: d += timedelta(1); n -= habil(d)
    return d


ALIAS = {'Nicolás': ['Nicolás', 'NICOLAS', 'nicolas '], 'Andrea': ['Andrea', 'ANDREA', 'andrea'], 'Rodrigo': ['Rodrigo', 'RODRIGO ', 'rodrigo']}
TX = {'Entregado': ['Entregado', 'ENTREGADO', 'entregado'], 'Nadie para recibir': ['Nadie para recibir', 'nadie p/ recibir', 'NO HAY NADIE'], 'Dirección incompleta': ['Dirección incompleta', 'direccion incompleta', 'DIR. INCOMPLETA'],
      'Producto equivocado': ['Producto equivocado', 'producto equivocado'], 'Producto dañado': ['Producto dañado', 'PRODUCTO DAÑADO', 'producto danado']}
fecha = lambda d: d.isoformat() if R.random() < .94 else d.strftime('%d/%m/%Y')
MESF = {12: 1.22, 1: .92, 2: .90, 3: .98, 4: .96, 5: 1.03, 6: .95, 7: .97, 8: 1.02, 9: .98, 10: 1.02, 11: 1.12}
pedidos, visitas, nv, np_ = [], [], 50000, 0
d = INI
while d <= FIN:
    if not habil(d): d += timedelta(1); continue
    for _ in range(max(12, round(R.gauss(35 * MESF[d.month], 4)))):
        np_ += 1; ped = f'P{np_:05d}'
        rub = R.choices(list(RUB), [18, 20, 20, 22, 20])[0]; base, mg, fr = RUB[rub]
        imp = round(max(420, R.lognormvariate(0, .42) * base) / 10) * 10
        ruta = R.choices(list(RUTAS), [v[1] for v in RUTAS.values()])[0]
        costo = round(imp * (1 - mg - R.uniform(-.04, .04)))
        falta = R.random() < .135                                              # no había mercadería: el pedido espera
        espera = R.choice([8, 9, 10, 11, 12, 13]) if falta else 1
        prom = sumar(d, 2)
        v = sumar(d, espera); intento = 1
        while True:
            chof = R.choices(list(CHOF), [c[1][ruta] for c in CHOF.values()])[0]
            p = RUTAS[ruta][2] * CHOF[chof][0] * (.35 if intento > 1 else 1)
            pd = min(.6, p * .16 * fr)                                        # el dañado depende de la mercadería
            nv += 1; perd = ''
            if R.random() < p * .84 + pd and intento < 4:
                mot = R.choices(MOT, [p * .40, p * (.36 if ruta == 'R3' else .26), p * .12, pd])[0]
                if mot == 'Producto dañado': perd = round(costo * R.uniform(.35, .75))
                visitas.append([nv, ped, fecha(v), R.choice(ALIAS[chof]), ruta, R.choice(TX[mot]), perd])
                v = sumar(v, R.choice([1, 2, 2, 3]) if mot != 'Producto dañado' else R.choice([3, 4, 5, 6])); intento += 1
            else:
                visitas.append([nv, ped, fecha(v), R.choice(ALIAS[chof]), ruta, R.choice(TX['Entregado']), perd]); break
        pedidos.append([ped, fecha(d), fecha(prom), ruta, rub, f'{imp},00' if R.random() < .05 else imp, costo])
    d += timedelta(1)
visitas.sort(key=lambda x: x[0])
rep = [x[:] for x in visitas[4200:4236]]                                     # una hoja de ruta cargada dos veces
visitas = visitas[:4236] + rep + visitas[4236:]
visitas += [[999001 + i, f'PRUEBA{i}', '2026-07-0%d' % (1 + i), 'Andrea', 'R1', 'Entregado', ''] for i in range(4)]
guardar('crudo_pedidos', ['nro_pedido', 'fecha_pedido', 'fecha_prometida', 'cod_ruta', 'rubro', 'importe', 'costo_mercaderia'], pedidos)
guardar('crudo_visitas', ['id_visita', 'nro_pedido', 'fecha_visita', 'chofer', 'cod_ruta', 'resultado', 'mercaderia_perdida'], visitas)
print(len(pedidos), 'pedidos,', len(visitas), 'visitas')
