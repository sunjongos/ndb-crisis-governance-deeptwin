@echo off
chcp 65001 >nul
echo Starting Hospital Crisis Governance Deep Twin Cockpit (127.0.0.1:8765)...
python -X utf8 "%~dp0app\crisis_cockpit_local_app.py"
pause
