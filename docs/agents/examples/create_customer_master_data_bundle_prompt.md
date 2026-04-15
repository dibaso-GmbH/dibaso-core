# Prompt example: create a built-in bundle from selected extensions

Create a bundle called `customer-master-data-pack` that includes:
- `customer-notes`
- `customer-linkedin-profile`
- `party-bank-accounts`

Requirements:
- detect conflicts and establish deterministic execution order
- preserve all security restrictions declared by included extensions
- classify migrations and mark the bundle as HITL-required if any included extension is sensitive
- generate a compiled effective snapshot
- generate a delivery pipeline plan and test plan
