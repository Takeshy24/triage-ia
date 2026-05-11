#!/bin/bash

# ═══════════════════════════════════════════════
# 🚀 INICIAR SISTEMA DE TRIAJE CLÍNICO
# ═══════════════════════════════════════════════

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Directorio base
BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$BASE_DIR"

# Activar entorno virtual
if [ -d "venv" ]; then
    source venv/bin/activate
    echo -e "${GREEN}✅ Entorno virtual activado${NC}"
else
    echo -e "${RED}❌ Entorno virtual no encontrado. Ejecute setup.sh primero${NC}"
    exit 1
fi

# Cargar variables de entorno
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo -e "${GREEN}✅ Variables de entorno cargadas${NC}"
else
    echo -e "${YELLOW}⚠️  Archivo .env no encontrado${NC}"
fi

# Verificar PostgreSQL
if ! pg_isready &> /dev/null; then
    echo -e "${YELLOW}⚠️  Iniciando PostgreSQL...${NC}"
    sudo service postgresql start
    sleep 2
fi

# Crear directorio de logs
mkdir -p logs

echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}     INICIANDO SERVICIOS               ${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo ""

# ════════════════════════════════════════════
# 1. Iniciar Mock HCE (puerto 6000)
# ════════════════════════════════════════════
echo -e "${BLUE}[1/5] Iniciando Mock HCE...${NC}"
cd "$BASE_DIR/backend/mock-hce"
python3 app.py > "$BASE_DIR/logs/mock_hce.log" 2>&1 &
MOCK_HCE_PID=$!
echo $MOCK_HCE_PID > "$BASE_DIR/logs/mock_hce.pid"
echo -e "${GREEN}✅ Mock HCE iniciado (PID: $MOCK_HCE_PID)${NC}"
sleep 2

# ════════════════════════════════════════════
# 2. Iniciar API Flask (puerto 5000)
# ════════════════════════════════════════════
echo -e "${BLUE}[2/5] Iniciando API Flask...${NC}"
cd "$BASE_DIR/api"
python3 app.py > "$BASE_DIR/logs/api.log" 2>&1 &
API_PID=$!
echo $API_PID > "$BASE_DIR/logs/api.pid"
echo -e "${GREEN}✅ API Flask iniciada (PID: $API_PID)${NC}"
sleep 3

# ════════════════════════════════════════════
# 3. Iniciar n8n (puerto 5678)
# ════════════════════════════════════════════
echo -e "${BLUE}[3/5] Iniciando n8n...${NC}"
export N8N_BASIC_AUTH_ACTIVE=true
export N8N_BASIC_AUTH_USER=admin
export N8N_BASIC_AUTH_PASSWORD=${N8N_PASSWORD:-admin123}
export N8N_PORT=5678
export DB_TYPE=postgresdb
export DB_POSTGRESDB_HOST=localhost
export DB_POSTGRESDB_DATABASE=triage_db
export DB_POSTGRESDB_USER=triage_user
export DB_POSTGRESDB_PASSWORD=triage_pass

n8n start > "$BASE_DIR/logs/n8n.log" 2>&1 &
N8N_PID=$!
echo $N8N_PID > "$BASE_DIR/logs/n8n.pid"
echo -e "${GREEN}✅ n8n iniciado (PID: $N8N_PID)${NC}"
sleep 5

# ════════════════════════════════════════════
# 4. Iniciar Streamlit (puerto 8501)
# ════════════════════════════════════════════
echo -e "${BLUE}[4/5] Iniciando Streamlit...${NC}"
cd "$BASE_DIR/frontend/streamlit"
streamlit run app.py --server.port=8501 --server.address=0.0.0.0 > "$BASE_DIR/logs/streamlit.log" 2>&1 &
STREAMLIT_PID=$!
echo $STREAMLIT_PID > "$BASE_DIR/logs/streamlit.pid"
echo -e "${GREEN}✅ Streamlit iniciado (PID: $STREAMLIT_PID)${NC}"
sleep 3

# ════════════════════════════════════════════
# 5. Iniciar React Admin (puerto 3000)
# ════════════════════════════════════════════
echo -e "${BLUE}[5/5] Iniciando React Admin...${NC}"
cd "$BASE_DIR/frontend/react"
REACT_APP_API_URL=http://localhost:5000 npm start > "$BASE_DIR/logs/react.log" 2>&1 &
REACT_PID=$!
echo $REACT_PID > "$BASE_DIR/logs/react.pid"
echo -e "${GREEN}✅ React Admin iniciado (PID: $REACT_PID)${NC}"
sleep 5

cd "$BASE_DIR"

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  🎉 SISTEMA DE TRIAJE INICIADO EXITOSAMENTE     ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📡 SERVICIOS DISPONIBLES:${NC}"
echo -e "  ${YELLOW}API Flask:${NC}        http://localhost:5000"
echo -e "  ${YELLOW}Streamlit App:${NC}    http://localhost:8501"
echo -e "  ${YELLOW}React Admin:${NC}     http://localhost:3000"
echo -e "  ${YELLOW}n8n Workflows:${NC}   http://localhost:5678"
echo -e "  ${YELLOW}Mock HCE:${NC}        http://localhost:6000"
echo ""
echo -e "${BLUE}🔑 CREDENCIALES:${NC}"
echo -e "  Usuario: ${YELLOW}admin${NC}"
echo -e "  Contraseña: ${YELLOW}admin123${NC}"
echo ""
echo -e "${BLUE}📊 MONITOREO:${NC}"
echo -e "  Logs disponibles en: ${YELLOW}./logs/${NC}"
echo -e "  Para ver logs en tiempo real:"
echo -e "    ${YELLOW}tail -f logs/api.log${NC}"
echo -e "    ${YELLOW}tail -f logs/streamlit.log${NC}"
echo ""
echo -e "${BLUE}🛑 Para detener todos los servicios:${NC}"
echo -e "  ${YELLOW}./stop.sh${NC}"
echo ""