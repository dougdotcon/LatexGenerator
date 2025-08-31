import gradio as gr
import requests
import os
import tempfile
import subprocess
from PIL import Image
import io
import time
from config import OPENROUTER_API_KEY, OPENROUTER_URL, MODELS, TECTONIC_TIMEOUT, IMAGE_RESOLUTION
from logger import logger, log_error_with_context, log_api_call, log_compilation_result
from validators import validate_caption, validate_latex_code, sanitize_caption, get_user_friendly_error, ValidationError
from image_evaluation import ImageEvaluator
from generation_history import history_manager, GenerationRecord
from download_manager import download_manager
from image_analyzer import image_analyzer

# Template LaTeX base
LATEX_TEMPLATE = """\\documentclass{standalone}
\\usepackage{tikz}
\\usepackage{pgfplots}
\\usepackage{amsmath}
\\usepackage{siunitx}
\\pgfplotsset{compat=1.18}

\\begin{document}
\\begin{tikzpicture}
%s
\\end{tikzpicture}
\\end{document}"""

def generate_latex_from_caption(caption, model="claude-3.5-sonnet", max_retries=3):
    """
    Gera código LaTeX a partir de uma legenda usando OpenRouter API com retry

    Args:
        caption (str): Legenda da figura
        model (str): Modelo a ser usado
        max_retries (int): Número máximo de tentativas

    Returns:
        str: Código LaTeX gerado ou mensagem de erro
    """

    # Validar entrada
    is_valid, error_msg = validate_caption(caption)
    if not is_valid:
        logger.warning(f"Validação falhou: {error_msg}")
        return f"❌ {error_msg}"

    # Sanitizar legenda
    caption = sanitize_caption(caption)
    logger.info(f"Processando legenda: {caption[:100]}...")

    prompt = f"""Você é um especialista em LaTeX e TikZ/PGFPlots. Sua tarefa é gerar código LaTeX compilável que represente a seguinte legenda de figura científica:

"{caption}"

INSTRUÇÕES IMPORTANTES:
1. Use apenas TikZ e PGFPlots para criar a visualização
2. Retorne APENAS o código LaTeX compilável dentro do ambiente tikzpicture (sem \\begin{document} ou \\documentclass)
3. Certifique-se de que o código seja sintaticamente correto e compilável
4. Use dados de exemplo realistas para criar gráficos significativos
5. Adicione legendas, rótulos de eixos e título apropriados
6. Use cores e estilos adequados para figuras científicas
7. Inclua coordenadas de dados numéricos específicos, não placeholders

EXEMPLOS DE LEGENDAS E TIPOS DE GRÁFICOS:
- "Gráfico de densidade de partículas vs tempo em escala log-log" → use \\loglogaxis com dados exponenciais
- "Distribuição normal de alturas da população" → use \\addplot com função normal e dados simulados
- "Comparação de métodos A, B e C em precisão" → use \\addplot coordinates com valores específicos
- "Evolução da perda de treinamento ao longo das épocas" → use \\addplot com dados de treinamento

Retorne apenas o conteúdo que deve ir dentro de \\begin{{tikzpicture}}...\\end{{tikzpicture}}:"""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODELS.get(model, MODELS["claude-3.5-sonnet"]),
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 2000,
        "temperature": 0.3
    }

    for attempt in range(max_retries):
        try:
            logger.info(f"Tentativa {attempt + 1}/{max_retries} - Chamando API com modelo {model}")

            response = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=30)
            response.raise_for_status()

            result = response.json()
            latex_code = result['choices'][0]['message']['content'].strip()

            # Limpar markdown
            if latex_code.startswith("```latex"):
                latex_code = latex_code.replace("```latex", "").replace("```", "").strip()
            elif latex_code.startswith("```"):
                latex_code = latex_code.replace("```", "").strip()

            # Validar código LaTeX gerado
            is_valid, error_msg = validate_latex_code(latex_code)
            if not is_valid:
                logger.warning(f"Código LaTeX inválido: {error_msg}")
                if attempt == max_retries - 1:
                    return f"❌ {error_msg}"
                continue

            log_api_call(model, len(caption), success=True)
            logger.info(f"Código LaTeX gerado com sucesso ({len(latex_code)} caracteres)")
            return latex_code

        except requests.exceptions.Timeout:
            logger.warning(f"Timeout na tentativa {attempt + 1}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
                continue
            return "⏱️ Timeout: API não respondeu. Tente novamente."

        except requests.exceptions.ConnectionError:
            logger.error(f"Erro de conexão na tentativa {attempt + 1}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            return "🌐 Erro de conexão. Verifique sua internet."

        except Exception as e:
            log_error_with_context(e, f"Tentativa {attempt + 1}")
            if attempt == max_retries - 1:
                log_api_call(model, len(caption), success=False)
                return get_user_friendly_error(e, "API call")
            time.sleep(1)

    return "❌ Falha após todas as tentativas. Tente novamente mais tarde."

def compile_latex_to_png(latex_code, filename="figure"):
    """
    Compila código LaTeX para PNG usando tectonic com melhor tratamento de erros

    Args:
        latex_code (str): Código LaTeX a ser compilado
        filename (str): Nome base do arquivo

    Returns:
        tuple: (BytesIO buffer or None, error message or None)
    """
    logger.info("Iniciando compilação LaTeX...")

    try:
        # Cria diretório temporário
        with tempfile.TemporaryDirectory() as temp_dir:
            tex_file = os.path.join(temp_dir, f"{filename}.tex")
            pdf_file = os.path.join(temp_dir, f"{filename}.pdf")
            png_file = os.path.join(temp_dir, f"{filename}.png")

            # Salva código LaTeX completo
            full_latex = LATEX_TEMPLATE % latex_code
            with open(tex_file, 'w', encoding='utf-8') as f:
                f.write(full_latex)

            logger.debug(f"Arquivo LaTeX salvo em: {tex_file}")

            # Compila com tectonic
            logger.info("Executando tectonic...")
            result = subprocess.run(
                ['tectonic', tex_file],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=TECTONIC_TIMEOUT
            )

            if result.returncode != 0:
                error_msg = result.stderr.strip()
                logger.error(f"Erro na compilação LaTeX: {error_msg}")
                log_compilation_result(success=False, error_msg=error_msg)

                # Tentar identificar tipo de erro
                if "undefined control sequence" in error_msg.lower():
                    return None, "📄 Erro de sintaxe LaTeX: sequência de controle indefinida."
                elif "missing" in error_msg.lower():
                    return None, "📄 Erro de sintaxe LaTeX: elemento obrigatório ausente."
                elif "timeout" in error_msg.lower():
                    return None, "⏱️ Timeout na compilação. Código LaTeX muito complexo."
                else:
                    return None, f"📄 Erro na compilação: {error_msg[:200]}..."

            logger.info("Compilação LaTeX bem-sucedida")

            # Verificar se PDF foi gerado
            if not os.path.exists(pdf_file):
                return None, "❌ PDF não foi gerado. Verifique o código LaTeX."

            # Converte PDF para PNG usando ImageMagick (via wand)
            logger.info("Convertendo PDF para PNG...")
            try:
                from wand.image import Image as WandImage

                with WandImage(filename=pdf_file, resolution=IMAGE_RESOLUTION) as img:
                    img.format = 'png'
                    img.save(filename=png_file)

                # Verificar se PNG foi gerado
                if not os.path.exists(png_file):
                    return None, "❌ Conversão para PNG falhou."

                # Carrega imagem PIL
                pil_image = Image.open(png_file)

                # Verificar se imagem é válida
                if pil_image.size[0] == 0 or pil_image.size[1] == 0:
                    return None, "❌ Imagem gerada tem tamanho zero."

                # Salva em buffer para retornar
                img_buffer = io.BytesIO()
                pil_image.save(img_buffer, format='PNG')
                img_buffer.seek(0)

                log_compilation_result(success=True)
                logger.info(f"Imagem PNG gerada com sucesso: {pil_image.size} pixels")
                return img_buffer, None

            except ImportError:
                logger.error("Wand/ImageMagick não instalado")
                return None, "❌ ImageMagick não encontrado. Instale com: pip install wand"
            except Exception as e:
                logger.error(f"Erro na conversão para PNG: {str(e)}")
                return None, f"❌ Erro na conversão para imagem: {str(e)}"

    except subprocess.TimeoutExpired:
        logger.error("Timeout na compilação LaTeX")
        return None, "⏱️ Timeout na compilação. Código LaTeX muito complexo."

    except OSError as e:
        logger.error(f"Erro de sistema de arquivos: {str(e)}")
        return None, "💽 Erro de sistema de arquivos. Verifique permissões."

    except Exception as e:
        log_error_with_context(e, "compilação LaTeX")
        return None, get_user_friendly_error(e, "compilação")

def process_caption(caption, model, target_image=None, progress=gr.Progress()):
    """
    Função principal que processa a legenda com feedback de progresso

    Args:
        caption (str): Legenda da figura
        model (str): Modelo LLM a usar
        target_image: Imagem alvo para comparação (opcional)
        progress: Objeto de progresso do Gradio
    """
    logger.info(f"Iniciando processamento de legenda com modelo {model}")

    if not caption.strip():
        return "⚠️ Por favor, insira uma legenda.", None, None, None

    evaluator = ImageEvaluator()

    try:
        # Passo 1: Validação inicial
        progress(0.1, "🔍 Validando entrada...")
        logger.info("Iniciando validação da entrada")

        # Passo 2: Geração de código LaTeX
        progress(0.3, "🤖 Gerando código LaTeX via API...")
        latex_code = generate_latex_from_caption(caption, model)

        if latex_code.startswith("❌") or latex_code.startswith("⏱️") or latex_code.startswith("🌐"):
            logger.error(f"Falha na geração: {latex_code}")
            return latex_code, None, None, None

        logger.info("Código LaTeX gerado com sucesso")

        # Passo 3: Compilação LaTeX
        progress(0.7, "📄 Compilando LaTeX...")
        img_buffer, error = compile_latex_to_png(latex_code)

        if error:
            logger.error(f"Falha na compilação: {error}")
            return f"✅ Código LaTeX gerado, mas erro na renderização: {error}", latex_code, None, None

        # Passo 4: Avaliação de similaridade (se imagem alvo fornecida)
        similarity_report = None
        if target_image is not None:
            progress(0.9, "📊 Avaliando similaridade visual...")
            logger.info("Iniciando avaliação de similaridade")

            # Converter buffer da imagem gerada para PIL
            img_buffer.seek(0)
            generated_pil = Image.open(img_buffer)

            # Avaliar similaridade
            metrics = evaluator.evaluate_similarity(generated_pil, target_image)

            # Gerar relatório
            similarity_report = evaluator.get_similarity_report(metrics)
            logger.info("Avaliação de similaridade concluída")

        # Passo 5: Finalização
        progress(1.0, "✅ Processamento concluído!")
        logger.info("Processamento concluído com sucesso")

        # Salvar no histórico
        similarity_metrics = None
        if similarity_report and target_image:
            # Extrair métricas do relatório de similaridade
            similarity_metrics = {}
            if "SSIM:" in similarity_report:
                try:
                    ssim_part = similarity_report.split("SSIM:")[1].split()[0]
                    similarity_metrics['ssim'] = float(ssim_part)
                except:
                    pass
            if "MSE:" in similarity_report:
                try:
                    mse_part = similarity_report.split("MSE:")[1].split()[0]
                    similarity_metrics['mse'] = float(mse_part)
                except:
                    pass
            if "PSNR:" in similarity_report:
                try:
                    psnr_part = similarity_report.split("PSNR:")[1].split()[0]
                    similarity_metrics['psnr'] = float(psnr_part)
                except:
                    pass

        # Adicionar ao histórico
        record = history_manager.add_generation(
            caption=caption,
            model=model,
            latex_code=latex_code,
            image_buffer=img_buffer,
            similarity_metrics=similarity_metrics
        )

        status_msg = f"🎉 Sucesso! Figura gerada (ID: {record.id[:8]}...)."
        if similarity_report:
            status_msg += " Similaridade avaliada com imagem alvo."

        return status_msg, latex_code, img_buffer, similarity_report

    except Exception as e:
        log_error_with_context(e, "processamento principal")
        error_msg = get_user_friendly_error(e, "processamento")
        logger.error(f"Erro geral no processamento: {error_msg}")
        return f"❌ Erro inesperado: {error_msg}", None, None, None

def get_history_summary():
    """Retorna resumo do histórico de gerações"""
    records = history_manager.get_recent_generations(5)
    stats = history_manager.get_stats()

    if not records:
        return "📭 Nenhum histórico encontrado. Gere sua primeira figura!"

    summary = f"📊 **Histórico de Gerações**\n\n"
    summary += f"Total: {stats['total_generations']} gerações\n"
    summary += f"Modelos usados: {', '.join(stats['models_used'])}\n\n"

    summary += "**Últimas gerações:**\n"
    for i, record in enumerate(records, 1):
        summary += f"{i}. {record.get_summary()}\n"

    return summary

def download_latex_file(record_id):
    """Prepara download do código LaTeX"""
    try:
        filepath = history_manager.export_latex_file(record_id)
        if filepath:
            return filepath
        else:
            return None
    except Exception as e:
        logger.error(f"Erro no download LaTeX: {e}")
        return None

def download_image_file(record_id):
    """Prepara download da imagem"""
    try:
        filepath = history_manager.export_image_file(record_id)
        if filepath:
            return filepath
        else:
            return None
    except Exception as e:
        logger.error(f"Erro no download da imagem: {e}")
        return None

def create_project_bundle(record_id):
    """Cria bundle completo do projeto"""
    try:
        record = history_manager.get_generation_by_id(record_id)
        if not record:
            return None

        # Preparar metadados
        metadata = {
            'caption': record.caption,
            'model': record.model,
            'timestamp': record.timestamp.isoformat(),
            'similarity_metrics': record.similarity_metrics
        }

        # Criar bundle
        image_buffer = None
        if record.image_data:
            import base64
            image_bytes = base64.b64decode(record.image_data)
            image_buffer = io.BytesIO(image_bytes)

        bundle_path = download_manager.create_project_bundle(
            latex_code=record.latex_code,
            image_buffer=image_buffer,
            metadata=metadata,
            filename_prefix=f"latex_figure_{record.id[:8]}"
        )

        return bundle_path

    except Exception as e:
        logger.error(f"Erro ao criar bundle: {e}")
        return None

def analyze_image_for_latex(image, model="gemini-flash"):
    """Analisa imagem e extrai informações para geração de LaTeX"""
    if image is None:
        return "⚠️ Por favor, faça upload de uma imagem para analisar.", gr.Button(visible=False)

    try:
        logger.info(f"Analisando imagem com modelo {model}")

        # Analisar imagem
        analysis = image_analyzer.analyze_image(image, model=model)

        if not analysis:
            return "❌ Erro na análise da imagem. Tente novamente.", gr.Button(visible=False)

        if analysis.startswith("Erro"):
            return f"❌ {analysis}", gr.Button(visible=False)

        # Retornar análise e mostrar botão de geração
        return f"✅ Análise concluída:\n\n{analysis}", gr.Button(visible=True)

    except Exception as e:
        logger.error(f"Erro na análise de imagem: {e}")
        return f"❌ Erro inesperado: {str(e)}", gr.Button(visible=False)

def generate_latex_from_image_analysis(analysis_text, model="claude-3.5-sonnet"):
    """Gera LaTeX a partir da análise de imagem"""
    if not analysis_text or analysis_text.startswith("❌") or analysis_text.startswith("⚠️"):
        return "❌ Nenhuma análise válida disponível.", None, None, None

    try:
        # Extrair a parte da análise (remover o prefixo)
        if analysis_text.startswith("✅ Análise concluída:\n\n"):
            clean_analysis = analysis_text.replace("✅ Análise concluída:\n\n", "")
        else:
            clean_analysis = analysis_text

        # Criar legenda baseada na análise
        caption = f"Gráfico baseado na análise: {clean_analysis[:100]}..."

        # Usar a função existente de processamento
        return process_caption(caption, model, None, gr.Progress())

    except Exception as e:
        logger.error(f"Erro na geração de LaTeX a partir da análise: {e}")
        return f"❌ Erro na geração: {str(e)}", None, None, None

# Interface Gradio
def create_interface():
    with gr.Blocks(title="Gerador de Figuras LaTeX", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 📊 Gerador de Figuras LaTeX a partir de Legendas")
        gr.Markdown("Transforme legendas de papers científicos em figuras LaTeX compiláveis usando IA")
        gr.Markdown("---")

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 📝 Entrada")

                caption_input = gr.Textbox(
                    label="Legenda da Figura",
                    placeholder="Ex: Gráfico de densidade de partículas vs tempo em escala log-log",
                    lines=4,
                    info="Digite uma legenda descritiva de uma figura científica"
                )

                model_selector = gr.Dropdown(
                    choices=list(MODELS.keys()),
                    value="claude-3.5-sonnet",
                    label="🤖 Modelo LLM",
                    info="Claude 3.5 Sonnet é recomendado para melhor qualidade"
                )

                # Upload opcional de imagem alvo
                with gr.Accordion("🎯 Imagem Alvo (Opcional)", open=False):
                    gr.Markdown("Faça upload de uma imagem de referência para avaliar similaridade visual")
                    target_image_input = gr.Image(
                        label="Imagem de referência",
                        type="pil",
                        height=200
                    )
                    gr.Markdown("*Upload uma imagem PNG/JPG para comparar com a figura gerada*")

                with gr.Row():
                    generate_btn = gr.Button("🚀 Gerar Figura", variant="primary", size="lg")
                    clear_btn = gr.Button("🗑️ Limpar", variant="secondary")

            with gr.Column(scale=2):
                gr.Markdown("### 📊 Resultados")

                status_output = gr.Textbox(
                    label="📋 Status do Processamento",
                    interactive=False,
                    lines=2
                )

                with gr.Tabs():
                    with gr.TabItem("📄 Código LaTeX"):
                        latex_output = gr.Code(
                            label="",
                            language="latex",
                            lines=20
                        )

                    with gr.TabItem("🖼️ Imagem Renderizada"):
                        image_output = gr.Image(
                            label=""
                        )

                    with gr.TabItem("📊 Avaliação Visual"):
                        similarity_output = gr.Markdown(
                            label="",
                            value="Nenhuma avaliação disponível. Faça upload de uma imagem alvo para comparar."
                        )

                    with gr.TabItem("📚 Histórico"):
                        history_output = gr.Markdown(
                            label="",
                            value=get_history_summary()
                        )
                        refresh_history_btn = gr.Button("🔄 Atualizar Histórico", size="sm")
                        clear_history_btn = gr.Button("🗑️ Limpar Histórico", variant="secondary", size="sm")

                    with gr.TabItem("🔍 Análise de Imagem"):
                        gr.Markdown("**Analise imagens existentes e gere LaTeX automaticamente**")

                        with gr.Row():
                            with gr.Column():
                                analysis_image_input = gr.Image(
                                    label="Imagem para analisar",
                                    type="pil",
                                    height=250
                                )
                                analysis_model_selector = gr.Dropdown(
                                    choices=["gemini-flash", "gpt-4-vision"],
                                    value="gemini-flash",
                                    label="🤖 Modelo de Visão"
                                )
                                analyze_btn = gr.Button("🔍 Analisar Imagem", variant="secondary")

                            with gr.Column():
                                analysis_output = gr.Textbox(
                                    label="📝 Análise da Imagem",
                                    lines=8,
                                    interactive=False
                                )
                                generate_from_analysis_btn = gr.Button(
                                    "🎨 Gerar LaTeX da Imagem",
                                    variant="primary",
                                    visible=False
                                )

        # Informações adicionais
        gr.Markdown("### ℹ️ Informações")
        with gr.Accordion("Sobre o processamento", open=False):
            gr.Markdown("""
            **Como funciona:**
            1. **Validação**: Verifica se a legenda é adequada
            2. **Geração**: Envia para OpenRouter API (com retry automático)
            3. **Compilação**: Usa Tectonic para compilar LaTeX → PDF
            4. **Renderização**: Converte PDF para PNG usando ImageMagick
            5. **Avaliação** (opcional): Compara com imagem alvo usando SSIM, MSE, PSNR

            **Modelos disponíveis:**
            - **Claude 3.5 Sonnet**: Melhor qualidade, mais confiável
            - **GPT-4**: Boa alternativa, mais rápido
            - **Claude 3 Haiku**: Mais rápido, menor custo
            - **GPT-3.5 Turbo**: Opção econômica

            **Métricas de Similaridade:**
            - **SSIM**: Similaridade estrutural (0-1, 1=perfeita)
            - **MSE**: Erro quadrático médio (menor=melhor)
            - **PSNR**: Relação sinal-ruído (maior=melhor)
            - **pHash**: Hash perceptual (distância menor=mais similar)
            """)

        # Exemplos
        gr.Markdown("### 💡 Exemplos de uso")
        gr.Examples(
            examples=[
                "Gráfico de densidade de partículas vs tempo em escala log-log",
                "Distribuição normal da altura da população brasileira",
                "Comparação da precisão entre métodos A, B e C em diferentes datasets",
                "Evolução da perda de treinamento ao longo das épocas",
                "Diagrama de dispersão entre variáveis X e Y com correlação",
                "Histograma das notas dos alunos em estatística",
                "Gráfico de barras mostrando vendas por região"
            ],
            inputs=caption_input,
            label="Clique em um exemplo para testar:"
        )

        # Função para limpar
        def clear_all():
            return "", "", None, "Nenhuma avaliação disponível. Faça upload de uma imagem alvo para comparar.", get_history_summary(), None

        # Função para atualizar histórico
        def refresh_history():
            return get_history_summary()

        def clear_history():
            history_manager.clear_history()
            return "🗑️ Histórico limpo com sucesso!", get_history_summary()

        # Conecta eventos
        generate_btn.click(
            fn=process_caption,
            inputs=[caption_input, model_selector, target_image_input],
            outputs=[status_output, latex_output, image_output, similarity_output, history_output, analysis_output]
        )

        clear_btn.click(
            fn=clear_all,
            outputs=[caption_input, status_output, image_output, similarity_output, history_output, analysis_output]
        )

        refresh_history_btn.click(
            fn=refresh_history,
            outputs=history_output
        )

        clear_history_btn.click(
            fn=lambda: (clear_history()[0], clear_history()[1]),
            outputs=[status_output, history_output]
        )

        # Eventos de análise de imagem
        analyze_btn.click(
            fn=analyze_image_for_latex,
            inputs=[analysis_image_input, analysis_model_selector],
            outputs=[analysis_output, generate_from_analysis_btn]
        )

        generate_from_analysis_btn.click(
            fn=generate_latex_from_image_analysis,
            inputs=[analysis_output, model_selector],
            outputs=[status_output, latex_output, image_output, similarity_output]
        )

    return interface

if __name__ == "__main__":
    from config import GRADIO_PORT, GRADIO_SHARE
    interface = create_interface()
    interface.launch(server_port=GRADIO_PORT, share=GRADIO_SHARE)
