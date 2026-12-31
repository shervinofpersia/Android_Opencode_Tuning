# Provider Config Template — قالب امن و قابل اشتراک برای کانفیگ پروایدرهای OpenCode

**When to use:** you maintain an `opencode.jsonc` with several providers /
custom endpoints / MCP servers and want a structure you can edit, back up,
and share (screenshots, gists, repos) without leaking keys — and without
breaking your working config every time you add a model.
**Prerequisite:** OpenCode installed; config at
`${XDG_CONFIG_HOME:-$HOME/.config}/opencode/opencode.jsonc` (or a project
`opencode.jsonc`). Keep the `$schema` line — your editor then validates
field names for your OpenCode version, which matters because provider/model
fields evolve between releases.

> Every value below is a placeholder. There are no real endpoints, keys, or
> account details in this template — keep it that way in your own copy:
> **keys come from environment variables, never from the file.**

## The rules (read first)

1. **Back up before every edit.**
   `cp opencode.jsonc "opencode.jsonc.bak-$(date +%Y%m%d-%H%M%S)"`
   A broken config can stop OpenCode from starting; a timestamped backup is
   a 5-second rollback.
2. **No secrets in the file.** Use `{env:PROVIDER_API_KEY}` placeholders
   (below). A config with env placeholders is safe to commit, screenshot,
   and share; a config with a pasted key is a credential leak the moment it
   leaves your machine. If a key ever lands in a shared file, rotate it —
   deleting the line afterwards is not enough.
3. **Validate after every edit** (checklist at the end) before starting a
   long session on the new config.
4. **One change at a time.** Add one provider or model, validate, smoke-test
   it, then add the next. When something breaks you know exactly what did it.

## Template

```jsonc
{
  "$schema": "https://opencode.ai/config.json",

  // Default models: "provider-id/model-id".
  // Pick a strong model for main work and a cheap/fast one for titles,
  // summaries, and other small jobs.
  "model": "my-provider/my-strong-model",
  "small_model": "my-provider/my-cheap-model",

  // Providers you never want loaded (built-ins you don't use, or a custom
  // one you're temporarily retiring without deleting its block).
  "disabled_providers": ["unused-builtin"],

  "provider": {
    // A custom provider: any OpenAI-compatible endpoint works through the
    // openai-compatible adapter. For a built-in provider you only need to
    // override the bits you change (options/models) under its known id.
    "my-provider": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "My Provider (display name)",
      "options": {
        // Placeholder endpoint — replace with your provider's base URL,
        // or keep it out of the file entirely via env:
        "baseURL": "{env:PROVIDER_BASE_URL}",
        // e.g. "baseURL": "https://YOUR-PROVIDER.example/v1",
        "apiKey": "{env:PROVIDER_API_KEY}"
      },
      "models": {
        "my-strong-model": {
          "name": "My Strong Model",
          // Context/output ceilings in tokens. Set these to the provider's
          // documented limits — OpenCode uses them for compaction and
          // request sizing; guessing high causes mid-session failures.
          "limit": { "context": 200000, "output": 32000 },
          // USD per 1M tokens, for cost display. Use the provider's
          // published prices; 0 is fine for local/free endpoints.
          "cost": { "input": 0, "output": 0, "cache_read": 0, "cache_write": 0 },
          // What the model can take in / produce. Only claim modalities
          // the endpoint really supports (e.g. add "image" to input only
          // if vision actually works through this provider).
          "modalities": { "input": ["text"], "output": ["text"] },
          // Capability flags your OpenCode version supports (check the
          // schema in your editor): tool calling, reasoning, attachments…
          "tool_call": true,
          "reasoning": false,
          "attachment": false
        },
        "my-cheap-model": {
          "name": "My Cheap Model",
          "limit": { "context": 128000, "output": 16000 },
          "cost": { "input": 0, "output": 0 },
          "modalities": { "input": ["text"], "output": ["text"] },
          "tool_call": true
        }
      }
    }

    // Add further providers as siblings with their own ids, each with its
    // own env vars (PROVIDER2_API_KEY, …) so keys rotate independently.
  },

  // Plugins by package name (optionally pinned "name@version").
  // Only list plugins you actually installed/trust — they run as you.
  "plugin": [
    // "some-plugin-package"
  ],

  // MCP servers. Same secret rule: tokens via {env:...}, never inline.
  "mcp": {
    "my-local-server": {
      "type": "local",
      "command": ["my-mcp-server", "--stdio"],
      "environment": { "MY_MCP_TOKEN": "{env:MY_MCP_TOKEN}" },
      "enabled": true
    },
    "my-remote-server": {
      "type": "remote",
      "url": "https://YOUR-MCP.example/mcp",
      "headers": { "Authorization": "Bearer {env:MY_MCP_TOKEN}" },
      "enabled": false
    }
  }
}
```

