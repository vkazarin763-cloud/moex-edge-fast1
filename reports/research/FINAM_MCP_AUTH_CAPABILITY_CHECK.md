# Finam AI Screener MCP authentication probe

Purpose: determine whether the existing Finam AI Screener MCP credentials can support unattended read-only access from GitHub Actions.

The probe uses only the configured `FINAM_MCP_ID` and `FINAM_MCP_TOKEN` secrets. It never prints credentials, access tokens, response bodies, or account data. It first checks unauthenticated MCP initialization, then follows only OAuth metadata explicitly advertised by the server. It attempts `client_credentials` only if the published metadata explicitly lists that grant.

The workflow is isolated to `experiment/finam-ai-screener-mcp-probe`. It does not call broker account, order, position, or execution endpoints. It does not change `main` or any trading workflow.

Interpretation:
- `MCP_AUTHENTICATED`: unattended MCP initialization succeeded.
- `INTERACTIVE_AUTH_REQUIRED`: the advertised OAuth flow needs a human Authenticate/browser step; no headless GitHub Actions login is available through the tested grants.
- `SECRETS_MISSING`: one or both repository secrets are not configured for this workflow.
- Other results indicate a metadata, network, or authorization issue and must not be treated as successful access.

No refresh token is assumed or persisted. No OAuth tokens are written to repository files or artifacts.
