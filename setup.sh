#!/bin/bash

# ═══════════════════════════════════════════════
# 🔧 SCRIPT DE INSTALACIÓN - SISTEMA DE TRIAJE
# ═══════════════════════════════════════════════

echo "╔═══════════════════════════════════════════╗"
echo "║  🏥 INSTALANDO SISTEMA DE TRIAJE CLÍNICO ║"
echo "╚═══════════════════════════════════════════╝"
echo ""

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para verificar errores
check_error() {
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Error: $1${NC}"
        exit 1
    fi
}

# ════════════════════════════════════════════
# 1. VERIFICAR PRERREQUISITOS
# ════════════════════════════════════════════
echo -e "${BLUE}📋 Verificando prerrequisitos...${NC}"

# Verificar Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✅ Python encontrado: $PYTHON_VERSION${NC}"
else
    echo -e "${RED}❌ Python 3 no está instalado. Instálelo primero:${NC}"
    echo "   sudo apt-get install python3 python3-pip python3-venv"
    exit 1
fi

# Verificar Node.js (para n8n y React)
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✅ Node.js encontrado: $NODE_VERSION${NC}"
else
    echo -e "${YELLOW}⚠️  Node.js no instalado. Instalando...${NC}"
    curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
    sudo apt-get install -y nodejs
    check_error "No se pudo instalar Node.js"
fi

# Verificar PostgreSQL
if command -v psql &> /dev/null; then
    PG_VERSION=$(psql --version)
    echo -e "${GREEN}✅ PostgreSQL encontrado: $PG_VERSION${NC}"
else
    echo -e "${RED}❌ PostgreSQL no está instalado. Instálelo:${NC}"
    echo "   sudo apt-get install postgresql postgresql-contrib"
    exit 1
fi

# Verificar npm
if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✅ npm encontrado: v$NPM_VERSION${NC}"
else
    echo -e "${RED}❌ npm no está instalado${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  2. CONFIGURANDO ENTORNO VIRTUAL${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

# Crear entorno virtual
python3 -m venv venv
check_error "No se pudo crear el entorno virtual"

# Activar entorno virtual
source venv/bin/activate
echo -e "${GREEN}✅ Entorno virtual activado${NC}"

# Actualizar pip
pip install --upgrade pip
echo ""

# ════════════════════════════════════════════
# 3. INSTALAR DEPENDENCIAS PYTHON
# ════════════════════════════════════════════
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  3. INSTALANDO DEPENDENCIAS PYTHON${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

pip install -r requirements.txt
check_error "Error instalando dependencias Python"
echo -e "${GREEN}✅ Dependencias Python instaladas${NC}"
echo ""

# ════════════════════════════════════════════
# 4. CONFIGURAR BASE DE DATOS
# ════════════════════════════════════════════
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  4. CONFIGURANDO BASE DE DATOS${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

# Verificar si PostgreSQL está corriendo
if pg_isready &> /dev/null; then
    echo -e "${GREEN}✅ PostgreSQL está corriendo${NC}"
else
    echo -e "${YELLOW}⚠️  Iniciando PostgreSQL...${NC}"
    sudo service postgresql start
    check_error "No se pudo iniciar PostgreSQL"
fi

# Crear base de datos y usuario
echo "Creando base de datos y usuario..."
sudo -u postgres psql <<EOF
-- Crear usuario si no existe
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'triage_user') THEN
        CREATE ROLE triage_user WITH LOGIN PASSWORD 'triage_pass';
    END IF;
END
\$\$;

-- Crear base de datos si no existe
SELECT 'CREATE DATABASE triage_db OWNER triage_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'triage_db')\gexec

-- Dar privilegios
GRANT ALL PRIVILEGES ON DATABASE triage_db TO triage_user;
EOF
check_error "Error configurando PostgreSQL"

# Ejecutar schema
echo "Ejecutando schema.sql..."
PGPASSWORD=triage_pass psql -U triage_user -d triage_db -h localhost -f backend/sql/schema.sql
check_error "Error ejecutando schema.sql"

# Cargar datos de prueba
if [ -f backend/sql/seed_data.sql ]; then
    echo "Cargando datos de prueba..."
    PGPASSWORD=triage_pass psql -U triage_user -d triage_db -h localhost -f backend/sql/seed_data.sql
fi

echo -e "${GREEN}✅ Base de datos configurada exitosamente${NC}"
echo ""

# ════════════════════════════════════════════
# 5. INSTALAR N8N
# ════════════════════════════════════════════
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  5. INSTALANDO N8N${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

echo -e "${YELLOW}⚠️  Instalando n8n globalmente con npm...${NC}"
npm install -g n8n
check_error "Error instalando n8n"

echo -e "${GREEN}✅ n8n instalado correctamente${NC}"
echo ""

# ════════════════════════════════════════════
# 6. CONFIGURAR VARIABLES DE ENTORNO
# ════════════════════════════════════════════
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  6. CONFIGURANDO ENTORNO${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Archivo .env creado desde .env.example${NC}"
    echo -e "${YELLOW}   EDITAR .env con tus configuraciones:${NC}"
    echo -e "${YELLOW}   - OPENAI_API_KEY (obligatorio para IA)${NC}"
    echo -e "${YELLOW}   - TELEGRAM_BOT_TOKEN (opcional)${NC}"
    echo -e "${YELLOW}   - SECRET_KEY (cambiar en producción)${NC}"
else
    echo -e "${GREEN}✅ Archivo .env ya existe${NC}"
fi

# Cargar variables de entorno
export $(cat .env | grep -v '^#' | xargs)
echo ""

# ════════════════════════════════════════════
# 7. INSTALAR REACT (Frontend Admin)
# ════════════════════════════════════════════
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  7. INSTALANDO REACT DASHBOARD${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

cd frontend/react
npm install
check_error "Error instalando dependencias React"
cd ../..
echo -e "${GREEN}✅ React instalado correctamente${NC}"
echo ""

# ════════════════════════════════════════════
# 8. VERIFICAR INSTALACIÓN
# ════════════════════════════════════════════
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}  8. VERIFICANDO INSTALACIÓN${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

# Verificar Python packages
python3 -c "import flask; import streamlit; import openai" 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Paquetes Python verificados${NC}"
else
    echo -e "${RED}❌ Error: Faltan algunos paquetes Python${NC}"
fi

# Verificar n8n
n8n --version &> /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ n8n verificado${NC}"
else
    echo -e "${RED}❌ Error: n8n no se instaló correctamente${NC}"
fi

echo ""
echo -e "${GREEN}╔═══════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✅ INSTALACIÓN COMPLETADA EXITOSAMENTE  ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}Para iniciar el sistema ejecute:${NC}"
echo -e "  ${YELLOW}./start.sh${NC}"
echo ""
echo -e "${BLUE}Servicios que se iniciarán:${NC}"
echo "  📡 API Flask:        http://localhost:5000"
echo "  🎨 Streamlit:        http://localhost:8501"
echo "  ⚛️  React Admin:     http://localhost:3000"
echo "  ⚡ n8n:              http://localhost:5678"
echo "  🏥 Mock HCE:         http://localhost:6000"
echo ""
echo -e "${BLUE}Credenciales por defecto:${NC}"
echo "  Usuario: admin"
echo "  Contraseña: admin123"
echo ""