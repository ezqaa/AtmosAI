-- =============================================================================
-- Semilla 002: DATOS SINTÉTICOS DE PRUEBA  (solo desarrollo / demo)
-- NO son mediciones reales. Sirven para que API y frontend tengan algo que
-- consultar antes de que el pipeline de ingesta esté listo.
--
-- Requiere: atmosai.sql + 001_locations.sql
--   psql -v ON_ERROR_STOP=1 -d atmosai -f db/seeds/002_sample_data.sql
--
-- Es re-ejecutable: borra y regenera solo lo que ella misma creó
-- (fuente 'atmosai_synthetic', modelo demo e insight demo) con los
-- últimos 7 días relativos a "ahora".
-- =============================================================================
BEGIN;

-- Fuente sintética ------------------------------------------------------------
INSERT INTO ingest.data_sources (code, name, category, attribution)
VALUES ('atmosai_synthetic', 'Datos sintéticos AtmosAI (solo desarrollo)', 'mixed',
        'Generado localmente; no son mediciones reales')
ON CONFLICT (code) DO NOTHING;

DELETE FROM weather.observations
 WHERE source_id = (SELECT id FROM ingest.data_sources WHERE code = 'atmosai_synthetic');
DELETE FROM precipitation.measurements
 WHERE source_id = (SELECT id FROM ingest.data_sources WHERE code = 'atmosai_synthetic');

-- Clima: 1 observación por hora, últimos 7 días, todas las ubicaciones ---------
WITH base AS (
    SELECT l.id                              AS location_id,
           s.id                              AS source_id,
           t.ts                              AS ts,
           l.id::double precision            AS loc,
           extract(epoch FROM t.ts)::double precision AS ep,
           27 - 0.35 * abs(l.latitude)
              + 5 * sin(2 * pi() * (extract(hour FROM t.ts) + l.longitude / 15.0 - 9) / 24.0) AS temp
    FROM geo.locations AS l
    CROSS JOIN (SELECT id FROM ingest.data_sources WHERE code = 'atmosai_synthetic') AS s
    CROSS JOIN generate_series(date_trunc('hour', now()) - interval '7 days',
                               date_trunc('hour', now()),
                               interval '1 hour') AS t(ts)
)
INSERT INTO weather.observations
    (location_id, source_id, observed_at, temperature_c, humidity_pct, pressure_hpa,
     wind_speed_ms, wind_direction_deg, cloud_cover_pct)
SELECT location_id,
       source_id,
       ts,
       round(temp::numeric, 1),
       round(LEAST(98, GREATEST(25, 80 - 2.0 * (temp - 20) + 10 * sin(ep / 43200.0 + loc)))::numeric, 1),
       round((1012 + 4 * sin(ep / 61000.0 + loc))::numeric, 1),
       round((2.5 + 2 * abs(sin(ep / 21600.0 + loc)))::numeric, 1),
       round(mod((ep / 3600.0 * 7 + loc * 40)::numeric, 360.0), 0),
       round(LEAST(100, GREATEST(0, 50 + 45 * sin(ep / 50000.0 + loc * 2)))::numeric, 0)
FROM base;

-- Precipitación: acumulado horario, últimos 7 días ------------------------------
WITH base AS (
    SELECT l.id                              AS location_id,
           s.id                              AS source_id,
           t.ts                              AS ts,
           l.id::double precision            AS loc,
           extract(epoch FROM t.ts)::double precision AS ep
    FROM geo.locations AS l
    CROSS JOIN (SELECT id FROM ingest.data_sources WHERE code = 'atmosai_synthetic') AS s
    CROSS JOIN generate_series(date_trunc('hour', now()) - interval '7 days',
                               date_trunc('hour', now()),
                               interval '1 hour') AS t(ts)
), rain AS (
    SELECT location_id, source_id, ts,
           GREATEST(0, sin(ep / 61200.0 + loc * 1.7) + 0.5 * sin(ep / 9000.0 + loc) - 0.9) * 6 AS mm
    FROM base
)
INSERT INTO precipitation.measurements
    (location_id, source_id, product, period_start, period_end, amount_mm, intensity_mm_h, phase)
SELECT location_id,
       source_id,
       'gauge',
       ts,
       ts + interval '1 hour',
       round(mm::numeric, 2),
       round(mm::numeric, 2),
       'rain'
FROM rain;

-- Modelo ML demo + predicciones (Ciudad de Guatemala, próximas 6 h) -------------
INSERT INTO ml.models (name, version, task, target_variable, framework, algorithm, status)
VALUES ('precip_baseline', '0.0.1-demo', 'precipitation_forecast', 'precipitation_mm',
        'none', 'demo (valores inventados)', 'staging')
ON CONFLICT (name, version) DO NOTHING;

DELETE FROM ml.predictions
 WHERE model_id = (SELECT id FROM ml.models WHERE name = 'precip_baseline' AND version = '0.0.1-demo');

INSERT INTO ml.predictions
    (model_id, location_id, target_variable, issued_at, valid_at, value, lower_bound, upper_bound, confidence)
SELECT m.id,
       l.id,
       'precipitation_mm',
       date_trunc('hour', now()),
       date_trunc('hour', now()) + make_interval(hours => h),
       round((0.3 * h)::numeric, 2),
       0,
       round((0.3 * h + 1)::numeric, 2),
       0.6
FROM ml.models AS m
CROSS JOIN geo.locations AS l
CROSS JOIN generate_series(1, 6) AS h
WHERE m.name = 'precip_baseline' AND m.version = '0.0.1-demo'
  AND l.slug = 'gt-guatemala-city';

-- Prompt + insight de IA demo ---------------------------------------------------
INSERT INTO ai.prompts (name, version, template, is_active, notes)
VALUES ('weather_summary', 1,
        'Resume en español, en 2 frases, el clima de {{location}} con estos datos: {{context}}',
        true, 'Plantilla de ejemplo; reemplazar por la real en services/ai/prompts')
ON CONFLICT (name, version) DO NOTHING;

DELETE FROM ai.insights WHERE llm_model = 'demo-seed';

INSERT INTO ai.insights (location_id, kind, language, title, content, prompt_id, llm_model, expires_at)
SELECT l.id,
       'weather_summary',
       'es',
       'Resumen de ejemplo',
       'Texto de ejemplo (no generado por IA). Aquí irá el resumen del clima de la ubicación.',
       p.id,
       'demo-seed',
       now() + interval '1 day'
FROM geo.locations AS l
CROSS JOIN ai.prompts AS p
WHERE l.slug = 'gt-guatemala-city'
  AND p.name = 'weather_summary' AND p.version = 1;

-- Refrescar vistas materializadas con los datos nuevos -------------------------
REFRESH MATERIALIZED VIEW weather.daily_summary;
REFRESH MATERIALIZED VIEW precipitation.daily_totals;

COMMIT;
