---
name: telegram-ping
description: Sending the user a Telegram message. Use when the user asks to be pinged in Telegram: now, after a task finishes, when a monitor fires, or on any other condition.
---

# Telegram ping

```
curl -s --json '{"message":"**dotfiles**\nRender finished"}' http://vps:8644/webhooks/telegram-ping
```

The first line is the project name in bold, the message starts on the second line. The project name is the GitHub repo name from `git remote get-url origin` (`owner/dotfiles.git` → `dotfiles`); without a remote, the basename of `git rev-parse --show-toplevel`; outside a git repo, the basename of the working directory.

The message goes straight to the user's Telegram. A reply of `{"status": "delivered"}` means it arrived. `vps` is a tailnet host. If tailscaled runs with `--tun=userspace-networking`, add `-x http://localhost:1055` (its `--outbound-http-proxy-listen`).
