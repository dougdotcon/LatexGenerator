#!/usr/bin/env python3
"""
Script para testar se todas as dependências de processamento de imagem estão funcionando
"""

import sys
import traceback

def test_pillow():
    """Testa se Pillow está funcionando"""
    try:
        from PIL import Image
        print("✅ Pillow OK")
        return True
    except ImportError as e:
        print(f"❌ Pillow não encontrado: {e}")
        return False

def test_scikit_image():
    """Testa se scikit-image está funcionando"""
    try:
        from skimage.metrics import structural_similarity
        print("✅ scikit-image OK")
        return True
    except ImportError as e:
        print(f"❌ scikit-image não encontrado: {e}")
        return False

def test_imagehash():
    """Testa se imagehash está funcionando"""
    try:
        import imagehash
        print("✅ imagehash OK")
        return True
    except ImportError as e:
        print(f"❌ imagehash não encontrado: {e}")
        return False

def test_wand():
    """Testa se Wand/ImageMagick está funcionando"""
    try:
        from wand.image import Image
        print("✅ Wand/ImageMagick OK")
        return True
    except ImportError as e:
        print(f"❌ Wand não encontrado: {e}")
        return False
    except Exception as e:
        print(f"⚠️  Wand encontrado mas ImageMagick pode não estar instalado: {e}")
        return False

def test_tectonic():
    """Testa se Tectonic está instalado"""
    try:
        import subprocess
        result = subprocess.run(['tectonic', '--version'],
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Tectonic OK")
            return True
        else:
            print("❌ Tectonic não encontrado")
            return False
    except FileNotFoundError:
        print("❌ Tectonic não encontrado no PATH")
        return False
    except Exception as e:
        print(f"❌ Erro ao testar Tectonic: {e}")
        return False

def main():
    """Executa todos os testes"""
    print("🔍 Testando dependências de processamento de imagem...")
    print("=" * 50)

    tests = [
        test_pillow,
        test_scikit_image,
        test_imagehash,
        test_wand,
        test_tectonic
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Erro inesperado em {test.__name__}: {e}")
            traceback.print_exc()

    print("=" * 50)
    print(f"📊 Resultado: {passed}/{total} testes passaram")

    if passed == total:
        print("🎉 Todas as dependências estão OK!")
        return 0
    else:
        print("⚠️  Algumas dependências estão faltando.")
        print("   Execute: pip install -r requirements.txt")
        print("   Instale Tectonic: https://tectonic-typesetting.github.io/")
        print("   Instale ImageMagick: https://imagemagick.org/")
        return 1

if __name__ == "__main__":
    sys.exit(main())
