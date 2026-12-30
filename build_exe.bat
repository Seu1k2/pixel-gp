@echo off
chcp 65001 >nul
echo ===============================================
echo   PIXEL GP - exe 파일 만들기
echo   (Python이 깔린 PC에서 한 번만 하면 돼)
echo ===============================================
cd /d "%~dp0"
set SRC=pixel_gp.py
if not exist "%SRC%" set SRC=pixel_gp.pyw
if not exist "%SRC%" (
  echo [실패] 이 폴더에 pixel_gp.py 나 pixel_gp.pyw 가 없어.
  pause
  exit /b 1
)
echo 사용할 파일: %SRC%
python -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo.
  echo [실패] pip 설치가 안 됐어. Python이 깔려 있는지 확인해줘.
  pause
  exit /b 1
)
python -m PyInstaller --onefile --noconsole --name PixelGP "%SRC%"
if errorlevel 1 (
  echo.
  echo [실패] exe 만들기 실패. 위 빨간 글씨를 복사해서 보내줘.
  pause
  exit /b 1
)
echo.
echo 완성! dist 폴더 안의 PixelGP.exe 를 친구한테 보내면 돼.
explorer dist
pause
