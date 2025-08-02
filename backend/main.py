from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pipeline import download_audio, transcribe, make_qa, build_deck
import os, uuid

app = FastAPI()
os.makedirs("tmp", exist_ok=True)

@app.post("/generate")
async def generate(url: str, lang: str = "en"):
    try:
        audio = download_audio(url)
        text  = transcribe(audio)
        qas   = make_qa(text)
        deck  = build_deck(qas, f"Auto-{uuid.uuid4().hex[:6]}")
        return FileResponse(deck, filename="deck.apkg", media_type="application/octet-stream")
    except Exception as e:
        raise HTTPException(400, str(e)) 