@echo off
setlocal
set "ROOT_DIR=%~dp0"
set "SCHEMA_DIR=%ROOT_DIR%star_schema"
set "EXPR_FILE=%ROOT_DIR%Executive_Dashboard.SemanticModel\definition\expressions.tmdl"
set "PBIP_FILE=%ROOT_DIR%Executive_Dashboard.pbip"

echo [1/2] Configuring DataFolderPath in expressions.tmdl to: %SCHEMA_DIR%
powershell -NoProfile -Command "$q=[char]34; $p='%SCHEMA_DIR%'; $f='%EXPR_FILE%'; $c=[System.IO.File]::ReadAllText($f, [System.Text.UTF8Encoding]::new($false)); $pat='(expression\s+DataFolderPath\s*=\s*'+$q+')[^'+$q+']*('+$q+')'; $c=[regex]::Replace($c,$pat,{param($m)$m.Groups[1].Value+$p+$m.Groups[2].Value}); [System.IO.File]::WriteAllText($f, $c, [System.Text.UTF8Encoding]::new($false))"
if errorlevel 1 (
    echo [ERROR] Failed to update expressions.tmdl
    pause
    exit /b 1
)

echo [2/2] Launching Executive_Dashboard.pbip in Power BI Desktop...
where PBIDesktopStore.exe >nul 2>&1
if not errorlevel 1 (
    start "" PBIDesktopStore.exe "%PBIP_FILE%"
    goto :done
)
if exist "%ProgramFiles%\Microsoft Power BI Desktop\bin\PBIDesktop.exe" (
    start "" "%ProgramFiles%\Microsoft Power BI Desktop\bin\PBIDesktop.exe" "%PBIP_FILE%"
    goto :done
)
start "" "%PBIP_FILE%"
:done
endlocal
