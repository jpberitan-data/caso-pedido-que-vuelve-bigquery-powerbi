# ¿Cuánto cuesta un pedido que vuelve?

De cada 100 pedidos que salen, casi 9 vuelven al depósito. Nadie anota lo que cuesta, porque está repartido. Este caso lo junta: una base en **BigQuery** con cada visita y un tablero en **Power BI** que lee de ahí.

> **La empresa es inventada.** Los pedidos, las rutas, los costos y los choferes se crearon con un programa para este caso, con errores a propósito como los de cualquier sistema.

![Tablero: resumen](capturas/tablero-resumen.png)

## Qué dicen los datos

Diciembre de 2025 a noviembre de 2026, en pesos uruguayos.

1. **Un pedido que vuelve deja $ 126; uno que sale bien, $ 657.** En el año son $ 516 mil, y 304 pedidos terminaron en pérdida.
2. **Lo que más se repite no es lo que más cuesta.** «Nadie para recibir» es 4 de cada 10 vueltas. «Producto dañado» es 2 de cada 10 y más de la mitad del gasto.
3. **El promedio de espera es 3 días y casi nadie esperó 3.** Ocho de cada diez reciben en uno o dos días; uno de cada ocho espera 10 días o más, hasta 23.
4. **El chofer que parece el peor tiene la peor ruta.** Le vuelven 12,7 de cada 100. En la ruta larga es a quien menos le vuelven, y con las mismas rutas para todos queda en el medio.

## La base y las consultas

4 tablas crudas y 7 archivos SQL, cada uno con una pregunta. Corridos en BigQuery.

| Archivo | Pregunta | Qué usa |
| --- | --- | --- |
| [01_limpiar](sql/01_limpiar.sql) | ¿Qué pasó con cada pedido, visita por visita? | `NORMALIZE`, `REGEXP_REPLACE`, `ROW_NUMBER` |
| [02_controlar](sql/02_controlar.sql) | ¿Puedo confiar en la tabla? | `ASSERT`: si un control falla, se corta |
| [03_cuanto_cuesta_que_vuelva](sql/03_cuanto_cuesta_que_vuelva.sql) | ¿Cuánto cuesta que un pedido vuelva? | Agregación condicional, ventanas |
| [04_los_motivos](sql/04_los_motivos.sql) | ¿El motivo más repetido es el más caro? | `RANK` en dos órdenes |
| [05_el_promedio_engana](sql/05_el_promedio_engana.sql) | ¿Quién esperó 3 días? | `APPROX_QUANTILES`, `COUNTIF` |
| [06_choferes_y_rutas](sql/06_choferes_y_rutas.sql) | ¿Es el chofer o es la ruta? | Promedio ponderado con pesos comunes |
| [07_que_arreglar_primero](sql/07_que_arreglar_primero.sql) | ¿Dónde conviene empezar? | Participación acumulada |

Lo que dio cada una está en [`resultados`](resultados).

## La limpieza

11.918 visitas: quedaron 11.878. Afuera, 36 repetidas y 4 de prueba. Se unificaron los motivos («NO HAY NADIE» y «nadie p/ recibir» son lo mismo), los nombres y las fechas. Nada se borra en silencio: cada fila descartada queda con su motivo.

## Lo que hay que saber antes de usar los números

- Volver cuesta $ 190 de viaje y $ 110 de reprogramar. Son supuestos: se cambian en `datos/crudo/crudo_costos.csv`.
- Una rotura es una visita: 3 pedidos de muebles se rompieron dos veces. «De cada 100 pedidos» cuenta cada pedido una sola vez.
- La comparación de choferes mira solo la primera visita de cada pedido.

## Cómo se controló

- Los controles de `02_controlar` cortan la corrida si algo no cierra.
- [`scripts/comprobar.py`](scripts/comprobar.py) recalcula las cifras principales en Python desde los archivos crudos, por otro camino, y coinciden.

Para repetirlo, la [guía](GUIA.md).

---

Hecho por [Juan Pablo Beritán](https://beritandatos.com), analista de datos.
