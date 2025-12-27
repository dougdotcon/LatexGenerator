# LaTeXGeneratorAI

A professional system that generates compilable LaTeX figures for scientific papers using AI via OpenRouter API. It features automated compilation with Tectonic, rendering to PNG, and a web interface powered by Gradio.

## 🚀 Key Features

- ✅ **AI-Powered Generation**: Uses Claude 3.5 Sonnet via OpenRouter to generate LaTeX code from captions
- ✅ **Automated Compilation**: Compiles LaTeX to PDF via Tectonic, then converts to PNG via ImageMagick
- ✅ **Image Analysis**: Upload existing charts for analysis with Gemini Vision, generating LaTeX based on visual inspection
- ✅ **Web Interface**: Simple Gradio UI for easy interaction
- ✅ **Visual Evaluation**: SSIM/MSE comparison between generated and target images (planned for next version)

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- Tectonic (LaTeX compiler)
- ImageMagick (for PDF to PNG conversion)

### Method 1: Automatic Setup (Recommended)

1. **Navigate to the project directory:**
   bash
   cd latex_generator_ai
   

2. **Run the setup script:**
   bash
   python setup.py
   

   The script will:
   - Verify Python version
   - Configure environment variables
   - Install Python dependencies
   - Verify external tools (Tectonic, ImageMagick)
   - Run basic functionality tests

### Method 2: Manual Setup

1. **Clone the repository:**
   bash
   git clone <repository-url>
   cd latex_generator_ai
   

2. **Configure environment variables:**
   bash
   cp .env.example .env
   # Edit .env with your API keys and settings
   

3. **Install Python dependencies:**
   bash
   pip install -r requirements.txt
   

4. **Install Tectonic:**
   - **Windows**: Download from https://tectonic-typesetting.github.io/ or `choco install tectonic`
   - **macOS**: `brew install tectonic`
   - **Linux**: Use your package manager (e.g., `apt install tectonic`)

5. **Install ImageMagick:**
   - **Windows**: Download from https://imagemagick.org/script/download.php (enable legacy utilities)
   - **macOS**: `brew install imagemagick`
   - **Linux**: `sudo apt install imagemagick`

## 🎯 Usage

1. **Start the application:**
   bash
   python app.py
   

2. **Open your browser:**
   - Navigate to: http://localhost:7860

3. **Main Features:**

### 📝 **Caption-Based Generation**
- Enter a descriptive caption for your figure
- Select LLM model (Claude 3.5 Sonnet recommended)
- Optional: Upload a target image for SSIM evaluation
- Example captions:
  - "Particle density vs time plot in log-log scale"
  - "Normal distribution of Brazilian population height"
  - "Accuracy comparison between methods A, B and C"

### 🔍 **Image Analysis**
- Upload an existing chart image
- System automatically analyzes it with Gemini Vision
- Describes chart type, axes, colors, and style
- Generates LaTeX code based on the analysis
- Supports multiple image formats (PNG, JPG, JPEG)

## 🏗️ Architecture

### Main Flow:

Caption → OpenRouter API → LaTeX Code → Tectonic → PDF → ImageMagick → PNG → Gradio UI


### Image Analysis Flow:

Image → Gemini Vision → Analysis → OpenRouter API → LaTeX Code → Render → UI


### Evaluation Flow (Planned):

Generated Image + Target Image → SSIM/MSE/PSNR/pHash → Similarity Report


## 📋 Technology Stack

- **Frontend/UI**: Gradio
- **Backend**: Python 3.8+
- **LLM API**: OpenRouter (Claude 3.5 Sonnet, GPT-4o, etc.)
- **Vision API**: Gemini Vision Pro
- **LaTeX Compilation**: Tectonic
- **Image Conversion**: ImageMagick/Wand
- **Image Analysis**: SSIM, MSE, PSNR, pHash

## ⚙️ Configuration

The `.env` file should contain:

env
# OpenRouter API Key (required)
OPENROUTER_API_KEY=your_key_here

# Optional: Gemini API Key for image analysis
GEMINI_API_KEY=your_gemini_key_here

# Optional: Custom settings
# TECTONIC_PATH=/path/to/tectonic
# IMAGEMAGICK_PATH=/path/to/imagemagick


## 📦 Requirements

See `requirements.txt` for full list. Key dependencies:

- `gradio` for UI
- `openrouter` (or generic OpenAI-compatible client)
- `google-generativeai` for Gemini Vision
- `wand` or `Pillow` for image processing
- `python-dotenv` for environment management

## 🤝 Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guide
- Add tests for new features
- Update documentation

## 📄 License

[Add your license information here]

## 🆘 Support

For issues or questions:
- Check the logs in the console
- Verify API keys in `.env`
- Ensure Tectonic and ImageMagick are in your system PATH