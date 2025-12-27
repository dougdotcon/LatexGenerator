# LaTeXGeneratorAI

Um sistema profissional que gera figuras LaTeX compiláveis para artigos científicos usando IA via API da OpenRouter. Ele possui compilação automática com Tectonic, renderização para PNG e uma interface web simplificada via Gradio.

## 🚀 Funcionalidades

- ✅ **Geração via IA**: Utiliza Claude 3.5 Sonnet via OpenRouter para gerar código LaTeX a partir de legendas
- ✅ **Compilação Automática**: Compila LaTeX para PDF via Tectonic e converte para PNG via ImageMagick
- ✅ **Análise de Imagem**: Faça upload de gráficos existentes para análise com Gemini Vision, gerando LaTeX baseado na inspeção visual
- ✅ **Interface Web**: Interface simples com Gradio para interação fácil
- ✅ **Avaliação Visual**: Comparação SSIM/MSE entre imagens geradas e alvo (planejado para próxima versão)

## 🛠️ Instalação

### Pré-requisitos

- Python 3.8 ou superior
- Tectonic (compilador LaTeX)
- ImageMagick (para conversão de PDF para PNG)

### Método 1: Instalação Automática (Recomendado)

1. **Navegue até o diretório do projeto:**
   bash
   cd latex_generator_ai
   

2. **Execute o script de configuração:**
   bash
   python setup.py
   

   O script irá:
   - Verificar a versão do Python
   - Configurar variáveis de ambiente
   - Instalar dependências Python
   - Verificar ferramentas externas (Tectonic, ImageMagick)
   - Executar testes básicos de funcionalidade

### Método 2: Instalação Manual

1. **Clone o repositório:**
   bash
   git clone <url-do-repositorio>
   cd latex_generator_ai
   

2. **Configure as variáveis de ambiente:**
   bash
   cp .env.example .env
   # Edite o .env com suas chaves de API e configurações
   

3. **Instale as dependências Python:**
   bash
   pip install -r requirements.txt
   

4. **Instale o Tectonic:**
   - **Windows**: Baixe de https://tectonic-typesetting.github.io/ ou `choco install tectonic`
   - **macOS**: `brew install tectonic`
   - **Linux**: Use seu gerenciador de pacotes (ex: `apt install tectonic`)

5. **Instale o ImageMagick:**
   - **Windows**: Baixe de https://imagemagick.org/script/download.php (ative utilitários legados)
   - **macOS**: `brew install imagemagick`
   - **Linux**: `sudo apt install imagemagick`

## 🎯 Como Usar

1. **Inicie a aplicação:**
   bash
   python app.py
   

2. **Abra seu navegador:**
   - Acesse: http://localhost:7860

3. **Principais Funcionalidades:**

### 📝 **Geração por Legenda**
- Digite uma legenda descritiva para sua figura
- Selecione o modelo LLM (Claude 3.5 Sonnet recomendado)
- Opcional: Faça upload de uma imagem alvo para avaliação SSIM
- Exemplos de legendas:
  - "Gráfico de densidade de partículas vs tempo em escala log-log"
  - "Distribuição normal da altura da população brasileira"
  - "Comparação da precisão entre métodos A, B e C"

### 🔍 **Análise de Imagem**
- Faça upload de uma imagem de gráfico existente
- O sistema analisa automaticamente com Gemini Vision
- Descreve tipo de gráfico, eixos, cores e estilo
- Gera código LaTeX baseado na análise
- Suporta múltiplos formatos de imagem (PNG, JPG, JPEG)

## 🏗️ Arquitetura

### Fluxo Principal:

Legenda → OpenRouter API → Código LaTeX → Tectonic → PDF → ImageMagick → PNG → Gradio UI


### Fluxo de Análise de Imagem:

Imagem → Gemini Vision → Análise → OpenRouter API → Código LaTeX → Render → UI


### Fluxo de Avaliação (Planejado):

Imagem Gerada + Imagem Alvo → SSIM/MSE/PSNR/pHash → Relatório de Similaridade


## 📋 Stack Tecnológico

- **Frontend/UI**: Gradio
- **Backend**: Python 3.8+
- **API LLM**: OpenRouter (Claude 3.5 Sonnet, GPT-4o, etc.)
- **API de Visão**: Gemini Vision Pro
- **Compilação LaTeX**: Tectonic
- **Conversão de Imagem**: ImageMagick/Wand
- **Análise de Imagem**: SSIM, MSE, PSNR, pHash

## ⚙️ Configuração

O arquivo `.env` deve conter:

env
# Chave da OpenRouter API (obrigatório)
OPENROUTER_API_KEY=sua_chave_aqui

# Opcional: Chave da Gemini para análise de imagem
GEMINI_API_KEY=sua_chave_gemini_aqui

# Opcional: Configurações personalizadas
# TECTONIC_PATH=/caminho/para/tectonic
# IMAGEMAGICK_PATH=/caminho/para/imagemagick


## 📦 Requisitos

Veja `requirements.txt` para a lista completa. Dependências principais:

- `gradio` para interface
- `openrouter` (ou cliente compatível com OpenAI)
- `google-generativeai` para Gemini Vision
- `wand` ou `Pillow` para processamento de imagem
- `python-dotenv` para gerenciamento de ambiente

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor, certifique-se de:
- O código segue o guia de estilo PEP 8
- Adicione testes para novas funcionalidades
- Atualize a documentação

## 📄 Licença

[Adicione informações de licença aqui]

## 🆘 Suporte

Para problemas ou dúvidas:
- Verifique os logs no console
- Confira as chaves de API no `.env`
- Garanta que Tectonic e ImageMagick estão no PATH do sistema