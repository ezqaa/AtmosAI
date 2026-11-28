-- =============================================================================
-- AtmosAI - Módulo de base de datos (PostgreSQL + PostGIS)
-- =============================================================================
-- Archivo principal: crea la base de datos `atmosai` y toda su estructura.
--
-- USO (debe ejecutarse con psql, porque usa \gexec y \connect):
--   psql -v ON_ERROR_STOP=1 -d postgres -f db/atmosai.sql
--
-- Requisitos:
--   * PostgreSQL 13+ (recomendado 16) con la extensión PostGIS disponible.
--   * Un usuario con permiso CREATEDB y capaz de ejecutar CREATE EXTENSION postgis
--     (superusuario, o que un admin ejecute `CREATE EXTENSION postgis;` antes).
--
-- Es IDEMPOTENTE: se puede volver a ejecutar sin errores (usa IF NOT EXISTS).
-- No contiene credenciales. La conexión se configura con variables de entorno
-- (ver db/README.md y db/.env.example).
--
-- Convenciones:
--   * Todas las fechas son timestamptz y se guardan en UTC.
--   * Unidades en el nombre de la columna: _c (°C), _pct (%), _hpa, _ms (m/s),
--     _mm, _m, _deg, _km.
--   * Las restricciones de valores usan CHECK (texto + CHECK en vez de ENUM)
--     para poder cambiarlas fácilmente con una migración.
-- =============================================================================

\set ON_ERROR_STOP on
\encoding UTF8

-- 1. Crear la base de datos (CREATE DATABASE no admite IF NOT EXISTS ni
--    transacciones, por eso se usa \gexec).
SELECT 'CREATE DATABASE atmosai' WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'atmosai') \gexec

\connect atmosai

SET client_min_messages = warning;

BEGIN;

-- =============================================================================
-- 2. Extensiones y esquemas
-- =============================================================================
CREATE EXTENSION IF NOT EXISTS postgis;   -- geography / geometry
CREATE EXTENSION IF NOT EXISTS pg_trgm;   -- búsqueda de ubicaciones por nombre

CREATE SCHEMA IF NOT EXISTS meta;          -- control interno (migraciones, utilidades)
CREATE SCHEMA IF NOT EXISTS geo;           -- ubicaciones
CREATE SCHEMA IF NOT EXISTS ingest;        -- fuentes de datos y corridas de ingesta
CREATE SCHEMA IF NOT EXISTS weather;       -- clima (observaciones y pronósticos)
CREATE SCHEMA IF NOT EXISTS precipitation; -- precipitación
CREATE SCHEMA IF NOT EXISTS ml;            -- modelos, métricas y predicciones
CREATE SCHEMA IF NOT EXISTS ai;            -- prompts e insights generados por IA

