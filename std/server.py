import os, io, time, uuid, tempfile
import torch
import soundfile as sf
from fastapi import FastAPI
from fastapi.responses import Response
from pydantic import BaseModel

app = FastAPI(title="dia2-tts-std")

# Lazy load, do not load on import, keep /health fast
_model = None
def get_model():
    global _model
    if _model is None:
        from dia2.engine import Dia2
        hf = os.environ.get("DIA2_HF", "nari-labs/Dia2-1B")
        _model = Dia2(repo=hf, device="cuda" if torch.cuda.is_available() else "cpu", dtype="bfloat16")
    return _model

class Req(BaseModel):
    input: str
    voice: str = "default"
    # Dia2 uses prefix wav from repo, not voice name
    prefix1: str = "example_prefix1.wav"
    prefix2: str = "example_prefix2.wav"

@app.get("/health")
def health():
    vram = 0
    if torch.cuda.is_available():
        vram = torch.cuda.memory_allocated() / 1024 / 1024
    return {"status": "ok", "codename": "dia2", "service": "dia2-tts-std", "device": "cuda" if torch.cuda.is_available() else "cpu", "vram": {"allocated_mib": round(vram, 1)}}

@app.get("/about")
def about():
    return {
        "codename": "dia2",
        "folder_asal": "dia2",
        "service": "dia2-tts-std",
        "container": "dia2-tts-std",
        "image": "dia2-tts-std:std",
        "port_std": 9102,
        "route_traefik": "/tts/dia2-tts-std",
        "engine": "Dia2",
        "model": "nari-labs/Dia2-1B",
        "repo": "nari-labs/dia2",
        "license": "Apache 2.0",
        "language_owner_claim": "EN only",
        "language_tested_node1": "EN good, MS sounds like American",
        "language_note": "Owner: only supports up to 2 minutes in English. BM works but American accent.",
        "api": "POST /v1/audio/speech",
        "dialog": "\x5bS1\x5d / \x5bS2\x5d - if no tag, server wraps as \x5bS1\x5d",
        "loud": "peak-normalized 0.98",
        "origin": "Free to use, no need to ask."
    }

@app.post("/v1/audio/speech")
def tts(req: Req):
    model = get_model()
    text = req.input.strip()
    if not text:
        return Response(content=b"", media_type="audio/wav", status_code=400)
    # If user does not put tag, wrap as 1 speaker
    if "\x5bS1\x5d" not in text and "\x5bS2\x5d" not in text:
        text = f"\x5bS1\x5d {text}"
    # Prefix from repo, file is at /app in Docker
    p1 = req.prefix1 if os.path.exists(req.prefix1) else "/app/example_prefix1.wav"
    p2 = req.prefix2 if os.path.exists(req.prefix2) else "/app/example_prefix2.wav"
    # Dia2 generate per original engine.py, return GenerationResult(waveform tensor, sample_rate from mimi)
    from dia2.generation import GenerationConfig, SamplingConfig
    cfg = GenerationConfig(cfg_scale=6.0, audio=SamplingConfig(temperature=0.8, top_k=50))
    result = model.generate(text, config=cfg, prefix_speaker_1=p1, prefix_speaker_2=p2)
    sr = int(result.sample_rate) if hasattr(result, "sample_rate") else 24000
    wav_t = result.waveform
    out = wav_t.detach().cpu().numpy()
    if out.ndim == 2:
        out = out[0]
    # Peak normalize LOUD 0.98
    import numpy as np
    audio = np.asarray(out, dtype=np.float32)
    peak = np.max(np.abs(audio)) if audio.size else 0
    if peak > 0:
        audio = audio / peak * 0.98
    buf = io.BytesIO()
    sf.write(buf, audio, sr, format="WAV", subtype="PCM_16")
    return Response(content=buf.getvalue(), media_type="audio/wav")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9102)
