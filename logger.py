import logging
import sys
from datetime import datetime

def setup_logger():
    """Configura o sistema de logging da aplicação"""

    # Criar logger
    logger = logging.getLogger('latex_generator')
    logger.setLevel(logging.DEBUG)

    # Formato do log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Handler para arquivo
    file_handler = logging.FileHandler('latex_generator.log', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Handler para console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Adicionar handlers ao logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

# Instância global do logger
logger = setup_logger()

def log_error_with_context(error, context=""):
    """Log detalhado de erro com contexto"""
    logger.error(f"Erro: {str(error)}")
    if context:
        logger.error(f"Contexto: {context}")
    logger.error(f"Timestamp: {datetime.now().isoformat()}")

def log_api_call(model, caption_length, success=True):
    """Log de chamadas da API"""
    status = "SUCCESS" if success else "FAILED"
    logger.info(f"API Call - Model: {model}, Caption Length: {caption_length}, Status: {status}")

def log_compilation_result(success=True, error_msg=""):
    """Log de resultado da compilação LaTeX"""
    if success:
        logger.info("LaTeX compilation successful")
    else:
        logger.error(f"LaTeX compilation failed: {error_msg}")
