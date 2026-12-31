"""Arma el proyecto de Power BI (powerbi/CasoPedidoQueVuelve.pbip): modelo conectado a BigQuery, medidas, cuatro páginas, tema y fondos.

Uso:  PROYECTO_BIGQUERY=mi-proyecto python3 scripts/armar_powerbi.py        (necesita Pillow)
"""
from tablero_pbi import *
import tablero_pbi as t_

t_.iniciar('CasoPedidoQueVuelve', 'entregas', 'Empresa inventada', [
    ('resumen', 'Resumen', 'Un pedido que vuelve se come casi toda su ganancia'),
    ('motivos', 'Los motivos', 'Lo que más se repite no es lo que más cuesta'),
    ('espera', 'El promedio', 'El promedio dice 3 días. Casi nadie esperó 3'),
    ('choferes', 'Rutas y choferes', 'Rodrigo parece el peor. Le toca la peor ruta')])

# ---------------------------------------------------------------- modelo
bq('Pedidos', 'pedidos', [('nro_pedido', TXT), ('fecha_pedido', DATE), ('cod_ruta', TXT), ('rubro', TXT), ('importe', NUM), ('dejaba', NUM), ('veces_que_volvio', INT), ('costo_de_volver', NUM), ('dejo', NUM), ('dias_de_espera', INT), ('a_tiempo', LOG)],
   hidden=('nro_pedido', 'fecha_pedido', 'cod_ruta', 'importe', 'dejaba', 'veces_que_volvio', 'costo_de_volver', 'dejo', 'a_tiempo'))
bq('Visitas', 'visitas', [('nro_pedido', TXT), ('chofer', TXT), ('resultado', TXT), ('intento', INT), ('volvio', INT), ('costo_viaje', NUM), ('costo_reprogramar', NUM), ('mercaderia_perdida', NUM), ('costo_de_volver', NUM)],
   hidden=('nro_pedido', 'intento', 'volvio', 'costo_viaje', 'costo_reprogramar', 'mercaderia_perdida', 'costo_de_volver'))
bq('Rutas', 'rutas', [('cod_ruta', TXT), ('ruta', TXT)], hidden=('cod_ruta',), orden={'ruta': 'cod_ruta'})
calendario('2025, 12, 1', '2026, 11, 30')
lista('Pasos', 'Paso', [('Dejaba', 1), ('Viaje de nuevo', 2), ('Reprogramar', 3), ('Mercadería perdida', 4)])
lista('Baja', 'Cuánto baja', [(f'{n} de cada 100', n) for n in (0, 25, 50, 75, 100)])
LISTAS = {'Paso': ['Dejaba', 'Viaje de nuevo', 'Reprogramar', 'Mercadería perdida']}

