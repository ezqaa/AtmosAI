# AtmosAI

Análisis meteorológico y de precipitación a escala mundial.

## Estructura

| Carpeta | Qué contiene | Quién la trabaja |
|---|---|---|
| `apps/api` | Backend FastAPI | Backend |
| `apps/web` | Frontend React + TypeScript | Frontend |
| `services/data` | Ingesta de meteorología y precipitación | Datos |
| `services/ml` | Entrenamiento e inferencia | ML |
| `services/ai` | Integración con Gemini | ML / IA |
| `packages/contracts` | Contratos compartidos entre API y frontend | Backend y frontend |
| `db` | Migraciones y datos iniciales de PostgreSQL + PostGIS | Backend y datos |
| `infra` | Entorno local y CI | Compartido |
| `docs` | Arquitectura y dominios | Compartido |
| `scripts` | Tareas repetibles de desarrollo | Compartido |

## Qué hace

AtmosAI muestra el clima de un punto del mapa, la lluvia reciente, alertas de lluvia fuerte, calor, viento, tormenta y sismos cercanos, y un chat que explica qué precaución tomar. El chat usa Gemini. El clima y la lluvia salen de Open-Meteo. Los sismos salen del USGS. Los lugares guardados usan PostgreSQL con PostGIS. El inicio de sesión del sitio usa Firebase.

La lluvia histórica de varios años y el entrenamiento de modelos propios no están incluidos. Las carpetas `services/data` y `services/ml` reservan ese trabajo. La rama `feat/db-setup` tiene un esquema SQL aparte y no forma parte de la aplicación que corre en `main`.

## Cómo ejecutarlo

Requisitos: Python 3.11 o superior, Node.js, PostgreSQL con PostGIS, y una clave de Gemini creada en https://aistudio.google.com/apikey. Open-Meteo y USGS no piden clave.

Backend, desde `apps/api`:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install google-genai
copy .env.example .env
```

En `.env`, pon la URL de tu base local. No subas ese archivo.

```text
DATABASE_URL=postgresql://postgres:your-password@localhost:5432/atmosai
```

Crea la base `atmosai`, ejecuta `db/migrations/001_enable_postgis.sql` y `db/migrations/002_create_places.sql`, y arranca la API desde `apps/api` con la clave solo en esa sesión de terminal:

```bash
# Windows Git Bash
export GEMINI_API_KEY="your-key"
uvicorn app.main:app --reload
```

Comprueba `http://127.0.0.1:8000/health` y la documentación en `http://127.0.0.1:8000/docs`.

Frontend, desde `apps/web`:

```bash
npm install
```

Crea `apps/web/.env` (tampoco se sube) con la API local y la configuración web de Firebase:

```text
VITE_API_URL=http://127.0.0.1:8000
VITE_FIREBASE_API_KEY=
VITE_FIREBASE_AUTH_DOMAIN=
VITE_FIREBASE_PROJECT_ID=
VITE_FIREBASE_APP_ID=
```

```bash
npm run dev
```

Abre `http://localhost:5173`. Si el resumen no responde, las tarjetas usan datos de ejemplo. El chat no tiene ese respaldo: necesita la API y `GEMINI_API_KEY`.

## Cómo empezar a colaborar

1. Clonar el repositorio.
2. Trabajar en la carpeta que te corresponde.
3. Publicar los cambios en una rama propia y abrir un pull request hacia `main`.
