@echo off
echo Iniciando Atelie Pro...

:: Verifica se a versao compilada existe
if exist "dist\AtelieApp.exe" (
    echo Executavel encontrado. Iniciando...
    start "" "dist\AtelieApp.exe"
    exit
)

:: Tenta executar com o Python caso possivel
set PYTHON_CMD=python
python --version >nul 2>&1
if %errorlevel% equ 0 goto start_app

set PYTHON_CMD=py
py --version >nul 2>&1
if %errorlevel% equ 0 goto start_app

echo.
echo [ERRO] Python nao foi encontrado no PATH do seu sistema.
echo Por favor, instale o Python ou adicione-o as variaveis de ambiente do Windows.
echo.
pause
exit /b 1

:start_app
:: Inicia primeiro o banco de dados
echo Inicializando banco de dados...
%PYTHON_CMD% init_db.py

:: Inicia a aplicacao
echo Iniciando servidor e abrindo aplicacao...
%PYTHON_CMD% desktop_launcher.py
pause
