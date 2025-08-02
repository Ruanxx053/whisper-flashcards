# Whisper-Flashcards

> 🎯 输入 YouTube/Bilibili 链接 → Whisper 转文本 → LLM 提炼 Q&A → 一键生成 Anki 卡片包

一个智能化的视频学习工具，能够自动从视频中提取知识点并生成 Anki 记忆卡片，让学习更高效！

## ✨ 功能特性

- 🎥 **多平台支持**: 支持 YouTube、Bilibili 等主流视频平台
- 🎤 **智能转录**: 使用 whisper.cpp 进行本地音频转录，保护隐私
- 🤖 **AI 提炼**: 通过 OpenAI GPT 自动提取视频要点并生成问答对
- 📚 **Anki 集成**: 自动生成 .apkg 格式的 Anki 卡片包
- 🌐 **Web 界面**: 提供友好的 Web 界面，操作简单
- 🔌 **浏览器插件**: Chrome 扩展，一键生成卡片
- 🐳 **Docker 支持**: 容器化部署，环境配置简单

## 🏗️ 技术栈

### 后端
- **FastAPI**: 高性能 Python Web 框架
- **whisper.cpp**: 本地语音转录引擎
- **OpenAI SDK**: GPT 模型调用
- **yt-dlp**: 视频下载工具
- **genanki**: Anki 卡片包生成

### 前端
- **Next.js 15**: React 全栈框架
- **TypeScript**: 类型安全
- **Tailwind CSS**: 现代化 UI 设计

### 其他
- **Docker**: 容器化部署
- **Chrome Extension**: 浏览器插件

## 📁 项目结构

```
whisper-flashcards/
├── backend/                 # 后端服务
│   ├── main.py             # FastAPI 主服务
│   ├── pipeline.py         # 核心处理流程
│   ├── api.py              # API 接口
│   ├── local_pipeline.py   # 本地处理脚本
│   └── prompts/            # AI 提示词模板
│       └── qa.txt          # 问答生成提示词
├── frontend/               # 前端应用
│   ├── app/                # Next.js 应用
│   ├── package.json        # 依赖配置
│   └── public/             # 静态资源
├── extension/              # Chrome 插件
│   ├── manifest.json       # 插件配置
│   └── popup.html          # 插件弹窗
├── whisper.cpp/            # Whisper 转录引擎
├── Dockerfile              # Docker 配置
└── README.md               # 项目说明
```

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Node.js 18+
- Git
- OpenAI API Key

### 1. 克隆项目

```bash
git clone https://github.com/Ruanxx053/whisper-flashcards.git
cd whisper-flashcards
```

### 2. 后端设置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install fastapi uvicorn openai yt-dlp genanki

# 设置环境变量
export OPENAI_API_KEY="your-openai-api-key"
# Windows
set OPENAI_API_KEY=your-openai-api-key
```

### 3. 编译 Whisper.cpp

```bash
# 进入 whisper.cpp 目录
cd whisper.cpp

# 编译 (Windows)
mkdir build && cd build
cmake ..
cmake --build . --config Release

# 下载模型
cd models
# 下载 ggml-base.en.bin 模型文件
```

### 4. 前端设置

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 5. 启动服务

```bash
# 启动后端服务
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 启动前端服务 (新终端)
cd frontend
npm run dev
```

## 📖 使用方法

### Web 界面

1. 打开浏览器访问 `http://localhost:3000`
2. 输入视频 URL（支持 YouTube、Bilibili）
3. 点击"生成卡片"按钮
4. 等待处理完成后下载 .apkg 文件
5. 导入 Anki 即可开始学习

### 命令行使用

```bash
# 直接处理视频
cd backend
python pipeline.py "https://www.youtube.com/watch?v=example"
```

### Chrome 插件

1. 打开 Chrome 扩展管理页面
2. 启用开发者模式
3. 加载 `extension` 目录
4. 在视频页面点击插件图标即可生成卡片

## 🔧 配置说明

### 环境变量

```bash
OPENAI_API_KEY=your-openai-api-key  # OpenAI API 密钥
```

### 模型配置

- **Whisper 模型**: 默认使用 `ggml-base.en.bin`
- **GPT 模型**: 默认使用 `gpt-3.5-turbo-16k`

### 自定义提示词

编辑 `backend/prompts/qa.txt` 来自定义问答生成逻辑。

## 🐳 Docker 部署

```bash
# 构建镜像
docker build -t whisper-flashcards .

# 运行容器
docker run -p 8000:8000 -e OPENAI_API_KEY=your-key whisper-flashcards
```

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发流程

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

### 代码规范

- 使用 TypeScript 进行类型检查
- 遵循 PEP 8 Python 代码规范
- 添加适当的注释和文档

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [whisper.cpp](https://github.com/ggerganov/whisper.cpp) - 本地语音转录
- [OpenAI](https://openai.com/) - GPT 模型服务
- [Anki](https://apps.ankiweb.net/) - 记忆卡片软件
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - 视频下载工具

## 📞 联系方式

- GitHub: [@Ruanxx053](https://github.com/Ruanxx053)
- 项目地址: [https://github.com/Ruanxx053/whisper-flashcards](https://github.com/Ruanxx053/whisper-flashcards)

---

⭐ 如果这个项目对你有帮助，请给它一个 Star！ 