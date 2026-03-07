@echo off
setlocal ENABLEDELAYEDEXPANSION

echo ==============================================
echo   Sistema de Asistencia Escolar (Windows)
echo ==============================================

if not exist .env (
  echo [INFO] No existe .env. Creando desde .env.example...
  if exist .env.example (
    copy /Y .env.example .env >nul
    echo [OK] Archivo .env creado. Editalo con tus credenciales antes de continuar.
  ) else (
    echo [ERROR] No existe .env.example
    pause
    exit /b 1
  )
)

where py >nul 2>&1
if %errorlevel% neq 0 (
  echo [ERROR] Python Launcher (py) no encontrado. Instala Python 3.10+ y marca "Add to PATH".
  pause
  exit /b 1
)

if not exist .venv (
  echo [INFO] Creando entorno virtual...
  py -m venv .venv
  if %errorlevel% neq 0 (
    echo [ERROR] No se pudo crear .venv
    pause
    exit /b 1
  )
)

echo [INFO] Activando entorno virtual...
call .venv\Scripts\activate.bat
if %errorlevel% neq 0 (
  echo [ERROR] No se pudo activar el entorno virtual
  pause
  exit /b 1
)

echo [INFO] Instalando dependencias...
python -m pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
  echo [ERROR] Fallo al instalar dependencias
  pause
  exit /b 1
)

echo [INFO] Verificando sintaxis Python...
python -m py_compile backend\*.py scripts\*.py
if %errorlevel% neq 0 (
  echo [ERROR] Fallo en verificacion de sintaxis
  pause
  exit /b 1
)

echo.
echo [OK] Iniciando servidor Flask...
echo [INFO] Abre: http://localhost:5000
echo.
python backend\app.py

endlocal
