@echo off
setlocal
pushd "%~dp0"
if errorlevel 1 exit /b 1

set "FAILED="
for %%S in (*.asc) do (
    if exist "%%~fS" (
        call :remove "%%~dpnS.net"
        call :remove "%%~dpnS.log"
        call :remove "%%~dpnS.raw"
        call :remove "%%~dpnS.op.raw"
    )
)

popd
if defined FAILED exit /b 1
echo LTspice simulation artifacts cleaned. Plot settings and source files were kept.
exit /b 0

:remove
if not exist "%~1" exit /b 0
del /q "%~1"
if exist "%~1" (
    echo ERROR: Could not remove "%~1"
    set "FAILED=1"
) else (
    echo Removed "%~1"
)
exit /b 0
