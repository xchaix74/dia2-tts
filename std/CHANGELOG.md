
## 2026-11-20 01:36 — STD-2 LOCK
- Fix torch cu132 --no-deps rosak → cu128 tanpa --no-deps ikut melotts
- Tambah whisper_timestamped → POST 500 jadi 200
- WAV 102K RIFF pass, Tailscale /health + /about 200, VRAM 4595.7 MiB
- NOTA: ujian ringkas pun ambik ~10 minit (first WAV) — jangan tulis 5s

## 0.1.0 - 09/12/2026 - Dia2 STD Final - Running on node1

### Added
- STD project at /opt/03-ai-heavy/dia2/std
- Image xchaix74/dia2-tts:std
- Container dia2-tts-std, port 9102, route /tts/dia2-tts-std
- Model nari-labs/Dia2-1B, English only, up to 2 minutes, 2 speakers
- std/requirements.txt direct only, 11 lines incl comment, torch 2.15.0+cu134
- std/Dockerfile CG 3.1.0 template, cudnn-devel base, ffmpeg added, HF_HUB_OFFLINE removed, prefix COPY from test/
- std/scripts/dev.sh copied verbatim from CG, patched for dia2, 773 lines, bash -n passed
- std/server.py __main__ uvicorn on 0.0.0.0:9102, codename dia2, speaker tags \x5bS1\x5d / \x5bS2\x5d
- Central compose block dockerfile std/Dockerfile, image xchaix74/dia2-tts:std, no additional_contexts, no pip-cache

### Fixed
- Torch lock fixed to torch==2.15.0+cu134. torchaudio removed, Dia2 does not use it.
- Dockerfile prefix COPY paths changed to test/example_prefix1.wav and test/example_prefix2.wav.
- Server codename fixed from STD-2 to dia2.
- Server speaker tags fixed to hex escapes to survive paste.
- Server __main__ block added.

### Verified
- Test 1 Simple: /tmp/dia2-test.wav, 278K, 24000 Hz, 142080 frames, 5.92 s, 200 OK.
- Test 2 Real txt audio/transcripts/en/1.txt, 205 chars: /tmp/dia2-test-en1.wav, 421K, 430124 bytes, 24000 Hz, 215040 frames, 8.96 s, 200 OK.
- Audio clear, English, male.
- Logs docker logs dia2-tts-std shows Uvicorn running on 0.0.0.0:9102, GET /health 200 OK, Loading weights 350/350, Detected language English, POST /v1/audio/speech 200 OK x2.
- No errors in final logs. Triton TRITON_DEFAULT_FP_FUSION warning only.

### Known Issue
- Pace fast, as if no full stop. Cause single-speaker wrap + one long line + Dia2 conversational prosody. Not crash. Workaround split into speaker turns, add ..., or tune sampling config.

### Removed
- requirements-lock.yaml not used. Pip decides transitive.
- torchaudio from requirements not used by Dia2.
