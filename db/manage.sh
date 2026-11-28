#!/usr/bin/env bash
# Utilidad para el módulo de base de datos de AtmosAI.
# Requiere el cliente `psql` y estas variables de entorno (ver db/.env.example):
#   POSTGRES_USER, POSTGRES_PASSWORD  (obligatorias)
#   POSTGRES_HOST (def. localhost), POSTGRES_PORT (def. 5432)
#
# Uso:
#   ./db/manage.sh install     # crea la BD `atmosai` y toda la estructura
#   ./db/manage.sh seed        # carga db/seeds/*.sql (datos de prueba)
#   ./db/manage.sh migrate     # aplica migraciones pendientes de db/migrations/
#   ./db/manage.sh status      # lista migraciones aplicadas
set -euo pipefail

DB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DB_NAME="atmosai"

: "${POSTGRES_USER:?Define POSTGRES_USER (ver db/.env.example)}"
: "${POSTGRES_PASSWORD:?Define POSTGRES_PASSWORD (ver db/.env.example)}"

export PGHOST="${POSTGRES_HOST:-localhost}"
export PGPORT="${POSTGRES_PORT:-5432}"
export PGUSER="$POSTGRES_USER"
export PGPASSWORD="$POSTGRES_PASSWORD"

cmd_install() {
  # Se conecta a la BD de mantenimiento `postgres` porque atmosai aún puede no existir.
  psql -v ON_ERROR_STOP=1 -d postgres -f "$DB_DIR/atmosai.sql"
}

cmd_seed() {
  shopt -s nullglob
  local f
  for f in "$DB_DIR"/seeds/*.sql; do
    echo "Cargando semilla: $(basename "$f")"
    psql -v ON_ERROR_STOP=1 -d "$DB_NAME" -f "$f"
  done
}

cmd_migrate() {
  shopt -s nullglob
  local f name version desc applied
  for f in "$DB_DIR"/migrations/[0-9][0-9][0-9][0-9]_*.sql; do
    name="$(basename "$f" .sql)"
    if ! [[ "$name" =~ ^[0-9]{4}_[a-z0-9_]+$ ]]; then
      echo "Nombre de migración inválido: $name" >&2
      exit 1
    fi
    version="${name%%_*}"
    desc="${name#*_}"
    applied="$(psql -d "$DB_NAME" -Atc "SELECT 1 FROM meta.schema_migrations WHERE version = '$version'")"
    if [[ -z "$applied" ]]; then
      echo "Aplicando migración $name ..."
      psql -v ON_ERROR_STOP=1 --single-transaction -d "$DB_NAME" \
        -f "$f" \
        -c "INSERT INTO meta.schema_migrations (version, description) VALUES ('$version', '${desc//_/ }')"
    fi
  done
  echo "Migraciones al día."
}

cmd_status() {
  psql -d "$DB_NAME" -c "SELECT version, description, applied_at FROM meta.schema_migrations ORDER BY version"
}

case "${1:-}" in
  install) cmd_install ;;
  seed)    cmd_seed ;;
  migrate) cmd_migrate ;;
  status)  cmd_status ;;
  *) echo "Uso: $0 {install|seed|migrate|status}" >&2; exit 1 ;;
esac
