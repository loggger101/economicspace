@echo off
REM ===========================================================================
REM  Asteroid mining profitability pipeline -- Windows launcher.
REM
REM  FOR THE DASHBOARD, DOUBLE-CLICK "_START HERE.vbs" INSTEAD. It opens the UI
REM  in your browser with no console window at any point -- which a .bat
REM  cannot do, because cmd creates the window before the first line runs.
REM
REM  This file is the TERMINAL entry point: a menu when double-clicked, or an
REM  argument to skip straight to one option, with the destination after it:
REM
REM      run.bat rerun leo
REM
REM  The menu lists every option. This finds a Python, checks the packages are
REM  there and hands over to menu.py, which run.sh hands over to as well.
REM ===========================================================================

setlocal EnableDelayedExpansion
cd /d "%~dp0"

set "ARG1=%~1"

REM  A double-click from Explorer passes NO arguments, so "was an argument
REM  given" is the whole test for interactive-vs-scripted, and it needs no
REM  guesswork. An argument path never pauses and exits with the pipeline's
REM  real code, so `run.bat quick` can be scheduled. (A %cmdcmdline% heuristic
REM  was tried first and false-positived on `cmd /c run.bat quick`, which would
REM  hang a scheduled job forever on a prompt nobody is there to answer.)

REM  The pipeline's own output is pure ASCII, so this is belt and braces
REM  rather than the fix: it covers tqdm, exception text and any data value
REM  that reaches stdout. PYTHONUTF8 cannot move an output byte -- every CSV
REM  is written by pandas to_csv, which is UTF-8 regardless of locale.
chcp 65001 >nul 2>&1
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

REM -- Find an interpreter -----------------------------------------------------
REM  `py` is the Windows launcher and the one this repo documents. A bare
REM  `python` hits the Microsoft Store alias and fails, so it is only a
REM  fallback and is verified before use.
set "PY="
py -3 -c "import sys" >nul 2>&1 && set "PY=py -3"
if not defined PY (
  python -c "import sys" >nul 2>&1 && set "PY=python"
)
if not defined PY (
  echo.
  echo   Python was not found.
  echo.
  echo   Install Python 3.12 or newer from https://www.python.org/downloads/
  echo   and tick "Add python.exe to PATH" in the installer.
  echo.
  if not defined ARG1 pause
  exit /b 1
)

REM -- Check the pipeline's dependencies --------------------------------------
REM  The import names of the four modules' _REQUIRED_PKGS; verify_docs.py
REM  check 7 holds this line to their union. It asked for pyarrow, which left
REM  that list at master v1.36.0, and not for spacecost, so a machine without
REM  pyarrow was offered the install on every launch and the install never
REM  brought it. With an argument nothing may prompt or pause (a scheduled job
REM  would hang there): a scripted run installs without asking, which the
REM  modules do at import anyway, and a failure exits with a code instead of a
REM  pause.
%PY% -c "import requests,pandas,numpy,tqdm,spacecost,spacevalue,spacemission" >nul 2>&1
if errorlevel 1 (
  echo.
  echo   Some required packages are missing:
  echo     requests  pandas  numpy  tqdm  spacecost  spacevalue  spacemission
  echo.
  if not defined ARG1 (
    set "INSTALL="
    set /p "INSTALL=  Install them now? [Y/n] "
    if /i "!INSTALL!"=="n" (
      echo   Cannot run without them. Exiting.
      pause
      exit /b 1
    )
  )
  echo.
  %PY% -m pip install -r requirements.txt
  if errorlevel 1 (
    echo.
    echo   Install failed. Try running this from a terminal to see why.
    if not defined ARG1 pause
    exit /b 1
  )
)

REM -- The menu, and everything a choice starts, is menu.py -------------------
%PY% menu.py %*
set "RC=!errorlevel!"
REM  A double-click that failed keeps its window, so the reason can be read.
if not defined ARG1 if not "!RC!"=="0" pause
exit /b !RC!
