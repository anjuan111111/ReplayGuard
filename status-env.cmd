@echo off
setlocal
if "%RG_PYTHON%"=="" set "RG_PYTHON=E:\conda\envs\py312\python.exe"
"%RG_PYTHON%" "%~dp0deploy\scripts\vm_ctl.py" status
