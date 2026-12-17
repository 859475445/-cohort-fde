@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
where py >nul 2>&1
if errorlevel 1 (
 python cohort-scope/scripts/scope.py examples/fiber.json
) else (
 py -3 cohort-scope/scripts/scope.py examples/fiber.json
)
pause
