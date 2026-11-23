# syntax=docker/dockerfile:1.7
#
# Same uv-workspace build pattern as the other Python services: dibaso-common
# hard-depends on dibaso-rust-bindings (PyO3/maturin, built from crates/), so
# the image needs the Rust toolchain plus the crate sources and workspace
# Cargo.toml. A plain `pip install libs/dibaso_common` cannot resolve that
# workspace-only dependency. See LESSONS_LEARNED.md (2026-05-29 and 2026-11-23).
ARG PYTHON_BASE=python:3.14-slim

FROM ${PYTHON_BASE} AS base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV CARGO_HOME=/opt/cargo
ENV RUSTUP_HOME=/opt/rustup
ENV PATH=/opt/cargo/bin:${PATH}

WORKDIR /app

# curl is also used by the compose healthcheck.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
  && rm -rf /var/lib/apt/lists/*

RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | \
  sh -s -- -y --profile minimal --default-toolchain stable && \
  rustc --version && cargo --version

COPY pyproject.toml uv.lock /app/
COPY settings.toml.example /app/settings.toml
COPY infra/ai /app/infra/ai
COPY libs /app/libs
COPY apps /app/apps
COPY examples /app/examples
COPY crates /app/crates
COPY Cargo.toml /app/Cargo.toml
RUN python -m pip install --no-cache-dir -U uv && \
    uv sync --frozen --package dibaso-enterprise-core-mock

FROM base AS runtime
EXPOSE 8055
CMD ["uv", "run", "--package", "dibaso-enterprise-core-mock", "uvicorn", "enterprise_core_mock.main:app", "--host", "0.0.0.0", "--port", "8055"]
