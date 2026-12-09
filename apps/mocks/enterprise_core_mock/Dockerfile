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
  && rm -rf /var/lib/apt/lists/* \
  && groupadd --gid 10001 app \
  && useradd --uid 10001 --gid 10001 --create-home --no-log-init app \
  && mkdir -p /opt/cargo /opt/rustup \
  && chown 10001:10001 /app /opt/cargo /opt/rustup \
  && python -m pip install --no-cache-dir uv==0.13.13

COPY docker/python/install_rustup.sh /usr/local/bin/install_rustup.sh
USER 10001:10001
RUN sh /usr/local/bin/install_rustup.sh

COPY --chown=10001:10001 pyproject.toml uv.lock /app/
COPY --chown=10001:10001 settings.toml.example /app/settings.toml
COPY --chown=10001:10001 infra/ai /app/infra/ai
COPY --chown=10001:10001 libs /app/libs
COPY --chown=10001:10001 apps /app/apps
COPY --chown=10001:10001 examples /app/examples
COPY --chown=10001:10001 crates /app/crates
COPY --chown=10001:10001 Cargo.toml /app/Cargo.toml
RUN uv sync --frozen --package dibaso-enterprise-core-mock

FROM base AS runtime
HEALTHCHECK --interval=5s --timeout=3s --start-period=30s --retries=5 \
  CMD ["curl", "-f", "http://localhost:8055/health"]
EXPOSE 8055
CMD ["uv", "run", "--package", "dibaso-enterprise-core-mock", "uvicorn", "enterprise_core_mock.main:app", "--host", "0.0.0.0", "--port", "8055"]
