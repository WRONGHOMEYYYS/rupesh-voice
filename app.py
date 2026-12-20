import edge_tts
import io
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_voices_cache = None

@app.get("/speech")
async def speech(
    voice: str = Query(...),
    text: str = Query(...),
):
    communicate = edge_tts.Communicate(text, voice)
    audio_bytes = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_bytes.write(chunk["data"])
    audio_bytes.seek(0)
    return StreamingResponse(audio_bytes, media_type="audio/mpeg")

@app.get("/voices")
async def voices():
    global _voices_cache
    if _voices_cache is None:
        all_voices = await edge_tts.list_voices()
        _voices_cache = [
            {"name": v["ShortName"], "gender": v["Gender"], "locale": v["Locale"]}
            for v in all_voices
            if v["Locale"] in ["hi-IN", "en-IN", "en-US"]
        ]
    return _voices_cache

@app.get("/")
async def root():
    return {"status": "ok", "usage": "/speech?voice=hi-IN-MadhurNeural&text=hello"}
