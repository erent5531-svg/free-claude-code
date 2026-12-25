# Use Free Claude Code from an iPhone with GitHub Codespaces

This setup runs FCC and the Codex CLI in a GitHub Codespace. Your iPhone is only
the browser/client; the Codespace supplies the Linux environment that iOS does
not provide.

## Before you create a Codespace

- Confirm GitHub Codespaces is available on your account.
- Check **GitHub Settings → Billing and licensing → Usage** and set a spending
  limit of **$0** if you do not want any paid usage. Do not create a machine if
  GitHub says the free allowance is exhausted or asks you to enable paid usage.
- This repository's Codespaces port is configured as **private**. Do not change
  port 8082 to public.

GitHub may change free allowances and machine pricing. A free setup is not a
promise of unlimited compute.

## Create it from an iPhone

1. Open your fork:
   https://github.com/erent5531-svg/free-claude-code
2. Select the `iphone-codespaces-setup` branch.
3. Open **Code → Codespaces → Create codespace on iphone-codespaces-setup**.
4. Choose a free-eligible machine size if one is offered. If only paid options
   are offered, stop rather than starting one.
5. Wait for the Codespace to build. The first build installs Python 3.14.10,
   the locked FCC dependencies, and the Codex CLI. It can take several minutes.
6. If the terminal does not start automatically, run:

   ```bash
   bash .devcontainer/start.sh
   ```

7. Open the **Ports** tab, find port **8082**, and open its forwarded address.
   Confirm its visibility is **Private**. Sign in to GitHub if prompted.
8. FCC Admin should open in Safari. The Code page uses the Codex CLI installed
   in the Codespace.

## Connect a model provider

FCC does not provide unlimited model inference. In Admin → Providers, connect a
provider that currently offers a free quota, or use an eligible account-based
OAuth provider. Provider quotas, model availability, phone verification,
regional availability, and terms can change.

- Do not paste API keys into chat, GitHub commits, screenshots, or source files.
- Add credentials only in FCC's Admin provider settings.
- Check the provider's own pricing page before using it. A free label can have
  rate limits and can change.
- Do not enter payment details if the goal is strictly zero paid usage.

## Start using the browser coding session

1. Open **Admin → Providers** and connect an eligible provider.
2. Apply a model that is available for that provider.
3. Open **Admin → Code**.
4. Create a session and choose a workspace folder in the Codespace.
5. Send a small test task first, such as asking the agent to explain the project.
6. Review file changes and approvals before allowing commands that modify files.

## Security and privacy

- The Codespaces container listens on port 8082, but the forwarded port is
  configured as **Private**, not Public.
- The Admin security check accepts the Codespaces forwarding hostname only
  when the process explicitly opts in and the hostname matches GitHub's
  configured forwarding domain. Local-only behavior remains the default.
- Keep the Codespace and GitHub account protected with strong authentication.
- Never share the forwarded URL or make the port public.
- Stop the Codespace when finished. A stopped Codespace does not use active
  compute, but stored Codespaces consume storage quota and may be deleted under
  GitHub retention policies.

## Troubleshooting

- **Build fails:** Reopen the Codespace terminal and inspect the first failing
  command. Re-run `bash .devcontainer/setup.sh` after correcting the issue.
- **Admin shows 403:** Confirm the Codespace was created from
  `iphone-codespaces-setup`, port 8082 is Private, and the server was started
  with `.devcontainer/start.sh`.
- **Code page says Codex is unavailable:** Run
  `npm install --global @openai/codex`, then restart FCC.
- **No models appear:** Connect a provider and apply an available model in
  Admin → Providers.
- **Server is stopped:** Run `bash .devcontainer/start-background.sh` in the terminal.

This guide does not deploy a permanent public server. Codespaces is a
development workspace and may stop when idle or when its usage allowance ends.
