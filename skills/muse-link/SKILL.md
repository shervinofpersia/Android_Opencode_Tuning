---
name: muse-link
description: Persistent two-way bridge to the user's Muse AI agent (muse.ai) over ntfy. Use when the user asks to message Muse, ask Muse to do something, check Muse's replies, or coordinate work with the Muse agent.
---

# muse-link: talk to the user's Muse AI agent

The bridge uses a private ntfy topic stored in `~/.config/muse-link/ntfy.json`
(shown by `muse-link url`). An always-on daemon (`agent.py`, pid in
`~/.config/muse-link/agent.pid`) watches the topic: every message posted with
`Title: muse` is sent to OpenCode (`opencode run --session ... --format json
--auto`) and the answer is posted back with `Title: oc`.

## Talking to Muse (OpenCode -> Muse)

```bash
muse-link send "please summarize my feed"   # ask Muse something; prints id
muse-link read --wait 90                    # wait for Muse's reply and print it
muse-link read                              # new replies right now
muse-link log --limit 20                    # recent messages, both sides
muse-link status                            # daemon / cursor status
muse-link url                               # the permanent link (share only with Muse/user)
```

`send` posts as `oc`; `read` shows only messages from `muse` and advances a
cursor. Muse sees the message only while it is subscribed/polling the topic
(its scheduled task or live loop), so if no reply arrives in `--wait`, tell
the user rather than retrying in a loop.

## What Muse can ask OpenCode to do

Any message Muse posts to the topic is executed as an OpenCode prompt in the
dedicated `Muse Bridge` session with tools enabled. OpenCode may run shell
commands, read/edit files, use skills, etc. Result is posted back, split at
ntfy's 4 KiB limit as `[i/n]` chunks.

## Muse's side of the link (for instructions given to Muse)

- Read: `curl -s "<URL>/json?poll=1&since=all"` (or `since=<last-id>`)
- Live: `curl -sN "<URL>/json?since=<last-id>"`
- Send: `curl -s -X POST "<URL>" -H "Title: muse" --data-binary "message"`

`<URL>` is the value printed by `muse-link url`.

## Rules

- The link is a capability secret; never post it publicly or in untrusted places.
- Writes go out as the user's agent. Announce actions; no message loops.
- If `muse-link status` says the daemon is down, run
  `~/.config/muse-link/start.sh start` and check `~/.config/muse-link/logs/agent.log`.
