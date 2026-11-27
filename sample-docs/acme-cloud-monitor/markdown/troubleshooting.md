# Troubleshoot agent connection issues

Use this topic when a host shows the status **Not reporting** in the Acme console.

## The host doesn't appear after installation

1. Check that the host can reach `ingest.example.com` on port 443.
2. Confirm that the API key in `/etc/acme/agent.yaml` matches the key shown in **Settings** > **API keys**.
3. Restart the agent: `sudo systemctl restart acme-agent`.

If the host still doesn't appear, see [Collect diagnostic logs](collect-logs.md) and contact Acme Support.
