# STD-2 — dia2 — dia2-tts-std — port 9102

## Status
LOCK — audio ok, external ok (Tailscale 100.94.126.84:9102)

## Engine / Model
- Engine: Dia2
- Model: nari-labs/Dia2-1B
- Repo: nari-labs/dia2
- License: Apache 2.0
- API: POST /v1/audio/speech
- Dialog:  /  — kalau tak letak tag, server bungkus jadi 
- LOUD: peak-normalized 0.98
- Origin: Free to use, no need to ask.

## Bahasa
- Owner claim: EN only — "only supports up to 2 minutes in English"
- Tested node1: EN bagus, MS bunyi macam American
- Note: BM boleh bunyi tapi accent American.

## MASA UJIAN — JANGAN TIPU
- Ujian ringkas pun ambik masa ~10 minit!
- Kenapa lama: build 62s (torch) / 376s (first torch cu128) + first WAV 3 minit load model 1B + download weights HF + transcribe prefix pakai whisper_timestamped + generate
- Next WAV laju sebab model dah warm — tapi first WAV tetap ~10 minit dari install sampai WAV siap
- Jangan tulis "5s" dalam NOTA — 5s tu tunggu container Up je, bukan WAV siap

## Dockerfile.std — fix yang buat pass
1. Buang `--upgrade pip` — tak payah upgrade, rosakkan cache
2. Torch: `torch==2.15.0+cu132` + `--no-deps` ROSAK — `libcudart.so.13` missing
   Betul ikut melotts: `torch torchaudio --index-url .../cu128` tanpa `--no-deps`
3. Tambah `whisper_timestamped` — tanpa dia, POST 500 `ModuleNotFoundError: No module named 'whisper_timestamped'` sebab server hantar prefix_speaker_1/2 setiap kali → Dia2 panggil `build_prefix_plan` → `transcribe_words`
4. PIP-FIRST COPY-LAST — tukar server.py saja tak payah download torch lagi

## dev.sh
- Local: /opt/03-ai-heavy/dia2/std/dev.sh
- Gaya apt-get: install / test / logs / status
- Cari DC/Dockerfile dari tempat dia duduk, walk-up ke root
- Container name TIDAK derive dari folder — SVC tulis terus `dia2-tts-std` sebab folder `dia2` != container `dia2-tts-std`
- Prune / stop old container sebelum up — ikut pattern whisper/slimplus/scripts/dev.sh

## Test 2026-11-20 01:36
- `dev.sh install` → Build 62.0s, Self-test 2 OK, 0 gagal
- `dev.sh test` → /tmp/dia2-test.wav 102K, header RIFF...WAVEfmt...data, POST 200 OK
- Full log: `Loading weights 100% 350/350`, `Detected language: English` x2, `POST 200 OK`
- Tailscale: /health + /about 200, VRAM allocated 4595.7 MiB, device cuda
- Warning tinggal 1: `unauthenticated requests to HF Hub` — HF_TOKEN tak pass dalam container (STD biar dulu)

## TODO FAT
- Pass HF_TOKEN dalam compose (jangan hardcode)
- Fix FutureWarning kalau ada — jangan bawa dari STD
- Try package baru — STD pakai lama sebab engine lama

## BETULAN MASA — 2026-11-20 01:44
- Yang tulis "first WAV 3 minit" tu SALAH — tu agak je, bukan ukur
- Betul: user tunggu depan PuTTY 10 minit dari install sampai WAV siap
- Jangan tulis 3 minit lagi — tulis apa user nampak: 10 minit total

## PENGAJARAN COLD START — 2026-11-20 01:49
- Setiap cold start download hampir 10GB — GILA, jangan ulang
- 10GB = torch cu128 + CUDA + Dia2 1B + whisper + deps + pip cache
- Punca: cache tak persistent — container mati, cache hilang, download balik
- FAT MESTI: volume persistent /root/.cache/huggingface + /root/.cache/pip, jangan rebuild kalau Dockerfile tak berubah, HF_HOME tetap
- Target FAT: first download 10GB sekali je, restart lepas tu 0GB, terus warm

## CARA DEV BETUL — 2026-11-20 01:50
- Dev betul tak download 10GB setiap kali — sekali je, lepas tu simpan dalam volume
- Traefik / Salbier total control pun tak buat 10GB every time — dia orang cuma arah jalan + buka pintu, bukan download model
- STD gila sebab: cache dalam container ephemeral, mati hilang, download balik
- FAT mesti: volume HF + pip persistent, base image torch sekali je, jangan rebuild torch kalau tak ubah Dockerfile

## ROOT CAUSE 10GB — 2026-11-20 01:51
- Image dia2-tts-std:std MEMANG dibina — ada torch + code, tapi TAKDE weights HF
- Weights Dia2 1B + whisper download masa container jalan, simpan dalam /root/.cache/huggingface dalam writable layer container
- dev.sh buat "Stop + remove container lama" setiap install = buang writable layer = buang weights 10GB sekali
- Container baru naik kosong balik = download balik 10GB
- Fix FAT: volume persistent dia2-fat-hf:/root/.cache/huggingface — remove container pun weights tak hilang
- JANGAN bakar weights dalam image — image jadi 10GB+, lagi gila

## dev.sh — 2026-11-20 01:55
- Turunkan container = ./std/dev.sh stop — BUKAN down
- dev.sh takde arahan down — install / reinstall / update / upgrade / start / stop / restart / clean / status / logs / shell / test saja
- Jangan pakai docker compose direct — pakai dev.sh je

## REPAIR — 2026-11-20 02:06 — STOP + DC
- Stop ikut dev.sh stop — down = stop, bukan down
- DC repair: tambah volume /opt/03-ai-heavy/dia2-cache:/root/.cache/huggingface
- Root cause 10GB: weights dalam writable layer container, remove container = buang weights — volume ni fix dia
- DC config pass

## Tambahan 09/12/2026 - Final STD

- Language: en only, up to 2 minutes per request, owner statement English only.
- Voices: no named voices, only 2 speakers S1 and S2, voice by prefix audio, prefix files test/example_prefix1.wav and test/example_prefix2.wav, if no prefix voice random per generation.
- Output: WAV only, PCM_16, 24000 Hz, mono, no MP3 in server.
- Input: must start with speaker tag, server wraps single speaker as S1, for dialogue alternate S1 and S2 per turn.
- Pace: conversational and fast, full stop does not create long pause, test script joins text to one long line, to slow split into speaker turns or add ...
- Footprint: model weights 2.15 GB bf16, RAM 4 GB to 6 GB for 1B.
- Stability: stable for English short text up to 2 minutes, 2 tests both 200 OK, no crash.
- Approach: PyTorch only, owner code 100 percent, no official ONNX, no official C++.
- CG 3.1.0: 1 local pool only std/.cg-local-pool, do not copy cg-fetch into dia2, pip decides transitive, cg-fetch only downloads.
- GPU: node1 RTX 5060 Ti 16GB Blackwell sm_120, CUDA host 13.5, container CUDA 13.5, STD GPU only in practice, CPU fallback exists in code but very slow.
- Verification: /tmp/dia2-test.wav 278K 24000 Hz 142080 frames 5.92 s, /tmp/dia2-test-en1.wav 421K 24000 Hz 215040 frames 8.96 s, both 200 OK, audio clear English male.
