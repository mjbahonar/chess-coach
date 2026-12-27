@echo off
setlocal
cd /d "%~dp0"
title Chess Coach
set "RUN=.venv\Scripts\python.exe"
set "PY="
set "NEED=import chess, sys; sys.version_info >= (3, 14) or __import__('backports.zstd')"

rem 1. Python, in a folder of its own (.venv). Made again if the Python behind it is gone.
if exist "%RUN%" "%RUN%" -c "" >nul 2>nul && goto packages
call :find
if not defined PY call :install
if not defined PY goto nopython
echo First start: getting everything ready. This takes about a minute.
call %PY% -m venv --clear .venv
if errorlevel 1 goto failed

rem 2. The Python packages in requirements.txt
:packages
"%RUN%" -c "%NEED%" >nul 2>nul && goto run
echo Downloading the Python packages...
"%RUN%" -m pip install --retries 1 --timeout 15 --disable-pip-version-check -q -r requirements.txt
"%RUN%" -c "import chess" >nul 2>nul || goto nopackages

rem 3. The app. It offers the other downloads itself.
:run
"%RUN%" app.py %*
if errorlevel 1 pause
exit /b

:find
for %%P in ("py -3" "python" "python3") do if not defined PY call :try %%~P
for %%V in (314 313 312 311) do for %%D in ("%LocalAppData%\Programs\Python" "%ProgramFiles%") do (
  if not defined PY if exist "%%~D\Python%%V\python.exe" call :try "%%~D\Python%%V\python.exe"
)
exit /b

:try
call %* -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul && set PY=%*
exit /b

:install
where winget >nul 2>nul || exit /b
echo Chess Coach needs Python, a free program from python.org. It is not on this computer yet.
choice /c YN /m "Download and install Python 3.14 now"
if errorlevel 2 exit /b
call winget install --id Python.Python.3.14 -e --source winget --scope user --accept-package-agreements --accept-source-agreements
call :find
exit /b

:nopython
echo.
echo Python 3.11 or newer was not found.
echo Install it from https://www.python.org/downloads/ and run start.bat again.
pause
exit /b 1

:nopackages
echo.
echo The Python packages could not be downloaded.
echo Check your internet connection and run start.bat again.
pause
exit /b 1

:failed
echo.
echo The folder .venv could not be made. Unpack Chess Coach in a folder of your own, for example Documents.
pause
exit /b 1
