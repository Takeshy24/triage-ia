"""
API Flask para Sistema de Triaje Clínico
Provee endpoints RESTful para dashboards y operaciones CRUD
"""
import os
import psycopg2
import psycopg2.extras
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from functools import wraps
import bcrypt
import logging

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuración desde variables de entorno
DB_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': os.getenv('POSTGRES_PORT', '5432'),
    'dbname': os.getenv('POSTGRES_DB', 'triage_db'),
    'user': os.getenv('POSTGRES_USER', 'triage_user'),
    'password': os.getenv('POSTGRES_PASSWORD', 'triage_pass')
}

def get_db_connection():
    """Obtiene conexión a la base de datos"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False
        return conn
    except Exception as e:
        logger.error(f"Error conectando a BD: {e}")
        raise

def token_required(f):
    """Decorator para verificar autenticación básica"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not auth.username or not auth.password:
            return jsonify({'error': 'Autenticación requerida'}), 401
        
        try:
            conn = get_db_connection()
            cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            
            cur.execute("""
                SELECT id_usuario, username, rol, password_hash 
                FROM usuarios 
                WHERE username = %s AND activo = true
            """, (auth.username,))
            
            user = cur.fetchone()
            
            if user and bcrypt.checkpw(auth.password.encode('utf-8'), 
                                       user['password_hash'].encode('utf-8')):
                return f(user['id_usuario'], user['rol'], *args, **kwargs)
            else:
                return jsonify({'error': 'Credenciales inválidas'}), 401
                
        except Exception as e:
            logger.error(f"Error en autenticación: {e}")
            return jsonify({'error': 'Error interno'}), 500
        finally:
            if conn:
                conn.close()
    
    return decorated

# ============ ENDPOINTS DASHBOARD ============

