@echo off
rem Dung cho lich chay moi dem: tai thoi tiet moi roi chay du doan, ghi vao nhat_ky_dem.txt
cd /d "%~dp0"
.venv\Scripts\python.exe cap_nhat_thoi_tiet.py >> nhat_ky_dem.txt 2>&1
.venv\Scripts\python.exe mo_hinh\chay.py >> nhat_ky_dem.txt 2>&1
