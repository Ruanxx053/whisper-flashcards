# Whisper-Flashcards

> 输入 YouTube/Bilibili 链接 → Whisper 转文本 → LLM 提炼 Q&A → 一键生成 .apkg 卡片包

## 技术栈
- Next.js (前端)
- FastAPI (后端)
- whisper.cpp (本地转录)
- OpenAI SDK (LLM)
- genanki (Anki包生成)
- yt-dlp (音频下载)

## 目录结构
```
whisper-flashcards/
├── backend/
│   ├── main.py            # FastAPI
│   ├── pipeline.py        # 整条链路
│   └── prompts/           # 可 PR 的 prompt 模板
├── frontend/
│   └── pages/index.tsx    # Next.js
├── extension/
│   ├── manifest.json      # Chrome 插件
│   └── popup.html         # 插件弹窗
├── Dockerfile
└── README.md              # 含演示 GIF
```

## 快速开始
详见各子目录说明。

## 演示
![demo](./demo.gif) 