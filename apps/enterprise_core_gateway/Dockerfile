# syntax=docker/dockerfile:1.7
ARG PYTHON_BASE=python:3.14-slim

FROM ${PYTHON_BASE} AS base

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV CARGO_HOME=/opt/cargo
ENV RUSTUP_HOME=/opt/rustup
ENV PATH=/opt/cargo/bin:${PATH}

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
  && rm -rf /var/lib/apt/lists/*

# Ensure PyO3/maturin builds work in containerized uv sync and test runs.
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
    uv sync --frozen --package dibaso-enterprise-core-gateway

FROM base AS runtime
CMD ["uv", "run", "--package", "dibaso-enterprise-core-gateway", "python", "-m", "enterprise_core_gateway.main"]

FROM base AS migrator
CMD ["python", "-c", "print('No schema migrations for this service; migrator is a no-op.')"]
