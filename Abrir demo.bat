@echo off
cd /d "%~dp0"
start "" http://localhost:4180
node servidor/index.mjs
pause
