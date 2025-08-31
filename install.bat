@echo off
echo ========================================
echo  Instalador - Gerador de Figuras LaTeX
echo ========================================
echo.

echo [1/4] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado. Instale Python 3.8+ primeiro.
    pause
    exit /b 1
)
echo Python encontrado!

echo.
echo [2/4] Instalando dependencias Python...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERRO: Falha ao instalar dependencias Python.
    pause
    exit /b 1
)
echo Dependencias Python instaladas!

echo.
echo [3/4] Verificando Tectonic...
tectonic --version >nul 2>&1
if %errorlevel% neq 0 (
    echo AVISO: Tectonic nao encontrado.
    echo Baixe em: https://tectonic-typesetting.github.io/
    echo Ou instale via Chocolatey: choco install tectonic
    echo.
) else (
    echo Tectonic encontrado!
)

echo.
echo [4/4] Verificando ImageMagick...
magick --version >nul 2>&1
if %errorlevel% neq 0 (
    echo AVISO: ImageMagick nao encontrado.
    echo Baixe em: https://imagemagick.org/
    echo Ou instale via Chocolatey: choco install imagemagick
    echo.
) else (
    echo ImageMagick encontrado!
)

echo.
echo ========================================
echo  Instalacao concluida!
echo ========================================
echo.
echo Para executar: python app.py
echo.
echo Acesse: http://localhost:7860
echo.
pause
