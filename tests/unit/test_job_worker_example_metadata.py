"""job_worker runs execute_activation, so its composition root must hand the example metadata to the catalog recompile."""

import importlib

from dibaso_composition import activator
from dibaso_examples.sqlalchemy_models import metadata


def test_job_worker_sets_example_metadata_for_catalog_recompile(monkeypatch):
    monkeypatch.setattr(activator, "_example_metadata", None)
    importlib.reload(importlib.import_module("job_worker.main"))
    assert activator._example_metadata is metadata
