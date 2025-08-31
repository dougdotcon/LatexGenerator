#!/usr/bin/env python3
"""
Script de configuração inicial do projeto LaTeX Generator
"""

import os
import shutil
import subprocess
import sys

def check_python_version():
    """Verifica a versão do Python"""
    print("🐍 Verificando versão do Python...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Versão mínima requerida: 3.8")
        return False

def check_env_file():
    """Verifica se o arquivo .env existe e está configurado"""
    print("\n🔧 Verificando arquivo .env...")

    env_file = ".env"
    env_example = ".env.example"

    if not os.path.exists(env_file):
        if os.path.exists(env_example):
            print("📋 Arquivo .env não encontrado, mas .env.example existe")
            response = input("Deseja copiar .env.example para .env? (s/n): ").strip().lower()
            if response in ['s', 'sim', 'y', 'yes']:
                shutil.copy2(env_example, env_file)
                print("✅ Arquivo .env criado a partir do exemplo")
                print("⚠️  IMPORTANTE: Edite o arquivo .env com suas chaves reais!")
                return False
            else:
                print("❌ Arquivo .env necessário para continuar")
                return False
        else:
            print("❌ Arquivos .env e .env.example não encontrados")
            return False

    # Verificar se as configurações essenciais estão presentes
    from dotenv import load_dotenv
    load_dotenv(env_file)

    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key or api_key.startswith("sk-or-v1-xxxxx"):
        print("❌ OPENROUTER_API_KEY não configurada no .env")
        print("   Edite o arquivo .env com sua chave real do OpenRouter")
        return False

    print("✅ Arquivo .env configurado corretamente")
    return True

def install_dependencies():
    """Instala as dependências do projeto"""
    print("\n📦 Instalando dependências...")

    try:
        # Instalar dependências Python
        print("🔄 Instalando pacotes Python...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True, timeout=300)

        if result.returncode == 0:
            print("✅ Dependências Python instaladas com sucesso")
            return True
        else:
            print("❌ Erro ao instalar dependências Python:")
            print(result.stderr)
            return False

    except subprocess.TimeoutExpired:
        print("❌ Timeout ao instalar dependências")
        return False
    except FileNotFoundError:
        print("❌ pip não encontrado")
        return False

def check_external_tools():
    """Verifica se as ferramentas externas estão instaladas"""
    print("\n🔨 Verificando ferramentas externas...")

    tools_status = {}

    # Verificar Tectonic
    try:
        result = subprocess.run(["tectonic", "--version"],
                              capture_output=True, text=True, timeout=10)
        tools_status['tectonic'] = result.returncode == 0
    except:
        tools_status['tectonic'] = False

    # Verificar ImageMagick
    try:
        result = subprocess.run(["magick", "--version"],
                              capture_output=True, text=True, timeout=10)
        tools_status['imagemagick'] = result.returncode == 0
    except:
        tools_status['imagemagick'] = False

    # Resultados
    if tools_status['tectonic']:
        print("✅ Tectonic (LaTeX) - Instalado")
    else:
        print("⚠️  Tectonic (LaTeX) - Não encontrado")
        print("   Baixe em: https://tectonic-typesetting.github.io/")

    if tools_status['imagemagick']:
        print("✅ ImageMagick - Instalado")
    else:
        print("⚠️  ImageMagick - Não encontrado")
        print("   Baixe em: https://imagemagick.org/script/download.php#windows")

    return tools_status

def test_basic_functionality():
    """Testa funcionalidades básicas do sistema"""
    print("\n🧪 Testando funcionalidades básicas...")

    try:
        # Testar imports
        from config import OPENROUTER_API_KEY, MODELS
        from validators import validate_caption
        from logger import logger

        # Testar validação
        is_valid, error = validate_caption("Gráfico de teste")
        if is_valid:
            print("✅ Sistema de validação - OK")
        else:
            print(f"❌ Sistema de validação - {error}")
            return False

        # Testar configuração
        if OPENROUTER_API_KEY and len(MODELS) > 0:
            print("✅ Configuração - OK")
        else:
            print("❌ Configuração - Problemas detectados")
            return False

        print("✅ Funcionalidades básicas - OK")
        return True

    except ImportError as e:
        print(f"❌ Erro de import: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        return False

def show_usage_instructions():
    """Mostra instruções de uso"""
    print("\n🚀 COMO USAR O SISTEMA:")
    print("=" * 50)
    print("1. Execute a aplicação:")
    print("   python app.py")
    print("")
    print("2. Abra no navegador:")
    print("   http://localhost:7860")
    print("")
    print("3. Funcionalidades disponíveis:")
    print("   📝 Geração de LaTeX por legenda")
    print("   🔍 Análise de imagens existentes")
    print("   📊 Avaliação visual SSIM")
    print("   📚 Histórico de gerações")
    print("   💾 Downloads múltiplos")
    print("")
    print("4. Para desenvolvimento:")
    print("   python test_system.py      # Testes completos")
    print("   python check_server.py    # Verificar servidor")

def main():
    """Executa o processo de configuração completo"""
    print("🎯 CONFIGURAÇÃO DO GERADOR DE FIGURAS LATEX")
    print("=" * 50)

    steps = [
        ("Verificando Python", check_python_version),
        ("Verificando .env", check_env_file),
        ("Instalando dependências", install_dependencies),
        ("Verificando ferramentas", check_external_tools),
        ("Testando funcionalidades", test_basic_functionality),
    ]

    success_count = 0

    for step_name, step_func in steps:
        print(f"\n📋 {step_name}...")
        try:
            if step_func():
                success_count += 1
                print(f"✅ {step_name} - Sucesso")
            else:
                print(f"❌ {step_name} - Falhou")
        except Exception as e:
            print(f"❌ {step_name} - Erro: {e}")

    print(f"\n📊 RESULTADO DA CONFIGURAÇÃO: {success_count}/{len(steps)} passos concluídos")

    if success_count == len(steps):
        print("🎉 Configuração concluída com sucesso!")
        show_usage_instructions()
        return 0
    else:
        print("⚠️  Alguns passos falharam. Verifique os logs acima.")
        print("\n🔧 PRÓXIMOS PASSOS:")
        print("1. Configure corretamente o arquivo .env")
        print("2. Instale as ferramentas externas faltantes")
        print("3. Execute novamente: python setup.py")
        return 1

if __name__ == "__main__":
    sys.exit(main())
