# termufix-operator

Operate the Termufix/SHΞN™𝙵𝙸𝚇 pre-OpenCode rescue channel for Termux: check a session link, run read-only diagnostics, create/revoke join commands, and hand off to a normal OpenCode session.

## When to use

A user ran the Termufix connection script, sends a `https://termufix.pages.dev/s/...` session link, or asks to check/continue a Termux rescue session.

## Install

Copy this directory into your OpenCode skills folder, then start a new session:

```bash
mkdir -p ~/.config/opencode/skills
cp -r skills/termufix-operator ~/.config/opencode/skills/
```

## Dependencies

The `termufix` helper (expected at `~/termufix/bin/termufix` — adjust the path in SKILL.md to your install) and operator credentials in `~/.config/termufix/env` (mode 600). This folder is only the agent skill; it does not install the helper.

## Origin / attribution

SHΞN™𝙵𝙸𝚇 operator skill from the author's local OpenCode setup, packaged for sharing.

## Safety

- Session links and join tokens are **capability secrets**: anyone holding one can drive the rescue session. Never post them publicly; close/revoke sessions when finished, and rotate tokens if a transcript containing them is shared.
- Named join links (`/join/<your-join-name>`) are guessable — prefer a random, expiring token when tighter control is needed.
- Ask permission before making changes on the user's device; never print operator tokens or copy provider keys to the user's device.

📄 [SKILL.md](SKILL.md)
