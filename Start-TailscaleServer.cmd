@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "server_ip="
for /f "delims=" %%I in ('"%ProgramFiles%\Tailscale\tailscale.exe" ip -4 2^>nul') do set "server_ip=%%I"
if not defined server_ip (
    echo Tailscale has no IPv4 address. Connect Tailscale and try again.
    pause
    exit /b 1
)
if not defined NBA_LIVE_RUN_STADIUM_ID set "NBA_LIVE_RUN_STADIUM_ID=4111"
echo Live Run 3v3 stadium ID: %NBA_LIVE_RUN_STADIUM_ID%
python -u servidor.py "%server_ip%"
if errorlevel 1 (
    echo The NBA Live 19 server could not start. Check the error above.
    pause
    exit /b 1
)
