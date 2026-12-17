@echo off
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
where py >nul 2>&1
if errorlevel 1 (
 python demo.py
) else (
 py -3 demo.py
)
pause
