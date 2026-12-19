@echo off

cd /d "%~dp0"

echo Building SkillCraft...

python -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --windowed ^
    --name SkillCraft ^
    --add-data "ui/styles.qss:ui" ^
    main.py

if errorlevel 1 (
    echo Build failed.
    exit /b 1
)

echo.
echo Build successful.
echo Executable: dist\SkillCraft.exe