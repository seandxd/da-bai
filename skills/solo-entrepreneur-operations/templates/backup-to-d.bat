@echo off
chcp 65001 >nul
title 白泽造物 → D盘备份
color 0B

echo ========================================
echo   白泽造物文件备份工具
echo   源：C:\Users\seanjob\.hermes\baize\
echo   目：D:\baize-backup\
echo ========================================
echo.

set SOURCE=C:\Users\seanjob\.hermes\baize
set DEST=D:\baize-backup

REM --- 检查源目录 ---
if not exist "%SOURCE%" (
    echo [错误] 找不到源目录！
    echo 预期路径：%SOURCE%
    echo.
    echo 可能原因：Hermes 未在默认位置安装
    echo 请在 Windows 文件管理器搜索 "baize" 文件夹
    echo 找到后将本脚本第17行的路径改正确
    echo.
    pause
    exit /b 1
)
echo [OK] 源目录：%SOURCE%

REM --- 准备目标目录 ---
if not exist "%DEST%" mkdir "%DEST%"
echo [OK] 目标目录：%DEST%
echo.

REM --- 执行同步 ---
echo [运行] 正在同步文件到 D 盘...
echo 请不要关闭本窗口...
echo.
robocopy "%SOURCE%" "%DEST%" /MIR /R:2 /W:3 /NP /NDL /NJH /NJS
echo.
echo ========================================
echo   备份完成！
echo   时间：%DATE% %TIME%
echo   从：%SOURCE%
echo   到：%DEST%
echo ========================================
echo.
echo [提示] 首次备份后，后续备份只同步新增/修改的文件
echo        速度会越来越快。
echo.
pause
