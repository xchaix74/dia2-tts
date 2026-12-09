# NOTA dia2 - STD Final - Running on node1

## Ringkasan Eksekutif (BM)

Dia2 STD dah siap dan dah jalan di node1. Test audio English dah lepas, clear, lelaki, 24kHz. Ini engine dialog English sahaja, 2 speaker, sehingga 2 minit. Kod owner 100 peratus asli, tidak tambah ciri, tidak buang ciri. Build hanya melalui std/scripts/dev.sh install. Imej xchaix74/dia2-tts:std, port 9102, laluan /tts/dia2-tts-std.

## 1. Identiti

- Projek: /opt/03-ai-heavy/dia2
- STD: /opt/03-ai-heavy/dia2/std
- Imej: xchaix74/dia2-tts:std
- Container / service / router: dia2-tts-std
- Route: /tts/dia2-tts-std
- Port: 9102
- Codename dalam server.py: dia2
- Model: nari-labs/Dia2-1B
- Repo owner: nari-labs/dia2
- Lesen owner: Apache-2.0
- Build ONLY: std/scripts/dev.sh install
- Tiada docker build manual, tiada python server.py terus untuk production.

## 2. Hardware dan Base

- Host: node1
- GPU: RTX 5060 Ti 16GB, Blackwell, sm_120
- CUDA host / driver: 13.5
- CUDA container: 13.5
- Python: 3.14
- Torch: 2.15.0+cu134
- Base image: cudnn-devel, CUDA 13.5
- OS package tambahan: ffmpeg
- HF_HUB_OFFLINE dibuang. Model download melalui HF flow biasa masa first run.

## 3. Apa Dia2

- Dia2 ialah streaming dialogue TTS model dari Nari Labs.
- Keluar November 2025 dalam dua saiz: Dia2-1B dan Dia2-2B.
- STD ini guna Dia2-1B sahaja.
- Senibina: PyTorch, codec audio Kyutai Mimi, parallel decoding inspirasi SoundStorm.
- Generation: streaming, boleh mula selepas beberapa patah perkataan sampai.
- Parameter: 1.1B lebih kurang untuk Dia2-1B.
- Fail berat model.safetensors: 2.15 GB dalam bf16.
- RAM anggaran untuk 1B: 4 GB hingga 6 GB.
- RAM anggaran untuk 2B: 6 GB hingga 10 GB, untuk rujukan sahaja, bukan dalam STD ini.
- Tiada ONNX rasmi, tiada C++ rasmi dari owner. MLX dan GGUF komuniti ada, bukan dalam STD.
- STD approach: PyTorch sahaja, kod owner 100 peratus.

## 4. Bahasa

- Bahasa disokong: en sahaja.
- Owner tulis: model hanya support sehingga 2 minit dalam English.
- Model card language: en.
- Bahasa lain tidak disokong. Kalau hantar BM, bunyi masih accent American, bukan Baku. Itu cross-lingual, bukan bahasa rasmi dia.
- Server about lapor English sahaja. Itu betul, bukan bug.
- Tested node1: EN bagus, suara bagus untuk English. MS boleh bunyi tapi accent American.

## 5. Voice

- Tiada senarai voice bernama.
- Tiada voice S0 hingga S9.
- Hanya 2 speaker: S1 dan S2.
- Tag speaker dalam teks: S1 dan S2 dalam kurungan siku, dalam kod tulis \x5bS1\x5d dan \x5bS2\x5d supaya tahan paste.
- Voice ditentukan oleh fail prefix, bukan nama.
- Fail prefix dalam STD: test/example_prefix1.wav untuk S1, test/example_prefix2.wav untuk S2.
- Prefix audio = zero-shot voice cloning. Bagi audio rujukan pendek, model ikut suara tu.
- Kalau tiada prefix, suara rawak setiap kali generate. Teks sama boleh bagi suara lain sikit.
- Untuk suara stabil dan boleh ulang, sentiasa guna prefix audio yang sama.

## 6. Output Format

- Output dari server: WAV sahaja.
- Encoding: PCM_16
- Sample rate: 24000 Hz
- Channel: mono
- Tiada MP3, tiada OGG, tiada format lain dalam server.
- Kalau perlu MP3, tukar sendiri lepas generate, bukan dalam server.
- Bunyi bukan pertuturan yang model support: ketawa, batuk, mengeluh, tercungap, melalui token seperti (laughs), (applause) dalam skrip.

## 7. Peraturan Input

