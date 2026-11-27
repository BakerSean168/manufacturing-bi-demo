BEGIN;
CREATE TABLE IF NOT EXISTS public.production (
    batch_id text PRIMARY KEY,
    production_date date NOT NULL,
    production_line text NOT NULL CHECK (production_line IN ('Line A','Line B','Line C')),
    product text NOT NULL CHECK (product IN ('Polymer A','Polymer B','Composite C')),
    shift text NOT NULL CHECK (shift IN ('Day','Night')),
    produced_qty integer NOT NULL CHECK (produced_qty > 0),
    defect_qty integer NOT NULL CHECK (defect_qty BETWEEN 0 AND produced_qty),
    cost_cny numeric(14,2) NOT NULL CHECK (cost_cny >= 0)
);
COPY public.production (batch_id, production_date, production_line, product, shift, produced_qty, defect_qty, cost_cny)
FROM '/import/production.csv' WITH (FORMAT csv, HEADER true);
CREATE INDEX IF NOT EXISTS ix_production_date ON public.production(production_date);
CREATE INDEX IF NOT EXISTS ix_production_line_product ON public.production(production_line, product);
CREATE OR REPLACE VIEW public.daily_production AS
SELECT production_date, production_line, product,
       SUM(produced_qty) AS total_output,
       SUM(defect_qty) AS defective_units,
       (SUM(produced_qty)-SUM(defect_qty))::numeric / NULLIF(SUM(produced_qty),0) AS yield_rate,
       SUM(cost_cny) AS total_cost
FROM public.production
GROUP BY production_date, production_line, product;
COMMIT;
