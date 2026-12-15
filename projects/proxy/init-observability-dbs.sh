#!/bin/sh
set -e

if [ -n "${GLITCHTIP_DB:-}" ] && [ -n "${GLITCHTIP_DB_PASSWORD:-}" ]; then
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    DO \$\$
    BEGIN
      IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'glitchtip') THEN
        CREATE ROLE glitchtip LOGIN PASSWORD '${GLITCHTIP_DB_PASSWORD}';
      END IF;
    END
    \$\$;
    SELECT 'CREATE DATABASE ${GLITCHTIP_DB} OWNER glitchtip'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${GLITCHTIP_DB}')\gexec
EOSQL
fi

if [ -n "${UMAMI_DB:-}" ] && [ -n "${UMAMI_DB_PASSWORD:-}" ]; then
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<-EOSQL
    DO \$\$
    BEGIN
      IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'umami') THEN
        CREATE ROLE umami LOGIN PASSWORD '${UMAMI_DB_PASSWORD}';
      END IF;
    END
    \$\$;
    SELECT 'CREATE DATABASE ${UMAMI_DB} OWNER umami'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${UMAMI_DB}')\gexec
EOSQL
fi
