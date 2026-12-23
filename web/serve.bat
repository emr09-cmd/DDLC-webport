@echo off
cd /d "%~dp0"
echo Open http://localhost:8042/
python -m http.server 8042
