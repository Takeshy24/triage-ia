#!/bin/bash

# Configuración de base de datos
DB_NAME="triage_db"
DB_USER="triage_user"
DB_PASS="triage_pass"
DB_HOST="localhost"

echo "🗄️  Configurando base de datos PostgreSQL..."

# Verificar si psql está disponible
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL no está instalado"
    exit 1
fi

# Crear usuario y base de datos
sudo -u postgres psql <<EOF
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '$DB_USER') THEN
        CREATE ROLE $DB_USER WITH LOGIN PASSWORD '$DB_PASS';
    END IF;
END
\$\$;

SELECT 'CREATE DATABASE $DB_NAME OWNER $DB_USER'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$DB_NAME')\gexec

GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
EOF

# Ejecutar schema
PGPASSWORD=$DB_PASS psql -U $DB_USER -d $DB_NAME -h $DB_HOST -f schema.sql

# Ejecutar datos de prueba
PGPASSWORD=$DB_PASS psql -U $DB_USER -d $DB_NAME -h $DB_HOST -f seed_data.sql

# Ajustar permisos sobre schema, tablas y secuencias
PGPASSWORD=$DB_PASS psql -U $DB_USER -d $DB_NAME -h $DB_HOST <<EOF
GRANT USAGE ON SCHEMA public TO $DB_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO $DB_USER;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO $DB_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO $DB_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO $DB_USER;
EOF

echo "✅ Base de datos configurada exitosamente"