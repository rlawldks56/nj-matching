@echo off
cd /d "%~dp0"
git remote remove origin
git remote add origin https://github.com/rlawldks56/nj-matching.git
git remote -v
echo Now run: git push -u origin master
pause
