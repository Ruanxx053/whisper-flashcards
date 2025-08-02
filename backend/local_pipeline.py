#!/usr/bin/env python3


import json
import os
import sys
import time
import subprocess
import genanki
from openai import OpenAI
import traceback
import re
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # 自动读取 .env 文件

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
)

def log(msg: str):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

# 1. 转录（若已有 JSON 则跳过）
def transcribe(wav_path: str, json_path: str) -> str:
    wav_path = Path(wav_path)
    json_path = Path(json_path)
    if json_path.exists():
        log("检测到现成 JSON，跳过转录")
    else:
        log("开始转录音频")
        WHISPER_CLI = Path(r"C:\Users\peace\Desktop\jiaoben\whisper-flashcards\whisper.cpp\build\bin\Release\whisper-cli.exe")
        MODEL_PATH = Path(r"C:\Users\peace\Desktop\jiaoben\whisper-flashcards\whisper.cpp\models\ggml-base.en.bin")
        base = str(wav_path.with_suffix(''))  # 去掉 .wav 后缀
        if not wav_path.exists():
            print("[ERROR] 音频文件在转录前已丢失:", wav_path)
        else:
            print("[DEBUG] 转录前文件存在，大小:", wav_path.stat().st_size)
        cmd = [
            str(WHISPER_CLI),
            "-m", str(MODEL_PATH),
            "-f", str(wav_path),
            "-oj",
            "-of", base
        ]
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(wav_path.parent)
        )
        if result.returncode != 0:
            log(f"转录失败:\n{result.stderr}")
            raise RuntimeError("whisper.cpp 转录失败")
    with json_path.open('r', encoding='utf-8-sig') as f:
        data = json.load(f)
    text = " ".join(seg["text"].strip() for seg in data["transcription"])
    log(f"转录文本长度: {len(text)} 字符")
    return text

# 2. 用 DashScope 生成问答对
def make_qa(text: str) -> list[dict]:
    log("开始生成问答对... (DashScope)")
    prompt_path = "prompts/qa.txt"
    if not os.path.isfile(prompt_path):
        raise FileNotFoundError("缺少 prompts/qa.txt")
    prompt = open(prompt_path, encoding="utf-8").read()
    prompt = prompt.replace("{text}", text)

    resp = client.chat.completions.create(
        model="qwen-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )

    # === 调试：打印原始返回 ===
    try:
        raw = resp.choices[0].message.content
    except Exception as e:
        print("DashScope API 返回异常：", resp)
        sys.stdout.flush()
        raise e
    print("=== DashScope 原始返回 ===")
    print(raw)
    sys.stdout.flush()

    # 去掉可能的 ```json ... ``` 包裹
    clean = re.sub(r'^```json\s*|\s*```$', '', raw.strip(), flags=re.MULTILINE)
    qas = json.loads(clean)
    # =========================

    log(f"生成问答对数量: {len(qas)}")
    return qas

def make_summary(text: str, prompt: str) -> str:
    log("开始生成视频要点总结...")
    prompt = prompt.replace("{text}", text)
    resp = client.chat.completions.create(
        model="qwen-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    summary = resp.choices[0].message.content
    print("=== DashScope 原始返回 ===")
    print(summary)
    sys.stdout.flush()
    return summary

# 3. 生成 Anki 卡片包
def build_deck(qas: list[dict], title: str) -> str:
    log(f"开始生成 Anki 卡片包: {title}")
    model = genanki.Model(
        1607392319,
        "WhisperQA",
        fields=[{"name": "Question"}, {"name": "Answer"}],
        templates=[{
            "name": "Card 1",
            "qfmt": "{{Question}}",
            "afmt": "{{FrontSide}}<hr>{{Answer}}",
        }],
    )
    deck = genanki.Deck(2059400110, title)
    for qa in qas:
        note = genanki.Note(model=model, fields=[qa["Q"], qa["A"]])
        deck.add_note(note)
    outfile = os.path.join(os.getcwd(), f"{title}.apkg")
    genanki.Package(deck).write_to_file(outfile)
    log(f"Anki 卡片包已保存: {outfile}")
    return outfile

# 4. 主流程
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python local_pipeline.py <本地.wav>")
        sys.exit(1)
    try:
        log("==== 本地音频流程开始 ====")
        audio = sys.argv[1]
        text = transcribe(audio)
        qas = make_qa(text)
        apkg = build_deck(qas, "LocalDeck")
        log(f"流程结束，卡片包路径: {apkg}")
    except Exception as e:
        log(f"流程出错: {e}")
        print("=== 发生异常 ===")
        traceback.print_exc()
        sys.stdout.flush()
        sys.exit(1)