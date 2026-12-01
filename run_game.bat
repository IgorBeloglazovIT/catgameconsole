@echo off
chcp 65001 > nul
mode con: cols=116 lines=38
title КОТ «ТЕНЬ»: Ночные улицы и Крыши (Крупный масштаб HD)
python "%~dp0shadow_platformer_cmd.py"
pause
