# Build all deployable images in this monorepo.
# Usage:
#   docker buildx bake -f docker-bake.hcl

group "default" {
  targets = [
    "core-api-runtime",
    "agent-api-runtime",
    "mcp-server-runtime",
    "enterprise-core-gateway-runtime",
    "job-worker-runtime",
    "edge-gateway-runtime",
    "ui-shell"
  ]
}

target "python-free-threaded" {
  context = "."
  dockerfile = "docker/python/Dockerfile.free-threaded"
  tags = ["dibaso/python:3.14-free-threaded"]
}

target "core-api-runtime" {
  context = "."
  dockerfile = "apps/core_api/Dockerfile"
  target = "runtime"
  tags = ["dibaso/core-api:local"]
}

target "core-api-migrator" {
  context = "."
  dockerfile = "apps/core_api/Dockerfile"
  target = "migrator"
  tags = ["dibaso/core-api-migrator:local"]
}

target "core-api-runtime-ft" {
  inherits = ["core-api-runtime"]
  args = { PYTHON_BASE = "dibaso/python:3.14-free-threaded" }
  contexts = { "dibaso/python:3.14-free-threaded" = "target:python-free-threaded" }
  tags = ["dibaso/core-api:ft-local"]
}

target "agent-api-runtime" {
  context = "."
  dockerfile = "apps/agent_api/Dockerfile"
  target = "runtime"
  tags = ["dibaso/agent-api:local"]
}

target "agent-api-migrator" {
  context = "."
  dockerfile = "apps/agent_api/Dockerfile"
  target = "migrator"
  tags = ["dibaso/agent-api-migrator:local"]
}

target "mcp-server-runtime" {
  context = "."
  dockerfile = "apps/mcp_server/Dockerfile"
  target = "runtime"
  tags = ["dibaso/mcp-server:local"]
}

target "mcp-server-migrator" {
  context = "."
  dockerfile = "apps/mcp_server/Dockerfile"
  target = "migrator"
  tags = ["dibaso/mcp-server-migrator:local"]
}

target "enterprise-core-gateway-runtime" {
  context = "."
  dockerfile = "apps/enterprise_core_gateway/Dockerfile"
  target = "runtime"
  tags = ["dibaso/enterprise-core-gateway:local"]
}

target "enterprise-core-gateway-migrator" {
  context = "."
  dockerfile = "apps/enterprise_core_gateway/Dockerfile"
  target = "migrator"
  tags = ["dibaso/enterprise-core-gateway-migrator:local"]
}

target "job-worker-runtime" {
  context = "."
  dockerfile = "apps/job_worker/Dockerfile"
  target = "runtime"
  tags = ["dibaso/job-worker:local"]
}

target "job-worker-migrator" {
  context = "."
  dockerfile = "apps/job_worker/Dockerfile"
  target = "migrator"
  tags = ["dibaso/job-worker-migrator:local"]
}

target "edge-gateway-runtime" {
  context = "."
  dockerfile = "apps/edge_gateway/Dockerfile"
  target = "runtime"
  tags = ["dibaso/edge-gateway:local"]
}

target "edge-gateway-migrator" {
  context = "."
  dockerfile = "apps/edge_gateway/Dockerfile"
  target = "migrator"
  tags = ["dibaso/edge-gateway-migrator:local"]
}

target "ui-shell" {
  context = "."
  dockerfile = "apps/ui_shell/Dockerfile"
  tags = ["dibaso/ui-shell:local"]
}