- Input mesti mula dengan tag speaker. Server bungkus input speaker tunggal jadi S1 dalam kurungan siku automatik.
- Untuk dialog, ganti S1 dan S2 dalam kurungan siku setiap giliran.
- Max generation: lebih kurang 2 minit setiap request, had owner max_context_steps 1500.
- Teks panjang lebih 2 minit akan terpotong atau tak stabil. Pecah teks panjang jadi chunk bawah 2 minit.
- Titik ada dalam teks, tapi Dia2 tidak jadikan titik tu jeda panjang. Pace dia perbualan dan laju.
- Skrip test guna " ".join(text.split()), jadi semua baris baru hilang dan teks jadi satu baris panjang. Itu buat pace rasa lagi laju.
- Untuk perlahan, pecah jadi giliran speaker berasingan, atau tambah ... untuk paksa jeda, atau tune sampling config. Jangan ubah server tanpa backup dan CAT dulu.

## 8. requirements.txt

- Fail: std/requirements.txt
- Peraturan: direct / major sahaja, tiada transitive, tiada requirements-lock.yaml.
- Pip decide transitive.
- Jumlah: 11 baris termasuk komen dan extra index.
- Isi:
- Komen: Dia2 STD direct sahaja, transitive biar pip decide.
- Extra index: https://download.pytorch.org/whl/cu134
- torch 2.15.0+cu134
- transformers 5.12.1
- safetensors 0.5.3
- huggingface-hub 1.33.0
- sphn 0.2.1
- soundfile 0.14.0
- fastapi 0.165.0
- uvicorn 0.54.0
- numpy 2.5.5
- torchaudio dibuang. Dia2 tidak guna dia.
- torch lock cu134, jangan tukar ke cu12.

## 9. server.py

- Fail: std/server.py
- Codename mesti dia2, bukan STD-2.
- Blok __main__ ditambah: uvicorn pada 0.0.0.0:9102.
- Tag speaker mesti tahan paste, guna hex escapes \x5bS1\x5d dan \x5bS2\x5d.
- Logik device: cuda kalau ada, kalau tidak cpu. CPU fallback ada dalam kod, tapi tidak praktikal untuk STD.
- Health: GET /health balas ok.
- About: GET /about lapor model, bahasa, voice.
- Speech: POST /v1/audio/speech, JSON input teks.
- Log dalam English sahaja. Tiada Malay dalam kod, komen, log.

## 10. Dockerfile

- Fail: std/Dockerfile
- Template: CG 3.1.0 template, adapt minimal sahaja.
- Base: cudnn-devel, CUDA 13.5.
- OS package ditambah: ffmpeg.
- HF_HUB_OFFLINE dibuang.
- COPY prefix: test/example_prefix1.wav dan test/example_prefix2.wav, bukan root.
- Tiada additional_contexts, tiada pip-cache dalam central compose untuk dia2.
- Central compose: dockerfile std/Dockerfile, image xchaix74/dia2-tts:std.

## 11. dev.sh

- Fail: std/scripts/dev.sh
- Sumber: salin verbatim dari CG, lepas tu patch untuk laluan dia2, service, port.
- Baris: 773
- Semak: bash -n lulus.
- Build ONLY melalui std/scripts/dev.sh install dari root projek.
- Jangan docker build terus.

## 12. CG 3.1.0 Flow untuk dia2

- 1 local pool sahaja: std/.cg-local-pool.
- Tiada pool lain.
- Jangan salin cg-fetch ke dalam dia2. Single source kekal dalam CG.
- Flow: Dockerfile + pip decide fail tepat. Pip semak .cg-local-pool, hantar fail hilang + URL ke cg-fetch. cg-fetch hanya download.
- Padam .cg-local-pool hanya lepas 100 peratus rebuild berjaya disahkan dengan docker logs tiada ralat, bukan status ok sahaja.
- CG side dikendalikan oleh CG team. Dia2 side hanya adapt minimal Dockerfile.

## 13. Fail Test

- Test data: audio/transcripts/en/1.txt dan fail audio berkaitan.
- Prefix: test/example_prefix1.wav untuk S1, test/example_prefix2.wav untuk S2.
- Test mudah: teks pendek, 278 KB, 24000 Hz, 142080 frame, 5.92 saat, 200 OK.
- Test en/1.txt: 421 KB, 430124 bait, 24000 Hz, 215040 frame, 8.96 saat, 200 OK.
- Cara dengar: cat output wav ke fail, lepas tu main dengan player.
- User sendiri dah dengar audio Dia2 sebelum ini, kualiti sah.

## 14. Verify

- Semak container: docker ps, status Up.
- Semak health: GET /health balas 200 OK.
- Semak log: docker logs, tiada ralat.
- Semak TTS: POST /v1/audio/speech, dapat WAV 200 OK.
- Semak sample rate: 24000 Hz.
- Semak mono dan PCM_16.
- Semak codename: dia2, bukan STD-2.
- Semak port: 9102.
- Semak route: /tts/dia2-tts-std.
- Semak imej: xchaix74/dia2-tts:std.

