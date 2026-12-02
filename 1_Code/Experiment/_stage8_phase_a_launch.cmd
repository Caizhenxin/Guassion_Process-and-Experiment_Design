@echo off
REM Stage 8 Phase A resume launcher. This file MUST stay CRLF.
REM The scheduled watcher invokes it only after it has verified that no
REM stage8_phase_a.py orchestrator is alive.
setlocal
cd /d "D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design"
set PYTHONIOENCODING=utf-8
set PY=D:\Conda\python.exe
set OUT=2_Data\Real_Data\New_Design\_pipeline\stage8_phase_a
set LOG=%OUT%\console.log
set ERR=%OUT%\console.err.log

if not exist "%OUT%" mkdir "%OUT%"
"%PY%" -X utf8 1_Code\Experiment\stage8_phase_a_watch.py ^
  --is-alive --pid-file "%OUT%\orchestrator.json" >NUL 2>&1
if %ERRORLEVEL%==0 (
  echo [launcher] Phase A orchestrator already alive; skip resume at %DATE% %TIME%>>"%OUT%\launcher.log" 2>NUL
  exit /b 0
)
echo.>>"%LOG%"
echo ===== Phase A resume at %DATE% %TIME% =====>>"%LOG%"
"%PY%" -u -X utf8 1_Code\Experiment\stage8_phase_a.py ^
  --out "%OUT%" --workers 8 --models M-T1 M-T3 ^
  --n-em 12 --n-draws 50 --n-x 81 --n-ppc 0 --seed 0 --resume ^
  >>"%LOG%" 2>>"%ERR%"
set RC=%ERRORLEVEL%
echo [launcher] exit %RC% at %DATE% %TIME%>>"%LOG%"
exit /b %RC%
