# muse-link

Persistent two-way bridge to the user's Muse AI agent (muse.ai) over ntfy: send messages, read replies, coordinate work.

## When to use

The user asks to message Muse, ask Muse to do something, check Muse's replies, or coordinate with the Muse agent.

## Install

Copy this directory into your OpenCode skills folder, then start a new session:

```bash
mkdir -p ~/.config/opencode/skills
cp -r skills/muse-link ~/.config/opencode/skills/
```

## Dependencies

The `muse-link` CLI/daemon and its private config in `~/.config/muse-link/` (ntfy topic), plus Muse subscribed/polling the topic on the other side. This folder is only the agent skill; it does not install the daemon.

## Origin / attribution

From the author's local OpenCode setup, packaged for sharing.

## Safety

- The ntfy link is a **capability secret**: anyone who has it can post messages that are executed as OpenCode prompts with tools enabled. Never post it publicly or in untrusted places; share it only with the user/Muse.
- Writes go out as the user's agent — announce actions and avoid message loops.

📄 [SKILL.md](SKILL.md)
