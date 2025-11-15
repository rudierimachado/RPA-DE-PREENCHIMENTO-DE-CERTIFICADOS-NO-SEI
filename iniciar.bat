@echo off
setlocal ENABLEEXTENSIONS

rem Define o diretório onde o script está
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

rem Cria a pasta logs se não existir
if not exist "%SCRIPT_DIR%logs" mkdir "%SCRIPT_DIR%logs"

rem Gera timestamp para nome do log
for /f %%i in ('powershell -Command "Get-Date -Format \"yyyy-MM-dd_HH-mm-ss\""') do set "TIMESTAMP=%%i"
set "LOG_FILE=%SCRIPT_DIR%logs\robo_output_%TIMESTAMP%.log"

rem Força encoding para UTF-8
set PYTHONIOENCODING=utf-8

echo Rodando o robô...
powershell -Command "python -u main.py 2>&1 | Tee-Object -FilePath '%LOG_FILE%'"
echo Robô concluído.
exit
