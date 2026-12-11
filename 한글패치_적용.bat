@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title Christmas Tina 한글패치 v1.0.1
cd /d "%~dp0"
set "XD=%~dp0korean_patch\xdelta3.exe"
set "T=%~dp0korean_patch"
set "ERR=0"
set "DONE=0"
set "SKIP=0"
echo ================================================
echo  Christmas Tina -泡沫冬景- 비공식 한국어 패치 v1.0.1
echo ================================================
echo.
if not exist "%XD%" (
  echo [오류] korean_patch 폴더를 찾을 수 없습니다.
  echo        압축 안의 파일을 모두 게임 폴더에 풀었는지 확인해 주세요.
  goto :end
)
if not exist "ChristmasTina_Data\resources.assets" (
  echo [오류] 게임 폴더가 아닙니다. 이 파일을 ChristmasTina.exe가 있는 폴더에서 실행해 주세요.
  echo        Steam 라이브러리에서 게임 우클릭 - 관리 - 로컬 파일 보기
  goto :end
)
tasklist /fi "imagename eq ChristmasTina.exe" 2>nul | find /i "ChristmasTina.exe" >nul
if not errorlevel 1 (
  echo [오류] 게임이 켜져 있습니다. 게임을 끄고 다시 실행해 주세요.
  goto :end
)
echo 원본 파일을 확인하며 적용합니다. 큰 파일이 있어 1~2분쯤 걸립니다...
for /f "usebackq tokens=1-5 delims=|" %%a in ("%T%\files.txt") do call :apply "%%a" %%b %%c %%d %%e
echo.
echo 적용 !DONE!개, 이미 적용됨 !SKIP!개
if "%ERR%"=="0" (
  echo 완료했습니다. 게임을 켜면 한국어로 나옵니다.
) else (
  echo 일부 파일을 적용하지 못했습니다. 위 메시지를 확인해 주세요.
  echo 게임 파일이 바뀌었다면 Steam에서 게임 우클릭 - 속성 - 설치된 파일 - "게임 파일 무결성 확인" 후 다시 실행해 주세요.
)
:end
echo.
pause
exit /b

:apply
set "F=%~1"
if not exist "%F%" (
  echo   [오류] %F% 파일이 없습니다.
  set "ERR=1"
  exit /b
)
echo   %F%
call :md5 "%F%"
if /i "!H!"=="%3" (
  set /a SKIP+=1
  exit /b
)
if not "%5"=="" if /i "!H!"=="%5" (
  echo   [오류] %F% : 이전 버전 한글패치가 적용된 파일입니다.
  echo          Steam에서 "게임 파일 무결성 확인"을 한 뒤 다시 실행해 주세요.
  set "ERR=1"
  exit /b
)
if /i not "!H!"=="%2" (
  echo   [오류] %F% : 원본 파일과 다릅니다.
  set "ERR=1"
  exit /b
)
"%XD%" -d -f -s "%F%" "%T%\delta\%4" "%F%.ko.tmp" >nul 2>&1
if errorlevel 1 (
  echo   [오류] %F% : 패치를 적용하지 못했습니다.
  del /q "%F%.ko.tmp" 2>nul
  set "ERR=1"
  exit /b
)
call :md5 "%F%.ko.tmp"
if /i not "!H!"=="%3" (
  echo   [오류] %F% : 적용 결과가 맞지 않습니다.
  del /q "%F%.ko.tmp"
  set "ERR=1"
  exit /b
)
move /y "%F%.ko.tmp" "%F%" >nul
set /a DONE+=1
exit /b

:md5
set "H="
for /f "skip=1 delims=" %%h in ('certutil -hashfile "%~1" MD5') do (
  if not defined H set "H=%%h"
)
set "H=!H: =!"
exit /b
