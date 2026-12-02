@echo off
REM Stage 8 Phase A dashboard + auto-resume. This file MUST stay CRLF.
REM Registered as scheduled task DSH_stage8_phase_a_watch.
setlocal
cd /d "D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design"
set DSH_HOME=C:\Users\%USERNAME%\AppData\Roaming\dsh-desktop\harness
set PYTHONIOENCODING=utf-8
set PY=D:\Conda\python.exe
set OUT=2_Data\Real_Data\New_Design\_pipeline\stage8_phase_a

if not exist "%OUT%" mkdir "%OUT%"
"%PY%" -u -X utf8 1_Code\Experiment\stage8_phase_a_watch.py ^
  --out-dir "%OUT%" --pid-file "%OUT%\orchestrator.json" ^
  --relaunch "1_Code\Experiment\_stage8_phase_a_launch.cmd" ^
  --job-id stage8_phase_a --loop --every 30 --auto-resume ^
  --max-restart 5 --min-gap 300 --startup-wait 20 ^
  >>"%OUT%\watch.log" 2>>"%OUT%\watch.err.log"
exit /b %ERRORLEVEL%
