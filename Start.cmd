@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -m venv .venv
if not exist ".venv\Scripts\python.exe" goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe -c "from data import load;load()" || goto fail
.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --server.headless=false
exit /b
:fail
echo Check Python, the internet connection for packages, and the original ZIP in dataset.
pause
exit /b 1
