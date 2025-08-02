@echo off
chcp 65001 >nul
echo 🚀 Whisper-Flashcards 安装脚本
echo ================================

REM 检查 Python 版本
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python 检查通过

REM 检查 Node.js 版本
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Node.js，请先安装 Node.js 18+
    pause
    exit /b 1
)
echo ✅ Node.js 检查通过

REM 创建后端虚拟环境
echo 📦 设置后端环境...
cd backend
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
echo ✅ 后端依赖安装完成

REM 设置前端环境
echo 📦 设置前端环境...
cd ..\frontend
npm install
echo ✅ 前端依赖安装完成

REM 检查 whisper.cpp
echo 🔍 检查 whisper.cpp...
cd ..\whisper.cpp
if not exist "build\bin\Release\whisper-cli.exe" (
    echo ⚠️  warning: whisper.cpp 未编译，请手动编译或下载预编译版本
    echo    编译命令: mkdir build ^&^& cd build ^&^& cmake .. ^&^& cmake --build . --config Release
)

REM 检查模型文件
if not exist "models\ggml-base.en.bin" (
    echo ⚠️  warning: 未找到 Whisper 模型文件，请下载 ggml-base.en.bin 到 models\ 目录
)

echo.
echo 🎉 安装完成！
echo.
echo 下一步：
echo 1. 设置 OPENAI_API_KEY 环境变量
echo 2. 编译 whisper.cpp (如果未编译)
echo 3. 下载 Whisper 模型文件
echo 4. 运行 'cd backend ^&^& uvicorn main:app --reload' 启动后端
echo 5. 运行 'cd frontend ^&^& npm run dev' 启动前端
echo.
echo 详细说明请查看 README.md
pause 