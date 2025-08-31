"""
Configurações da aplicação - Carregadas do arquivo .env
"""
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

# API OpenRouter
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Verificar se a API key foi carregada
if not OPENROUTER_API_KEY:
    print("⚠️  AVISO: OPENROUTER_API_KEY não encontrada no arquivo .env")
    print("   Copie .env.example para .env e configure sua API key")
    OPENROUTER_API_KEY = "sk-or-v1-placeholder"  # Placeholder para evitar erros

# Modelos disponíveis
MODELS = {
    "claude-3.5-sonnet": "anthropic/claude-3.5-sonnet",
    "claude-3-haiku": "anthropic/claude-3-haiku",
    "gpt-4": "openai/gpt-4",
    "gpt-3.5-turbo": "openai/gpt-3.5-turbo"
}

# Configurações de compilação
TECTONIC_TIMEOUT = int(os.getenv("TECTONIC_TIMEOUT", "30"))  # segundos
IMAGE_RESOLUTION = int(os.getenv("IMAGE_RESOLUTION", "150"))  # DPI

# Configurações da interface
GRADIO_PORT = int(os.getenv("GRADIO_PORT", "7860"))
GRADIO_SHARE = os.getenv("GRADIO_SHARE", "false").lower() == "true"

# Configurações de logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Validação das configurações
def validate_config():
    """Valida se todas as configurações necessárias estão presentes"""
    issues = []

    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith("sk-or-v1-placeholder"):
        issues.append("OPENROUTER_API_KEY não configurada")

    if GRADIO_PORT < 1024 or GRADIO_PORT > 65535:
        issues.append(f"GRADIO_PORT inválido: {GRADIO_PORT}")

    if TECTONIC_TIMEOUT < 10:
        issues.append(f"TECTONIC_TIMEOUT muito baixo: {TECTONIC_TIMEOUT}s")

    if IMAGE_RESOLUTION < 50 or IMAGE_RESOLUTION > 600:
        issues.append(f"IMAGE_RESOLUTION inválida: {IMAGE_RESOLUTION} DPI")

    if issues:
        print("⚠️  PROBLEMAS DE CONFIGURAÇÃO:")
        for issue in issues:
            print(f"   - {issue}")
        print("\nVerifique seu arquivo .env")
    else:
        print("✅ Configurações validadas com sucesso")

    return len(issues) == 0

# Executar validação na importação
validate_config()
