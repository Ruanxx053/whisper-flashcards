from fastapi import FastAPI, BackgroundTasks, UploadFile, Form, Request
from fastapi.responses import FileResponse, JSONResponse
import uuid
import os
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 或指定你的前端地址如 ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TASKS = {}

import os

def make_paths(tmp_dir: Path) -> tuple[Path, Path]:
    stem = uuid.uuid4().hex
    wav_path = (tmp_dir / stem).with_suffix('.wav').resolve()
    json_path = wav_path.with_suffix('.json')
    return wav_path, json_path

BASE_DIR = Path(__file__).parent.resolve()

def process_audio_task(wav_path, json_path, prompt):
    from local_pipeline import transcribe, make_summary, build_deck
    try:
        text = transcribe(wav_path, json_path)
        summary = make_summary(text, prompt)
        apkg = build_deck([{"Q": "视频要点总结", "A": summary}], f"LocalDeck_{Path(wav_path).stem}")
        TASKS[Path(wav_path).stem] = {"status": "done", "apkg": apkg}
    except Exception as e:
        TASKS[Path(wav_path).stem] = {"status": "error", "error": str(e)}

@app.post("/submit/")
async def submit_audio(file: UploadFile, prompt: str = Form(...)):
    wav_path, json_path = make_paths(BASE_DIR)
    with open(wav_path, "wb") as f:
        f.write(await file.read())
        f.flush()
        os.fsync(f.fileno())
    from local_pipeline import transcribe, make_summary
    text = transcribe(str(wav_path), str(json_path))
    summary = make_summary(text, prompt)
    return JSONResponse({"summary": summary})

@app.post("/submit_url/")
async def submit_url(request: Request):
    data = await request.json()
    url = data.get("url")
    prompt = data.get("prompt", "请根据以下内容，提炼出视频的主要要点，输出为一个简明扼要的中文总结：\n\n{text}")
    if not url:
        return {"error": "缺少视频链接"}
    import yt_dlp
    wav_path, json_path = make_paths(BASE_DIR)
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": str(wav_path.with_suffix('')),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "wav",
            "preferredquality": "192",
        }],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url)
    from local_pipeline import transcribe, make_summary
    text = transcribe(str(wav_path), str(json_path))
    summary = make_summary(text, prompt)
    return JSONResponse({"summary": summary})

@app.get("/status/{task_id}")
def get_status(task_id: str):
    return TASKS.get(task_id, {"status": "not_found"})

@app.get("/download/{task_id}")
def download_apkg(task_id: str):
    info = TASKS.get(task_id)
    if info and info.get("status") == "done":
        return FileResponse(info["apkg"], filename=os.path.basename(info["apkg"]))
    return JSONResponse({"error": "Not ready"}, status_code=404)