## Setting the environment variables

The placeholders read from the environment of the process that launches
OpenCode. Set them where your shell/session will have them, e.g. in your
shell profile (Termux: `~/.zshrc` or `~/.bashrc`):

```bash
export PROVIDER_API_KEY="…"          # your real key, only here
export PROVIDER_BASE_URL="https://YOUR-PROVIDER.example/v1"
export MY_MCP_TOKEN="…"
```

Keep that profile file private (`chmod 600`), never commit it, and prefer a
secret manager / keyring where your platform offers one. If OpenCode is
launched by a service or another app (not your interactive shell), make
sure the variables are set in *that* process's environment too — "works in
my terminal, fails in the app" is almost always this.

## Choosing defaults

- **`model`** — the model you trust for real work; optimize for quality and
  tool-calling reliability, not price.
- **`small_model`** — cheap and fast; it handles titles/summaries, so a
  weak-but-quick model is fine and saves real money over a month.
- **Fallbacks are manual by design:** keep a second provider block ready
  (different env key) so switching during an outage is a one-line `model`
  change — or just pick the other model in the TUI — instead of an
  emergency config rewrite.
- **`disabled_providers`** — park providers you don't use so model lists
  stay short and nothing phones home unexpectedly; deleting the block is
  for providers you're done with for good.
- **Stable ids:** provider/model ids appear in `model`, scripts, and
  session history. Rename display `name`s freely; treat ids as permanent.

## Validate after editing

1. **Syntax:** JSONC allows comments/trailing commas, plain `jq` does not.
   Use your editor's schema validation (the `$schema` line), or a JSONC
   parser if you have one. If your file is comment-free, `jq . opencode.jsonc`
   is a quick parse check.
2. **Config loads:** start OpenCode and confirm no config error; then list
   what it sees, e.g. `opencode models my-provider` (exact subcommand may
   vary by version — check `opencode --help`).
3. **Smoke test:** one tiny prompt on the new/default model, and one on
   `small_model`. Confirm the env vars resolved (an auth error here usually
   means the launching process didn't inherit them).
4. **Secret sweep before sharing:** search the file for anything that looks
   like a key before committing/screenshotting:
   `grep -nE 'sk-|api[_-]?key.*[A-Za-z0-9]{16,}' opencode.jsonc`
   (the `{env:...}` placeholders should be the only matches, if any).
5. **Rollback if needed:** restore the timestamped backup from rule 1 —
   don't debug a broken config from memory.

## Sample prompt

> Read my `opencode.jsonc`. First copy it to a timestamped backup. Then add
> a custom provider with id `my-provider` using the openai-compatible
> adapter, `baseURL`/`apiKey` from `{env:PROVIDER_BASE_URL}` /
> `{env:PROVIDER_API_KEY}` (never write a real key into the file), and one
> model with limit/cost/modalities I give you. Validate the JSONC against
> the schema, show me the diff, and tell me the exact `export` lines I need
> to add to my shell profile.
