-- 05 · «Entregamos en 3 días promedio». ¿Quién esperó 3 días?
-- Técnicas: APPROX_QUANTILES para la mediana y el 90%, UNION de un resumen, COUNTIF

SELECT
  ROUND(AVG(dias_de_espera), 1) AS promedio,
  APPROX_QUANTILES(dias_de_espera, 100)[OFFSET(50)] AS la_mitad_espero_hasta,
  APPROX_QUANTILES(dias_de_espera, 100)[OFFSET(90)] AS nueve_de_diez_hasta,
  MAX(dias_de_espera) AS el_que_mas_espero,
  ROUND(100 * COUNTIF(dias_de_espera <= 2) / COUNT(*), 1) AS pct_1_o_2_dias,
  ROUND(100 * COUNTIF(dias_de_espera BETWEEN 3 AND 4) / COUNT(*), 1) AS pct_3_o_4_dias,
  ROUND(100 * COUNTIF(dias_de_espera >= 10) / COUNT(*), 1) AS pct_10_o_mas,
  ROUND(100 * COUNTIF(a_tiempo) / COUNT(*), 1) AS pct_a_tiempo
FROM entregas.pedidos;
