# AtmosAI · Módulo de base de datos

PostgreSQL + PostGIS. Esta carpeta es **independiente**: contiene solo la estructura y los datos
iniciales. Backend, ingesta, ML e IA solo necesitan conectarse por el puerto **5432**.

```
db/
├── atmosai.sql                    # Estructura completa (crea la BD `atmosai`)
├── migrations/                    # Cambios futuros de estructura (0002, 0003, ...)
│   └── 0000_plantilla.sql.example
├── seeds/
│   ├── 001_locations.sql          # 30 ciudades del mundo
│   └── 002_sample_data.sql        # Datos SINTÉTICOS para desarrollo
├── manage.sh                      # Atajo: install | seed | migrate | status
├── .env.example                   # Variables de conexión (sin credenciales reales)
└── README.md
```

> Las carpetas se llaman `migrations/` y `seeds/` (como ya estaban en el repo).

---

## 1. Parámetros de conexión

| Parámetro | Valor | Variable de entorno |
|---|---|---|
| Motor | PostgreSQL 13+ (recomendado 16) con PostGIS | — |
| Host | `localhost` (configurable) | `POSTGRES_HOST` |
| Puerto | `5432` | `POSTGRES_PORT` |
| Base de datos | `atmosai` | `POSTGRES_DB` |
| Usuario | definido por cada quien | `POSTGRES_USER` |
| Contraseña | definida por cada quien | `POSTGRES_PASSWORD` |

Copia `db/.env.example` a `.env` (ya está ignorado por git) y ajusta usuario y contraseña.
**Nunca subas credenciales al repositorio.**

---

## 2. Instalación

### Paso 0 · Tener PostgreSQL con PostGIS en el puerto 5432

La forma más rápida es Docker (la imagen ya trae PostGIS):

```bash
docker run -d --name atmosai-db -p 5432:5432 \
  -e POSTGRES_USER="$POSTGRES_USER" \
  -e POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
  -v atmosai_pgdata:/var/lib/postgresql/data \
  postgis/postgis:16-3.4
```

Si instalas PostgreSQL de forma nativa, instala también PostGIS (en Windows: *Application Stack Builder → Spatial Extensions → PostGIS*).

### Paso 1 · Crear la estructura

`atmosai.sql` usa comandos de `psql` (`\gexec`, `\connect`), así que **debe ejecutarse con `psql`**
y conectándose a la base `postgres` (la base `atmosai` aún no existe):

**Linux / macOS / Git Bash**
```bash
export PGHOST=localhost PGPORT=5432 PGUSER="$POSTGRES_USER" PGPASSWORD="$POSTGRES_PASSWORD"
psql -v ON_ERROR_STOP=1 -d postgres -f db/atmosai.sql
```

**Windows PowerShell**
```powershell
$env:PGHOST="localhost"; $env:PGPORT="5432"
$env:PGUSER=$env:POSTGRES_USER; $env:PGPASSWORD=$env:POSTGRES_PASSWORD
psql -v ON_ERROR_STOP=1 -d postgres -f db\atmosai.sql
```

**Atajo con el script** (Linux / macOS / Git Bash):
```bash
./db/manage.sh install
```

El script es **idempotente**: puedes ejecutarlo de nuevo sin errores ni pérdida de datos.

### Paso 2 · (Opcional) Cargar datos de prueba

```bash
./db/manage.sh seed
# o manualmente:
psql -v ON_ERROR_STOP=1 -d atmosai -f db/seeds/001_locations.sql
psql -v ON_ERROR_STOP=1 -d atmosai -f db/seeds/002_sample_data.sql
```

`002_sample_data.sql` genera 7 días de clima y precipitación **sintéticos** (fuente `atmosai_synthetic`)
más un modelo, predicciones e insight de ejemplo. Se puede re-ejecutar para "refrescar" las fechas.
No usar en producción.

### Si algo falla

