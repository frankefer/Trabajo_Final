@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Proyecto 6: Ranking y Unranking ===
if not exist ".venv\Scripts\python.exe" (
    echo Primera vez: creando entorno e instalando librerias, espera unos minutos...
    python -m venv .venv || py -m venv .venv
    if not exist ".venv\Scripts\python.exe" (
        echo.
        echo ERROR: no se encontro Python. Instala Python 3.11+ marcando "Add python.exe to PATH".
        pause
        exit /b 1
    )
    ".venv\Scripts\python.exe" -m pip install --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR al instalar las librerias. Revisa tu internet o la version de Python.
        pause
        exit /b 1
    )
)
echo Abriendo el programa en el navegador (http://localhost:8501)...
echo Para cerrarlo, presiona Ctrl + C en esta ventana.
".venv\Scripts\python.exe" -m streamlit run app.py
pause
