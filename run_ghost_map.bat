@echo off
REM Run the Python script and open the generated HTML map in the default browser
REM Usage: double-click this file or run it from PowerShell/CMD

REM Change directory to the script folder (works when double-clicked)
cd /d "%~dp0"

echo Running ghost_map_python.py ...
python "%~dp0ghost_map_python.py"

echo Opening ghost_map_python.html in the default browser ...
start "" "%~dp0ghost_map_python.html"

exit /b 0
