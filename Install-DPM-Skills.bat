@echo off
setlocal enabledelayedexpansion

set "REPO_DIR=%~dp0"
set "SKILLS_SRC=%REPO_DIR%dpm-skills"

if not exist "%SKILLS_SRC%" (
  echo Could not find the dpm-skills folder next to this installer.
  pause
  exit /b 1
)

set "TARGETS=%USERPROFILE%\.claude\skills;%USERPROFILE%\.gemini\skills;%USERPROFILE%\.codex\skills;%USERPROFILE%\.cursor\skills;%USERPROFILE%\.agents\skills"
set /a COUNT=0

for /d %%S in ("%SKILLS_SRC%\*") do (
  if exist "%%S\SKILL.md" (
    set "SKILL_NAME=%%~nxS"
    for %%T in (%TARGETS%) do (
      if not exist "%%~T" mkdir "%%~T"
      if exist "%%~T\!SKILL_NAME!" rmdir /s /q "%%~T\!SKILL_NAME!"
      xcopy /e /i /y /q "%%S" "%%~T\!SKILL_NAME!" >nul
    )
    set /a COUNT+=1
  )
)

echo.
echo ============================================================================
echo  Success! Installed !COUNT! DesignOps skills for Claude, Gemini, Codex, and Cursor.
echo  You can close this window and just talk to your AI assistant in plain English.
echo ============================================================================
echo.
pause