| Error | Causa / solución |
|---|---|
| `could not open extension control file ... postgis.control` | PostGIS no está instalado. Usa la imagen `postgis/postgis` o instala PostGIS. |
| `permission denied to create extension "postgis"` | Pide a un superusuario ejecutar `CREATE EXTENSION postgis;` en la BD `atmosai`, o usa un usuario superusuario en local. |
| `permission denied to create database` | El usuario necesita el permiso `CREATEDB`. |
| `syntax error at or near "\"` | Estás ejecutando el archivo con otro cliente. Usa `psql`. |
| `connection refused` | PostgreSQL no está corriendo o no escucha en el puerto 5432. |

---

## 3. Cómo conectar cada módulo

Todos leen las mismas variables de entorno.

**Backend (FastAPI + SQLAlchemy)**
```python
import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create(
    "postgresql+psycopg",            # o "postgresql+psycopg2"
    username=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    database=os.getenv("POSTGRES_DB", "atmosai"),
)
engine = create_engine(url, pool_pre_ping=True)
```
(`URL.create` escapa solo los caracteres especiales de la contraseña.)

**Ingesta / ML (psycopg directo)**
```python
import os, psycopg

conn = psycopg.connect(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=os.getenv("POSTGRES_PORT", "5432"),
    dbname=os.getenv("POSTGRES_DB", "atmosai"),
    user=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
)
```

**psql / DBeaver / pgAdmin**: host `localhost`, puerto `5432`, base `atmosai`.

**Importante para todos:** las tablas viven en esquemas (`weather.observations`, no `observations`).
En SQLAlchemy usa `__table_args__ = {"schema": "weather"}`.

---

## 4. Modelo de datos

Un esquema por dominio, alineado con la estructura del repo:

| Esquema | Dominio del repo | Tablas / objetos |
|---|---|---|
| `geo` | `apps/api/.../geo` | `locations`, función `nearest_locations(lat, lon, n)` |
| `ingest` | `services/data` | `data_sources`, `ingestion_runs` |
| `weather` | `.../weather` | `observations`, `forecasts`, vista `latest_observations`, mat. view `daily_summary` |
| `precipitation` | `.../precipitation` | `measurements`, mat. view `daily_totals` |
| `ml` | `services/ml` | `models`, `model_metrics`, `predictions` |
| `ai` | `services/ai` | `prompts`, `insights` |
| `meta` | — | `schema_migrations`, función `set_updated_at()` |

```mermaid
erDiagram
    DATA_SOURCES ||--o{ INGESTION_RUNS : registra
    DATA_SOURCES ||--o{ OBSERVATIONS : provee
    DATA_SOURCES ||--o{ FORECASTS : provee
    DATA_SOURCES ||--o{ MEASUREMENTS : provee
    INGESTION_RUNS ||--o{ OBSERVATIONS : carga
    INGESTION_RUNS ||--o{ FORECASTS : carga
    INGESTION_RUNS ||--o{ MEASUREMENTS : carga
    LOCATIONS ||--o{ OBSERVATIONS : tiene
    LOCATIONS ||--o{ FORECASTS : tiene
    LOCATIONS ||--o{ MEASUREMENTS : tiene
    LOCATIONS ||--o{ PREDICTIONS : tiene
    LOCATIONS ||--o{ INSIGHTS : tiene
    MODELS ||--o{ PREDICTIONS : genera
    MODELS ||--o{ MODEL_METRICS : evalua
    PROMPTS ||--o{ INSIGHTS : produce
```

### Tres tablas de "clima futuro" que NO hay que confundir

| Tabla | Qué es |
|---|---|
| `weather.observations` / `precipitation.measurements` | Datos reales o estimados (pasado y presente) |
| `weather.forecasts` | Pronóstico de un proveedor externo |
| `ml.predictions` | Predicción de **nuestros** modelos |

### Convenciones

- **Fechas:** `timestamptz`, siempre en UTC. Los resúmenes diarios usan el día UTC.
- **Unidades en el nombre:** `temperature_c`, `humidity_pct`, `pressure_hpa`, `wind_speed_ms`, `amount_mm`…
- **Ubicaciones:** inserta con `latitude` y `longitude`; la columna `geom` (PostGIS) se calcula sola.
- **Valores controlados:** son `text` + `CHECK` (no ENUM) para poder cambiarlos con una migración.
- **Datos faltantes:** usa `NULL`, no `0`.
- **Binarios de modelos:** no se guardan en la BD; `ml.models.artifact_uri` apunta a la ruta del archivo.