## 15. Stabiliti

- Owner sebut stability untuk conversation: untuk Dia2, kurang lebih sama level dengan Dia 1 untuk perbualan panjang. Dia2 lebih baik untuk audio lebih 60 saat dan lebih stabil untuk dialog panjang.
- Node1 test: stable untuk chunk bawah 2 minit.
- Untuk audio panjang, pecah jadi chunk dan sambung sendiri, jangan paksa satu request 2 minit lebih.

## 16. Isu Diketahui

- Pace laju: sebab Dia2 dialog style, dan skrip test gabung teks jadi satu baris. Bukan bug server.
- BM accent American: model EN sahaja, cross-lingual bukan bahasa rasmi.
- Tiada voice bernama: hanya S1 dan S2, voice dari prefix.
- Tiada MP3: server WAV sahaja.
- CPU fallback ada, tapi tidak praktikal untuk 1B. Guna GPU.
- Tag speaker hilang kalau paste direct. Guna hex \x5bS1\x5d dan \x5bS2\x5d dalam kod, dan tulis S1 dalam kurungan siku dalam nota.

## 17. Housekeeping

- std/*.bak* dipindah ke backups/.
- std/scripts/*.bak* dan dev.sh lama dipindah ke backups/.
- std/requirements-std02-*.lock dan requirements-torch.txt dipindah ke backups/.
- std/kpm-* dipindah ke test/.
- std/__pycache__ dibuang.
- std/Dockerfile.std dipindah ke backups/.
- docs/NOTA-STD02-CG.md rename ke docs/NOTA-dia2.md.
- docs/CHANGELOG-STD02.md rename ke docs/CHANGELOG-dia2.md.
- Fail .bak dalam docs/ kekal sebagai backup tempatan, jangan upload ke GH.
- Fail test wav dalam test/ dan example_prefix dalam test/ jangan upload kalau besar dan bukan kod. Semak .gitignore sebelum git add.
- Prinsip: GH hanya kod bersih, imej berkaitan, README, CHANGELOG, LICENSE, docs. Nota peribadi, backup, log, db, jangan upload.

## 18. SOP Dia2

- Backup dulu sebelum edit apa-apa. Jangan overwrite direct.
- CAT dulu fail asal sebelum edit. Satu fail satu langkah.
- Tanya dulu sebelum padam atau ubah apa-apa.
- Kod, komen, log, API dalam English sahaja. Chat sahaja BM.
- Jangan guna head / tail / sed. Guna cat fail penuh. Guna heredoc untuk tulis fail penuh.
- Jangan docker build manual. Build ONLY melalui std/scripts/dev.sh install.
- Jangan salin cg-fetch ke dalam dia2.
- Nota append ke md sedia ada dengan heredoc, jangan buat md baru.
- Jangan guna laluan mutlak dalam kod / skrip, anggap hidden path. Tanya dulu kalau jumpa.
- Guna § untuk contoh find-replace, bukan tanda tolak, supaya tidak rosak path.
- Fail dalam std/ mesti asli owner 100 peratus. Model kongsi letak di model/ sama tier dengan std/, bukan subfolder dalam std/.
- Validate lepas setiap langkah: heredoc + compile + kira baris sahaja. Jangan CAT ulang tanpa sebab.

## 19. DH / GH Prep

- DH imej: xchaix74/dia2-tts:std
- DH latest: hanya tag latest kalau user sahkan. Jangan tag latest tanpa sah.
- GH: git add hanya fail yang diluluskan dari root /opt/03-ai-heavy/dia2.
- GH: commit, push ke main.
- Semak git status sebelum add. std/, test/, docs/ masih untracked, jadi semak senarai tepat sebelum add.
- Semak .gitignore: backup, test ignore, kecuali wav prefix yang dibenarkan.
- Fail besar: jangan push wav test besar, jangan push .cg-local-pool, jangan push backups/.

## 20. Takedown Lepas DH / GH

- Lepas DH / GH siap, takedown Dia2 untuk bebas GPU untuk projek TTS mini lain.
- Langkah: docker stop dia2-tts-std
- Lepas tu: docker rm dia2-tts-std
- Semak: docker ps dan nvidia-smi
- Jangan buang imej kecuali user sahkan. Imej kekal di DH dan local untuk guna semula.
- Status akhir: Dia2 STD siap, test lepas, nota siap, sedia DH / GH, lepas tu takedown.

## 21. Masa Kerja

- Kerja dari 9 malam sampai 6 pagi, lebih kurang 9 jam.
- Isu utama bukan Dia2, tapi perubahan assistant yang tidak ikut template CG dan SOP.
- Pelajaran: SESUAIKAN maksud salin template CG verbatim, ubah hanya nilai projek, jangan ubah logik.
