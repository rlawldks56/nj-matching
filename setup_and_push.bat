@echo off
cd /d "%~dp0"
echo === Current branch ===
git branch -a
echo.
echo === Status ===
git status
echo.
echo Adding all files...
git add .
git status
echo.
echo Committing...
git commit -m "Initial commit - neungchin app"
echo.
echo Renaming branch to main...
git branch -M main
echo.
echo Pushing to GitHub...
git push -u origin main
echo.
pause
