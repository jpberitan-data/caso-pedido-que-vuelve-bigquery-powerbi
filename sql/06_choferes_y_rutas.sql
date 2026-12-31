-- 06 · ¿Rodrigo es el peor chofer, o le toca la peor ruta?
-- Primera visita de cada pedido. Se compara el número a secas con el que tendría cada chofer si todos hicieran la misma mezcla de rutas.
-- Técnicas: GROUPING SETS, promedio ponderado con pesos comunes (estandarización)

WITH primera AS (
  SELECT chofer, cod_ruta, volvio FROM entregas.visitas WHERE intento = 1
),
peso AS (
  SELECT cod_ruta, COUNT(*) / SUM(COUNT(*)) OVER () AS parte FROM primera GROUP BY cod_ruta
),
por_ruta AS (
  SELECT chofer, cod_ruta, COUNT(*) AS visitas, AVG(volvio) AS vuelve FROM primera GROUP BY chofer, cod_ruta
)
SELECT
  p.chofer,
  SUM(p.visitas) AS visitas,
  ROUND(100 * SUM(IF(p.cod_ruta = 'R3', p.visitas, 0)) / SUM(p.visitas), 1) AS pct_en_ruta_larga,
  ROUND(100 * SUM(p.visitas * p.vuelve) / SUM(p.visitas), 1) AS le_vuelve_pct,
  ROUND(100 * SUM(p.vuelve * w.parte), 1) AS con_las_mismas_rutas_pct,
  ROUND(100 * MAX(IF(p.cod_ruta = 'R1', p.vuelve, NULL)), 1) AS ruta_corta_pct,
  ROUND(100 * MAX(IF(p.cod_ruta = 'R2', p.vuelve, NULL)), 1) AS ruta_media_pct,
  ROUND(100 * MAX(IF(p.cod_ruta = 'R3', p.vuelve, NULL)), 1) AS ruta_larga_pct
FROM por_ruta AS p
JOIN peso AS w USING (cod_ruta)
GROUP BY p.chofer
ORDER BY le_vuelve_pct DESC;
