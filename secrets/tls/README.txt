Purpose: store TLS certificates and private keys outside git.

Rules:
- Never commit private keys.
- Local certificates are per-developer and machine-specific.
- Staging and production certificates are provisioned by operations, not synced to git.
- If mkcert is used locally, never share or commit the mkcert CA private key.
