import edge_tts
import io
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI()

# Allow your Lovable app (and anywhere) to call this
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/speech")
async def speech(
    voice: str = Query(..., description="Edge TTS voice id, e.g. hi-IN-MadhurNeural"),
    text: str = Query(..., description="Text to speak"),
):
    communicate = edge_tts.Communicate(text, voice)
    audio_bytes = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_bytes.write(chunk["data"])
    audio_bytes.seek(0)
    return StreamingResponse(audio_bytes, media_type="audio/mpeg")

@app.get("/")
async def root():
    return {"status": "ok", "usage": "/speech?voice=hi-IN-MadhurNeural&text=hello"}
