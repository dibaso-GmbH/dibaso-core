# docker/python

**Audience:** operators, developers, and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
This directory contains Python-runtime Docker build assets for the framework, including the optional free-threaded build path.

## Contents
- `Dockerfile.free-threaded`
- `BUILD_MATRIX.md`

## When to use
- use the default CPython 3.14 base for most services
- use the free-threaded build only where compatibility has been validated and there is a real reason to do so

## Related docs
- `docker/python/BUILD_MATRIX.md`
- `docs/architecture/phase0_hardening.md`
