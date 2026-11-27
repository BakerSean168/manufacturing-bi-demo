let
    Source = PostgreSQL.Database("localhost:55432", "manufacturing", [Query="select batch_id, production_date, production_line, product, shift, produced_qty, defect_qty, cost_cny from public.production"]),
    Typed = Table.TransformColumnTypes(Source, {{"batch_id", type text}, {"production_date", type date}, {"production_line", type text}, {"product", type text}, {"shift", type text}, {"produced_qty", Int64.Type}, {"defect_qty", Int64.Type}, {"cost_cny", type number}}, "en-US"),
    Month = Table.AddColumn(Typed, "month", each Date.ToText([production_date], "yyyy-MM"), type text)
in
    Month
