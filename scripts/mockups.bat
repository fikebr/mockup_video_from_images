@echo off
setlocal enabledelayedexpansion
REM Mockup video generator batch script
REM Usage: mockups <extension>
REM Example: mockups jpg

if "%1"=="" (
    echo Usage: mockups ^<extension^>
    echo Example: mockups jpg
    exit /b 1
)

set EXT=%1
set PROJECT_DIR=E:\Dropbox\Dev\Projects\POD Projects\_Image Tools\mockup_video_from_images
set CURRENT_DIR=%CD%

REM Build space-delimited list of files matching the extension
set FILE_LIST=
for %%f in ("%CURRENT_DIR%\*.%EXT%") do (
    if defined FILE_LIST (
        set FILE_LIST=!FILE_LIST! "%%~ff"
    ) else (
        set FILE_LIST="%%~ff"
    )
)

if not defined FILE_LIST (
    echo No files found matching *.%EXT% in current directory
    exit /b 1
)

REM Change to project directory and run the command
cd /d "%PROJECT_DIR%"
if errorlevel 1 (
    echo Failed to change to project directory: %PROJECT_DIR%
    exit /b 1
)

REM Run the mockup video generator
uv run mockup-video %FILE_LIST%

endlocal