V = 'Pedidos[veces_que_volvio] > 0'
m('Pedidos entregados', 'Base', N0, 'COUNTROWS ( Pedidos )', '', ('P', 'count(*)'))
m('Volvieron', 'Base', N0, f'CALCULATE ( [Pedidos entregados], KEEPFILTERS ( {V} ) )', 'Pedidos que volvieron al menos una vez antes de entregarse.', ('P', 'count(*) FILTER (WHERE veces_que_volvio > 0)'))
m('Vuelve', 'Base', PCT1, 'DIVIDE ( [Volvieron], [Pedidos entregados] )', 'Parte de los pedidos que volvió al menos una vez.', ('P', 'avg((veces_que_volvio > 0)::int)'))
m('Costo de volver', 'Base', PESO, 'SUM ( Pedidos[costo_de_volver] )', 'Viaje de nuevo, reprogramar y mercadería perdida.', ('P', 'sum(costo_de_volver)'))
m('Costo por mes', 'Base', PESO, 'DIVIDE ( [Costo de volver], DISTINCTCOUNT ( Calendario[AñoMesNum] ) )', '', ('P', 'sum(costo_de_volver) / count(DISTINCT mesnum)'))
m('Deja si sale bien', 'Base', PESO, 'CALCULATE ( AVERAGE ( Pedidos[dejo] ), KEEPFILTERS ( Pedidos[veces_que_volvio] = 0 ) )', 'Ganancia media de un pedido entregado a la primera.', ('P', 'avg(dejo) FILTER (WHERE veces_que_volvio = 0)'))
m('Deja si vuelve', 'Base', PESO, f'CALCULATE ( AVERAGE ( Pedidos[dejo] ), KEEPFILTERS ( {V} ) )', 'Ganancia media de un pedido que volvió, ya con ese costo restado.', ('P', 'avg(dejo) FILTER (WHERE veces_que_volvio > 0)'))
m('Terminaron en pérdida', 'Base', N0, 'CALCULATE ( [Pedidos entregados], KEEPFILTERS ( Pedidos[dejo] < 0 ) )', '', ('P', 'count(*) FILTER (WHERE dejo < 0)'))
m('Texto vuelve', 'Formato', None, 'FORMAT ( COALESCE ( [Volvieron], 0 ), "#,0" ) & " de " & FORMAT ( COALESCE ( [Pedidos entregados], 0 ), "#,0" ) & " pedidos"', '', ('txt', 'Volvieron', 'Pedidos entregados', 'f', lambda x, y: f'{x:,.0f} de {y:,.0f} pedidos'.replace(',', '.')))
m('Texto deja', 'Formato', None, 'IF ( ISBLANK ( [Deja si sale bien] ), "ninguno salió bien", "si sale bien deja " & FORMAT ( [Deja si sale bien], "$ #,0;-$ #,0;$ 0" ) )', '', ('txt', 'Deja si sale bien', None, 'f', lambda x, y: f'si sale bien deja $ {x:,.0f}'))
m('Texto costo', 'Formato', None, 'FORMAT ( COALESCE ( [Costo de volver], 0 ), "$ #,0;-$ #,0;$ 0" ) & " en " & DISTINCTCOUNT ( Calendario[AñoMesNum] ) & IF ( DISTINCTCOUNT ( Calendario[AñoMesNum] ) = 1, " mes", " meses" )', '', ('txt', 'Costo de volver', None, 'f', lambda x, y: f'$ {x:,.0f} en 12 meses'.replace(',', '.')))
m('Texto pérdida', 'Formato', None, '"de " & FORMAT ( COALESCE ( [Volvieron], 0 ), "#,0" ) & IF ( [Volvieron] = 1, " que volvió", " que volvieron" )', '', ('txt', 'Volvieron', None, 'f', lambda x, y: f'de {x:,.0f} que volvieron'.replace(',', '.')))
paso = lambda c: f'-1 * DIVIDE ( CALCULATE ( SUM ( Visitas[{c}] ), Visitas[volvio] = 1 ), [Volvieron] )'
m('Por pedido', 'Base', PESO, f'''
SWITCH (
    SELECTEDVALUE ( Pasos[Valor] ),
    1, CALCULATE ( AVERAGE ( Pedidos[dejaba] ), KEEPFILTERS ( {V} ) ),
    2, {paso('costo_viaje')},
    3, {paso('costo_reprogramar')},
    4, {paso('mercaderia_perdida')}
)''', 'De lo que dejaba un pedido a lo que dejó después de volver. Promedio de los que volvieron.', ('q', {('Paso',): """WITH v AS (SELECT count(*) n, avg(dejaba) d FROM "P" WHERE veces_que_volvio > 0), c AS (SELECT sum(costo_viaje) a, sum(costo_reprogramar) b, sum(mercaderia_perdida) m FROM "T")
SELECT 'Dejaba', d FROM v UNION ALL SELECT 'Viaje de nuevo', -a/n FROM v, c UNION ALL SELECT 'Reprogramar', -b/n FROM v, c UNION ALL SELECT 'Mercadería perdida', -m/n FROM v, c"""}))
m('Veces', 'Motivos', N0, 'CALCULATE ( COUNTROWS ( Visitas ), KEEPFILTERS ( Visitas[volvio] = 1 ) )', 'Visitas que terminaron con el pedido de vuelta en el depósito.', ('T', 'nullif(count(*) FILTER (WHERE volvio = 1), 0)'))
m('Costo', 'Motivos', PESO, 'CALCULATE ( SUM ( Visitas[costo_de_volver] ), KEEPFILTERS ( Visitas[volvio] = 1 ) )', '', ('T', 'sum(costo_de_volver) FILTER (WHERE volvio = 1)'))
m('Cuesta cada vez', 'Motivos', PESO, 'DIVIDE ( [Costo], [Veces] )', '', ('T', 'sum(costo_de_volver) FILTER (WHERE volvio = 1) / nullif(count(*) FILTER (WHERE volvio = 1), 0)'))
dan = "resultado = 'Producto dañado'"
m('Veces que se dañó', 'Motivos', N0, 'CALCULATE ( [Veces], KEEPFILTERS ( Visitas[resultado] = "Producto dañado" ) )', '', ('T', f'count(*) FILTER (WHERE {dan})'))
m('Costo del daño', 'Motivos', PESO, 'CALCULATE ( [Costo], KEEPFILTERS ( Visitas[resultado] = "Producto dañado" ) )', '', ('T', f'sum(costo_de_volver) FILTER (WHERE {dan})'))
m('Se daña', 'Motivos', PCT1, 'DIVIDE ( CALCULATE ( DISTINCTCOUNT ( Visitas[nro_pedido] ), KEEPFILTERS ( Visitas[resultado] = "Producto dañado" ) ), [Pedidos entregados] )', 'Pedidos con al menos una rotura, sobre los pedidos de ese rubro.', ('T', f'count(DISTINCT nro_pedido) FILTER (WHERE {dan}) * 1.0 / count(DISTINCT nro_pedido)'))
m('Ahorro por mes', 'Motivos', PESO, 'SELECTEDVALUE ( Baja[Valor], 50 ) / 100 * DIVIDE ( [Costo del daño], DISTINCTCOUNT ( Calendario[AñoMesNum] ) )', 'Lo que se deja de perder si el daño baja en esa parte.', ('T', f'0.5 * sum(costo_de_volver) FILTER (WHERE {dan}) / 12'))
m('Texto ahorro', 'Formato', None, '"hoy el daño cuesta " & FORMAT ( COALESCE ( DIVIDE ( [Costo del daño], DISTINCTCOUNT ( Calendario[AñoMesNum] ) ), 0 ), "$ #,0;-$ #,0;$ 0" ) & " por mes"', '', ('txt', 'Costo del daño', None, 'f', lambda x, y: f'hoy el daño cuesta $ {float(x) / 12:,.0f} por mes'.replace(',', '.')))
m('Espera promedio', 'Espera', N1, 'AVERAGE ( Pedidos[dias_de_espera] )', 'Días entre el pedido y la entrega.', ('P', 'avg(dias_de_espera)'))
m('La mitad esperó hasta', 'Espera', N0, 'MEDIAN ( Pedidos[dias_de_espera] )', '', ('P', 'median(dias_de_espera)'))
m('Nueve de cada diez, hasta', 'Espera', N0, 'PERCENTILE.INC ( Pedidos[dias_de_espera], 0.9 )', '', ('P', 'quantile_cont(dias_de_espera, 0.9)'))
m('A tiempo', 'Espera', PCT1, 'DIVIDE ( CALCULATE ( [Pedidos entregados], KEEPFILTERS ( Pedidos[a_tiempo] = TRUE () ) ), [Pedidos entregados] )', 'Entregados en la fecha prometida o antes.', ('P', 'avg(a_tiempo::int)'))
m('Esperaron 3 días', 'Espera', N0, 'CALCULATE ( [Pedidos entregados], KEEPFILTERS ( Pedidos[dias_de_espera] = 3 ) )', '', ('P', 'nullif(count(*) FILTER (WHERE dias_de_espera = 3), 0)'))
m('Esperaron más o menos que eso', 'Espera', N0, 'CALCULATE ( [Pedidos entregados], KEEPFILTERS ( Pedidos[dias_de_espera] <> 3 ) )', '', ('P', 'nullif(count(*) FILTER (WHERE dias_de_espera <> 3), 0)'))
m('Primeras visitas', 'Choferes', N0, 'CALCULATE ( COUNTROWS ( Visitas ), KEEPFILTERS ( Visitas[intento] = 1 ) )', 'La primera vez que salió cada pedido.', ('T', 'count(*) FILTER (WHERE intento = 1)'))
m('Le vuelve', 'Choferes', PCT1, 'DIVIDE ( CALCULATE ( SUM ( Visitas[volvio] ), KEEPFILTERS ( Visitas[intento] = 1 ) ), [Primeras visitas] )', 'Parte de las primeras visitas que volvió.', ('T', 'sum(volvio) FILTER (WHERE intento = 1) * 1.0 / count(*) FILTER (WHERE intento = 1)'))
m('Con las mismas rutas', 'Choferes', PCT1, '''
VAR Todas = CALCULATE ( [Primeras visitas], REMOVEFILTERS ( Visitas[chofer] ), REMOVEFILTERS ( Rutas ) )
RETURN
    SUMX (
        ALL ( Rutas[ruta] ),
        [Le vuelve] * DIVIDE ( CALCULATE ( [Primeras visitas], REMOVEFILTERS ( Visitas[chofer] ) ), Todas )
    )''', 'Lo que le volvería a cada chofer si todos hicieran la misma mezcla de rutas.', ('q', {('chofer',): """WITH a AS (SELECT chofer, ruta, avg(volvio) v FROM "T" WHERE intento = 1 GROUP BY ALL), w AS (SELECT ruta, count(*) * 1.0 / sum(count(*)) OVER () p FROM "T" WHERE intento = 1 GROUP BY ruta) SELECT chofer, sum(v * p) FROM a JOIN w USING (ruta) GROUP BY chofer""", (): 'SELECT NULL'}))
