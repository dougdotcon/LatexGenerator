import re
from logger import logger

class ValidationError(Exception):
    """Exceção personalizada para erros de validação"""
    pass

def validate_caption(caption):
    """
    Valida a legenda fornecida pelo usuário

    Args:
        caption (str): Legenda a ser validada

    Returns:
        tuple: (is_valid, error_message)
    """
    if not caption or not caption.strip():
        return False, "A legenda não pode estar vazia."

    caption = caption.strip()

    # Verificar comprimento mínimo
    if len(caption) < 10:
        return False, "A legenda deve ter pelo menos 10 caracteres para gerar uma figura significativa."

    # Verificar comprimento máximo
    if len(caption) > 500:
        return False, "A legenda deve ter no máximo 500 caracteres."

    # Verificar se contém palavras-chave relacionadas a gráficos
    chart_keywords = [
        'gráfico', 'graph', 'plot', 'chart', 'figura', 'figure',
        'diagrama', 'diagram', 'distribuição', 'distribution',
        'comparação', 'comparison', 'evolução', 'evolution',
        'relação', 'relationship', 'correlação', 'correlation'
    ]

    caption_lower = caption.lower()
    has_chart_keyword = any(keyword in caption_lower for keyword in chart_keywords)

    if not has_chart_keyword:
        logger.warning(f"Legenda sem palavra-chave de gráfico: {caption}")
        # Não é erro crítico, apenas warning

    return True, ""

def validate_latex_code(latex_code):
    """
    Valida se o código LaTeX gerado é estruturalmente válido

    Args:
        latex_code (str): Código LaTeX a ser validado

    Returns:
        tuple: (is_valid, error_message)
    """
    if not latex_code or not latex_code.strip():
        return False, "Código LaTeX vazio gerado."

    # Verificar se contém elementos essenciais do TikZ
    essential_elements = ['\\begin{tikzpicture}', '\\end{tikzpicture}']

    for element in essential_elements:
        if element not in latex_code:
            return False, f"Elemento LaTeX essencial ausente: {element}"

    # Verificar se não contém código potencialmente perigoso
    dangerous_patterns = [
        r'\\input{.*}',
        r'\\include{.*}',
        r'\\write.*',
        r'\\openout.*',
        r'\\usepackage.*{shell}',
    ]

    for pattern in dangerous_patterns:
        if re.search(pattern, latex_code, re.IGNORECASE):
            logger.warning(f"Padrão potencialmente perigoso detectado: {pattern}")
            return False, "Código LaTeX contém elementos não permitidos por segurança."

    return True, ""

def sanitize_caption(caption):
    """
    Remove caracteres potencialmente problemáticos da legenda

    Args:
        caption (str): Legenda original

    Returns:
        str: Legenda sanitizada
    """
    # Remover caracteres de controle
    caption = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', caption)

    # Limitar caracteres especiais
    caption = re.sub(r'[^\w\s\-.,;:()áéíóúâêôãõçÁÉÍÓÚÂÊÔÃÕÇ]', '', caption)

    return caption.strip()

def get_user_friendly_error(error, context=""):
    """
    Converte erros técnicos em mensagens amigáveis para o usuário

    Args:
        error: Exceção ou mensagem de erro
        context (str): Contexto adicional

    Returns:
        str: Mensagem de erro amigável
    """
    error_str = str(error).lower()

    # Mapeamento de erros comuns para mensagens amigáveis
    error_mapping = {
        'timeout': "⏱️ Tempo limite excedido. Tente novamente ou use um modelo diferente.",
        'connection': "🌐 Erro de conexão. Verifique sua internet e tente novamente.",
        'unauthorized': "🔑 Erro de autenticação. Verifique a API key.",
        'rate limit': "⚡ Limite de taxa excedido. Aguarde alguns minutos antes de tentar novamente.",
        'compilation': "📄 Erro na compilação LaTeX. O código gerado pode ter problemas de sintaxe.",
        'memory': "💾 Erro de memória. Tente uma legenda mais simples.",
        'disk': "💽 Erro de espaço em disco. Libere espaço e tente novamente."
    }

    for key, message in error_mapping.items():
        if key in error_str:
            return message

    # Erro genérico
    if context:
        return f"❌ Erro inesperado ({context}). Tente novamente ou reporte o problema."

    return "❌ Erro inesperado. Tente novamente ou verifique os logs para mais detalhes."