### Para el equipo de datos (upserts)

Cada tabla de datos tiene una clave natural única, úsala con `ON CONFLICT` para que la ingesta sea re-ejecutable:

```sql
INSERT INTO weather.observations (location_id, source_id, run_id, observed_at, temperature_c, humidity_pct)
VALUES (%s, %s, %s, %s, %s, %s)
ON CONFLICT (location_id, source_id, observed_at)
DO UPDATE SET temperature_c = EXCLUDED.temperature_c,
              humidity_pct  = EXCLUDED.humidity_pct;
```

| Tabla | Clave natural |
|---|---|
| `weather.observations` | `(location_id, source_id, observed_at)` |
| `weather.forecasts` | `(location_id, source_id, issued_at, valid_at)` |
| `precipitation.measurements` | `(location_id, source_id, product, period_start, period_end)` |
| `ml.predictions` | `(model_id, location_id, target_variable, issued_at, valid_at)` |

Flujo sugerido por pipeline: `INSERT INTO ingest.ingestion_runs ... RETURNING id` → cargar datos con ese `run_id`
→ `UPDATE ingest.ingestion_runs SET status='succeeded', finished_at=now(), rows_inserted=...`.
Después de cargas grandes: `REFRESH MATERIALIZED VIEW CONCURRENTLY weather.daily_summary;` (y `precipitation.daily_totals`).

### Para el backend (consultas útiles)

```sql
-- Ubicaciones por nombre (tolera errores de escritura)
SELECT id, name, country_code FROM geo.locations
WHERE name ILIKE '%guate%' ORDER BY similarity(name, 'guate') DESC LIMIT 10;

-- Las 5 ubicaciones más cercanas a un clic en el mapa (lat 14.63, lon -90.51)
SELECT * FROM geo.nearest_locations(14.63, -90.51, 5);

-- Último clima de cada ubicación
SELECT * FROM weather.latest_observations;

-- Lluvia diaria de los últimos 7 días
SELECT day, total_mm FROM precipitation.daily_totals
WHERE location_id = 1 AND day >= current_date - 7 ORDER BY day;

-- Predicciones vigentes del modelo en producción
SELECT p.valid_at, p.value, p.lower_bound, p.upper_bound
FROM ml.predictions p JOIN ml.models m ON m.id = p.model_id
WHERE m.status = 'production' AND p.location_id = 1 AND p.target_variable = 'precipitation_mm'
  AND p.valid_at >= now() ORDER BY p.valid_at;
```

---

## 5. Migraciones

`atmosai.sql` es la **versión 0001** (estructura base). Todo cambio posterior se hace como migración:

1. Copia `migrations/0000_plantilla.sql.example` a `migrations/0002_lo_que_cambia.sql`.
2. Escribe el SQL **sin** `BEGIN/COMMIT`.
3. Aplica con `./db/manage.sh migrate` (o manualmente con `psql --single-transaction`).
4. Abre un PR; **no edites migraciones ya aplicadas**.

Consulta el estado con `./db/manage.sh status`.

---

## 6. Seguridad

- Sin credenciales en el repo: `.env` está en `.gitignore`; solo se versiona `.env.example`.
- Las API keys de proveedores (`ingest.data_sources.config`) **no** se guardan en la BD: usa variables de entorno.
- Para producción: crear roles con mínimo privilegio (p. ej. la API solo lectura/escritura en lo suyo, el pipeline de ingesta solo escritura en `weather`/`precipitation`/`ingest`) y no usar el superusuario `postgres`.

## 7. Fuera del alcance de este módulo (por ahora)

- **Usuarios, autenticación y ubicaciones favoritas:** el README del repo no los menciona. Si el backend los necesita, se agrega con una migración (`app.users`, `app.saved_locations`).
- **Particionado de tablas** por mes: hoy basta con los índices (BTREE + BRIN). Si la ingesta global crece a decenas de millones de filas, conviene particionar `weather.observations` y `precipitation.measurements`.
- **Roles y permisos** (ver sección 6).
