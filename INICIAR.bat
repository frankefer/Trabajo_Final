@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ranking y unranking combinatorio
echo === Ranking y unranking combinatorio ===
echo.

rem ---------------------------------------------------------------
rem 1) Si ya existe el entorno .venv de esta carpeta, se usa ese.
rem ---------------------------------------------------------------
if exist ".venv\Scripts\python.exe" (
    set PY=".venv\Scripts\python.exe"
    goto :verificar
)

rem ---------------------------------------------------------------
rem 2) Buscar un Python 3.11+ para Windows que funcione de verdad.
rem    Se ignoran el acceso directo falso de Microsoft Store y los
rem    Python de MSYS2/Cygwin, que no sirven para instalar las librerias.
rem ---------------------------------------------------------------
set PY=
call :probar py -3
if not defined PY call :probar python
if not defined PY call :probar python3
if not defined PY for /f "delims=" %%P in ('where python python3 2^>nul') do if not defined PY call :probar "%%P"
if not defined PY call :buscar_con_powershell
if not defined PY for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*" "%USERPROFILE%\anaconda3" "%USERPROFILE%\miniconda3" "%LOCALAPPDATA%\anaconda3" "%LOCALAPPDATA%\miniconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3") do if not defined PY if exist "%%~D\python.exe" call :probar "%%~D\python.exe"

rem Ultimo intento: cualquier Python que ya tenga las librerias instaladas.
if not defined PY call :probar_libs python
if not defined PY for /f "delims=" %%P in ('where python python3 2^>nul') do if not defined PY call :probar_libs "%%P"
if defined PY goto :lanzar

if not defined PY (
    echo ERROR: no se encontro Python 3.11 o superior.
    echo Instala Python desde https://www.python.org/downloads/
    echo marcando la casilla "Add python.exe to PATH", y vuelve a intentar.
    echo.
    pause
    exit /b 1
)
echo Python encontrado: %PY%

rem 3) Si ese Python ya tiene las librerias, se abre el programa directo.
%PY% -c "import streamlit, plotly, pandas, numpy, scipy, matplotlib" >nul 2>&1
if not errorlevel 1 goto :lanzar

rem 4) Si no, se crea el entorno .venv dentro de esta carpeta.
echo Primera vez: creando el entorno .venv, espera unos minutos...
%PY% -m venv --clear .venv
if not exist ".venv\Scripts\python.exe" goto :error_venv
set PY=".venv\Scripts\python.exe"

:verificar
%PY% -c "import streamlit, plotly, pandas, numpy, scipy, matplotlib" >nul 2>&1
if not errorlevel 1 goto :lanzar
echo Instalando librerias (solo la primera vez, necesita internet)...
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR al instalar las librerias. Revisa tu internet o la version de Python.
    pause
    exit /b 1
)

:lanzar
echo.
echo Abriendo el programa en el navegador (http://localhost:8501)...
echo Para cerrarlo, presiona Ctrl + C en esta ventana.
%PY% -m streamlit run app.py
pause
exit /b 0

:error_venv
echo.
echo ERROR: no se pudo crear el entorno .venv con %PY%
pause
exit /b 1

rem ---------------------------------------------------------------
:probar
rem Acepta el comando solo si ejecuta Python 3.11+ compilado para Windows (MSC).
%* -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) and 'MSC' in sys.version else 1)" >nul 2>&1
if not errorlevel 1 set PY=%*
exit /b 0

:probar_libs
rem Acepta cualquier Python que ya tenga las librerias del programa.
%* -c "import streamlit, plotly, pandas, numpy, scipy, matplotlib" >nul 2>&1
if not errorlevel 1 set PY=%*
exit /b 0

:buscar_con_powershell
rem Encuentra los Python que ve PowerShell (por ejemplo, Anaconda).
for /f "usebackq delims=" %%P in (`powershell -NoLogo -Command "Get-Command python.exe, python3.exe -All -CommandType Application -ErrorAction SilentlyContinue | ForEach-Object { $_.Source }" 2^>nul`) do if not defined PY call :probar "%%P"
exit /b 0