@app.route('/api/dashboard/operacional', methods=['GET'])
@token_required
def dashboard_operacional(user_id, user_role):
    """Dashboard operacional con métricas del día actual"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        # Métricas del día
        cur.execute("""
            SELECT 
                COUNT(*) as total_triages,
                COUNT(CASE WHEN nivel_urgencia = 'critico' THEN 1 END) as criticos,
                COUNT(CASE WHEN nivel_urgencia = 'alto' THEN 1 END) as altos,
                COUNT(CASE WHEN nivel_urgencia = 'moderado' THEN 1 END) as moderados,
                COUNT(CASE WHEN nivel_urgencia = 'bajo' THEN 1 END) as bajos,
                COUNT(CASE WHEN estado = 'pendiente' THEN 1 END) as pendientes,
                AVG(EXTRACT(EPOCH FROM (updated_at - created_at))/60) as tiempo_promedio
            FROM triajes 
            WHERE DATE(created_at) = CURRENT_DATE
        """)
        
        metrics = cur.fetchone()
        
        # Últimos 10 triajes
        cur.execute("""
            SELECT 
                t.id_triaje,
                p.nombre as paciente,
                t.nivel_urgencia,
                t.estado,
                t.created_at,
                u.username as atendido_por
            FROM triajes t
            JOIN pacientes p ON t.id_paciente = p.id_paciente
            LEFT JOIN usuarios u ON t.id_usuario = u.id_usuario
            WHERE DATE(t.created_at) = CURRENT_DATE
            ORDER BY t.created_at DESC
            LIMIT 10
        """)
        
        ultimos_triages = cur.fetchall()
        
        # Distribución por horas
        cur.execute("""
            SELECT 
                EXTRACT(HOUR FROM created_at) as hora,
                COUNT(*) as cantidad
            FROM triajes
            WHERE DATE(created_at) = CURRENT_DATE
            GROUP BY EXTRACT(HOUR FROM created_at)
            ORDER BY hora
        """)
        
        distribucion_horaria = cur.fetchall()
        
        return jsonify({
            'metricas': dict(metrics) if metrics else {},
            'ultimos_triages': [dict(row) for row in ultimos_triages],
            'distribucion_horaria': [dict(row) for row in distribucion_horaria],
            'fecha': datetime.now().strftime('%Y-%m-%d')
        })
        
    except Exception as e:
        logger.error(f"Error en dashboard operacional: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/dashboard/gestion', methods=['GET'])
@token_required
def dashboard_gestion(user_id, user_role):
    """Dashboard de gestión con métricas agregadas"""
    try:
        # Parámetros de filtro
        dias = request.args.get('dias', 30, type=int)
        fecha_inicio = datetime.now() - timedelta(days=dias)
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        # Métricas agregadas
        cur.execute("""
            SELECT 
                DATE(created_at) as fecha,
                COUNT(*) as total,
                COUNT(CASE WHEN nivel_urgencia IN ('critico', 'alto') THEN 1 END) as urgentes,
                AVG(EXTRACT(EPOCH FROM (updated_at - created_at))/60) as tiempo_promedio,
                COUNT(CASE WHEN enviado_hce = true THEN 1 END) as sincronizados
            FROM triajes
            WHERE created_at >= %s AND estado = 'completado'
            GROUP BY DATE(created_at)
            ORDER BY fecha DESC
        """, (fecha_inicio,))
        
        tendencias = cur.fetchall()
        
        # Métricas por profesional
        cur.execute("""
            SELECT 
                u.username,
                COUNT(*) as total_triages,
                AVG(EXTRACT(EPOCH FROM (t.updated_at - t.created_at))/60) as tiempo_promedio
            FROM triajes t
            JOIN usuarios u ON t.id_usuario = u.id_usuario
            WHERE t.created_at >= %s
            GROUP BY u.username
            ORDER BY total_triages DESC
        """, (fecha_inicio,))
        
        por_profesional = cur.fetchall()
        
        # Indicadores de calidad
        cur.execute("""
            SELECT 
                COUNT(CASE WHEN enviado_hce = true THEN 1 END) * 100.0 / COUNT(*) as tasa_sincronizacion,
                COUNT(CASE WHEN nivel_urgencia IN ('critico', 'alto') 
                    AND EXTRACT(EPOCH FROM (updated_at - created_at))/60 <= 15 
                    THEN 1 END) * 100.0 / 
                NULLIF(COUNT(CASE WHEN nivel_urgencia IN ('critico', 'alto') THEN 1 END), 0) 
                as cumplimiento_tiempo
            FROM triajes
            WHERE created_at >= %s
        """, (fecha_inicio,))
        
        calidad = cur.fetchone()
        
        return jsonify({
            'tendencias': [dict(row) for row in tendencias],
            'por_profesional': [dict(row) for row in por_profesional],
            'indicadores_calidad': dict(calidad) if calidad else {},
            'periodo': {
                'inicio': fecha_inicio.strftime('%Y-%m-%d'),
                'fin': datetime.now().strftime('%Y-%m-%d')
            }
        })
        
    except Exception as e:
        logger.error(f"Error en dashboard gestión: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/pacientes', methods=['GET', 'POST'])
@token_required
def listar_o_crear_pacientes(user_id, user_role):
    """Lista pacientes con búsqueda o crea uno nuevo"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

        if request.method == 'POST':
            data = request.json
            cur.execute("""
                INSERT INTO pacientes (nombre, fecha_nacimiento, genero, contacto, antecedentes, id_hce_externo)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id_paciente
            """, (data['nombre'], data['fecha_nacimiento'], data['genero'], 
                  data['contacto'], data['antecedentes'], data.get('id_hce_externo')))
            
            id_paciente = cur.fetchone()[0]
            conn.commit()
            return jsonify({'id_paciente': id_paciente, 'message': 'Paciente creado'}), 201

        # Lógica GET (existente)
        query = request.args.get('q', '')
        if query:
            cur.execute("""
                SELECT * FROM pacientes 
                WHERE nombre ILIKE %s OR contacto ILIKE %s
                ORDER BY created_at DESC
                LIMIT 50
            """, (f'%{query}%', f'%{query}%'))
        else:
            cur.execute("""
                SELECT * FROM pacientes 
                ORDER BY created_at DESC 
                LIMIT 50
            """)
        
        pacientes = cur.fetchall()
        return jsonify([dict(row) for row in pacientes])
        
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if conn: conn.close()