m('Va a la ruta larga', 'Choferes', PCT0, 'DIVIDE ( CALCULATE ( [Primeras visitas], KEEPFILTERS ( Rutas[ruta] = "Ruta larga" ) ), [Primeras visitas] )', '', ('T', "count(*) FILTER (WHERE intento = 1 AND ruta = 'Ruta larga') * 1.0 / count(*) FILTER (WHERE intento = 1)"))
m('Fondo de ruta', 'Formato', None, 'VAR V = [Le vuelve]\nRETURN\n    SWITCH ( TRUE (), ISBLANK ( V ), BLANK (), V >= 0.15, "#0F3828", V >= 0.12, "#1D5A41", V >= 0.08, "#C7AB6E", V >= 0.06, "#E3D5BA", "#FFFAF4" )')
m('Letra de ruta', 'Formato', None, 'IF ( [Le vuelve] >= 0.12, "#FFFAF4", "#042315" )')
o_texto('Vuelve', 'Sin pedidos', 'Pedidos entregados')
for n in ('Espera promedio', 'La mitad esperó hasta', 'Nueve de cada diez, hasta', 'A tiempo'): o_texto(n, 'Sin pedidos', 'Pedidos entregados' if n == 'A tiempo' else None)
cero('Costo por mes', 'Terminaron en pérdida', 'Ahorro por mes')
m('Lo que deja si vuelve', 'Tarjetas', None, 'IF ( ISBLANK ( [Deja si vuelve] ), "Ninguno volvió", FORMAT ( [Deja si vuelve], "$ #,0;-$ #,0;$ 0" ) )', '', ('txt', 'Deja si vuelve', None, 'f', lambda x, y: f'$ {x:,.0f}'))
cerrar_modelo([('Pedidos', 'fecha_pedido', 'Calendario', 'Date'), ('Pedidos', 'cod_ruta', 'Rutas', 'cod_ruta'), ('Visitas', 'nro_pedido', 'Pedidos', 'nro_pedido')])

