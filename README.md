# AtmosAI

Análisis meteorológico y de precipitación a escala mundial.

## Estructura

| Carpeta | Qué contiene | Quién la trabaja |
|---|---|---|
| `apps/api` | Backend FastAPI | Backend |
| `apps/web` | Frontend React + TypeScript | Frontend |
| `apps/extension` | Extensión del navegador: aviso ambiental sobre la página que estás investigando | Frontend |
| `services/data` | Ingesta de meteorología y precipitación | Datos |
| `services/ml` | Entrenamiento e inferencia | ML |
| `services/ai` | Integración con Gemini | ML / IA |
| `packages/contracts` | Contratos compartidos entre API, web y extensión | Backend, frontend y extensión |
| `db` | Migraciones y datos iniciales de PostgreSQL + PostGIS | Backend y datos |
| `infra` | Entorno local y CI | Compartido |
| `docs` | Arquitectura y dominios | Compartido |
| `scripts` | Tareas repetibles de desarrollo | Compartido |

## Cómo empezar

1. Clonar el repositorio.
2. Trabajar en la carpeta que te corresponde.
3. Publicar los cambios en una rama propia y abrir un pull request hacia `main`.
