"""
Configuración centralizada para la API Flask
"""
import os
from datetime import timedelta

class Config:
    """Configuración base"""
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Base de datos
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')
    POSTGRES_DB = os.getenv('POSTGRES_DB', 'triage_db')
    POSTGRES_USER = os.getenv('POSTGRES_USER', 'triage_user')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'triage_pass')
    
    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4')
    
    # Seguridad
    BCRYPT_ROUNDS = 12
    TOKEN_EXPIRATION = timedelta(hours=8)
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # n8n Webhooks
    N8N_WEBHOOK_URL = os.getenv('N8N_WEBHOOK_URL', 'http://localhost:5678/webhook')
    N8N_ALERTA_TRIAJE = f"{N8N_WEBHOOK_URL}/alerta-triaje"
    N8N_SYNC_HCE = f"{N8N_WEBHOOK_URL}/sync-hce"
    
    # Mock HCE
    HCE_API_URL = os.getenv('HCE_API_URL', 'http://localhost:6000/api/hce')
    HCE_API_KEY = os.getenv('HCE_API_KEY', 'hce_mock_key_2024')
    
    # Reportes
    REPORTES_DIR = os.getenv('REPORTES_DIR', '/tmp/triage_reportes')

class DevelopmentConfig(Config):
    """Configuración de desarrollo"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'

class ProductionConfig(Config):
    """Configuración de producción"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'
    BCRYPT_ROUNDS = 14

class TestingConfig(Config):
    """Configuración para pruebas"""
    TESTING = True
    DEBUG = True
    POSTGRES_DB = 'triage_db_test'

# Mapeo de configuraciones
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config():
    """Obtiene la configuración según el entorno"""
    env = os.getenv('FLASK_ENV', 'development')
    return config_by_name.get(env, DevelopmentConfig)