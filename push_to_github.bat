@echo off
cd /d "%~dp0"
echo Trying: push master to main...
git push -u origin master:main
if %errorlevel% neq 0 (
  echo.
  echo Trying: force push master...
  git push -u origin master --force
)
pause
