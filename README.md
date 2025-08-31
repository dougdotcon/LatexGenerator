# 📊 Gerador de Figuras LaTeX - MVP

Sistema que gera figuras LaTeX compiláveis a partir de legendas de papers científicos usando IA via OpenRouter API.

## 🚀 Funcionalidades

- ✅ Geração de código LaTeX usando Claude 3.5 Sonnet via OpenRouter
- ✅ Compilação automática com Tectonic
- ✅ Renderização para PNG
- ✅ Interface web simples com Gradio
- 🔄 Avaliação visual SSIM (próxima versão)
- 🎨 Pós-processamento com Nano Banana (planejado)

## 🛠️ Instalação

### Método 1: Instalação Automática (Recomendado)

1. **Clone/prepare o ambiente:**
   ```bash
   cd latex_mvp
   ```

2. **Execute o script de configuração automática:**
   ```bash
   python setup.py
   ```

   Este script irá:
   - ✅ Verificar versão do Python
   - ✅ Configurar arquivo .env
   - ✅ Instalar dependências Python
   - ✅ Verificar ferramentas externas
   - ✅ Testar funcionalidades básicas

### Método 2: Instalação Manual

1. **Configure o ambiente:**
   ```bash
   cd latex_mvp
   ```

2. **Configure variáveis de ambiente:**
   ```bash
   # Copie o arquivo de exemplo
   cp .env.example .env

   # Edite o arquivo .env com suas chaves
   # NOTEPAD .env  # ou seu editor preferido
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Instale Tectonic (compilador LaTeX):**
   - **Windows**: Baixe o executável de https://tectonic-typesetting.github.io/
   - Adicione ao PATH do sistema
   - Ou via Chocolatey: `choco install tectonic`

5. **Instale ImageMagick (para conversão PDF→PNG):**
   - **Windows**: Baixe de https://imagemagick.org/script/download.php#windows
   - Durante instalação, marque "Install legacy utilities (e.g. convert)"
   - Ou via Chocolatey: `choco install imagemagick`

## 🎯 Como Usar

1. **Execute a aplicação:**
   ```bash
   python app.py
   ```

2. **Abra no navegador:**
   - Acesse: http://localhost:7860

3. **Funcionalidades principais:**

#### 📝 **Geração por Legenda**
- Digite uma legenda descritiva
- Escolha modelo LLM (Claude 3.5 Sonnet recomendado)
- Opcional: Upload imagem alvo para avaliação SSIM
- Exemplos:
  - "Gráfico de densidade de partículas vs tempo em escala log-log"
  - "Distribuição normal da altura da população brasileira"
  - "Comparação da precisão entre métodos A, B e C"

#### 🔍 **Análise de Imagem (NOVO!)**
- Upload uma imagem de gráfico existente
- Sistema analisa automaticamente com Gemini Vision
- Descreve tipo de gráfico, eixos, cores, estilo
- Gera código LaTeX baseado na análise
- Suporte para múltiplos formatos de imagem

## 🏗️ Arquitetura

### Fluxo Principal:
```
Legenda → OpenRouter API → Código LaTeX → Tectonic → PDF → Wand → PNG → Gradio UI
```

### Fluxo de Análise de Imagem:
```
Imagem → Gemini Vision → Análise → OpenRouter API → Código LaTeX → Render → UI
```

### Sistema de Avaliação:
```
Imagem Gerada + Imagem Alvo → SSIM/MSE/PSNR/pHash → Relatório de Similaridade
```

## 📋 Stack Tecnológico

- **Frontend/UI**: Gradio
- **Backend**: Python 3.8+
- **LLM API**: OpenRouter (Claude 3.5 Sonnet, GPT-4, etc.)
- **Visão Computacional**: OpenRouter (Gemini 2.5 Flash, GPT-4 Vision)
- **Compilação LaTeX**: Tectonic
- **Processamento de Imagem**: Wand/Pillow/OpenCV
- **Avaliação Visual**: scikit-image (SSIM/MSE/PSNR/pHash)
- **Histórico**: JSON persistente
- **Downloads**: Sistema de arquivos temporários

## 🔧 Configuração

A API key do OpenRouter já está configurada no código. Para usar outros modelos:

```python
# No arquivo app.py, linha ~18
model="openai/gpt-4"  # ou "anthropic/claude-3-haiku", etc.
```

## 📈 Roadmap

### ✅ Versão Atual (v0.1)
- Interface básica Gradio
- Integração OpenRouter
- Compilação LaTeX básica
- Renderização PNG

### 🔄 Próximas Versões
- **v0.2**: Avaliação SSIM e upload de imagem-alvo
- **v0.3**: Integração Nano Banana para estilização
- **v0.4**: Melhorias na UI e histórico de gerações

## 🤝 Contribuição

Para melhorias:
1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📝 Licença

Este projeto é para fins educacionais e de pesquisa.

---

**Desenvolvido com ❤️ para facilitar a criação de figuras científicas em LaTeX**