# ---------------------------------------------------------------- páginas
encabezados({'resumen': 'Datos de diciembre de 2025 a noviembre de 2026. Lo que cuesta volver: otro viaje ($ 190), reprogramar ($ 110) y la mercadería que se rompe',
             'motivos': 'Cada visita que terminó con el pedido de vuelta en el depósito, por motivo. Datos de diciembre de 2025 a noviembre de 2026',
             'espera': 'Días entre que el cliente pide y recibe. Datos de diciembre de 2025 a noviembre de 2026',
             'choferes': 'Primera visita de cada pedido. Los nombres son inventados. Diciembre de 2025 a noviembre de 2026'})
MES, RUT, RUB = ('Calendario', 'Mes', 'Mes'), ('Rutas', 'ruta', 'Ruta'), ('Pedidos', 'rubro', 'Rubro')
mes = (FC('Calendario', 'Mes'), 'Ascending')

p = 'resumen'; filtros(p, [MES, RUT, RUB], an=220)
for i, (t, md, b) in enumerate([('De cada 100 pedidos, vuelven', 'Vuelve (tarjeta)', 'Texto vuelve'), ('Cuesta por mes', 'Costo por mes (o cero)', 'Texto costo'), ('Un pedido que vuelve deja', 'Lo que deja si vuelve', 'Texto deja'), ('Terminaron en pérdida', 'Terminaron en pérdida (o cero)', 'Texto pérdida')]):
    tarjeta(p, f'k{i}', X + i * (MEDIO + 12), 160, MEDIO, t, md, b)
