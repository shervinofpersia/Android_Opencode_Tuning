---
name: termufix-operator
description: Use when a user says they ran the Termufix/SHΞN™𝙵𝙸𝚇 connection script, sends a https://termufix.pages.dev/s/... session link, or asks to check/continue a Termux rescue session. Also use for creating a one-time Termufix join command or installing/repairing OpenCode through the rescue channel.
---

# Termufix operator

Termufix (`SHΞN™𝙵𝙸𝚇`) is a pre-OpenCode rescue channel for Termux. The user
runs one `curl ... | bash` command, then sends back a private session link. The
link is a capability; it is not a service password and must not be posted
publicly.

Local project and helper:

- `~/termufix/`
- `~/termufix/bin/termufix`
- Credentials: `~/.config/termufix/env` (mode 600)

## When the user says “the user ran the script / check access”

1. Ask for the session link printed by the script. It looks like:

   `https://termufix.pages.dev/s/s_xxxxxxxx/xxxxxxxx...`

   Do not ask for their service password or OpenCode password.

2. Check access:

   ```sh
   ~/termufix/bin/termufix state '<session-url>'
   ```

3. If it says `offline`, wait about 10 seconds and retry up to 3 times. If it is
   still offline, tell the user the device has not polled yet or Termux was
   closed, and ask them to keep the window open or rerun the same command.

4. Only after the session is `online`, report in simple language that access is
   established. Then run a read-only diagnostic first:

   ```sh
   ~/termufix/bin/termufix run '<session-url>' \
     'uname -a; getprop ro.product.model 2>/dev/null; getprop ro.build.version.release 2>/dev/null; df -h "$HOME"; opencode --version 2>&1 || true'
   ```

5. Explain what you found briefly and **ask permission before making changes**
   (installing, deleting, editing config, changing repositories, etc.). The
   operator will relay this to the user.

6. Send one command at a time with `run`. If it returns `busy`, wait and inspect
   with `state`; do not force a second command. Commands have a 900-second
   timeout and are not interactive, so use `-y` / `--yes` flags.

7. When finished, close the session:

   ```sh
   ~/termufix/bin/termufix close '<session-url>'
   ```

## Creating a join command

Users can create their own command at <https://termufix.pages.dev>: type a
small first name and the page produces the command and then the session link.

The operator can also create one:

```sh
~/termufix/bin/termufix new 'Name' 24
```

Send only the printed `curl ... | bash` line to the user. The token expires
(default/max 24 h; max 72 h). Do not reuse an old token after it expires.

For a permanent, name-based link:

```sh
~/termufix/bin/termufix alias <your-join-name>
```

This produces:

```sh
curl -fsSL https://termufix.pages.dev/join/<your-join-name> | bash
```

A named link is guessable; anyone who knows the name can start a session. Use a
random token when tighter control is needed. Revoke either kind with
`~/termufix/bin/termufix revoke <name-or-token>`.

## OpenCode handoff

Once the rescue channel is online:

- Check whether OpenCode is present:

  ```sh
  ~/termufix/bin/termufix run '<session-url>' 'opencode --version 2>&1 || true'
  ```

- If it is missing, ask permission, then repair `pkg`/APT and install OpenCode.
  Prefer the official Termux package or a known-good `.deb` URL supplied by the
  operator. Use non-interactive flags.
- To start a normal remote OpenCode session:

  ```sh
  ~/termufix/bin/termufix run '<session-url>' 'opencode pair --remote -y 2>&1'
  ```

  The printed `https://.../auth/connect/<code>` link is one-time. Redeem it for
  a session token and use it as `OPENCODE_PASSWORD` with `opencode api --server`.
  Do not put it in a public place.
- Once the normal OpenCode session works, the Termufix channel can be closed.

## Safety

- Treat the session URL and the join token as secrets.
- Never print `CLOUDFLARE_API_TOKEN` or `TERMUFIX_ADMIN_TOKEN`.
- Do not run destructive commands, package removals, `rm -rf`, credential
  exports, or key transfers without explicit permission.
- Do not copy the operator's main provider keys to the user's device. If keys
  are needed, use scoped/separate keys or the user's own login.
- If a transcript containing tokens is shared, recommend rotating them.
