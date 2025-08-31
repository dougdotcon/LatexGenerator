#!/usr/bin/env python3
"""
Script para verificar se o servidor Gradio está rodando
"""

import requests
import time
import sys

def check_server_status():
    """Verifica se o servidor está respondendo"""
    try:
        print("🔍 Verificando servidor em http://localhost:7860...")

        # Tentar conectar por alguns segundos
        for i in range(10):
            try:
                response = requests.get("http://localhost:7860", timeout=5)
                if response.status_code == 200:
                    print("✅ Servidor respondendo!")
                    print(f"   Status: {response.status_code}")
                    print(f"   Content-Type: {response.headers.get('content-type', 'N/A')}")
                    print(f"   Content-Length: {len(response.text)} caracteres")

                    # Verificar se é realmente Gradio
                    if "gradio" in response.text.lower():
                        print("✅ Interface Gradio detectada!")
                    else:
                        print("⚠️  Resposta recebida, mas pode não ser Gradio")

                    return True

            except requests.exceptions.ConnectionError:
                print(f"⏳ Tentativa {i+1}/10 - Aguardando servidor...")
                time.sleep(2)
            except Exception as e:
                print(f"❌ Erro na tentativa {i+1}: {e}")
                time.sleep(1)

        print("❌ Servidor não respondeu após 10 tentativas")
        return False

    except KeyboardInterrupt:
        print("\n🛑 Verificação interrompida pelo usuário")
        return False
    except Exception as e:
        print(f"❌ Erro geral na verificação: {e}")
        return False

def show_server_info():
    """Mostra informações sobre o servidor"""
    print("\nℹ️  INFORMAÇÕES DO SERVIDOR:")
    print("   URL: http://localhost:7860")
    print("   Porta: 7860")
    print("   Framework: Gradio")
    print("   Status: Executando em background")
    print("\n📋 FUNCIONALIDADES DISPONÍVEIS:")
    print("   • Geração de LaTeX por legenda")
    print("   • Análise de imagens existentes")
    print("   • Avaliação visual SSIM/MSE/PSNR")
    print("   • Histórico de gerações")
    print("   • Downloads múltiplos")
    print("   • Interface web completa")

if __name__ == "__main__":
    print("🚀 VERIFICAÇÃO DO SERVIDOR LATEX GENERATOR")
    print("=" * 50)

    if check_server_status():
        show_server_info()
        print("\n🎉 SISTEMA TOTALMENTE OPERACIONAL!")
        print("🌐 Abra seu navegador e acesse: http://localhost:7860")
        sys.exit(0)
    else:
        print("\n❌ SERVIDOR NÃO ESTÁ RESPONDENDO")
        print("\n🔧 SOLUÇÕES:")
        print("   1. Execute: python app.py")
        print("   2. Aguarde alguns segundos para inicialização")
        print("   3. Verifique se a porta 7860 está livre")
        print("   4. Execute novamente: python check_server.py")
        sys.exit(1)
