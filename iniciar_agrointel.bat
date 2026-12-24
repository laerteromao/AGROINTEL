@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher nao encontrado. Instale Python 3.11 e tente novamente.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Criando ambiente virtual...
  py -3.11 -m venv .venv
  if errorlevel 1 goto :erro
)

if not exist ".venv\Scripts\streamlit.exe" (
  echo Instalando dependencias...
  ".venv\Scripts\python.exe" -m pip install --upgrade pip
  if errorlevel 1 goto :erro
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto :erro
)

if not defined LOCALAPPDATA (
  echo LOCALAPPDATA nao esta definido no Windows.
  goto :erro
)
if not defined AGROINTEL_DATA_DIR set "AGROINTEL_DATA_DIR=%LOCALAPPDATA%\AGROINTEL\data"
if not exist "%AGROINTEL_DATA_DIR%" mkdir "%AGROINTEL_DATA_DIR%"

echo.
echo AGROINTEL Soil sera iniciado apenas neste computador.
echo Dados locais: %AGROINTEL_DATA_DIR%
echo Para encerrar, feche esta janela ou pressione Ctrl+C.
echo.

".venv\Scripts\python.exe" -m streamlit run app_novo.py
if errorlevel 1 goto :erro
exit /b 0

:erro
echo.
echo Nao foi possivel iniciar o AGROINTEL Soil. Verifique a instalacao do Python 3.11 e a conexao para baixar dependencias.
pause
exit /b 1
