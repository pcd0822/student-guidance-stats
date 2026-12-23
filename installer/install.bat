@echo off
setlocal
rem ==================================================================
rem  Student guidance stats - installer / updater (Windows)
rem  Downloads the latest release from GitHub and installs it to
rem  %USERPROFILE%\GuidanceStats. Existing data\ is never touched.
rem  This file is ASCII on purpose (Korean user paths stay safe in cmd).
rem
rem  The download itself lives in get.ps1 (same folder). Do NOT inline it
rem  here as a one-line powershell command: security software blocks a command
rem  line that downloads and runs a script ("Access is denied").
rem ==================================================================
set "GS_REPO=pcd0822/student-guidance-stats"

rem Run from a temp copy so updating the install folder cannot break this script.
if /i not "%~1"=="--from-temp" (
  if not defined GS_DEST if exist "%~dp0..\start.bat" for %%I in ("%~dp0..") do set "GS_DEST=%%~fI"
  if not exist "%~dp0get.ps1" goto :noget
  copy /y "%~f0" "%TEMP%\gs_install.bat" >nul
  copy /y "%~dp0get.ps1" "%TEMP%\gs_get.ps1" >nul
  "%TEMP%\gs_install.bat" --from-temp
)

if not defined GS_DEST set "GS_DEST=%USERPROFILE%\GuidanceStats"
echo.
echo  Student guidance stats - install / update
echo  Folder: %GS_DEST%
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0gs_get.ps1"
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" (
  echo.
  echo  Install failed. Read the message above.
  echo  If downloads are blocked at school, see README: "manual install".
  if not defined GS_NORUN pause
)
exit /b %RC%

:noget
echo.
echo  get.ps1 is missing next to install.bat.
echo  Unzip the whole GuidanceStats-install.zip first, then run install.bat again.
if not defined GS_NORUN pause
exit /b 1
