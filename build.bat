@echo off
REM MyTodoList 打包脚本
REM 使用 PyInstaller 将应用打包为可执行文件

echo 正在安装 PyInstaller...
.venv\Scripts\pip.exe install pyinstaller

echo.
echo 正在打包应用...
.venv\Scripts\pyinstaller.exe ^
    --name MyTodoList ^
    --icon assets/icon.ico ^
    --windowed ^
    --onefile ^
    --add-data "assets;assets" ^
    --hidden-import PIL._tkinter_finder ^
    src/main.py

echo.
echo 打包完成！可执行文件位于 dist/MyTodoList.exe
pause
