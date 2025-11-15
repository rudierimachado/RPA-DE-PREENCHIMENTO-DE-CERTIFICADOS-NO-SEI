"""
Configurações do Robô Florestal
Desenvolvido por RUDIERI MACHADO

Este módulo carrega as configurações do arquivo .env
"""
import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

class Config:
    """Classe para gerenciar configurações do robô"""
    
    # === CREDENCIAIS DE LOGIN ===
    LOGIN_EMAIL = os.getenv('LOGIN_EMAIL', 'email@exemplo.com')
    LOGIN_PASSWORD = os.getenv('LOGIN_PASSWORD', 'senha_padrao')
    
    # === CONFIGURAÇÕES DO SISTEMA ===
    SEI_LOGIN_URL = os.getenv('SEI_LOGIN_URL', 'https://exemplo.com/login')
    
    # === DIRETÓRIOS DE TRABALHO ===
    TARGET_EXECUTION_DIRECTORY = os.getenv('TARGET_EXECUTION_DIRECTORY', 'C:\\temp\\robo')
    
    # === ASSINATURA DIGITAL ===
    DIGITAL_SIGNATURE_PASSWORD = os.getenv('DIGITAL_SIGNATURE_PASSWORD', 'senha_padrao')
    RESPONSIBLE_TITLE = os.getenv('RESPONSIBLE_TITLE', 'Responsável Técnico')
    
    # === CONFIGURAÇÕES OPCIONAIS ===
    ELEMENT_TIMEOUT = int(os.getenv('ELEMENT_TIMEOUT', '10'))
    ACTION_INTERVAL = float(os.getenv('ACTION_INTERVAL', '0.5'))
    IMAGE_CONFIDENCE = float(os.getenv('IMAGE_CONFIDENCE', '0.6'))
    
    @classmethod
    def validate_config(cls):
        """Valida se as configurações essenciais estão definidas"""
        required_vars = [
            'LOGIN_EMAIL',
            'LOGIN_PASSWORD', 
            'SEI_LOGIN_URL',
            'TARGET_EXECUTION_DIRECTORY',
            'DIGITAL_SIGNATURE_PASSWORD'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Variáveis de ambiente obrigatórias não definidas: {', '.join(missing_vars)}")
        
        return True
