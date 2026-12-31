# terminux-charcoal-theme — تم تیره‌ی «Terminux Charcoal» برای TUI اوپن‌کد

A dark, neutral OpenCode TUI theme with a single orange accent — built for
long sessions in Termux/Android terminals where saturated blue/purple themes
get tiring. Light variants are included for every token, so switching the
terminal to light mode does not leave you with unreadable text.

## Palette

| Role | Dark | Light |
|---|---|---|
| background | `#0d0d0f` | `#f4f4f5` |
| text (ink) | `#ececed` | `#17171a` |
| primary | `#ff7a00` | `#c65300` |
| accent | `#ffa64d` | `#ff7a00` |
| success | `#3ddc84` | `#0f7a4d` |
| warning | `#ffb020` | `#9a6200` |
| error | `#ff4d6d` | `#c81e3a` |
| info / muted gray | `#8b8b95` | `#5c5c66` |

Panels, elements, borders, diff colors, Markdown, and syntax tokens are all
mapped from the same palette (see `defs` + `theme` in the JSON).

## Install

From this folder:

```bash
bash install.sh
```

This copies `terminux-charcoal.json` to
`${XDG_CONFIG_HOME:-$HOME/.config}/opencode/themes/` and prints the snippet
to add to `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/tui.json`:

```json
{"theme": "Terminux Charcoal"}
```

The installer **does not overwrite your `tui.json`** — merge the `theme` key
into the existing object yourself, or let the installer do a safe merge
(other keys preserved, timestamped backup taken first):

```bash
bash install.sh --set-theme
```

Re-running is safe (idempotent): if the installed theme file differs from
this one, the old copy is backed up as `terminux-charcoal.json.bak-<timestamp>`
before being replaced.

> Note: some OpenCode builds list custom themes by file name instead of
> display name. If `Terminux Charcoal` does not take effect, use
> `{"theme": "terminux-charcoal"}`.

Restart OpenCode (or reopen the TUI) after installing so the theme loads.

## Files

| File | Purpose |
|---|---|
| `terminux-charcoal.json` | Theme definition (`$schema: https://opencode.ai/theme.json`, `defs` + `theme` with dark/light values) |
| `install.sh` | Idempotent installer (`--set-theme`, `--uninstall`, `--help`) |

## Customize

Edit the `defs` values in your installed copy
(`~/.config/opencode/themes/terminux-charcoal.json`) — every `theme` token
references a `def` by name, so changing one hex value recolors everything
that uses it. Keep the dark/light pairs in sync.

## Uninstall

```bash
bash install.sh --uninstall
```

Removes the theme file only; remove the `"theme"` key from `tui.json`
yourself if you added it.
