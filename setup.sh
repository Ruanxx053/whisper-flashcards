#!/bin/bash

echo "🚀 Whisper-Flashcards 安装脚本"
echo "================================"

# 检查 Python 版本
python_version=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
if [[ $(echo "$python_version >= 3.8" | bc -l) -eq 0 ]]; then
    echo "❌ 需要 Python 3.8 或更高版本，当前版本: $python_version"
    exit 1
fi
echo "✅ Python 版本检查通过: $python_version"

# 检查 Node.js 版本
node_version=$(node --version 2>&1 | grep -oE '[0-9]+')
if [[ $node_version -lt 18 ]]; then
    echo "❌ 需要 Node.js 18 或更高版本，当前版本: $node_version"
    exit 1
fi
echo "✅ Node.js 版本检查通过: $(node --version)"

# 创建后端虚拟环境
echo "📦 设置后端环境..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "✅ 后端依赖安装完成"

# 设置前端环境
echo "📦 设置前端环境..."
cd ../frontend
npm install
echo "✅ 前端依赖安装完成"

# 检查 whisper.cpp
echo "🔍 检查 whisper.cpp..."
cd ../whisper.cpp
if [ ! -f "build/bin/Release/whisper-cli" ] && [ ! -f "build/bin/Release/whisper-cli.exe" ]; then
    echo "⚠️  warning: whisper.cpp 未编译，请手动编译或下载预编译版本"
    echo "   编译命令: mkdir build && cd build && cmake .. && cmake --build . --config Release"
fi

# 检查模型文件
if [ ! -f "models/ggml-base.en.bin" ]; then
    echo "⚠️  warning: 未找到 Whisper 模型文件，请下载 ggml-base.en.bin 到 models/ 目录"
fi

echo ""
echo "🎉 安装完成！"
echo ""
echo "下一步："
echo "1. 设置 OPENAI_API_KEY 环境变量"
echo "2. 编译 whisper.cpp (如果未编译)"
echo "3. 下载 Whisper 模型文件"
echo "4. 运行 'cd backend && uvicorn main:app --reload' 启动后端"
echo "5. 运行 'cd frontend && npm run dev' 启动前端"
echo ""
echo "详细说明请查看 README.md" 