vis(p, 'cascada', 'waterfallChart', X, 272, 560, 432, roles={"Category": [FC('Pasos', 'Paso')], "Y": [FM('Por pedido')]}, title='De lo que dejaba a lo que dejó: promedio de un pedido que vuelve', sort=(FC('Pasos', 'Paso'), 'Ascending'),
    obj={"sentimentColors": P(increaseFill=C(VERDE), decreaseFill=C(ROJO), totalFill=C(ORO)), "labels": ROTULOS, "categoryAxis": P(showAxisTitle=NO), "valueAxis": P(show=NO), "legend": P(show=NO)})
vis(p, 'mes', 'clusteredColumnChart', X + 572, 272, 480, 210, roles={"Category": [FC('Calendario', 'Mes')], "Y": [FM('Costo de volver')]}, title='Lo que cuesta cada mes', sort=mes, obj={"dataPoint": P(fill=C(ORO)), "categoryAxis": P(showAxisTitle=NO), "valueAxis": P(start=L('0D'))})
panel(p, X + 572, 494, 480, 210, 'Qué dicen los números', ['Uno de cada once pedidos vuelve. Dejaba $ 669 y termina dejando $ 126: hacen falta cinco pedidos que vuelven para ganar lo de uno que sale bien.', 'En el año son $ 516 mil. No aparece en ningún lado, porque está repartido entre combustible, sueldos y mercadería rota. (Total, sin filtros.)'])

p = 'motivos'; filtros(p, [MES, RUT, RUB], an=220)
for i, (md, t, c) in enumerate([('Veces', 'Cuántas veces pasó', GRIS), ('Costo', 'Cuánto costó', ORO)]):
    vis(p, md, 'clusteredBarChart', X + i * 332, 160, 320, 262, roles={"Category": [(FC('Visitas', 'resultado'), 'Motivo')], "Y": [FM(md)], "Tooltips": [FM('Cuesta cada vez')]}, title=t, sort=(FM(md), 'Descending'), obj=dict(BARRAS, dataPoint=P(fill=C(c))),
        solo=('Visitas', 'resultado', ['Nadie para recibir', 'Dirección incompleta', 'Producto equivocado', 'Producto dañado']))
vis(p, 'tabla', 'tableEx', X, 434, 652, 270, roles={"Values": [(FC('Pedidos', 'rubro'), 'Rubro'), (FM('Pedidos entregados'), 'Pedidos'), (FM('Veces que se dañó'), 'Roturas'), (FM('Se daña'), 'De cada 100 pedidos'), (FM('Costo del daño'), 'Costó')]}, title='Dónde se rompe la mercadería. Un mismo pedido puede romperse más de una vez', sort=(FM('Costo del daño'), 'Descending'))
t_.OSC.setdefault(p, []).append((X + 664, 160, 388, 544))
texto(p, 'perilla', X + 676, 168, 366, 200, [[('Empezaría por lo que se rompe', '12pt', ORO, True)], [('Que no haya nadie pasa el doble de veces, pero cada una cuesta $ 300. Un producto roto cuesta $ 1.428: es una de cada cinco vueltas y más de la mitad del gasto.', '11pt', '#FFFAF4', False)], [('Muebles, electrodomésticos y vajilla juntan casi todo. Ahí va primero el mejor embalaje. (Total, sin filtros.)', '11pt', '#FFFAF4', False)]])
filtro(p, X + 684, 396, 348, 'Baja', 'Cuánto baja', 'Si las roturas bajan', '50 de cada 100')
tarjeta(p, 'ahorro', X + 684, 480, 348, 'Se dejan de perder, por mes', 'Ahorro por mes (o cero)', 'Texto ahorro', al=122)
texto(p, 'nota', X + 676, 616, 366, 80, [[('A esa cuenta restale lo que cueste el embalaje nuevo.', '11pt', ARENA, False)]])
solo_filtros(p, 'Veces', 'Costo')   # la tabla y el simulador hablan solo de roturas: con otro motivo elegido quedarían vacíos

