-- =============================================================================
-- Semilla 001: ubicaciones base (ciudades del mundo)
-- Idempotente. Ejecutar DESPUÉS de db/atmosai.sql:
--   psql -v ON_ERROR_STOP=1 -d atmosai -f db/seeds/001_locations.sql
-- Solo se indica latitude/longitude; `geom` se calcula por trigger.
-- Incluye Cherrapunji y Quibdó (de los lugares más lluviosos del mundo)
-- para que las pruebas de precipitación tengan contraste.
-- =============================================================================
BEGIN;

INSERT INTO geo.locations (slug, name, country_code, timezone, latitude, longitude) VALUES
    -- Guatemala y Centroamérica
    ('gt-guatemala-city',   'Ciudad de Guatemala', 'GT', 'America/Guatemala',  14.6349,  -90.5069),
    ('gt-antigua',          'Antigua Guatemala',   'GT', 'America/Guatemala',  14.5586,  -90.7295),
    ('gt-quetzaltenango',   'Quetzaltenango',      'GT', 'America/Guatemala',  14.8347,  -91.5181),
    ('gt-puerto-barrios',   'Puerto Barrios',      'GT', 'America/Guatemala',  15.7278,  -88.5944),
    ('gt-flores',           'Flores',              'GT', 'America/Guatemala',  16.9333,  -89.8833),
    ('mx-mexico-city',      'Ciudad de México',    'MX', 'America/Mexico_City',19.4326,  -99.1332),
    ('cr-san-jose',         'San José',            'CR', 'America/Costa_Rica',  9.9281,  -84.0907),
    ('pa-panama-city',      'Ciudad de Panamá',    'PA', 'America/Panama',      8.9824,  -79.5199),
    -- Sudamérica
    ('co-bogota',           'Bogotá',              'CO', 'America/Bogota',      4.7110,  -74.0721),
    ('co-quibdo',           'Quibdó',              'CO', 'America/Bogota',      5.6947,  -76.6583),
    ('ec-quito',            'Quito',               'EC', 'America/Guayaquil',  -0.1807,  -78.4678),
    ('pe-lima',             'Lima',                'PE', 'America/Lima',      -12.0464,  -77.0428),
    ('cl-santiago',         'Santiago',            'CL', 'America/Santiago',  -33.4489,  -70.6693),
    ('ar-buenos-aires',     'Buenos Aires',        'AR', 'America/Argentina/Buenos_Aires', -34.6037, -58.3816),
    ('br-sao-paulo',        'São Paulo',           'BR', 'America/Sao_Paulo', -23.5505,  -46.6333),
    -- Norteamérica
    ('us-new-york',         'Nueva York',          'US', 'America/New_York',   40.7128,  -74.0060),
    ('us-miami',            'Miami',               'US', 'America/New_York',   25.7617,  -80.1918),
    ('us-los-angeles',      'Los Ángeles',         'US', 'America/Los_Angeles',34.0522, -118.2437),
    ('ca-toronto',          'Toronto',             'CA', 'America/Toronto',    43.6532,  -79.3832),
    -- Europa
    ('gb-london',           'Londres',             'GB', 'Europe/London',      51.5074,   -0.1278),
    ('es-madrid',           'Madrid',              'ES', 'Europe/Madrid',      40.4168,   -3.7038),
    ('fr-paris',            'París',               'FR', 'Europe/Paris',       48.8566,    2.3522),
    ('de-berlin',           'Berlín',              'DE', 'Europe/Berlin',      52.5200,   13.4050),
    -- África
    ('eg-cairo',            'El Cairo',            'EG', 'Africa/Cairo',       30.0444,   31.2357),
    ('ng-lagos',            'Lagos',               'NG', 'Africa/Lagos',        6.5244,    3.3792),
    ('ke-nairobi',          'Nairobi',             'KE', 'Africa/Nairobi',     -1.2921,   36.8219),
    -- Asia y Oceanía
    ('in-mumbai',           'Bombay (Mumbai)',     'IN', 'Asia/Kolkata',       19.0760,   72.8777),
    ('in-cherrapunji',      'Cherrapunji',         'IN', 'Asia/Kolkata',       25.2700,   91.7300),
    ('jp-tokyo',            'Tokio',               'JP', 'Asia/Tokyo',         35.6762,  139.6503),
    ('sg-singapore',        'Singapur',            'SG', 'Asia/Singapore',      1.3521,  103.8198),
    ('au-sydney',           'Sídney',              'AU', 'Australia/Sydney',  -33.8688,  151.2093)
ON CONFLICT (slug) DO NOTHING;

COMMIT;
