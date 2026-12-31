-- 02 · Controlar antes de mirar resultados
-- Pregunta: ¿puedo confiar en la base?
-- Técnicas: ASSERT. Si un control no se cumple, BigQuery corta y muestra el mensaje.

ASSERT (SELECT COUNT(*) FROM entregas.crudo_visitas)
     = (SELECT COUNT(*) FROM entregas.visitas)
     + (SELECT COUNTIF(motivo_descarte IS NOT NULL) FROM entregas.visitas_revisadas)
  AS 'Hay visitas que no están ni en la tabla limpia ni en las descartadas';

ASSERT (SELECT COUNT(*) FROM entregas.crudo_pedidos) = (SELECT COUNT(*) FROM entregas.pedidos)
  AS 'Se perdió un pedido, o hay uno sin visitas';

ASSERT NOT EXISTS (
  SELECT 1 FROM entregas.visitas WHERE fecha_visita IS NULL OR chofer IS NULL OR resultado IS NULL)
  AS 'Quedó un valor sin poder leer';

ASSERT NOT EXISTS (
  SELECT nro_pedido FROM entregas.visitas GROUP BY nro_pedido HAVING COUNTIF(resultado = 'Entregado') != 1)
  AS 'Un pedido no se entregó, o figura entregado dos veces';

ASSERT NOT EXISTS (SELECT 1 FROM entregas.pedidos WHERE dias_de_espera < 1)
  AS 'Un pedido figura entregado antes de pedirse';

ASSERT (SELECT SUM(costo_de_volver) FROM entregas.visitas) = (SELECT SUM(costo_de_volver) FROM entregas.pedidos)
  AS 'El costo por visita y el costo por pedido no coinciden';

-- Cada fila del archivo, con su destino
SELECT COALESCE(motivo_descarte, 'Visita válida') AS destino, COUNT(*) AS filas
FROM entregas.visitas_revisadas
GROUP BY destino
ORDER BY filas DESC;