@app.route('/api/triages', methods=['POST'])
@token_required
def crear_triaje(user_id, user_role):
    """Crea un nuevo registro de triaje"""
    try:
        data = request.json
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        cur.execute("""
            INSERT INTO triajes (
                id_paciente, id_usuario, nivel_urgencia, sintomas, recomendaciones, 
                presion_sistolica, presion_diastolica, frecuencia_cardiaca, 
                temperatura, saturacion_o2, estado
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'completado')
            RETURNING id_triaje
        """, (
            data['id_paciente'], user_id, data['nivel_urgencia'], 
            data['sintomas'], data['recomendaciones'],
            data.get('presion_sistolica'), data.get('presion_diastolica'),
            data.get('frecuencia_cardiaca'), data.get('temperatura'),
            data.get('saturacion_o2')
        ))
        
        id_triaje = cur.fetchone()[0]
        conn.commit()
        return jsonify({'id_triaje': id_triaje}), 201
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if conn: conn.close()

@app.route('/api/resultados_ia', methods=['POST'])
@token_required
def guardar_resultado_ia(user_id, user_role):
    """Guarda el detalle del análisis de IA"""
    try:
        data = request.json
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        # Convertir lista de diagnósticos a JSON para Postgres
        import json
        
        # Ajustar formato de confianza (de 0-100 a 0.00-1.00 para DECIMAL(3,2))
        confianza = float(data.get('confianza', 0))
        if confianza > 1:
            confianza = confianza / 100.0

        cur.execute("""
            INSERT INTO resultados_ia (id_triaje, nivel_urgencia_sugerido, recomendaciones, 
                                     diagnosticos_diferenciales, confianza_modelo, modelo_utilizado)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (data['id_triaje'], data['nivel_urgencia'], data['recomendaciones'],
              json.dumps(data['diagnosticos_diferenciales']), confianza, data.get('modelo', 'gpt-4o-mini')))
        
        conn.commit()
        return jsonify({'message': 'Resultado IA guardado'}), 201
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/pacientes/<int:id_paciente>/historial', methods=['GET'])
@token_required
def historial_paciente(user_id, user_role, id_paciente):
    """Obtiene historial de triajes de un paciente"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        cur.execute("""
            SELECT t.*, ri.nivel_urgencia_sugerido, ri.diagnosticos_diferenciales,
                   u.username as atendido_por
            FROM triajes t
            LEFT JOIN resultados_ia ri ON t.id_triaje = ri.id_triaje
            LEFT JOIN usuarios u ON t.id_usuario = u.id_usuario
            WHERE t.id_paciente = %s
            ORDER BY t.created_at DESC
        """, (id_paciente,))
        
        triajes = cur.fetchall()
        return jsonify([dict(row) for row in triajes])
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

# Endpoint para generar reporte PDF
@app.route('/api/reportes/generar', methods=['POST'])
@token_required
def generar_reporte(user_id, user_role):
    """Genera datos para reporte PDF"""
    try:
        data = request.json
        tipo_reporte = data.get('tipo', 'operacional')
        fecha_desde = data.get('fecha_desde')
        fecha_hasta = data.get('fecha_hasta')
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        
        # Query según tipo de reporte
        cur.execute("""
            SELECT 
                DATE(created_at) as fecha,
                COUNT(*) as total,
                COUNT(CASE WHEN nivel_urgencia = 'critico' THEN 1 END) as criticos,
                COUNT(CASE WHEN nivel_urgencia = 'alto' THEN 1 END) as altos,
                COUNT(CASE WHEN nivel_urgencia = 'moderado' THEN 1 END) as moderados,
                COUNT(CASE WHEN nivel_urgencia = 'bajo' THEN 1 END) as bajos
            FROM triajes
            WHERE created_at BETWEEN %s AND %s
            GROUP BY DATE(created_at)
            ORDER BY fecha
        """, (fecha_desde, fecha_hasta))
        
        datos_reporte = cur.fetchall()
        
        return jsonify({
            'datos': [dict(row) for row in datos_reporte],
            'metadata': {
                'generado_por': user_id,
                'fecha_generacion': datetime.now().isoformat(),
                'periodo': f"{fecha_desde} a {fecha_hasta}"
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)