-- =============================================================================
-- 3. Utilidades (meta)
-- =============================================================================
CREATE TABLE IF NOT EXISTS meta.schema_migrations (
    version     text        PRIMARY KEY,
    description text        NOT NULL,
    applied_at  timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE meta.schema_migrations IS
    'Versiones de migración aplicadas. 0001 = estructura base (este archivo).';

CREATE OR REPLACE FUNCTION meta.set_updated_at()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := now();
    RETURN NEW;
END;
$$;

-- =============================================================================
-- 4. ingest: fuentes de datos y corridas de ingesta
-- =============================================================================
CREATE TABLE IF NOT EXISTS ingest.data_sources (
    id          smallint    GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code        text        NOT NULL UNIQUE CHECK (code ~ '^[a-z0-9_]+$'),
    name        text        NOT NULL,
    category    text        NOT NULL CHECK (category IN ('weather', 'precipitation', 'mixed')),
    base_url    text,
    license     text,
    attribution text,
    is_active   boolean     NOT NULL DEFAULT true,
    config      jsonb       NOT NULL DEFAULT '{}'::jsonb,
    created_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE ingest.data_sources IS
    'Catálogo de proveedores de datos (APIs, satélites, reanálisis). Sin secretos: las API keys van en variables de entorno.';

CREATE TABLE IF NOT EXISTS ingest.ingestion_runs (
    id            bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_id     smallint    NOT NULL REFERENCES ingest.data_sources (id),
    pipeline      text        NOT NULL,   -- p. ej. 'weather', 'precipitation'
    status        text        NOT NULL DEFAULT 'running'
                              CHECK (status IN ('running', 'succeeded', 'failed', 'partial')),
    started_at    timestamptz NOT NULL DEFAULT now(),
    finished_at   timestamptz,
    window_start  timestamptz,            -- rango de datos que se intentó cargar
    window_end    timestamptz,
    rows_read     bigint      NOT NULL DEFAULT 0 CHECK (rows_read >= 0),
    rows_inserted bigint      NOT NULL DEFAULT 0 CHECK (rows_inserted >= 0),
    rows_rejected bigint      NOT NULL DEFAULT 0 CHECK (rows_rejected >= 0),
    error_message text,
    params        jsonb       NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT ingestion_runs_finished_ck CHECK (finished_at IS NULL OR finished_at >= started_at),
    CONSTRAINT ingestion_runs_window_ck   CHECK (window_end IS NULL OR window_start IS NULL OR window_end >= window_start)
);
COMMENT ON TABLE ingest.ingestion_runs IS
    'Bitácora de cada ejecución de un pipeline de services/data. Las tablas de datos referencian run_id para trazabilidad.';

CREATE INDEX IF NOT EXISTS ix_ingestion_runs_source_started
    ON ingest.ingestion_runs (source_id, started_at DESC);
CREATE INDEX IF NOT EXISTS ix_ingestion_runs_running
    ON ingest.ingestion_runs (started_at) WHERE status = 'running';

-- =============================================================================
-- 5. geo: ubicaciones
-- =============================================================================
-- Una "ubicación" puede ser una ciudad, una estación, una celda de malla
-- (para precipitación satelital global) o un punto personalizado.
-- Se inserta con latitude/longitude; `geom` se calcula solo (trigger).
CREATE TABLE IF NOT EXISTS geo.locations (
    id           bigint           GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    slug         text             NOT NULL UNIQUE CHECK (slug ~ '^[a-z0-9-]+$'),
    name         text             NOT NULL,
    kind         text             NOT NULL DEFAULT 'city'
                                  CHECK (kind IN ('city', 'station', 'grid_cell', 'custom')),
    country_code char(2)          CHECK (country_code ~ '^[A-Z]{2}$'),   -- ISO 3166-1 alpha-2
    admin1       text,                                                  -- estado / departamento
    timezone     text,                                                  -- IANA, p. ej. America/Guatemala
    latitude     double precision NOT NULL CHECK (latitude  BETWEEN  -90 AND  90),
    longitude    double precision NOT NULL CHECK (longitude BETWEEN -180 AND 180),
    elevation_m  double precision,
    population   integer          CHECK (population >= 0),
    geom         geography(Point, 4326) NOT NULL,                       -- lo llena el trigger
    source_id    smallint         REFERENCES ingest.data_sources (id) ON DELETE SET NULL,
    external_id  text,                                                  -- id en la fuente de origen
    metadata     jsonb            NOT NULL DEFAULT '{}'::jsonb,
    created_at   timestamptz      NOT NULL DEFAULT now(),
    updated_at   timestamptz      NOT NULL DEFAULT now(),
    CONSTRAINT locations_external_ref_ck CHECK ((source_id IS NULL) = (external_id IS NULL))
);
COMMENT ON TABLE geo.locations IS
    'Puntos del mundo para los que AtmosAI guarda datos. Insertar con latitude/longitude; geom se sincroniza por trigger.';

CREATE OR REPLACE FUNCTION geo.sync_location_geom()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.geom := ST_SetSRID(ST_MakePoint(NEW.longitude, NEW.latitude), 4326)::geography;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_sync_geom ON geo.locations;
CREATE TRIGGER trg_sync_geom
    BEFORE INSERT OR UPDATE OF latitude, longitude ON geo.locations
    FOR EACH ROW EXECUTE FUNCTION geo.sync_location_geom();

CREATE INDEX IF NOT EXISTS ix_locations_geom         ON geo.locations USING gist (geom);
CREATE INDEX IF NOT EXISTS ix_locations_name_trgm    ON geo.locations USING gin (name gin_trgm_ops);
CREATE INDEX IF NOT EXISTS ix_locations_country      ON geo.locations (country_code);
CREATE INDEX IF NOT EXISTS ix_locations_kind         ON geo.locations (kind);
CREATE UNIQUE INDEX IF NOT EXISTS ux_locations_source_external
    ON geo.locations (source_id, external_id) WHERE source_id IS NOT NULL;

-- Ubicaciones más cercanas a un punto (útil para "clic en el mapa").
CREATE OR REPLACE FUNCTION geo.nearest_locations(
    p_lat   double precision,
    p_lon   double precision,
    p_limit integer DEFAULT 5
)
RETURNS TABLE (id bigint, name text, country_code char(2), distance_km double precision)
LANGUAGE sql
STABLE
AS $$
    SELECT l.id,
           l.name,
           l.country_code,
           ST_Distance(l.geom, ST_SetSRID(ST_MakePoint(p_lon, p_lat), 4326)::geography) / 1000.0
    FROM geo.locations AS l
    ORDER BY l.geom <-> ST_SetSRID(ST_MakePoint(p_lon, p_lat), 4326)::geography
    LIMIT p_limit;
$$;

-- =============================================================================
-- 6. weather: observaciones y pronósticos de clima
-- =============================================================================
CREATE TABLE IF NOT EXISTS weather.observations (
    id                     bigint           GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    location_id            bigint           NOT NULL REFERENCES geo.locations (id) ON DELETE CASCADE,
    source_id              smallint         NOT NULL REFERENCES ingest.data_sources (id),
    run_id                 bigint           REFERENCES ingest.ingestion_runs (id) ON DELETE SET NULL,
    observed_at            timestamptz      NOT NULL,
    temperature_c          double precision CHECK (temperature_c          BETWEEN -100 AND 70),
    apparent_temperature_c double precision CHECK (apparent_temperature_c BETWEEN -120 AND 90),
    dew_point_c            double precision CHECK (dew_point_c            BETWEEN -100 AND 50),
    humidity_pct           double precision CHECK (humidity_pct           BETWEEN 0 AND 100),
    pressure_hpa           double precision CHECK (pressure_hpa           BETWEEN 300 AND 1100),
    wind_speed_ms          double precision CHECK (wind_speed_ms          >= 0),
    wind_direction_deg     double precision CHECK (wind_direction_deg     BETWEEN 0 AND 360),
    wind_gust_ms           double precision CHECK (wind_gust_ms           >= 0),
    cloud_cover_pct        double precision CHECK (cloud_cover_pct        BETWEEN 0 AND 100),
    visibility_m           double precision CHECK (visibility_m           >= 0),
    uv_index               double precision CHECK (uv_index               >= 0),
    weather_code           smallint,        -- código WMO (0-99) si la fuente lo entrega
    created_at             timestamptz      NOT NULL DEFAULT now(),
    CONSTRAINT uq_observations_point UNIQUE (location_id, source_id, observed_at)
);
COMMENT ON TABLE weather.observations IS
    'Clima observado / estimado (pasado y presente). Clave natural: (location_id, source_id, observed_at) -> usar ON CONFLICT para upserts.';

CREATE INDEX IF NOT EXISTS ix_observations_loc_time  ON weather.observations (location_id, observed_at DESC);
CREATE INDEX IF NOT EXISTS ix_observations_time_brin ON weather.observations USING brin (observed_at);

CREATE TABLE IF NOT EXISTS weather.forecasts (
    id                           bigint           GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    location_id                  bigint           NOT NULL REFERENCES geo.locations (id) ON DELETE CASCADE,
    source_id                    smallint         NOT NULL REFERENCES ingest.data_sources (id),
    run_id                       bigint           REFERENCES ingest.ingestion_runs (id) ON DELETE SET NULL,
    issued_at                    timestamptz      NOT NULL,   -- cuándo se emitió el pronóstico
    valid_at                     timestamptz      NOT NULL,   -- para qué momento aplica
    temperature_c                double precision CHECK (temperature_c          BETWEEN -100 AND 70),
    apparent_temperature_c       double precision CHECK (apparent_temperature_c BETWEEN -120 AND 90),
    humidity_pct                 double precision CHECK (humidity_pct           BETWEEN 0 AND 100),
    pressure_hpa                 double precision CHECK (pressure_hpa           BETWEEN 300 AND 1100),
    wind_speed_ms                double precision CHECK (wind_speed_ms          >= 0),
    wind_direction_deg           double precision CHECK (wind_direction_deg     BETWEEN 0 AND 360),
    wind_gust_ms                 double precision CHECK (wind_gust_ms           >= 0),
    cloud_cover_pct              double precision CHECK (cloud_cover_pct        BETWEEN 0 AND 100),
    precipitation_mm             double precision CHECK (precipitation_mm       >= 0),
    precipitation_probability_pct double precision CHECK (precipitation_probability_pct BETWEEN 0 AND 100),
    weather_code                 smallint,
    created_at                   timestamptz      NOT NULL DEFAULT now(),
    CONSTRAINT uq_forecasts_point UNIQUE (location_id, source_id, issued_at, valid_at)
);
COMMENT ON TABLE weather.forecasts IS
    'Pronósticos de proveedores externos. NO confundir con ml.predictions (predicciones de nuestros modelos).';

CREATE INDEX IF NOT EXISTS ix_forecasts_loc_valid ON weather.forecasts (location_id, valid_at DESC);

-- Última observación por ubicación (para tarjetas / mapa).
CREATE OR REPLACE VIEW weather.latest_observations AS
SELECT DISTINCT ON (o.location_id) o.*
FROM weather.observations AS o
ORDER BY o.location_id, o.observed_at DESC, o.source_id;

-- Resumen diario (día en UTC). Refrescar con:
--   REFRESH MATERIALIZED VIEW CONCURRENTLY weather.daily_summary;
CREATE MATERIALIZED VIEW IF NOT EXISTS weather.daily_summary AS
SELECT o.location_id,
       o.source_id,
       (o.observed_at AT TIME ZONE 'UTC')::date AS day,
       MIN(o.temperature_c)   AS temp_min_c,
       MAX(o.temperature_c)   AS temp_max_c,
       AVG(o.temperature_c)   AS temp_avg_c,
       AVG(o.humidity_pct)    AS humidity_avg_pct,
       AVG(o.pressure_hpa)    AS pressure_avg_hpa,
       MAX(o.wind_speed_ms)   AS wind_max_ms,
       MAX(o.wind_gust_ms)    AS wind_gust_max_ms,
       AVG(o.cloud_cover_pct) AS cloud_cover_avg_pct,
       COUNT(*)               AS n_observations
FROM weather.observations AS o
GROUP BY o.location_id, o.source_id, (o.observed_at AT TIME ZONE 'UTC')::date;

CREATE UNIQUE INDEX IF NOT EXISTS ux_weather_daily_summary
    ON weather.daily_summary (location_id, source_id, day);

-- =============================================================================
-- 7. precipitation: mediciones de precipitación
-- =============================================================================
CREATE TABLE IF NOT EXISTS precipitation.measurements (
    id             bigint           GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    location_id    bigint           NOT NULL REFERENCES geo.locations (id) ON DELETE CASCADE,
    source_id      smallint         NOT NULL REFERENCES ingest.data_sources (id),
    run_id         bigint           REFERENCES ingest.ingestion_runs (id) ON DELETE SET NULL,
    product        text             NOT NULL CHECK (product IN ('gauge', 'satellite', 'radar', 'reanalysis')),
    period_start   timestamptz      NOT NULL,
    period_end     timestamptz      NOT NULL,
    amount_mm      double precision NOT NULL CHECK (amount_mm >= 0),   -- acumulado en el periodo
    intensity_mm_h double precision CHECK (intensity_mm_h >= 0),
    phase          text             NOT NULL DEFAULT 'unknown'
                                    CHECK (phase IN ('rain', 'snow', 'mixed', 'unknown')),
    quality        double precision CHECK (quality BETWEEN 0 AND 1),   -- confianza 0..1
    created_at     timestamptz      NOT NULL DEFAULT now(),
    CONSTRAINT measurements_period_ck CHECK (period_end > period_start),
    CONSTRAINT uq_measurements_point UNIQUE (location_id, source_id, product, period_start, period_end)
);
COMMENT ON TABLE precipitation.measurements IS
    'Precipitación acumulada por periodo [period_start, period_end). Solo datos observados/estimados; los pronósticos van en weather.forecasts o ml.predictions.';

CREATE INDEX IF NOT EXISTS ix_measurements_loc_time  ON precipitation.measurements (location_id, period_start DESC);
CREATE INDEX IF NOT EXISTS ix_measurements_time_brin ON precipitation.measurements USING brin (period_start);

-- Totales diarios (día UTC de period_start). Refrescar con:
--   REFRESH MATERIALIZED VIEW CONCURRENTLY precipitation.daily_totals;
CREATE MATERIALIZED VIEW IF NOT EXISTS precipitation.daily_totals AS
SELECT m.location_id,
       m.source_id,
       m.product,
       (m.period_start AT TIME ZONE 'UTC')::date AS day,
       SUM(m.amount_mm)        AS total_mm,
       MAX(m.intensity_mm_h)   AS max_intensity_mm_h,
       COUNT(*)                AS n_measurements
FROM precipitation.measurements AS m
GROUP BY m.location_id, m.source_id, m.product, (m.period_start AT TIME ZONE 'UTC')::date;

CREATE UNIQUE INDEX IF NOT EXISTS ux_precip_daily_totals
    ON precipitation.daily_totals (location_id, source_id, product, day);

-- =============================================================================
-- 8. ml: registro de modelos, métricas y predicciones
-- =============================================================================
CREATE TABLE IF NOT EXISTS ml.models (
    id                  bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name                text        NOT NULL,
    version             text        NOT NULL,
    task                text        NOT NULL
                                    CHECK (task IN ('temperature_forecast', 'precipitation_forecast',
                                                    'precipitation_classification', 'anomaly_detection', 'other')),
    target_variable     text        NOT NULL CHECK (target_variable ~ '^[a-z][a-z0-9_]*$'),
    framework           text,
    algorithm           text,
    status              text        NOT NULL DEFAULT 'training'
                                    CHECK (status IN ('training', 'staging', 'production', 'archived', 'failed')),
    artifact_uri        text,       -- ruta/URI del archivo del modelo (el binario NO va en la BD)
    hyperparameters     jsonb       NOT NULL DEFAULT '{}'::jsonb,
    feature_names       text[],
    training_data_start timestamptz,
    training_data_end   timestamptz,
    trained_at          timestamptz,
    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_models_name_version UNIQUE (name, version)
);
COMMENT ON TABLE ml.models IS
    'Registro de modelos (services/ml/registry). Máximo un modelo en status=production por name.';

CREATE UNIQUE INDEX IF NOT EXISTS ux_models_one_production
    ON ml.models (name) WHERE status = 'production';

CREATE TABLE IF NOT EXISTS ml.model_metrics (
    id            bigint           GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_id      bigint           NOT NULL REFERENCES ml.models (id) ON DELETE CASCADE,
    metric        text             NOT NULL,    -- rmse, mae, r2, f1, ...
    value         double precision NOT NULL,
    split         text             NOT NULL CHECK (split IN ('train', 'validation', 'test', 'backtest')),
    horizon_hours integer          CHECK (horizon_hours >= 0),
    details       jsonb            NOT NULL DEFAULT '{}'::jsonb,
    evaluated_at  timestamptz      NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_model_metrics_model ON ml.model_metrics (model_id, metric);

CREATE TABLE IF NOT EXISTS ml.predictions (
    id              bigint           GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_id        bigint           NOT NULL REFERENCES ml.models (id) ON DELETE CASCADE,
    location_id     bigint           NOT NULL REFERENCES geo.locations (id) ON DELETE CASCADE,
    target_variable text             NOT NULL CHECK (target_variable ~ '^[a-z][a-z0-9_]*$'),
    issued_at       timestamptz      NOT NULL,   -- cuándo se generó la predicción
    valid_at        timestamptz      NOT NULL,   -- para qué momento es
    value           double precision NOT NULL,
    lower_bound     double precision,
    upper_bound     double precision,
    confidence      double precision CHECK (confidence BETWEEN 0 AND 1),
    created_at      timestamptz      NOT NULL DEFAULT now(),
    CONSTRAINT predictions_valid_ck  CHECK (valid_at >= issued_at),
    CONSTRAINT predictions_bounds_ck CHECK (lower_bound IS NULL OR upper_bound IS NULL OR lower_bound <= upper_bound),
    CONSTRAINT uq_predictions_point  UNIQUE (model_id, location_id, target_variable, issued_at, valid_at)
);
COMMENT ON TABLE ml.predictions IS
    'Salidas de inferencia de nuestros modelos (services/ml/inference). target_variable usa el nombre de la columna de origen, p. ej. precipitation_mm.';

CREATE INDEX IF NOT EXISTS ix_predictions_loc_target_valid
    ON ml.predictions (location_id, target_variable, valid_at DESC);
CREATE INDEX IF NOT EXISTS ix_predictions_model_issued
    ON ml.predictions (model_id, issued_at DESC);

-- =============================================================================
-- 9. ai: prompts e insights generados por IA (Gemini)
-- =============================================================================
CREATE TABLE IF NOT EXISTS ai.prompts (
    id              bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            text        NOT NULL,
    version         integer     NOT NULL CHECK (version >= 1),
    template        text        NOT NULL,
    llm_model       text,
    response_schema jsonb,      -- JSON Schema esperado de la respuesta (services/ai/schemas)
    is_active       boolean     NOT NULL DEFAULT false,
    notes           text,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_prompts_name_version UNIQUE (name, version)
);
COMMENT ON TABLE ai.prompts IS
    'Plantillas de prompt versionadas. Máximo una versión activa por name.';

CREATE UNIQUE INDEX IF NOT EXISTS ux_prompts_one_active
    ON ai.prompts (name) WHERE is_active;

CREATE TABLE IF NOT EXISTS ai.insights (
    id            bigint      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    location_id   bigint      REFERENCES geo.locations (id) ON DELETE CASCADE,  -- NULL = insight global
    kind          text        NOT NULL
                              CHECK (kind IN ('weather_summary', 'precipitation_summary', 'alert',
                                              'recommendation', 'explanation', 'other')),
    severity      text        CHECK (severity IN ('info', 'watch', 'warning', 'severe')),
    language      text        NOT NULL DEFAULT 'es' CHECK (language ~ '^[a-z]{2}(-[A-Z]{2})?$'),
    title         text,
    content       text        NOT NULL,
    structured    jsonb,      -- salida estructurada (si el prompt tiene response_schema)
    prompt_id     bigint      REFERENCES ai.prompts (id) ON DELETE SET NULL,
    llm_model     text,
    input_context jsonb,      -- datos que se enviaron al modelo (auditoría)
    input_hash    text,       -- hash del contexto: permite reutilizar (cachear) respuestas
    tokens_input  integer     CHECK (tokens_input  >= 0),
    tokens_output integer     CHECK (tokens_output >= 0),
    latency_ms    integer     CHECK (latency_ms    >= 0),
    valid_from    timestamptz NOT NULL DEFAULT now(),
    expires_at    timestamptz,
    created_at    timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT insights_validity_ck CHECK (expires_at IS NULL OR expires_at > valid_from)
);
COMMENT ON TABLE ai.insights IS
    'Textos/alertas generados por IA y su trazabilidad. Sirve también como caché vía input_hash.';

CREATE INDEX IF NOT EXISTS ix_insights_loc_kind_created
    ON ai.insights (location_id, kind, created_at DESC);
CREATE INDEX IF NOT EXISTS ix_insights_cache
    ON ai.insights (kind, language, input_hash) WHERE input_hash IS NOT NULL;

-- =============================================================================
-- 10. Triggers de updated_at
-- =============================================================================
DROP TRIGGER IF EXISTS trg_set_updated_at ON ingest.data_sources;
CREATE TRIGGER trg_set_updated_at BEFORE UPDATE ON ingest.data_sources
    FOR EACH ROW EXECUTE FUNCTION meta.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at ON geo.locations;
CREATE TRIGGER trg_set_updated_at BEFORE UPDATE ON geo.locations
    FOR EACH ROW EXECUTE FUNCTION meta.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at ON ml.models;
CREATE TRIGGER trg_set_updated_at BEFORE UPDATE ON ml.models
    FOR EACH ROW EXECUTE FUNCTION meta.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at ON ai.prompts;
CREATE TRIGGER trg_set_updated_at BEFORE UPDATE ON ai.prompts
    FOR EACH ROW EXECUTE FUNCTION meta.set_updated_at();

-- =============================================================================
-- 11. Datos iniciales (referencia mínima, idempotente)
-- =============================================================================
-- Ajustar según las fuentes que realmente use el equipo de datos.
INSERT INTO ingest.data_sources (code, name, category, base_url, attribution) VALUES
    ('open_meteo',      'Open-Meteo',                  'mixed',         'https://open-meteo.com',
        'Weather data by Open-Meteo.com'),
    ('nasa_gpm_imerg',  'NASA GPM IMERG',              'precipitation', 'https://gpm.nasa.gov/data/imerg',
        'NASA Global Precipitation Measurement (GPM) IMERG'),
    ('copernicus_era5', 'Copernicus ERA5 (reanálisis)', 'mixed',        'https://cds.climate.copernicus.eu',
        'Copernicus Climate Change Service (C3S)')
ON CONFLICT (code) DO NOTHING;

INSERT INTO meta.schema_migrations (version, description)
VALUES ('0001', 'baseline: estructura inicial de AtmosAI')
ON CONFLICT (version) DO NOTHING;

COMMIT;

\echo 'AtmosAI: base de datos lista (esquemas: meta, geo, ingest, weather, precipitation, ml, ai).'
