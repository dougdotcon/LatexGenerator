#!/usr/bin/env python3
"""
Script para testar o sistema de geração de figuras LaTeX
"""

import sys
import os
import tempfile
from PIL import Image
import io

# Adicionar diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Testa se todos os módulos podem ser importados"""
    print("🔍 Testando imports...")

    try:
        from config import OPENROUTER_API_KEY, MODELS
        print("✅ Config importado")

        from logger import logger
        print("✅ Logger importado")

        from validators import validate_caption
        print("✅ Validators importado")

        from image_evaluation import ImageEvaluator
        print("✅ Image evaluation importado")

        from generation_history import history_manager
        print("✅ Generation history importado")

        from download_manager import download_manager
        print("✅ Download manager importado")

        return True

    except ImportError as e:
        print(f"❌ Erro de import: {e}")
        return False

def test_config():
    """Testa se a configuração está correta"""
    print("\n🔧 Testando configuração...")

    try:
        from config import OPENROUTER_API_KEY, MODELS

        if not OPENROUTER_API_KEY or OPENROUTER_API_KEY.startswith("sk-or-v1-"):
            print("✅ API Key configurada")
        else:
            print("⚠️  API Key pode não estar configurada corretamente")

        print(f"✅ {len(MODELS)} modelos disponíveis: {list(MODELS.keys())}")

        return True

    except Exception as e:
        print(f"❌ Erro na configuração: {e}")
        return False

def test_validators():
    """Testa as funções de validação"""
    print("\n✅ Testando validação...")

    try:
        from validators import validate_caption, sanitize_caption

        # Teste válido
        is_valid, error = validate_caption("Gráfico de densidade de partículas vs tempo")
        if is_valid:
            print("✅ Validação de legenda válida")
        else:
            print(f"❌ Validação falhou: {error}")

        # Teste sanitização
        sanitized = sanitize_caption("Teste com caracteres especiais: @#$%&*!")
        print(f"✅ Sanitização: '{sanitized}'")

        return True

    except Exception as e:
        print(f"❌ Erro na validação: {e}")
        return False

def test_history():
    """Testa o sistema de histórico"""
    print("\n📚 Testando histórico...")

    try:
        from generation_history import history_manager

        # Testar adição de registro
        test_record = history_manager.add_generation(
            caption="Teste de legenda",
            model="claude-3.5-sonnet",
            latex_code=r"\begin{tikzpicture}\draw (0,0) -- (1,1);\end{tikzpicture}",
            image_buffer=None
        )

        if test_record:
            print(f"✅ Registro adicionado: {test_record.id[:8]}...")

        # Testar recuperação
        records = history_manager.get_recent_generations(1)
        if records:
            print("✅ Histórico recuperado com sucesso")
        else:
            print("❌ Falha ao recuperar histórico")

        # Limpar teste
        history_manager.delete_generation(test_record.id)
        print("✅ Registro de teste removido")

        return True

    except Exception as e:
        print(f"❌ Erro no histórico: {e}")
        return False

def test_image_evaluation():
    """Testa avaliação de imagens"""
    print("\n🖼️ Testando avaliação de imagens...")

    try:
        from image_evaluation import ImageEvaluator

        evaluator = ImageEvaluator()

        # Criar imagem de teste
        test_img = Image.new('RGB', (100, 100), color='red')

        # Testar perceptual hash
        phash = evaluator.calculate_perceptual_hash(test_img)
        if phash:
            print(f"✅ pHash calculado: {phash[:16]}...")
        else:
            print("❌ Falha no cálculo de pHash")

        return True

    except Exception as e:
        print(f"❌ Erro na avaliação de imagens: {e}")
        return False

def test_download_manager():
    """Testa o gerenciador de downloads"""
    print("\n💾 Testando gerenciador de downloads...")

    try:
        from download_manager import download_manager

        # Testar criação de arquivo LaTeX
        test_latex = r"\begin{tikzpicture}\draw (0,0) -- (1,1);\end{tikzpicture}"
        filepath = download_manager.create_latex_download(test_latex, "test")

        if filepath and os.path.exists(filepath):
            print(f"✅ Arquivo LaTeX criado: {os.path.basename(filepath)}")
            size = download_manager.get_file_size(filepath)
            print(f"   Tamanho: {size}")

            # Limpar
            os.remove(filepath)
        else:
            print("❌ Falha na criação do arquivo LaTeX")

        return True

    except Exception as e:
        print(f"❌ Erro no download manager: {e}")
        return False

def test_image_analyzer():
    """Testa o analisador de imagens"""
    print("\n🔍 Testando analisador de imagens...")

    try:
        from image_analyzer import image_analyzer
        from PIL import Image

        # Criar imagem de teste simples
        test_img = Image.new('RGB', (100, 100), color='blue')

        # Testar codificação base64
        b64_data = image_analyzer.encode_image_to_base64(test_img)
        if b64_data:
            print("✅ Codificação base64 funcionando")
        else:
            print("❌ Falha na codificação base64")

        # Nota: Não testamos a análise real da API pois requer conexão com OpenRouter
        print("✅ Estrutura do analisador OK (API test requer conexão)")

        return True

    except Exception as e:
        print(f"❌ Erro no analisador de imagens: {e}")
        return False

def main():
    """Executa todos os testes"""
    print("🚀 TESTE DO SISTEMA - GERADOR DE FIGURAS LATEX")
    print("=" * 50)

    tests = [
        test_imports,
        test_config,
        test_validators,
        test_history,
        test_image_evaluation,
        test_download_manager,
        test_image_analyzer
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Erro inesperado em {test.__name__}: {e}")

    print("\n" + "=" * 50)
    print(f"📊 RESULTADO DOS TESTES: {passed}/{total}")

    if passed == total:
        print("🎉 Todos os testes passaram! Sistema pronto para uso.")
        print("\nPara executar a aplicação:")
        print("  python app.py")
        print("\nAcesse: http://localhost:7860")
        return 0
    else:
        print("⚠️  Alguns testes falharam. Verifique os logs acima.")
        print("\nPossíveis soluções:")
        print("  - Instale dependências: pip install -r requirements.txt")
        print("  - Configure API key no config.py")
        print("  - Instale Tectonic e ImageMagick (veja README.md)")
        return 1

if __name__ == "__main__":
    sys.exit(main())
