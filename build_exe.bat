@echo off
chcp 65001 >nul
echo ===============================================
echo   PIXEL GP - exe 파일 만들기
echo   (Python이 깔린 PC에서 한 번만 하면 돼)
echo ===============================================
cd /d "%~dp0"
python -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo.
  echo [실패] pip 설치가 안 됐어. Python이 깔려 있는지 확인해줘.
  pause
  exit /b 1
)
python -m PyInstaller --onefile --noconsole --name PixelGP pixel_gp.py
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
