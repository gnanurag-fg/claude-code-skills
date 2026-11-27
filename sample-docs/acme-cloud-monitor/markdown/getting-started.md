# Get started with Acme Cloud Monitor

Set up monitoring for your first host in about 10 minutes. This topic is for administrators who are new to Acme Cloud Monitor.

## Before you begin

- You need an Acme Cloud Monitor account with the **Administrator** role.
- The host must run a supported 64-bit Linux distribution or Windows Server 2019 or later.

## Install the agent

1. Sign in to the Acme console.
2. Select **Hosts** > **Add host**.
3. Copy the install command for your operating system.
4. On the host, run the command as an administrator:

   ```bash
   curl -sSL https://example.com/acme/install.sh | sudo bash -s -- --key YOUR_API_KEY
   ```

5. Return to the console and select **Verify**.

   The host appears in the **Hosts** list with the status **Reporting**.

## Next steps

- [Configure alerts](configure-alerts.md) so that you're notified when a metric crosses a threshold.
