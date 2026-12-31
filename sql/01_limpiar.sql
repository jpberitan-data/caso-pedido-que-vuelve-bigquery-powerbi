-- 01 · Limpiar y armar la base
-- Pregunta: ¿qué pasó con cada pedido, visita por visita, y cuánto costó?
-- Técnicas: SAFE.PARSE_DATE, NORMALIZE para comparar sin tildes, ROW_NUMBER() para numerar visitas y sacar repetidas, tablas de hechos separadas
-- Las tablas crudas entran con todas las columnas como STRING: así ningún valor raro se pierde al cargar.

CREATE OR REPLACE TABLE entregas.rutas AS
SELECT cod_ruta, ruta FROM entregas.crudo_rutas;

-- Las visitas, con el motivo unificado: «NO HAY NADIE» y «nadie p/ recibir» son lo mismo
CREATE OR REPLACE TABLE entregas.visitas_revisadas AS
WITH tipadas AS (
  SELECT
    SAFE_CAST(id_visita AS INT64) AS id_visita,
    TRIM(nro_pedido) AS nro_pedido,
    COALESCE(SAFE.PARSE_DATE('%Y-%m-%d', fecha_visita), SAFE.PARSE_DATE('%d/%m/%Y', fecha_visita)) AS fecha_visita,
    REGEXP_REPLACE(NORMALIZE(LOWER(TRIM(chofer)), NFD), r'\pM', '') AS chofer_sin_tilde,
    cod_ruta,
    REGEXP_REPLACE(NORMALIZE(LOWER(TRIM(resultado)), NFD), r'\pM', '') AS resultado_sin_tilde,
    COALESCE(SAFE_CAST(NULLIF(mercaderia_perdida, '') AS NUMERIC), 0) AS mercaderia_perdida
  FROM entregas.crudo_visitas
)
SELECT
  id_visita, nro_pedido, fecha_visita, cod_ruta, mercaderia_perdida,
  CASE chofer_sin_tilde WHEN 'nicolas' THEN 'Nicolás' WHEN 'andrea' THEN 'Andrea' WHEN 'rodrigo' THEN 'Rodrigo' END AS chofer,
  CASE
    WHEN resultado_sin_tilde = 'entregado' THEN 'Entregado'
    WHEN resultado_sin_tilde LIKE '%nadie%' THEN 'Nadie para recibir'
    WHEN resultado_sin_tilde LIKE 'dir%' THEN 'Dirección incompleta'
    WHEN resultado_sin_tilde LIKE '%equivocado%' THEN 'Producto equivocado'
    WHEN resultado_sin_tilde LIKE '%danado%' THEN 'Producto dañado'
  END AS resultado,
  CASE
    WHEN nro_pedido LIKE 'PRUEBA%' THEN 'Prueba del sistema'
    WHEN ROW_NUMBER() OVER (PARTITION BY id_visita ORDER BY nro_pedido) > 1 THEN 'Visita repetida'
  END AS motivo_descarte
FROM tipadas;

-- Una fila por visita, numerada, con lo que costó si no se pudo entregar
CREATE OR REPLACE TABLE entregas.visitas AS
SELECT
  v.id_visita, v.nro_pedido, v.fecha_visita, v.chofer, v.cod_ruta, v.resultado,
  ROW_NUMBER() OVER (PARTITION BY v.nro_pedido ORDER BY v.id_visita) AS intento,
  IF(v.resultado = 'Entregado', 0, 1) AS volvio,
  IF(v.resultado = 'Entregado', 0, c.viaje) AS costo_viaje,
  IF(v.resultado = 'Entregado', 0, c.reprogramar) AS costo_reprogramar,
  v.mercaderia_perdida,
  IF(v.resultado = 'Entregado', 0, c.viaje + c.reprogramar) + v.mercaderia_perdida AS costo_de_volver
FROM entregas.visitas_revisadas AS v
CROSS JOIN (
  SELECT
    MAX(IF(concepto = 'Viaje', CAST(importe AS NUMERIC), NULL)) AS viaje,
    MAX(IF(concepto = 'Reprogramar', CAST(importe AS NUMERIC), NULL)) AS reprogramar
  FROM entregas.crudo_costos) AS c
WHERE v.motivo_descarte IS NULL;

-- Una fila por pedido: qué dejaba, qué costó que volviera, cuántos días esperó el cliente
CREATE OR REPLACE TABLE entregas.pedidos AS
WITH base AS (
  SELECT
    TRIM(nro_pedido) AS nro_pedido,
    COALESCE(SAFE.PARSE_DATE('%Y-%m-%d', fecha_pedido), SAFE.PARSE_DATE('%d/%m/%Y', fecha_pedido)) AS fecha_pedido,
    COALESCE(SAFE.PARSE_DATE('%Y-%m-%d', fecha_prometida), SAFE.PARSE_DATE('%d/%m/%Y', fecha_prometida)) AS fecha_prometida,
    cod_ruta, rubro,
    SAFE_CAST(REPLACE(importe, ',', '.') AS NUMERIC) AS importe,
    SAFE_CAST(costo_mercaderia AS NUMERIC) AS costo_mercaderia
  FROM entregas.crudo_pedidos
),
resumen AS (
  SELECT nro_pedido, COUNT(*) AS visitas, SUM(volvio) AS veces_que_volvio, SUM(costo_de_volver) AS costo_de_volver,
         MAX(IF(resultado = 'Entregado', fecha_visita, NULL)) AS fecha_entrega
  FROM entregas.visitas
  GROUP BY nro_pedido
)
SELECT
  b.nro_pedido, b.fecha_pedido, b.fecha_prometida, r.fecha_entrega, b.cod_ruta, b.rubro, b.importe,
  b.importe - b.costo_mercaderia AS dejaba,
  r.visitas, r.veces_que_volvio, r.costo_de_volver,
  b.importe - b.costo_mercaderia - r.costo_de_volver AS dejo,
  DATE_DIFF(r.fecha_entrega, b.fecha_pedido, DAY) AS dias_de_espera,
  r.fecha_entrega <= b.fecha_prometida AS a_tiempo
FROM base AS b
JOIN resumen AS r USING (nro_pedido);
