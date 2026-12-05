@echo off
cd /d "%~dp0"
if not exist node_modules call npm ci --registry https://registry.npmjs.org
call npm run dev
pause
