-- 04 · El motivo que más se repite, ¿es el que más cuesta?
-- Técnicas: RANK en dos órdenes, participación con ventana sobre el agregado

SELECT
  resultado AS motivo,
  COUNT(*) AS veces,
  ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_veces,
  ROUND(SUM(costo_de_volver) / COUNT(*), 0) AS cuesta_cada_vez,
  SUM(costo_de_volver) AS costo,
  ROUND(100 * SUM(costo_de_volver) / SUM(SUM(costo_de_volver)) OVER (), 1) AS pct_costo,
  RANK() OVER (ORDER BY COUNT(*) DESC) AS puesto_por_veces,
  RANK() OVER (ORDER BY SUM(costo_de_volver) DESC) AS puesto_por_costo
FROM entregas.visitas
WHERE volvio = 1
GROUP BY motivo
ORDER BY costo DESC;
