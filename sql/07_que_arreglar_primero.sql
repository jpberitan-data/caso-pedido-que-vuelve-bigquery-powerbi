-- 07 · ¿Dónde conviene empezar?
-- Mercadería que se daña, por rubro: cuánto cuesta y cuánto se ahorra por mes si baja a la mitad.
-- Técnicas: JOIN entre visitas y pedidos, participación acumulada

SELECT
  p.rubro,
  COUNT(*) AS veces_danado,
  ROUND(100 * COUNT(DISTINCT v.nro_pedido) / MAX(t.pedidos), 1) AS de_cada_100_pedidos,
  SUM(v.costo_de_volver) AS costo,
  ROUND(100 * SUM(SUM(v.costo_de_volver)) OVER (ORDER BY SUM(v.costo_de_volver) DESC) / SUM(SUM(v.costo_de_volver)) OVER (), 1) AS pct_acumulado,
  ROUND(SUM(v.costo_de_volver) / 12 / 2, 0) AS ahorro_por_mes_si_baja_a_la_mitad
FROM entregas.visitas AS v
JOIN entregas.pedidos AS p USING (nro_pedido)
JOIN (SELECT rubro, COUNT(*) AS pedidos FROM entregas.pedidos GROUP BY rubro) AS t ON t.rubro = p.rubro
WHERE v.resultado = 'Producto dañado'
GROUP BY p.rubro
ORDER BY costo DESC;
