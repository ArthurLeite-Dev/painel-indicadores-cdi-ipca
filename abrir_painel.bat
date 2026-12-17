@echo off
rem Gera painel.html a partir dos exemplos e abre no navegador padrao.
cd /d "%~dp0"

python --version >nul 2>&1
if not errorlevel 1 (
    set "PYTHON=python"
    goto gerar
)
py --version >nul 2>&1
if not errorlevel 1 (
    set "PYTHON=py"
    goto gerar
)

echo.
echo Python nao encontrado neste computador.
echo Instale o Python em https://www.python.org/downloads/
echo e marque a opcao "Add Python to PATH" durante a instalacao.
echo Depois abra este arquivo de novo.
echo.
pause
exit /b 1

:gerar
%PYTHON% -m src.painel --html painel.html
if errorlevel 1 (
    echo.
    echo Nao foi possivel gerar o painel. Veja a mensagem acima.
    echo.
    pause
    exit /b 1
)
start "" "painel.html"
