SELECT COUNT(*) AS batch_count,
       SUM(produced_qty) AS total_output,
       SUM(defect_qty) AS defective_units,
       ROUND(100.0*(SUM(produced_qty)-SUM(defect_qty))/NULLIF(SUM(produced_qty),0), 2) AS yield_percent,
       SUM(cost_cny) AS total_cost,
       ROUND(SUM(cost_cny)/NULLIF(SUM(produced_qty),0),2) AS cost_per_unit
FROM public.production;
SELECT production_date, SUM(produced_qty) AS output,
       ROUND(100.0*SUM(defect_qty)/NULLIF(SUM(produced_qty),0),2) AS defect_percent
FROM public.production
GROUP BY production_date ORDER BY production_date;
SELECT production_line, product,
       SUM(produced_qty) AS output,
       ROUND(100.0*SUM(defect_qty)/NULLIF(SUM(produced_qty),0),2) AS defect_percent,
       SUM(cost_cny) AS cost
FROM public.production GROUP BY production_line, product
ORDER BY defect_percent DESC;
SELECT DATE_TRUNC('week',production_date)::date AS week_start, production_line,
       ROUND(100.0*SUM(defect_qty)/NULLIF(SUM(produced_qty),0),2) AS defect_percent
FROM public.production GROUP BY 1,2
HAVING 100.0*SUM(defect_qty)/NULLIF(SUM(produced_qty),0) > 4
ORDER BY 1,2;
