#!/bin/bash

# ═══════════════════════════════════════════════
# 🛑 DETENER SISTEMA DE TRIAJE CLÍNICO
# ═══════════════════════════════════════════════

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "🛑 Deteniendo servicios..."

# Función para matar proceso por PID file
kill_process() {
    local pid_file="$BASE_DIR/logs/$1.pid"
    local service_name="$2"
    
    if [ -f "$pid_file" ]; then
        PID=$(cat "$pid_file")
        if kill -0 $PID 2>/dev/null; then
            kill $PID
            echo -e "${GREEN}✅ $service_name detenido (PID: $PID)${NC}"
        else
            echo -e "${RED}❌ $service_name no estaba ejecutándose${NC}"
        fi
        rm "$pid_file"
    else
        echo -e "${RED}❌ No se encontró PID para $service_name${NC}"
    fi
}

# Detener servicios en orden inverso
kill_process "react" "React Admin"
kill_process "streamlit" "Streamlit"
kill_process "n8n" "n8n"
kill_process "api" "API Flask"
kill_process "mock_hce" "Mock HCE"

# Matar cualquier proceso residual
pkill -f "python3 app.py" 2>/dev/null
pkill -f "streamlit run" 2>/dev/null
pkill -f "n8n start" 2>/dev/null

echo ""
echo -e "${GREEN}✅ Todos los servicios detenidos${NC}"