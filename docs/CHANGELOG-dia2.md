# CHANGELOG dia2 - STD

All notable changes to Dia2 STD will be documented in this file.
Format: Keep a Changelog. Versioning: Semantic Versioning.
Language: English for code / docs. Chat only in BM.

## [0.1.0] - 09/12/2026 - STD Final - Running on node1

### Added
- Dia2 STD running on node1, image xchaix74/dia2-tts:std, container dia2-tts-std, port 9102, route /tts/dia2-tts-std.
- Model nari-labs/Dia2-1B, owner repo nari-labs/dia2, license Apache-2.0.
- server.py with __main__ uvicorn on 0.0.0.0:9102, codename dia2.
- Health GET /health, About GET /about, Speech POST /v1/audio/speech.
- Output WAV PCM_16, 24000 Hz, mono.
- Prefix audio test/example_prefix1.wav for S1, test/example_prefix2.wav for S2, zero-shot voice cloning.
- Dockerfile based on CG 3.1.0 template, minimal adapt only, base cudnn-devel CUDA 13.5, plus ffmpeg.
- requirements.txt direct / major only, 11 lines, torch 2.15.0+cu134, no transitive, no lock file.
- dev.sh copied verbatim from CG then patched for dia2 path, service, port, 773 lines, bash -n pass.
- docs/NOTA-dia2.md rewritten and reorganized, 21 sections, final.
- .gitignore STD section, backups / test ignores, prefix wav exceptions.

### Changed
- Codename changed from STD-2 to dia2 in server.py.
- Speaker tags changed to hex escapes \x5bS1\x5d and \x5bS2\x5d to survive paste.
- HF_HUB_OFFLINE removed, model download via normal HF flow on first run.
- torchaudio removed from requirements.txt, Dia2 does not use it.
- docs/NOTA-STD02-CG.md renamed to docs/NOTA-dia2.md.
- docs/CHANGELOG-STD02.md renamed to docs/CHANGELOG-dia2.md.

### Fixed
- Server did not start via __main__ before, now uvicorn block added.
- Speaker tags lost on paste before, now hex escapes in code and S1 in kurungan siku wording in nota.
- COPY prefix path fixed to test/example_prefix1.wav and test/example_prefix2.wav, not root.
- requirements.txt cleaned to direct only, transitive left to pip.

### Removed
- No docker build manual, build ONLY via std/scripts/dev.sh install.
- No cg-fetch copy into Dia2, single source stays in CG.
- No requirements-lock.yaml, no requirements-std02-*.lock, no requirements-torch.txt in std/.
- No Dockerfile.std in std/, moved to backups/.
- No __pycache__ in std/.
- No additional_contexts, no pip-cache in central compose for dia2.

### Verified
- Simple test: 278 KB, 24000 Hz, 142080 frames, 5.92 s, 200 OK.
- en/1.txt test: 421 KB, 430124 bytes, 24000 Hz, 215040 frames, 8.96 s, 200 OK.
- /health 200 OK, docker ps Up, docker logs no errors.
- EN audio clear, male, 24kHz, user heard Dia2 audio before, quality confirmed.

### Known Issues
- Pace fast, Dia2 dialogue style plus test script joins text into one line, not a server bug.
- BM accent American, model EN only, cross-lingual not official language.
- No named voices, only S1 and S2 from prefix.
- No MP3, server WAV only.
- CPU fallback exists but not practical for 1B, use GPU.
- Max generation about 2 minutes per request, owner max_context_steps 1500, split long text into chunks.

### Housekeeping
- std/*.bak* moved to backups/.
- std/scripts/*.bak* and old dev.sh moved to backups/.
- std/requirements-std02-*.lock and requirements-torch.txt moved to backups/.
- std/kpm-* moved to test/.
- std/Dockerfile.std moved to backups/.
- docs/*.bak.20261209-1540 kept as local backup, do not upload to GH.

### Next
- DH: tag and push xchaix74/dia2-tts:std, latest only if user confirms.
- GH: git add only approved files from /opt/03-ai-heavy/dia2, commit, push to main.
- Takedown after DH / GH: docker stop dia2-tts-std, docker rm dia2-tts-std, verify docker ps and nvidia-smi, keep image unless user confirms removal.
