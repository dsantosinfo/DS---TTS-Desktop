"""
Script para build do DS - TTS Desktop
Gera executável usando PyInstaller
"""

import os
import subprocess
import sys

def install_pyinstaller():
    """Instala PyInstaller se não estiver instalado"""
    try:
        import PyInstaller
        print("✓ PyInstaller já instalado")
    except ImportError:
        print("📦 Instalando PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def build_executable():
    """Gera o executável"""
    print("🔨 Iniciando build do executável...")
    
    # Comando PyInstaller
    cmd = [
        "pyinstaller",
        "--onefile",                    # Arquivo único
        "--windowed",                   # Sem console
        "--name=DS-TTS-Desktop",        # Nome do executável
        "--icon=ico.ico",               # Ícone
        "--add-data=ico.ico;.",         # Inclui ícone no build
        "app.py"                        # Arquivo principal
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("✅ Build concluído com sucesso!")
        print("📁 Executável gerado em: dist/DS-TTS-Desktop.exe")
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro no build: {e}")
        return False
    
    return True

def main():
    """Função principal"""
    print("🚀 DS - TTS Desktop - Build Script")
    print("=" * 40)
    
    # Verifica se está no diretório correto
    if not os.path.exists("app.py"):
        print("❌ Erro: app.py não encontrado. Execute no diretório do projeto.")
        return
    
    if not os.path.exists("ico.ico"):
        print("⚠️ Aviso: ico.ico não encontrado. Build continuará sem ícone.")
    
    # Instala PyInstaller
    install_pyinstaller()
    
    # Gera executável
    if build_executable():
        print("\n🎉 Build finalizado!")
        print("📋 Próximos passos:")
        print("   1. Teste o executável em dist/DS-TTS-Desktop.exe")
        print("   2. Distribua o arquivo .exe")
        print("   3. O usuário precisará apenas da chave Groq API")

if __name__ == "__main__":
    main()