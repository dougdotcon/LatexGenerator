import base64
import io
from typing import Dict, List, Optional, Any
import requests
from PIL import Image
from logger import logger
from config import OPENROUTER_API_KEY, OPENROUTER_URL

class ImageAnalyzer:
    """Analisador de imagens usando modelos de visão computacional via OpenRouter"""

    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.base_url = OPENROUTER_URL

        # Modelos disponíveis para análise de imagem
        self.vision_models = {
            "gemini-flash": "google/gemini-2.5-flash-image-preview:free",
            "gemini-pro": "google/gemini-2.5-pro-preview",
            "gpt-4-vision": "openai/gpt-4-vision-preview",
            "claude-3-haiku": "anthropic/claude-3-haiku",  # Suporte limitado a imagens
        }

    def encode_image_to_base64(self, image: Image.Image, format: str = "PNG") -> str:
        """Converte imagem PIL para base64"""
        try:
            buffer = io.BytesIO()
            image.save(buffer, format=format)
            buffer.seek(0)
            image_data = buffer.getvalue()
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            logger.error(f"Erro ao codificar imagem: {e}")
            return None

    def analyze_image(self, image: Image.Image, prompt: str = None,
                     model: str = "gemini-flash") -> Optional[str]:
        """
        Analisa imagem usando modelo de visão computacional

        Args:
            image: Imagem PIL para analisar
            prompt: Prompt personalizado (opcional)
            model: Modelo a usar

        Returns:
            str: Análise da imagem ou None se erro
        """

        if model not in self.vision_models:
            logger.error(f"Modelo não suportado: {model}")
            return None

        if prompt is None:
            prompt = """Analise esta imagem e descreva detalhadamente:
1. Tipo de gráfico/visualização (barras, linhas, dispersão, etc.)
2. Eixos X e Y (rótulos, unidades, escalas)
3. Elementos principais (linhas, pontos, legendas)
4. Estilo e cores usados
5. Qualquer texto ou rótulos visíveis
6. Características especiais (log scale, grid, etc.)

Forneça uma descrição completa que possa ser usada para recriar esta visualização."""

        try:
            # Codificar imagem
            image_base64 = self.encode_image_to_base64(image)
            if not image_base64:
                return None

            # Preparar mensagem
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ]

            # Fazer chamada para API
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.vision_models[model],
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.1
            }

            logger.info(f"Analisando imagem com modelo {model}")
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()

            result = response.json()
            analysis = result['choices'][0]['message']['content']

            logger.info(f"Análise de imagem concluída ({len(analysis)} caracteres)")
            return analysis

        except requests.exceptions.Timeout:
            logger.error("Timeout na análise de imagem")
            return "Erro: Timeout na análise da imagem"
        except Exception as e:
            logger.error(f"Erro na análise de imagem: {e}")
            return f"Erro na análise: {str(e)}"

    def extract_chart_metadata(self, image: Image.Image) -> Dict[str, Any]:
        """
        Extrai metadados específicos de gráficos da imagem

        Args:
            image: Imagem do gráfico

        Returns:
            dict: Metadados extraídos
        """

        prompt = """Extraia metadados específicos deste gráfico/visualização:

FORMATO JSON:
{
  "chart_type": "bar|line|scatter|pie|histogram|boxplot|heatmap",
  "x_axis": {
    "label": "rótulo do eixo X",
    "unit": "unidade (se aplicável)",
    "scale": "linear|log|semilog"
  },
  "y_axis": {
    "label": "rótulo do eixo Y",
    "unit": "unidade (se aplicável)",
    "scale": "linear|log|semilog"
  },
  "title": "título do gráfico (se houver)",
  "legend": ["item1", "item2", "item3"],
  "colors": ["cor1", "cor2", "cor3"],
  "data_points": "estimativa de número de pontos",
  "style": "academic|business|technical|simple"
}

Retorne apenas o JSON válido."""

        analysis = self.analyze_image(image, prompt)
        if not analysis:
            return {}

        try:
            # Tentar extrair JSON da resposta
            import json
            import re

            # Procurar por bloco JSON na resposta
            json_match = re.search(r'\{.*\}', analysis, re.DOTALL)
            if json_match:
                metadata = json.loads(json_match.group())
                logger.info("Metadados extraídos com sucesso")
                return metadata
            else:
                logger.warning("Não foi possível extrair JSON da resposta")
                return {"raw_analysis": analysis}

        except Exception as e:
            logger.error(f"Erro ao processar metadados: {e}")
            return {"raw_analysis": analysis}

    def generate_latex_from_image(self, image: Image.Image, model: str = "gemini-flash") -> Optional[str]:
        """
        Gera código LaTeX diretamente da análise de imagem

        Args:
            image: Imagem para analisar
            model: Modelo de visão a usar

        Returns:
            str: Código LaTeX gerado
        """

        prompt = """Analise esta imagem de gráfico/visualização e gere código LaTeX compilável usando TikZ/PGFPlots que recrie esta visualização.

INSTRUÇÕES IMPORTANTES:
1. Use apenas TikZ e PGFPlots
2. Retorne APENAS o código LaTeX dentro de \\begin{tikzpicture}...\\end{tikzpicture}
3. Inclua dados de exemplo realistas baseados na imagem
4. Adicione rótulos, legendas e título apropriados
5. Use cores e estilos similares aos da imagem
6. Certifique-se de que o código seja compilável

Código LaTeX:"""

        return self.analyze_image(image, prompt, model)

    def compare_images(self, image1: Image.Image, image2: Image.Image,
                      model: str = "gemini-flash") -> Optional[str]:
        """
        Compara duas imagens e descreve diferenças

        Args:
            image1: Primeira imagem
            image2: Segunda imagem
            model: Modelo a usar

        Returns:
            str: Comparação das imagens
        """

        # Preparar imagens para análise
        img1_b64 = self.encode_image_to_base64(image1)
        img2_b64 = self.encode_image_to_base64(image2)

        if not img1_b64 or not img2_b64:
            return "Erro ao processar imagens para comparação"

        prompt = """Compare estas duas imagens de gráficos/visualizações e descreva:

1. Diferenças visuais principais
2. Similaridades estruturais
3. Diferenças em layout e design
4. Elementos únicos em cada imagem
5. Qualidade relativa de cada visualização

Forneça uma análise detalhada:"""

        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{img1_b64}"
                        }
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{img2_b64}"
                        }
                    }
                ]
            }
        ]

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": self.vision_models[model],
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.1
            }

            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()

            result = response.json()
            comparison = result['choices'][0]['message']['content']

            return comparison

        except Exception as e:
            logger.error(f"Erro na comparação de imagens: {e}")
            return f"Erro na comparação: {str(e)}"

# Instância global do analisador
image_analyzer = ImageAnalyzer()
