# dia2-tts - STD

Dia2 STD running on node1. Streaming dialogue TTS, English only, 2 speakers, up to 2 minutes.

Owner code 100 percent original, no features added, no features removed. Build ONLY via std/scripts/dev.sh install.

## Identity

- Project: /opt/03-ai-heavy/dia2
- STD: /opt/03-ai-heavy/dia2/std
- Image: xchaix74/dia2-tts:std
- Container / service / router: dia2-tts-std
- Route: /tts/dia2-tts-std
- Port: 9102
- Codename: dia2
- Model: nari-labs/Dia2-1B
- Owner repo: nari-labs/dia2
- Owner license: Apache-2.0

## Hardware

- Host: node1
- GPU: RTX 5060 Ti 16GB, Blackwell, sm_120
- CUDA host / driver: 13.5
- CUDA container: 13.5
- Python: 3.14
- Torch: 2.15.0+cu134
- Base: cudnn-devel, CUDA 13.5, plus ffmpeg

## What is Dia2

- Dia2 is a streaming dialogue TTS model from Nari Labs, released Nov 2025, in two sizes Dia2-1B and Dia2-2B.
- This STD uses Dia2-1B only.
- Architecture: PyTorch, Kyutai Mimi audio codec, parallel decoding inspired by SoundStorm.
- Parameters about 1.1B, model.safetensors 2.15 GB bf16, RAM 4 GB to 6 GB.
- Generation is streaming, can start after the first few words arrive.

## Language, Voice, Output

- Language: en only. Model only supports up to 2 minutes of generation in English.
- Voice: no named voices, only 2 speakers S1 and S2 in square brackets, in code \x5bS1\x5d and \x5bS2\x5d.
- Voice comes from prefix audio files, not from names. Prefix: test/example_prefix1.wav for S1, test/example_prefix2.wav for S2.
- Output: WAV only, PCM_16, 24000 Hz, mono. No MP3 in server.
- Non-speech sounds: laugh, cough, sigh, gasp, via tokens such as (laughs), (applause).

## API

- Health: GET /health returns ok
- About: GET /about reports model, language, voice
- Speech: POST /v1/audio/speech, JSON text input
- Input must start with a speaker tag. Server wraps single-speaker input as S1 in square brackets automatically.
- Max generation about 2 minutes, owner limit max_context_steps 1500. Split long text into chunks under 2 minutes.

## Build

- Build ONLY: std/scripts/dev.sh install from project root.
- No manual docker build, no direct python server.py for production.
- requirements.txt direct / major only, 11 lines, torch 2.15.0+cu134, pip decides transitive, no lock file.
- Dockerfile template CG 3.1.0, minimal adapt only, base cudnn-devel CUDA 13.5, plus ffmpeg.
- CG flow: 1 local pool only std/.cg-local-pool, Dockerfile + pip decide exact files, pip checks pool, forwards missing file + URL to cg-fetch, cg-fetch only downloads. Do not copy cg-fetch into dia2.

## Verified

- Simple test: 278 KB, 24000 Hz, 142080 frames, 5.92 s, 200 OK.
- en/1.txt test: 421 KB, 430124 bytes, 24000 Hz, 215040 frames, 8.96 s, 200 OK.
- /health 200 OK, docker ps Up, docker logs no errors.
- EN audio clear, male, 24kHz, user already heard Dia2 audio before.

## Files

- std/server.py, std/Dockerfile, std/requirements.txt, std/scripts/dev.sh
- std/NOTA.md, std/CHANGELOG.md
- docs/NOTA-dia2.md, docs/CHANGELOG-dia2.md
- test/example_prefix1.wav, test/example_prefix2.wav

## Owner Note

- Owner code in folder dia2/, gradio_app.py, input.txt, pyproject.toml, uv.lock stays original owner code.
- This README is STD version. Original owner README is backed up locally as README.md.bak.20261209-1700, not uploaded to GH.
- License: Apache-2.0, owner Nari Labs. STD follows same license.
