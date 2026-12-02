# Provisioning gVisor (runsc) for the agent shell sandbox

The `shell.run` agent tool (plan 170 H3) executes untrusted, AI-generated
commands inside **ephemeral Docker containers gated by gVisor**. gVisor
(`runsc`) intercepts the container's system calls in a user-space kernel,
isolating them from the host kernel and closing the container-escape gap that
standard (shared-kernel) containers leave open.

> **Fail-closed:** until `runsc` is registered as a Docker runtime on a worker
> node, `shell.run` is registered but every invocation fails with
> `WF_AGENT_SHELL_SANDBOX_FAILED`. The worker **never** falls back to the host
> `runc` runtime. This is intentional — no untrusted code runs unsandboxed.

## 1. Install gVisor on every worker node

Follow the upstream install (https://gvisor.dev/docs/user_guide/install/). On a
Debian/Ubuntu worker, the gVisor `runsc` binary is installed to `/usr/local/bin`
(or `/usr/bin`) and made executable.

## 2. Register `runsc` as a Docker runtime

Add the runtime to `/etc/docker/daemon.json`:

```json
{
  "runtimes": {
    "runsc": {
      "path": "/usr/local/bin/runsc"
    }
  }
}
```

Then restart the Docker daemon so the runtime is picked up:

```bash
sudo systemctl reload docker   # or: sudo systemctl restart docker
```

## 3. Verify the runtime is registered

```bash
docker info --format '{{json .Runtimes}}'
# must include "runsc"
docker run --rm --runtime=runsc hello-world
```

The `DockerSandboxRunner` checks `client.info()["Runtimes"]` for `runsc` before
spawning a container (`runtime_available()`); if it is absent it raises
`WF_AGENT_SHELL_SANDBOX_FAILED`.

## 4. Sandbox lockdown (enforced by the runner, not configurable per-call)

Every `shell.run` container is spawned with:

- `runtime='runsc'` (gVisor)
- `network_disabled=True` (no egress)
- read-only root FS + a single writable tmp workspace mount
- `cap_drop=['ALL']`, `security_opt=['no-new-privileges']`, non-root user
- `nano_cpus`, `mem_limit`, `pids_limit` caps (DoS protection)
- a wall-clock deadline (`WF_AGENT_SHELL_TIMEOUT` on overrun)
- `container.remove(force=True)` in a `finally` block (no leaked containers)

No secret/credential is passed into the sandbox env unless explicitly scoped to
that tool for that tenant. stdout/stderr are tail-captured and size-capped.

## See also

- Architecture: `_devel/archive/170_extension_approval_via_workflow_engine.yaml` (phase H3)
- Code: `libs/dibaso_composition/sandbox/runner.py`, `.../sandbox/shell_tool.py`
- Agentic overview: `docs/development/agentic-workflows.md`
