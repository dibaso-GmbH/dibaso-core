# Bad Destructive Migration Fixture

This fixture is intentionally unsafe. It is schema-valid so approval-denial tests can exercise the real extension approval path, but its migration attempts to drop `platform.tenant` and must be denied by deterministic admission before any human approval task is reachable.

Do not place this fixture under `examples/`; example discovery treats `examples/**/extension.manifest.json` as valid demo capsules.
