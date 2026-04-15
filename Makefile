SHELL := /bin/bash

.PHONY: help doctor up up-full down logs build fmt lint test test-integration smoke alembic-core-upgrade alembic-core-current ui-install ui-dev ui-build ui-test ui-test-e2e release-zip verify-artifact check-lockfiles catalog-compile catalog-dry-run catalog-audit registry-generate registry-verify

help:
	@echo "Targets:"
	@echo "  doctor   - check required local dev dependencies"
	@echo "  up       - start local stack"
	@echo "  up-full  - start local stack (adds optional full profile services)"
	@echo "  down     - stop local stack"
	@echo "  build    - build all Docker images (buildx bake)"
	@echo "  logs     - tail compose logs"
	@echo "  smoke    - run smoke test"
	@echo "  alembic-core-upgrade - upgrade core_api schema to head using DIBASO_ALEMBIC_DATABASE_URL"
	@echo "  alembic-core-current - show current core_api Alembic revision"
	@echo "  fmt      - format (ruff)"
	@echo "  lint     - lint (ruff)"
	@echo "  test     - run unit tests (no Docker required)"
	@echo "  test-integration - run integration tests (requires Docker)"
	@echo "  ui-install - install pnpm workspace dependencies (frozen)"
	@echo "  ui-dev     - run SvelteKit ui shell"
	@echo "  ui-build   - build UI shell"
	@echo "  ui-test    - run frontend tests"
	@echo "  ui-test-e2e - run Playwright tests"
	@echo "  catalog-compile  - compile and load query catalog"
	@echo "  catalog-dry-run  - dry-run catalog compilation report"
	@echo "  catalog-audit    - audit SQLAlchemy metadata annotations"
	@echo "  registry-generate - regenerate skill registry catalogs"
	@echo "  registry-verify   - verify skill registry is not stale"

doctor:
	./scripts/dev_prereqs_check.sh

up:
	docker compose -f compose/docker-compose.yml up -d --build

up-full:
	docker compose -f compose/docker-compose.yml --profile full up -d --build

down:
	docker compose -f compose/docker-compose.yml down -v

logs:
	docker compose -f compose/docker-compose.yml logs -f --tail=200

build:
	docker buildx bake -f docker-bake.hcl

smoke:
	./scripts/smoke_test.sh

fmt:
	ruff format .

lint:
	ruff check .

test:
	uv run pytest -q -m "not integration"

test-integration:
	uv run pytest -q -m integration


alembic-core-upgrade:
	uv run --package dibaso-core-api alembic -c apps/core_api/alembic.ini upgrade head

alembic-core-current:
	uv run --package dibaso-core-api alembic -c apps/core_api/alembic.ini current

ui-install:
	corepack enable && corepack pnpm install --frozen-lockfile

ui-dev:
	corepack pnpm --filter @dibaso/ui-shell dev

ui-build:
	corepack pnpm --filter @dibaso/ui-shell build

ui-test:
	corepack pnpm -r test

ui-test-e2e:
	corepack pnpm --filter @dibaso/ui-shell test:e2e

check-lockfiles:
	.venv/bin/python3 scripts/check_lockfiles.py

release-zip:
	mkdir -p dist
	.venv/bin/python3 scripts/package_release.py --src . --output dist/dibaso-framework-$(VERSION).zip --manifest dist/artifact-manifest.json

verify-artifact:
	.venv/bin/python3 scripts/verify_artifact.py dist/dibaso-framework-$(VERSION).zip

catalog-compile:
	uv run python scripts/generate_query_catalog.py --database-url "$${DATABASE_URL}"

catalog-dry-run:
	uv run python scripts/generate_query_catalog.py --dry-run

catalog-audit:
	uv run python -c "from dibaso_common.db.sqlalchemy_core import metadata as fw; from dibaso_examples.sqlalchemy_models import metadata as ex; from dibaso_query_introspection.sqlalchemy_scan import audit_report; r = audit_report(fw) + audit_report(ex); [print(l) for l in r] if r else print('All columns have complete metadata.')"

registry-generate:
	uv run python -m scripts.skill_extractor --catalogs all

registry-verify:
	uv run python scripts/verify_skill_registry.py
