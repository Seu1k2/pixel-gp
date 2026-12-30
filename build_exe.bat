@echo off
rem PIXEL GP - build PixelGP.exe (ASCII only on purpose: Korean text breaks cmd parsing)
echo ===============================================
echo   PIXEL GP - building PixelGP.exe
echo ===============================================
cd /d "%~dp0"
set "SRC="
if exist "pixel_gp.py" set "SRC=pixel_gp.py"
if not defined SRC if exist "pixel_gp.pyw" set "SRC=pixel_gp.pyw"
rem Windows may hide extensions, so a renamed file can really be "pixel_gp.pyw.py"
if not defined SRC for %%F in ("pixel_gp*.py*") do if not defined SRC set "SRC=%%F"
if not defined SRC goto nosrc
echo Source file: %SRC%
echo.
echo [1/2] Installing PyInstaller...
python -m pip install --upgrade pyinstaller
if errorlevel 1 goto nopip
echo.
echo [2/2] Building exe... (takes a few minutes)
python -m PyInstaller --onefile --noconsole --name PixelGP "%SRC%"
if errorlevel 1 goto nobuild
echo.
echo DONE! PixelGP.exe is in the "dist" folder.
explorer dist
pause
exit /b 0

:nosrc
echo [FAILED] pixel_gp.py or pixel_gp.pyw is not in this folder:
echo %CD%
echo Files here:
dir /b
pause
exit /b 1

:nopip
echo.
echo [FAILED] Could not install PyInstaller. Is Python installed and on PATH?
pause
exit /b 1

:nobuild
echo.
echo [FAILED] Build failed. Take a screenshot of the red text above and send it.
pause
exit /b 1
