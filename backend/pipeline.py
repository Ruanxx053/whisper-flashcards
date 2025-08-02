import subprocess, json, os, tempfile, genanki, openai, yt_dlp
import sys
import time

openai.api_key = os.getenv("OPENAI_API_KEY")

def log(msg):
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

def download_audio(url: str) -> str:
    log(f"开始下载音频: {url}")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": tempfile.mktemp(suffix=".webm"),
        "quiet": True,
        "retries": 10,
        "fragment_retries": 10,
        "socket_timeout": 30,
        "nocheckcertificate": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        path = ydl.prepare_filename(info)
        log(f"音频下载完成: {path}")
        return path

def transcribe(path: str) -> str:
    log(f"开始转录音频: {path}")
    cmd = [
        r"C:\Users\peace\Desktop\jiaoben\whisper-flashcards\whisper.cpp\build\bin\Release\whisper-cli.exe",
        "-m", r"C:\Users\peace\Desktop\jiaoben\whisper-flashcards\whisper.cpp\models\ggml-base.en.bin",
        "-f", path,
        "-oj"
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        log(f"转录失败: {result.stderr.decode()}")
        raise RuntimeError("whisper.cpp 转录失败")
    log(f"转录完成，输出 JSON: {path.replace('.webm', '.json')}")
    with open(path.replace(".webm", ".json")) as f:
        text = " ".join(seg["text"].strip() for seg in json.load(f)["segments"])
    log(f"转录文本长度: {len(text)} 字符")
    return text

def make_qa(text: str) -> list[dict]:
    log("开始调用 OpenAI 生成问答对")
    prompt = open("prompts/qa.txt", encoding="utf-8").read()
    resp = openai.ChatCompletion.create(
        model="gpt-3.5-turbo-16k",
        messages=[{"role": "user", "content": prompt.format(text=text)}],
        temperature=0.3,
    )
    log("OpenAI 返回结果，解析 JSON")
    qas = json.loads(resp.choices[0].message.content)
    log(f"生成问答对数量: {len(qas)}")
    return qas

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

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python pipeline.py <视频URL>")
        exit(1)
    try:
        log("==== Whisper-Flashcards 自动化流程开始 ====")
        audio = download_audio(sys.argv[1])
        text = transcribe(audio)
        qas = make_qa(text)
        apkg = build_deck(qas, "AutoDeck")
        log(f"流程结束，卡片包路径: {apkg}")
    except Exception as e:
        log(f"流程出错: {e}")
        sys.exit(1) 