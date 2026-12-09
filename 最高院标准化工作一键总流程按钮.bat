@echo off
chcp 936 >nul
title 最高院标准化工作 一键总流程
cd /d "%~dp0"

echo ============================================
echo   最高院标准化工作 - 一键总流程
echo   抓取 - 清洗 - 脱敏 - 元信息
echo ============================================
echo.

where python >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0一键总流程.py"
    goto :end
)

where python3 >nul 2>nul
if %errorlevel%==0 (
    python3 "%~dp0一键总流程.py"
    goto :end
)

echo [错误] 未找到 Python，请先安装 Python 3 并加入系统 PATH。
echo.
pause
exit /b 1

:end
exit /b 0