p = 'espera'; filtros(p, [MES, RUT, RUB], an=220)
for i, (t, md) in enumerate([('El promedio, en días', 'Espera promedio (tarjeta)'), ('La mitad esperó hasta, en días', 'La mitad esperó hasta (tarjeta)'), ('Nueve de cada diez, en días', 'Nueve de cada diez, hasta (tarjeta)'), ('Llegaron en la fecha prometida', 'A tiempo (tarjeta)')]):
    tarjeta(p, f'k{i}', X + i * (MEDIO + 12), 160, MEDIO, t, md, al=84)
vis(p, 'dias', 'columnChart', X, 256, 700, 448, roles={"Category": [(FC('Pedidos', 'dias_de_espera'), 'Días')], "Y": [FM('Esperaron 3 días'), FM('Esperaron más o menos que eso')]}, title='Cuántos pedidos esperaron cada cantidad de días', sort=(FC('Pedidos', 'dias_de_espera'), 'Ascending'),
    obj={"dataPoint": [color('Esperaron 3 días', ROJO), color('Esperaron más o menos que eso', VERDE)], "categoryAxis": P(showAxisTitle=SI, titleText=T('Días de espera'))})
panel(p, X + 712, 256, 340, 448, 'Qué dicen los números', ['Hay dos grupos de clientes. Ocho de cada diez reciben en uno o dos días. Uno de cada ocho espera 10 días o más, y alguno llegó a 23.', 'El promedio cae en el medio, donde no hay casi nadie: 2 de cada 100 esperaron justo 3 días.', 'Si mirás solo el promedio, el que espera dos semanas no aparece. Yo miraría cuántos pasan de 5 días y qué pidieron.', '(Total, sin filtros.)'])
solo_filtros(p)   # tocar un día convertiría el promedio en ese mismo día

p = 'choferes'
vis(p, 'crudo', 'clusteredBarChart', X, 92, 346, 250, roles={"Category": [(FC('Visitas', 'chofer'), 'Chofer')], "Y": [FM('Le vuelve')]}, title='Lo que se ve: a quién le vuelven más', sort=(FM('Le vuelve'), 'Descending'), obj=dict(BARRAS, dataPoint=P(fill=C(GRIS))))
vis(p, 'justo', 'clusteredBarChart', X + 358, 92, 346, 250, roles={"Category": [(FC('Visitas', 'chofer'), 'Chofer')], "Y": [FM('Con las mismas rutas')]}, title='Si todos hicieran las mismas rutas', sort=(FM('Con las mismas rutas'), 'Descending'), obj=dict(BARRAS, dataPoint=P(fill=C(ORO))))
vis(p, 'matriz', 'pivotTable', X, 354, 704, 170, roles={"Rows": [(FC('Visitas', 'chofer'), 'Chofer')], "Columns": [FC('Rutas', 'ruta')], "Values": [FM('Le vuelve')]}, title='De cada 100 primeras visitas, cuántas vuelven en cada ruta',
    obj={"values": celdas('Le vuelve', 'Fondo de ruta', 'Letra de ruta'), "subTotals": P(rowSubtotals=NO, columnSubtotals=NO)}, prev=dict(tramos=[(.15, VERDE), (.12, VERDE2), (.08, ORO), (.06, ARENA), (0, '#FFFAF4')], claro=.12, ordcol=['Ruta corta', 'Ruta media', 'Ruta larga'].index))
vis(p, 'tabla', 'tableEx', X, 536, 704, 168, roles={"Values": [(FC('Visitas', 'chofer'), 'Chofer'), FM('Primeras visitas'), FM('Va a la ruta larga'), FM('Le vuelve'), FM('Con las mismas rutas')]}, title='La cuenta completa', sort=(FM('Le vuelve'), 'Descending'), obj={"total": P(totals=NO)})
panel(p, X + 716, 92, 336, 612, 'Antes de hablar con Rodrigo', ['A Rodrigo le vuelven 12,7 de cada 100 pedidos; a los otros dos, 7,2. Parece el problema.', 'Pero 77 de cada 100 de sus visitas son en la ruta larga, donde a todos les va peor. Y en esa ruta, al que menos le vuelven es a él: 14,2 contra 15,7 y 17,3.', 'Con las mismas rutas para todos, queda en el medio.', 'El tema para hablar es la ruta larga: horarios, zona y qué se promete. Cambiar de chofer no lo arregla.'])
solo_filtros(p, 'matriz')   # una sola ruta cambiaría unos cuadros y otros no
cerrar_informe()
