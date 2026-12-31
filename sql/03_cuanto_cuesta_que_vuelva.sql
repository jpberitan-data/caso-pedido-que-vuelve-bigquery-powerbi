-- 03 · ¿Cuánto cuesta que un pedido vuelva?
-- Los que salieron bien contra los que volvieron al menos una vez.
-- Técnicas: agregación condicional, promedio sobre dos grupos

SELECT
  IF(veces_que_volvio = 0, 'Salió bien', 'Volvió al menos una vez') AS pedido,
  COUNT(*) AS pedidos,
  ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_pedidos,
  ROUND(AVG(dejaba), 0) AS dejaba_cada_uno,
  ROUND(AVG(costo_de_volver), 0) AS costo_cada_uno,
  ROUND(AVG(dejo), 0) AS dejo_cada_uno,
  COUNTIF(dejo < 0) AS terminaron_en_perdida,
  SUM(costo_de_volver) AS costo_total,
  ROUND(SUM(costo_de_volver) / 12, 0) AS costo_por_mes
FROM entregas.pedidos
GROUP BY pedido
ORDER BY pedidos DESC;
