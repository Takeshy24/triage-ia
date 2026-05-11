"""
Mock de Historia Clínica Electrónica (HCE)
Simula un sistema externo de HCE para pruebas de integración
"""
from flask import Flask, request, jsonify
from datetime import datetime
import random

app = Flask(__name__)

# Base de datos simulada de pacientes
PACIENTES_MOCK = {
    "HCE-001": {
        "id": "HCE-001",
        "nombre": "Ana María García",
        "fecha_nacimiento": "1985-03-15",
        "grupo_sanguineo": "O+",
        "alergias": ["Penicilina", "Sulfa"],
        "antecedentes": [
            "Diabetes tipo 2 (2018)",
            "Hipertensión arterial (2019)",
            "Apendicectomía (2020)"
        ],
        "medicamentos_actuales": [
            "Metformina 850mg c/12h",
            "Losartan 50mg/día"
        ],
        "ultimo_control": "2024-01-10",
        "triajes_previos": []
    },
    "HCE-002": {
        "id": "HCE-002",
        "nombre": "Carlos Ruiz Martínez",
        "fecha_nacimiento": "1970-11-22",
        "grupo_sanguineo": "A+",
        "alergias": [],
        "antecedentes": [
            "Infarto agudo al miocardio (2021)",
            "Stent coronario (2021)"
        ],
        "medicamentos_actuales": [
            "Aspirina 100mg/día",
            "Atorvastatina 40mg/día",
            "Clopidogrel 75mg/día"
        ],
        "ultimo_control": "2024-01-20",
        "triajes_previos": [
            {
                "fecha": "2024-01-20",
                "nivel_urgencia": "moderado",
                "motivo": "Dolor torácico no especifico"
            }
        ]
    },
    "HCE-789": {
        "id": "HCE-789",
        "nombre": "Venancio",
        "fecha_nacimiento": "1990-05-20",
        "grupo_sanguineo": "O-",
        "alergias": [],
        "antecedentes": ["Hipertensión"],
        "medicamentos_actuales": [],
        "ultimo_control": "2024-02-15",
        "triajes_previos": []
    }
}

@app.route('/api/hce/<id_paciente>', methods=['GET'])
def consultar_hce(id_paciente):
    """Consulta los datos clínicos de un paciente"""
    # Verificar API Key
    api_key = request.headers.get('X-API-Key')
    if api_key != 'hce_mock_key_2024':
        return jsonify({"error": "API Key inválida"}), 401
    
    paciente = PACIENTES_MOCK.get(id_paciente)
    if not paciente:
        return jsonify({
            "error": "Paciente no encontrado",
            "sugerencia": "Considere registrar como nuevo paciente"
        }), 404
    
    return jsonify({
        "success": True,
        "data": paciente,
        "timestamp": datetime.now().isoformat()
    }), 200

@app.route('/api/hce/registrar-triaje', methods=['POST'])
def registrar_triaje():
    """Recibe resultados de triaje y los almacena"""
    api_key = request.headers.get('X-API-Key')
    if api_key != 'hce_mock_key_2024':
        return jsonify({"error": "API Key inválida"}), 401
    
    # Log detallado para depuración
    print(f"--- NUEVA PETICIÓN ---")
    print(f"Content-Type: {request.content_type}")
    print(f"Raw Body: {request.data.decode('utf-8')}")
    
    data = request.get_json(silent=True, force=True)
    
    if not data:
        return jsonify({
            "error": "Cuerpo de solicitud vacío o no es JSON válido",
            "content_type_recibido": request.content_type,
            "raw_data": request.data.decode('utf-8')
        }), 400
    
    print(f"DEBUG: JSON Procesado: {data}")
    
    # Validar campos requeridos
    campos_requeridos = ['id_paciente', 'id_triaje', 'nivel_urgencia']
    for campo in campos_requeridos:
        if campo not in data or data[campo] is None:
            return jsonify({"error": f"Campo requerido faltante o nulo: {campo}", "recibido": data}), 400
    
    # Asegurar que id_paciente sea string para la búsqueda en el MOCK
    paciente_id = str(data['id_paciente'])
    if paciente_id in PACIENTES_MOCK:
        nuevo_triaje = {
            "fecha": datetime.now().isoformat(),
            "id_triaje": data['id_triaje'],
            "nivel_urgencia": data['nivel_urgencia'],
            "recomendaciones": data.get('recomendaciones', ''),
            "ia_diagnosticos": data.get('ia_diagnosticos', ''),
            "confianza_ia": data.get('confianza_ia', 0)
        }
        PACIENTES_MOCK[paciente_id]['triajes_previos'].append(nuevo_triaje)
        
        return jsonify({
            "success": True,
            "message": "Triaje registrado en HCE",
            "id_registro": f"HCE-TRI-{data['id_triaje']:04d}",
            "timestamp": datetime.now().isoformat()
        }), 200
    else:
        return jsonify({
            "success": False,
            "error": "Paciente no existe en HCE",
            "action": "Registrar paciente primero"
        }), 404

@app.route('/api/hce/buscar', methods=['GET'])
def buscar_paciente():
    """Busca pacientes en la HCE por nombre o ID"""
    api_key = request.headers.get('X-API-Key')
    if api_key != 'hce_mock_key_2024':
        return jsonify({"error": "API Key inválida"}), 401
    
    query = request.args.get('q', '').lower()
    resultados = []
    
    for id_pac, datos in PACIENTES_MOCK.items():
        if query in datos['nombre'].lower() or query in id_pac.lower():
            resultados.append({
                "id": id_pac,
                "nombre": datos['nombre'],
                "fecha_nacimiento": datos['fecha_nacimiento'],
                "ultimo_control": datos['ultimo_control']
            })
    
    return jsonify({
        "success": True,
        "resultados": resultados,
        "total": len(resultados)
    }), 200

@app.route('/health', methods=['GET'])
def health():
    """Endpoint de salud del servicio"""
    return jsonify({
        "status": "healthy",
        "service": "Mock HCE",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=6000, debug=True)