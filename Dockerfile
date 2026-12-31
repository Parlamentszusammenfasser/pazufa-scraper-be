# Based on: https://github.com/astral-sh/uv-docker-example/blob/main/multistage.Dockerfile

## Builder image
FROM ghcr.io/astral-sh/uv:python3.15-trixie-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# Omit development dependencies
ENV UV_NO_DEV=1

# Use the Python of the image, the final image has the same one at the same location
ENV UV_PYTHON_DOWNLOADS=0

# uv needs git for pazufa-metrics-client, which is not on PyPI
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /scraper
# Copy instead of mount to allow rootless run, e.g. with podman
COPY pyproject.toml uv.lock /scraper/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project
COPY . /scraper
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

#######################################################################################
## Final PaZuFa Scraper Image
FROM python:3.15-slim-trixie

RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-deu \
 && rm -rf /var/lib/apt/lists/*

# Setup a non-root user
RUN groupadd --system --gid 999 nonroot \
 && useradd --system --gid 999 --uid 999 --create-home nonroot

# Copy the application from the builder
COPY --from=builder --chown=nonroot:nonroot /scraper /scraper

# Place executables in the environment at the front of the path
ENV PATH="/scraper/.venv/bin:$PATH"

# Use the non-root user to run our application
USER nonroot

WORKDIR /scraper
ENTRYPOINT ["pazufa-scraper-be"]
