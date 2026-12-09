# dia2-tts-std - tiru template CG 3.1.0, guna requirements.txt saja
# Local first. Internet second. Catch and release.
# Build ONLY via: ./scripts/dev.sh install (generic dev.sh, DC central 03-ai-heavy)
# DO NOT docker build manually. dev.sh decides, Dockerfile follows.
# CG rules: 1 pool, 1 guardian. Pool is 1 flat folder. DB is light index only.
# 1 local pool only: .cg-local-pool. No other local pool.
#
# CONTRACT sama seperti CG 3.1.0:
#   dev.sh only reads Dockerfile. dev.sh does NOT fetch.
#   dev.sh passes CG_AVAILABLE as build-arg only.
#   Dockerfile is brain. Dockerfile calls requirements.txt dan pyproject.toml.
#   requirements.txt hanya major saja, tak perlu transitive. pip akan pandai cari transitive.
#   Dockerfile COPY .cg-local-pool/ /tmp/cg-local-pool/ - 1 local pool only for build-context.
#   Tiada dry-run, tiada lock, tiada cg-fetch, tiada --no-index.
FROM nvidia/cuda:13.5.0-cudnn-devel-ubuntu26.04
ARG CG_AVAILABLE=0
ARG CG_VERSION=3.1.0
ENV CG_VERSION=$CG_VERSION
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip python3-venv python3-dev build-essential git curl ffmpeg && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /app/venv
COPY std/.cg-local-pool/ /tmp/cg-local-pool/
COPY std/requirements.txt /tmp/requirements.txt
COPY std/Dockerfile /app/Dockerfile
COPY pyproject.toml /app/pyproject.toml
COPY dia2/ /app/dia2/
COPY std/server.py /app/server.py
COPY test/example_prefix1.wav /app/example_prefix1.wav
COPY test/example_prefix2.wav /app/example_prefix2.wav
RUN if [ "$CG_AVAILABLE" = "1" ]; then \
      echo "CG build: CG OK, pip cari dari pool dulu, transitive dari internet kalau tak ada"; \
      /app/venv/bin/pip install --find-links /tmp/cg-local-pool -r /tmp/requirements.txt; \
      /app/venv/bin/pip install --find-links /tmp/cg-local-pool setuptools wheel; \
      /app/venv/bin/pip install --find-links /tmp/cg-local-pool --no-build-isolation -e .; \
    else \
      echo "CG build: CG not up, install from internet (bootstrap)"; \
      /app/venv/bin/pip install -r /tmp/requirements.txt; \
      /app/venv/bin/pip install setuptools wheel; \
      /app/venv/bin/pip install --no-build-isolation -e .; \
    fi
EXPOSE 9102
CMD ["/app/venv/bin/python", "-u", "server.py"]
